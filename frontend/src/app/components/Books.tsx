import { useState, useEffect } from "react";
import { Loader, Download, BookOpen, Plus } from "lucide-react";
import { bookService, Book } from "../../services/bookService";
import { authService } from "../../services/authService";

interface BookWithProgress extends Book {
  isDownloading?: boolean;
  isCoverLoading?: boolean;
}

const isAbsoluteUrl = (url?: string | null): boolean =>
  Boolean(url && /^https?:\/\//i.test(url));

export function Books() {
  const [books, setBooks] = useState<BookWithProgress[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showUploadForm, setShowUploadForm] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [isAdmin, setIsAdmin] = useState(false);

  const [formData, setFormData] = useState({
    title: "",
    author: "",
    year: new Date().getFullYear().toString(),
    description: "",
    pdfFile: null as File | null,
    coverFile: null as File | null,
  });

  useEffect(() => {
    loadUser();
    loadBooks();
  }, []);

  const loadUser = async () => {
    try {
      const currentUser = await authService.getCurrentUser();
      setIsAdmin(!!currentUser.is_admin);
    } catch {
      setIsAdmin(false);
    }
  };

  const loadBooks = async () => {
    try {
      setError(null);
      setIsLoading(true);
      const data = await bookService.getBooks();
      setBooks(
        data.map((book) => ({
          ...book,
          image_url: isAbsoluteUrl(book.image_url) ? book.image_url : undefined,
          isCoverLoading: Boolean(book.image_url && !isAbsoluteUrl(book.image_url)),
        }))
      );
      
      // Load covers for books where image_url is an object key in storage
      const booksWithImages = data.filter(
        (book) => book.image_url && !isAbsoluteUrl(book.image_url)
      );
      if (booksWithImages.length > 0) {
        const bookIds = booksWithImages.map(book => book.id);
        const bulkImageUrls = await bookService.getBulkImageUrls(bookIds);
        const imageUrlMap = new Map(bulkImageUrls.items.map(item => [item.book_id, item.image_url]));
        
        setBooks(prevBooks => prevBooks.map(book => {
          const imageUrl = imageUrlMap.get(book.id);
          return {
            ...book,
            image_url: imageUrl || book.image_url,
            isCoverLoading: false,
          };
        }));
      } else {
        setBooks((prevBooks) =>
          prevBooks.map((book) => ({ ...book, isCoverLoading: false }))
        );
      }
    } catch (err: any) {
      setError(err.message || "Failed to load books");
    } finally {
      setIsLoading(false);
    }
  };

  const loadBookCover = async (bookId: number) => {
    setBooks((prev) =>
      prev.map((b) =>
        b.id === bookId ? { ...b, isCoverLoading: true } : b
      )
    );
    try {
      const result = await bookService.getImageUrl(bookId);
      setBooks((prev) =>
        prev.map((b) =>
          b.id === bookId
            ? {
                ...b,
                image_url: result.url || undefined,
                isCoverLoading: false,
              }
            : b
        )
      );
    } catch (err: any) {
      console.error("Failed to load cover:", err);
      setBooks((prev) =>
        prev.map((b) =>
          b.id === bookId
            ? { ...b, image_url: undefined, isCoverLoading: false }
            : b
        )
      );
    }
  };

  const handleDownload = async (bookId: number) => {
    try {
      setBooks((prev) =>
        prev.map((b) =>
          b.id === bookId ? { ...b, isDownloading: true } : b
        )
      );

      const result = await bookService.getDownloadUrl(bookId);
      // Open the presigned URL in a new tab
      window.open(result.url, "_blank");
    } catch (err: any) {
      alert("Failed to download book: " + err.message);
    } finally {
      setBooks((prev) =>
        prev.map((b) =>
          b.id === bookId ? { ...b, isDownloading: false } : b
        )
      );
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value, files } = e.target;

    if (files) {
      if (name === "pdfFile") {
        setFormData((prev) => ({ ...prev, pdfFile: files[0] }));
      } else if (name === "coverFile") {
        setFormData((prev) => ({ ...prev, coverFile: files[0] }));
      }
    } else {
      setFormData((prev) => ({ ...prev, [name]: value }));
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.title || !formData.author || !formData.pdfFile) {
      setUploadError("Please fill in all required fields");
      return;
    }

    try {
      setUploadError(null);
      setIsUploading(true);

      const response = await bookService.uploadBook(
        formData.title,
        formData.author,
        formData.pdfFile,
        formData.coverFile || undefined,
        formData.description || undefined,
        parseInt(formData.year) || new Date().getFullYear()
      );

      // Add the new book to the list
      setBooks((prev) => [
        ...prev,
        {
          ...(response as BookWithProgress),
          image_url: isAbsoluteUrl(response.image_url) ? response.image_url : undefined,
          isCoverLoading: Boolean(response.image_url && !isAbsoluteUrl(response.image_url)),
        },
      ]);
      if (response.image_url) {
        loadBookCover(response.id);
      }

      // Reset form
      setFormData({
        title: "",
        author: "",
        year: new Date().getFullYear().toString(),
        description: "",
        pdfFile: null,
        coverFile: null,
      });
      setShowUploadForm(false);
    } catch (err: any) {
      setUploadError(err.message || "Failed to upload book");
    } finally {
      setIsUploading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Loader className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h2 className="mb-2">📚 Библиотека</h2>
          <p className="text-gray-600">
            Читайте русские книги и развивайте словарный запас
          </p>
        </div>
        {isAdmin && (
          <button
            onClick={() => setShowUploadForm(!showUploadForm)}
            className="flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg shadow-md hover:bg-blue-700 hover:shadow-lg transition-all"
          >
            <Plus className="w-5 h-5" />
            Добавить книгу
          </button>
        )}
      </div>

      {/* Upload Form */}
      {isAdmin && showUploadForm && (
        <div className="bg-white rounded-xl shadow-md p-6 mb-8 border border-gray-200">
          <h3 className="text-lg font-semibold mb-4">Загрузить новую книгу</h3>
          {uploadError && (
            <div className="mb-4 p-4 bg-red-100 border border-red-300 text-red-700 rounded-lg">
              {uploadError}
            </div>
          )}
          <form onSubmit={handleUpload} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Название книги *
                </label>
                <input
                  type="text"
                  name="title"
                  value={formData.title}
                  onChange={handleInputChange}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Например: Война и мир"
                  disabled={isUploading}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Автор книги *
                </label>
                <input
                  type="text"
                  name="author"
                  value={formData.author}
                  onChange={handleInputChange}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Например: Лев Толстой"
                  disabled={isUploading}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Год публикации *
                </label>
                <input
                  type="number"
                  name="year"
                  value={formData.year}
                  onChange={handleInputChange}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Например: 1869"
                  disabled={isUploading}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Описание (опционально)
                </label>
                <input
                  type="text"
                  name="description"
                  value={formData.description}
                  onChange={handleInputChange}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Описание книги"
                  disabled={isUploading}
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                PDF файл *
              </label>
              <input
                type="file"
                name="pdfFile"
                accept=".pdf"
                onChange={handleInputChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                disabled={isUploading}
              />
              <p className="text-xs text-gray-500 mt-1">
                Максимум 50MB. Форматы: PDF
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Обложка (опционально)
              </label>
              <input
                type="file"
                name="coverFile"
                accept="image/*"
                onChange={handleInputChange}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                disabled={isUploading}
              />
              <p className="text-xs text-gray-500 mt-1">
                Максимум 10MB. Форматы: JPEG, PNG, WebP, GIF
              </p>
            </div>
            <div className="flex gap-3 justify-end pt-4">
              <button
                type="button"
                onClick={() => setShowUploadForm(false)}
                disabled={isUploading}
                className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-all"
              >
                Отменить
              </button>
              <button
                type="submit"
                disabled={isUploading}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all disabled:opacity-50 flex items-center gap-2"
              >
                {isUploading ? (
                  <>
                    <Loader className="w-4 h-4 animate-spin" />
                    Загрузка...
                  </>
                ) : (
                  "Загрузить"
                )}
              </button>
            </div>
          </form>
        </div>
      )}

      {error && (
        <div className="mb-6 p-4 bg-red-100 border border-red-300 text-red-700 rounded-lg">
          {error}
        </div>
      )}

      {/* Books Grid */}
      {books.length === 0 ? (
        <div className="text-center py-12">
          <BookOpen className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <p className="text-gray-600">
            Нет книг в библиотеке. Добавьте первую книгу!
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {books.map((book) => (
            <div
              key={book.id}
              className="bg-white rounded-xl shadow-md hover:shadow-xl transition-all overflow-hidden border border-gray-200 group"
            >
              {/* Book Cover */}
              <div className="relative w-full h-64 bg-gradient-to-br from-blue-200 to-indigo-200 flex items-center justify-center overflow-hidden">
                {book.image_url ? (
                  <img
                    src={book.image_url}
                    alt={book.title}
                    className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
                    loading="lazy"
                    onError={() =>
                      setBooks((prevBooks) =>
                        prevBooks.map((currentBook) =>
                          currentBook.id === book.id
                            ? {
                                ...currentBook,
                                image_url: undefined,
                                isCoverLoading: false,
                              }
                            : currentBook
                        )
                      )
                    }
                  />
                ) : book.isCoverLoading ? (
                  <Loader className="w-8 h-8 animate-spin text-blue-600" />
                ) : (
                  <BookOpen className="w-16 h-16 text-blue-500 absolute" />
                )}
              </div>

              {/* Book Info */}
              <div className="p-4">
                <h3 className="font-semibold text-gray-800 mb-1 line-clamp-2">
                  {book.title}
                </h3>
                <p className="text-sm text-gray-600 mb-3 line-clamp-1">
                  {book.author}
                </p>

                {book.level && (
                  <div className="mb-3">
                    <span className="inline-block px-2 py-1 text-xs font-medium bg-blue-100 text-blue-700 rounded">
                      {book.level}
                    </span>
                  </div>
                )}

                {book.description && (
                  <p className="text-xs text-gray-500 mb-4 line-clamp-2">
                    {book.description}
                  </p>
                )}

                <button
                  onClick={() => handleDownload(book.id)}
                  disabled={book.isDownloading}
                  className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all disabled:opacity-50 text-sm font-medium"
                >
                  {book.isDownloading ? (
                    <>
                      <Loader className="w-4 h-4 animate-spin" />
                      Загрузка...
                    </>
                  ) : (
                    <>
                      <Download className="w-4 h-4" />
                      Скачать
                    </>
                  )}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Info Section */}
      <div className="mt-12 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-2xl p-8 border border-blue-200">
        <h3 className="mb-4">📖 Наша библиотека</h3>
        <ul className="space-y-3 text-gray-700">
          <li className="flex items-start gap-3">
            <span className="text-blue-600 font-bold">•</span>
            <span>Классические произведения русской литературы</span>
          </li>
          <li className="flex items-start gap-3">
            <span className="text-blue-600 font-bold">•</span>
            <span>
              Подобранные по уровню сложности для разных уровней обучения
            </span>
          </li>
          <li className="flex items-start gap-3">
            <span className="text-blue-600 font-bold">•</span>
            <span>Совершенствуйте навыки чтения и расширяйте словарный запас</span>
          </li>
          <li className="flex items-start gap-3">
            <span className="text-blue-600 font-bold">•</span>
            <span>Все книги доступны для скачивания в высоком качестве</span>
          </li>
        </ul>
      </div>
    </div>
  );
}
