import { apiClient } from './api';
import { API_ENDPOINTS } from '../config/api';

export interface GrammarTheme {
  id: number;
  title: string;
  text_content?: string;
  parent_id?: number | null;
  description?: string;
  name?: string;
  lessonCount?: number;
  progress?: number;
}

export interface GrammarLesson {
  id: number;
  themeId: number;
  title: string;
  content: string;
  explanation?: string;
  examples?: string[];
}

export interface GrammarQuestion {
  id: number;
  theme_id: number;
  question_text: string;
  correct_answer: string;
  wrong_answer1: string;
  wrong_answer2: string;
  wrong_answer3: string;
  explanation?: string;
}

export interface GrammarThemeDetail extends GrammarTheme {
  questions?: GrammarQuestion[];
}

class GrammarService {
  async getThemes(): Promise<GrammarTheme[]> {
    return apiClient.get<GrammarTheme[]>(API_ENDPOINTS.GRAMMAR_THEMES);
  }

  async getTheme(id: number): Promise<GrammarTheme> {
    return apiClient.get<GrammarThemeDetail>(
      API_ENDPOINTS.GRAMMAR_THEME_DETAIL.replace('{id}', String(id))
    );
  }

  async getLessons(themeId: number): Promise<GrammarLesson[]> {
    return apiClient.get<GrammarLesson[]>(
      API_ENDPOINTS.GRAMMAR_LESSONS.replace('{themeId}', String(themeId))
    );
  }

  async getQuestions(themeId: number): Promise<GrammarQuestion[]> {
    return apiClient.get<GrammarQuestion[]>(
      API_ENDPOINTS.GRAMMAR_QUESTIONS.replace('{themeId}', String(themeId))
    );
  }
}

export const grammarService = new GrammarService();
