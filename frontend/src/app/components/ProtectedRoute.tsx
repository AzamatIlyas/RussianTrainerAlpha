import { useState, useEffect } from "react";
import { Navigate } from "react-router";
import { authService } from "../../services/authService";
import { Loader } from "lucide-react";

interface ProtectedRouteProps {
  children: React.ReactNode;
}

export function ProtectedRoute({ children }: ProtectedRouteProps) {
  const [isChecking, setIsChecking] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    const checkAuth = async () => {
      try {
        // First check if token exists
        if (!authService.isLoggedIn()) {
          setIsAuthenticated(false);
          setIsChecking(false);
          return;
        }

        // Then validate token by fetching user data
        await authService.getCurrentUser();
        setIsAuthenticated(true);
      } catch (error) {
        console.error("Auth validation failed:", error);
        // Token is invalid or expired
        authService.logout();
        setIsAuthenticated(false);
      } finally {
        setIsChecking(false);
      }
    };

    checkAuth();
  }, []);

  if (isChecking) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Loader className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
          <p className="text-gray-700">Проверка авторизации...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
}
