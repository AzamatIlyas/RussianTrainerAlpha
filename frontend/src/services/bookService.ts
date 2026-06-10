import { apiClient } from './api';
import { API_ENDPOINTS } from '../config/api';

export interface Book {
  id: number;
  title: string;
  author: string;
  description?: string;
  year: number;
  file_url?: string;
  image_url?: string;
  created_at?: string;
  // Aliases for convenience
  coverImageUrl?: string;
  pdfUrl?: string;
  level?: string;
  createdAt?: string;
  updatedAt?: string;
}

export interface BookUploadResponse {
  id: number;
  title: string;
  author: string;
  year: number;
  description?: string;
  file_url?: string;
  image_url?: string;
  created_at?: string;
}

export interface BookImageUrlItem {
  book_id: number;
  image_url?: string | null;
}

export interface BookImageUrlsBulkResponse {
  items: BookImageUrlItem[];
}

class BookService {
  async getBooks(): Promise<Book[]> {
    return apiClient.get<Book[]>(API_ENDPOINTS.BOOKS_LIST);
  }

  async getBook(id: number): Promise<Book> {
    return apiClient.get<Book>(
      API_ENDPOINTS.BOOKS_DETAIL.replace('{id}', String(id))
    );
  }

  async uploadBook(
    title: string,
    author: string,
    pdfFile: File,
    coverImageFile?: File,
    description?: string,
    year?: number
  ): Promise<BookUploadResponse> {
    const formData = new FormData();
    formData.append('title', title);
    formData.append('author', author);
    formData.append('year', String(year || new Date().getFullYear()));
    if (description) {
      formData.append('description', description);
    }
    formData.append('file', pdfFile);
    if (coverImageFile) {
      formData.append('image', coverImageFile);
    }

    return apiClient.request<BookUploadResponse>(
      API_ENDPOINTS.BOOKS_UPLOAD,
      {
        method: 'POST',
        headers: {
          // Remove Content-Type header to let browser set it with boundary
        },
        body: formData,
      }
    );
  }

  async getDownloadUrl(id: number): Promise<{ url: string }> {
    const response = await apiClient.get<{ download_url?: string; url?: string }>(
      API_ENDPOINTS.BOOKS_DOWNLOAD.replace('{id}', String(id))
    );
    // Backend returns download_url, normalize to url
    return {
      url: response.download_url || response.url || '',
    };
  }

  async getImageUrl(id: number): Promise<{ url: string; image_url?: string }> {
    const response = await apiClient.get<{ url?: string; image_url?: string }>(
      API_ENDPOINTS.BOOKS_IMAGE_URL.replace('{id}', String(id))
    );
    // Backend returns image_url, normalize to url
    return {
      url: response.image_url || response.url || '',
      image_url: response.image_url,
    };
  }

  async getBulkImageUrls(bookIds: number[]): Promise<BookImageUrlsBulkResponse> {
    return apiClient.post<BookImageUrlsBulkResponse>(
      API_ENDPOINTS.BOOKS_IMAGE_URLS_BULK,
      { book_ids: bookIds }
    );
  }

  async deleteBook(id: number): Promise<void> {
    return apiClient.delete(
      API_ENDPOINTS.BOOKS_DETAIL.replace('{id}', String(id))
    );
  }
}

export const bookService = new BookService();
