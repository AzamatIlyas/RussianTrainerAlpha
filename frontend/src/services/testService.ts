import { apiClient } from './api';
import { API_ENDPOINTS } from '../config/api';

export interface TestAnswer {
  id: number;
  text: string;
  is_correct: boolean;
}

export interface TestQuestion {
  id: number;
  question_text: string;
  test_id: number;
  answers: TestAnswer[];
}

export interface Test {
  id: number;
  title?: string;
  name?: string;
  description?: string;
  created_at?: string;
}

export interface TestSubmitResponse {
  correct: number;
  total: number;
  level: number;
  xp_earned: number;
}

export interface TestProgress {
  learned_since_last_test: number;
  required: number;
  ready: boolean;
}

export interface TestHistoryAnswer {
  id: number;
  text: string;
  is_correct: boolean;
}

export interface TestHistoryQuestion {
  id: number;
  question_text: string;
  answers: TestHistoryAnswer[];
  user_answer_id?: number | null;
}

export interface TestHistory {
  test_id: number;
  submitted_at?: string | null;
  questions: TestHistoryQuestion[];
}

export interface TestHistoryBulkResponse {
  items: TestHistory[];
}

class TestService {
  async getAllTests(): Promise<Test[]> {
    return apiClient.get<Test[]>(API_ENDPOINTS.TESTS_LIST);
  }

  async getTest(testId: number): Promise<Test> {
    return apiClient.get<Test>(
      API_ENDPOINTS.TESTS_DETAIL.replace('{id}', String(testId))
    );
  }

  async getTestQuestions(testId: number): Promise<TestQuestion[]> {
    return apiClient.get<TestQuestion[]>(
      API_ENDPOINTS.TESTS_QUESTIONS.replace('{id}', String(testId))
    );
  }

  async getTestProgress(testId: number): Promise<TestProgress> {
    return apiClient.get<TestProgress>(
      API_ENDPOINTS.TESTS_PROGRESS.replace('{id}', String(testId))
    );
  }

  async getAllProgress(testIds: number[]): Promise<Record<number, TestProgress>> {
    const entries = await Promise.all(
      testIds.map(async (id) => [id, await this.getTestProgress(id)] as const)
    );
    return entries.reduce<Record<number, TestProgress>>((acc, [id, progress]) => {
      acc[id] = progress;
      return acc;
    }, {});
  }

  async getTestHistory(testId: number): Promise<TestHistory> {
    return apiClient.get<TestHistory>(
      API_ENDPOINTS.TESTS_HISTORY.replace('{id}', String(testId))
    );
  }

  async getTestsHistoryBulk(testIds: number[]): Promise<TestHistoryBulkResponse> {
    return apiClient.post<TestHistoryBulkResponse>(
      API_ENDPOINTS.TESTS_HISTORY_BULK,
      { test_ids: testIds }
    );
  }

  async submitTest(
    testId: number,
    answers: { question_id: number; answer_id: number }[]
  ): Promise<TestSubmitResponse> {
    return apiClient.post<TestSubmitResponse>(
      API_ENDPOINTS.TESTS_SUBMIT.replace('{id}', String(testId)),
      { answers }
    );
  }
}

export const testService = new TestService();
