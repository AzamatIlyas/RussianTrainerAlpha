// API Configuration

export const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";//'https://russiantrainer.onrender.com';

export const API_ENDPOINTS = {
  // Auth
  AUTH_LOGIN: '/auth/login',
  AUTH_REGISTER: '/auth/register',
  AUTH_LOGOUT: '/auth/logout',
  AUTH_REFRESH: '/auth/refresh',

  // User
  USER_ME: '/users/me',
  USER_STATS: '/users/me/stats',
  USER_PROFILE: '/users/{id}',
  USER_UPDATE: '/users/{id}',

  // Grammar
  GRAMMAR_THEMES: '/grammar/themes',
  GRAMMAR_THEME_DETAIL: '/grammar/themes/{id}',
  GRAMMAR_LESSONS: '/grammar/themes/{themeId}/lessons',
  GRAMMAR_QUESTIONS: '/grammar/themes/{themeId}/questions',

  // Books
  BOOKS_LIST: '/book/',
  BOOKS_DETAIL: '/book/{id}',
  BOOKS_UPLOAD: '/book/upload',
  BOOKS_DOWNLOAD: '/book/{id}/download',
  BOOKS_IMAGE_URL: '/book/{id}/image-url',
  BOOKS_IMAGE_URLS_BULK: '/book/image-urls/bulk',

  // Words & Flashcards
  WORDS_LIST: '/words/',
  WORDS_DETAIL: '/words/{id}',
  CARDS_LIST: '/cards/',
  CARDS_CORRECT: '/cards/{wordId}/correct',
  CARDS_WRONG: '/cards/{wordId}/wrong',

  // Tests
  TESTS_LIST: '/tests/',
  TESTS_DETAIL: '/tests/{id}',
  TESTS_QUESTIONS: '/tests/{id}/questions',
  TESTS_PROGRESS: '/tests/{id}/progress',
  TESTS_HISTORY: '/tests/{id}/history',
  TESTS_HISTORY_BULK: '/tests/history/bulk',
  TESTS_SUBMIT: '/tests/{id}/submit',

  // Levels
  LEVELS_LIST: '/level/',
  LEVELS_DETAIL: '/level/{id}',

  // Chat/AI
  CHAT_SEND: '/chat/',
  CHAT_HISTORY: '/chat/history',
};

export class APIError extends Error {
  constructor(
    public status: number,
    message: string,
    public data?: any
  ) {
    super(message);
    this.name = 'APIError';
  }
}
