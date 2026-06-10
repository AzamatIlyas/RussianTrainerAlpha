import { apiClient } from './api';
import { API_ENDPOINTS } from '../config/api';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
}

export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  is_admin: boolean;
  xp?: number;
  level_id?: number;
}

export interface AuthResponse {
  user: User;
  access_token?: string;
  refresh_token?: string;
}

class AuthService {
  async login(email: string, password: string): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>(
      API_ENDPOINTS.AUTH_LOGIN,
      { email, password }
    );
    
    // Store token in localStorage
    if (response.access_token) {
      localStorage.setItem('accessToken', response.access_token);
    }
    if (response.refresh_token) {
      localStorage.setItem('refreshToken', response.refresh_token);
    }
    
    return response;
  }

  async register(
    email: string,
    password: string,
    first_name: string,
    last_name: string
  ): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>(
      API_ENDPOINTS.AUTH_REGISTER,
      { email, password, first_name, last_name }
    );
    
    // Store token in localStorage
    if (response.access_token) {
      localStorage.setItem('accessToken', response.access_token);
    }
    if (response.refresh_token) {
      localStorage.setItem('refreshToken', response.refresh_token);
    }
    
    return response;
  }

  async logout(): Promise<void> {
    try {
      await apiClient.post(API_ENDPOINTS.AUTH_LOGOUT);
    } finally {
      // Clear tokens
      localStorage.removeItem('accessToken');
      localStorage.removeItem('refreshToken');
    }
  }

  async getCurrentUser(): Promise<User> {
    return apiClient.get<User>(API_ENDPOINTS.USER_ME);
  }

  getToken(): string | null {
    return localStorage.getItem('accessToken');
  }

  isLoggedIn(): boolean {
    return !!this.getToken();
  }
}

export const authService = new AuthService();
