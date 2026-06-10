import { apiClient } from './api';
import { API_ENDPOINTS } from '../config/api';

export interface UserWord {
  word_id: number;
  user_id: number;
  learned: boolean;
  correct_answers: number;
  learned_at?: string;
}

export interface UserStats {
  level?: string | null;
  xp: number;
  words_learned: number;
  tests_completed: number;
  streak_days: number;
  achievements?: Achievement[];
}

export interface Achievement {
  code: string;
  title: string;
  description: string;
  achieved: boolean;
  current?: number;
  target?: number;
}

class UserService {
  async getLearnedWords(): Promise<UserWord[]> {
    return apiClient.get<UserWord[]>('/users/me/words?learned=true');
  }

  async getAllWords(): Promise<UserWord[]> {
    return apiClient.get<UserWord[]>('/users/me/words');
  }

  async getLearnedWordsCount(): Promise<number> {
    try {
      const words = await this.getLearnedWords();
      return words.length;
    } catch (error) {
      return 0;
    }
  }

  async getStats(): Promise<UserStats> {
    return apiClient.get<UserStats>(API_ENDPOINTS.USER_STATS);
  }
}

export const userService = new UserService();
