import { Outlet, Link, useLocation, useNavigate } from "react-router";
import { Home, BookOpen, FileText, MessageSquare, User, Sparkles, Library, LogOut } from "lucide-react";
import { useState, useEffect } from "react";
import { authService } from "../../services/authService";

interface UserData {
  id: number;
  email: string;
  first_name?: string;
  last_name?: string;
}

export function RootLayout() {
  const location = useLocation();
  const navigate = useNavigate();
  const [user, setUser] = useState<UserData | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const loadUser = async () => {
      try {
        if (authService.isLoggedIn()) {
          const currentUser = await authService.getCurrentUser();
          setUser(currentUser);
        }
      } catch (error) {
        console.error("Failed to load user:", error);
      } finally {
        setIsLoading(false);
      }
    };

    loadUser();
  }, []);

  const handleLogout = async () => {
    try {
      await authService.logout();
      setUser(null);
      navigate("/login", { replace: true });
    } catch (error) {
      console.error("Logout failed:", error);
    }
  };

  const navigation = [
    { name: "Главная", path: "/", icon: Home },
    { name: "Карточки", path: "/flashcards", icon: BookOpen },
    { name: "Книги", path: "/books", icon: Library },
    { name: "Тесты", path: "/tests", icon: FileText },
    { name: "Правила", path: "/grammar", icon: Sparkles },
    { name: "ИИ Помощник", path: "/ai-assistant", icon: MessageSquare },
    { name: "Профиль", path: "/profile", icon: User },
  ];

  return (
    <div className="size-full flex flex-col bg-gradient-to-br from-blue-50 to-indigo-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="px-6 py-4 flex justify-between items-center">
          <div>
            <h1 className="font-bold text-blue-600">🇷🇺 Русский язык</h1>
            <p className="text-sm text-gray-600">Платформа для изучения русского языка</p>
          </div>
          {!isLoading && user && (
            <div className="flex items-center gap-6">
              <div className="flex items-center gap-2 px-4 py-2 bg-yellow-50 rounded-lg">
                <span className="text-lg">⚡</span>
                <div>
                  <p className="text-xs text-gray-600">Опыт</p>
                  <p className="text-lg font-bold text-yellow-600">{user.xp || 0}</p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm font-medium text-gray-700">{user.first_name || user.email}</p>
                <p className="text-xs text-gray-500">{user.email}</p>
              </div>
              <button
                onClick={handleLogout}
                className="p-2 hover:bg-red-100 text-red-600 rounded-lg transition-all"
                title="Выход"
              >
                <LogOut className="w-5 h-5" />
              </button>
            </div>
          )}
        </div>
      </header>

      <div className="flex-1 flex overflow-hidden">
        {/* Sidebar Navigation */}
        <nav className="w-64 bg-white shadow-md border-r border-gray-200 overflow-y-auto">
          <div className="p-4 space-y-2">
            {navigation.map((item) => {
              const isActive = location.pathname === item.path ||
                (item.path !== "/" && location.pathname.startsWith(item.path));
              const Icon = item.icon;

              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
                    isActive
                      ? "bg-blue-600 text-white shadow-md"
                      : "text-gray-700 hover:bg-gray-100"
                  }`}
                >
                  <Icon className="w-5 h-5" />
                  <span className="font-medium">{item.name}</span>
                </Link>
              );
            })}
          </div>
        </nav>

        {/* Main Content */}
        <main className="flex-1 overflow-y-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
