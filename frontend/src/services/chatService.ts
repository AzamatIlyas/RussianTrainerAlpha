import { apiClient } from './api';
import { API_ENDPOINTS } from '../config/api';

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

export interface ChatResponse {
  user_message: string;
  corrected_message: string | null;
  ai_response: string;
}

class ChatService {
  async sendMessage(message: string): Promise<string> {
    const response = await apiClient.post<ChatResponse>(
      API_ENDPOINTS.CHAT_SEND,
      { message }
    );
    return response.ai_response || 'No response';
  }

  async getHistory(): Promise<ChatMessage[]> {
    return apiClient.get<ChatMessage[]>(API_ENDPOINTS.CHAT_HISTORY);
  }

  async clearHistory(): Promise<any> {
    return apiClient.delete(API_ENDPOINTS.CHAT_HISTORY);
  }
}

export const chatService = new ChatService();
