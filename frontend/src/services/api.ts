import { API_BASE_URL, APIError, API_ENDPOINTS } from '../config/api';

interface FetchOptions extends RequestInit {
  body?: any;
  queryParams?: Record<string, string | number | boolean | undefined>;
  retry?: boolean;
}

class APIClient {
  private baseURL: string;
  private defaultHeaders: Record<string, string>;
  private refreshPromise: Promise<string | null> | null;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
    this.defaultHeaders = {
      'Content-Type': 'application/json',
    };
    this.refreshPromise = null;
  }

  private getAuthToken(): string | null {
    return localStorage.getItem('accessToken');
  }

  private buildUrl(endpoint: string, params?: Record<string, string | number>): string {
    let url = `${this.baseURL}${endpoint}`;

    if (params) {
      Object.entries(params).forEach(([key, value]) => {
        url = url.replace(`{${key}}`, String(value));
      });
    }

    return url;
  }

  private buildQueryString(params?: Record<string, string | number | boolean | undefined>): string {
    if (!params) return '';

    const filtered = Object.entries(params)
      .filter(([, value]) => value !== undefined)
      .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`)
      .join('&');

    return filtered ? `?${filtered}` : '';
  }

  private async handleResponse<T>(response: Response): Promise<T> {
    const contentType = response.headers.get('content-type');
    let data: any;

    if (contentType?.includes('application/json')) {
      data = await response.json();
    } else {
      data = await response.text();
    }

    if (!response.ok) {
      throw new APIError(
        response.status,
        data?.detail || data?.message || `HTTP ${response.status}`,
        data
      );
    }

    return data as T;
  }

  private async refreshAccessToken(): Promise<string | null> {
    if (this.refreshPromise) {
      return this.refreshPromise;
    }

    const refreshToken = localStorage.getItem('refreshToken');
    if (!refreshToken) {
      return null;
    }

    this.refreshPromise = (async () => {
      try {
        const url = `${this.baseURL}${API_ENDPOINTS.AUTH_REFRESH}?refresh_token=${encodeURIComponent(refreshToken)}`;
        const response = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
        });
        const data = await this.handleResponse<{ access_token?: string; refresh_token?: string }>(response);
        if (data?.access_token) {
          localStorage.setItem('accessToken', data.access_token);
        }
        if (data?.refresh_token) {
          localStorage.setItem('refreshToken', data.refresh_token);
        }
        return data?.access_token || null;
      } catch {
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        return null;
      } finally {
        this.refreshPromise = null;
      }
    })();

    return this.refreshPromise;
  }

  async request<T>(endpoint: string, options: FetchOptions = {}): Promise<T> {
    const {
      method = 'GET',
      headers = {},
      body,
      queryParams,
      retry = false,
      ...restOptions
    } = options;

    const url = this.buildUrl(endpoint) + this.buildQueryString(queryParams);

    // ✅ Мержим все заголовки сразу, затем удаляем Content-Type для FormData
    let finalHeaders: Record<string, string> = {
      ...this.defaultHeaders,
      ...(headers as Record<string, string>),
    };

    if (body instanceof FormData) {
      delete finalHeaders['Content-Type'];
    }

    const token = this.getAuthToken();
    if (token) {
      finalHeaders['Authorization'] = `Bearer ${token}`;
    }

    const fetchOptions: RequestInit = {
      method,
      headers: finalHeaders,
      ...restOptions,
    };

    if (body) {
      fetchOptions.body = body instanceof FormData
        ? body
        : typeof body === 'string'
          ? body
          : JSON.stringify(body);
    }

    try {
      const response = await fetch(url, fetchOptions);
      return await this.handleResponse<T>(response);
    } catch (error) {
      if (error instanceof APIError && error.status === 401 && !retry) {
        const isAuthEndpoint =
          endpoint === API_ENDPOINTS.AUTH_LOGIN ||
          endpoint === API_ENDPOINTS.AUTH_REGISTER ||
          endpoint === API_ENDPOINTS.AUTH_REFRESH;

        if (!isAuthEndpoint) {
          const refreshed = await this.refreshAccessToken();
          if (refreshed) {
            return this.request<T>(endpoint, { ...options, retry: true });
          }
        }
      }
      if (error instanceof APIError) throw error;
      throw new APIError(0, 'Network error', error);
    }
  }

  async get<T>(endpoint: string, options?: FetchOptions): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: 'GET' });
  }

  async post<T>(endpoint: string, body?: any, options?: FetchOptions): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: 'POST', body });
  }

  async put<T>(endpoint: string, body?: any, options?: FetchOptions): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: 'PUT', body });
  }

  async patch<T>(endpoint: string, body?: any, options?: FetchOptions): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: 'PATCH', body });
  }

  async delete<T>(endpoint: string, options?: FetchOptions): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: 'DELETE' });
  }
}

export const apiClient = new APIClient();
