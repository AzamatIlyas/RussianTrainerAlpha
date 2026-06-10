import { apiClient } from './api';
import { API_ENDPOINTS } from '../config/api';

export interface Word {
  id: number;
  russian: string;
  kazakh: string;
  level_id: number;
}

export interface UserWord {
  word_id: number;
  user_id: number;
  learned: boolean;
  correct_answers: number;
  learned_at?: string;
  word?: Word;
}

export interface CardAnswerResponse {
  correct_answers: number;
  learned: boolean;
  xp_gained: number;
}

class CardService {
  async getCards(): Promise<Word[]> {
    return apiClient.get<Word[]>(API_ENDPOINTS.CARDS_LIST);
  }

  async submitCorrectAnswer(wordId: number): Promise<CardAnswerResponse> {
    const endpoint = API_ENDPOINTS.CARDS_CORRECT.replace('{wordId}', String(wordId));
    return apiClient.post<CardAnswerResponse>(endpoint);
  }

  async submitWrongAnswer(wordId: number): Promise<CardAnswerResponse> {
    const endpoint = API_ENDPOINTS.CARDS_WRONG.replace('{wordId}', String(wordId));
    return apiClient.post<CardAnswerResponse>(endpoint);
  }
}

export const cardService = new CardService();
