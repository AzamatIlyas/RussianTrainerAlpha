import { useState, useEffect } from "react";
import { useParams } from "react-router";
import { motion } from "motion/react";
import { CheckCircle, XCircle, Trophy, ArrowRight, AlertCircle, Loader } from "lucide-react";
import { testService, Test, TestQuestion, TestProgress, TestHistory } from "../../services/testService";

export function Tests() {
  const { testId } = useParams<{ testId?: string }>();
  const [tests, setTests] = useState<Test[]>([]);
  const [selectedTest, setSelectedTest] = useState<Test | null>(null);
  const [questions, setQuestions] = useState<TestQuestion[]>([]);
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState<{ [key: number]: number }>({});
  const [showResult, setShowResult] = useState(false);
  const [testCompleted, setTestCompleted] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [progressByTestId, setProgressByTestId] = useState<{ [key: number]: TestProgress }>({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [reviewData, setReviewData] = useState<TestHistory | null>(null);
  const [showReview, setShowReview] = useState(false);
  const [activeTab, setActiveTab] = useState<"tests" | "history">("tests");
  const [historyByTestId, setHistoryByTestId] = useState<{ [key: number]: TestHistory }>({});
  const [isHistoryLoading, setIsHistoryLoading] = useState(false);
  const [reviewSource, setReviewSource] = useState<"submit" | "history">("submit");

  const REQUIRED_LEARNED_WORDS = 20;

  useEffect(() => {
    loadInitialData();
  }, [testId]);

  const loadHistoryMap = async (sourceTests: Test[]) => {
    const testIds = sourceTests.filter((t) => t.id !== 1).map((t) => t.id);
    if (testIds.length === 0) {
      return {} as { [key: number]: TestHistory };
    }
    const response = await testService.getTestsHistoryBulk(testIds);
    const map: { [key: number]: TestHistory } = {};
    for (const item of response.items) {
      map[item.test_id] = item;
    }
    return map;
  };

  const loadInitialData = async () => {
    try {
      setIsLoading(true);
      setError(null);
      
      // 1. Load all tests
      const testsData = await testService.getAllTests();
      setTests(testsData);

      // 2. Load progress and history in parallel
      const [allProgress, allHistory] = await Promise.all([
        testService.getAllProgress(testsData.map((t) => t.id)),
        loadHistoryMap(testsData),
      ]);
      setProgressByTestId(allProgress);
      setHistoryByTestId(allHistory);

      // 3. If testId is in URL params, start that test immediately
      if (testId) {
        const test = testsData.find((t) => t.id === parseInt(testId));
        if (test) {
          const progress = allProgress[test.id];
          if (!progress.ready) {
            if (test.id === 1) {
              setError("Placement test already completed.");
            } else {
              setError(`You need to learn ${progress.required} words since the last test. Learned: ${progress.learned_since_last_test}/${progress.required}`);
            }
            return;
          }
          setSelectedTest(test);
          await loadTestQuestions(test.id);
        } else {
          setError("Test not found");
        }
      }
    } catch (err: any) {
      console.error("Failed to load data:", err);
      setError(err.message || "Failed to load data");
    } finally {
      setIsLoading(false);
    }
  };

  const loadTestQuestions = async (testId: number) => {
    try {
      setIsLoading(true);
      setError(null);
      const questionsData = await testService.getTestQuestions(testId);
      setQuestions(questionsData);
      setCurrentQuestion(0);
      setSelectedAnswers({});
      setShowResult(false);
      setTestCompleted(false);
    } catch (err: any) {
      console.error("Failed to load test questions:", err);
      setSelectedTest(null);
      setError(err.message || "Failed to load test questions");
    } finally {
      setIsLoading(false);
    }
  };

  const loadHistory = async () => {
    if (tests.length === 0) {
      return;
    }
    try {
      setIsHistoryLoading(true);
      const map = await loadHistoryMap(tests);
      setHistoryByTestId(map);
    } catch (err: any) {
      console.error("Failed to load test history:", err);
      setError(err.message || "Failed to load test history");
    } finally {
      setIsHistoryLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === "history" && tests.length > 0) {
      loadHistory();
    }
  }, [activeTab, tests, progressByTestId]);

  const handleStartTest = async (test: Test) => {
    const progress = progressByTestId[test.id] || await testService.getTestProgress(test.id);
    if (!progress.ready) {
      if (test.id === 1) {
        setError("Placement test already completed.");
      } else {
        setError(`You need to learn ${progress.required} words since the last test. Learned: ${progress.learned_since_last_test}/${progress.required}`);
      }
      return;
    }
    setSelectedTest(test);
    await loadTestQuestions(test.id);
  };

  const handleSelectAnswer = (answerId: number) => {
    if (!showResult) {
      setSelectedAnswers({
        ...selectedAnswers,
        [questions[currentQuestion].id]: answerId,
      });
      setShowResult(true);
    }
  };

  const handleNextQuestion = () => {
    if (currentQuestion < questions.length - 1) {
      setCurrentQuestion(currentQuestion + 1);
      setShowResult(false);
    } else {
      setTestCompleted(true);
    }
  };

  const handleSubmitTest = async () => {
    try {
      setIsSubmitting(true);
      const answers = questions.map((q) => ({
        question_id: q.id,
        answer_id: selectedAnswers[q.id],
      }));
      
      if (selectedTest) {
        await testService.submitTest(selectedTest.id, answers);
        if (selectedTest.id === 1) {
          handleRestartTest();
          return;
        }
        const history = await testService.getTestHistory(selectedTest.id);
        setReviewSource("submit");
        setReviewData(history);
        setShowReview(true);
      }
    } catch (err: any) {
      console.error("Failed to submit test:", err);
      setError(err.message || "Ошибка при отправке теста");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleRestartTest = () => {
    setSelectedTest(null);
    setQuestions([]);
    setCurrentQuestion(0);
    setSelectedAnswers({});
    setShowResult(false);
    setTestCompleted(false);
    setShowReview(false);
    setReviewData(null);
    loadInitialData();
  };

  const handleOpenHistory = (history: TestHistory) => {
    setReviewSource("history");
    setReviewData(history);
    setShowReview(true);
  };

  const handleCloseReview = () => {
    if (reviewSource === "submit") {
      handleRestartTest();
      return;
    }
    setShowReview(false);
    setReviewData(null);
  };

  const primaryTest = tests.find((t) => t.id !== 1);
  const primaryProgress = primaryTest ? progressByTestId[primaryTest.id] : null;
  const learnedSinceLastTest = primaryProgress?.learned_since_last_test ?? 0;
  const requiredLearned = primaryProgress?.required ?? REQUIRED_LEARNED_WORDS;
  const isReadyForVocabTests = primaryProgress?.ready ?? false;
  const hasPlacementTest = tests.some((test) => test.id === 1);
  const placementProgress = hasPlacementTest ? progressByTestId[1] : undefined;
  const placementAvailable = hasPlacementTest ? (placementProgress?.ready ?? true) : false;
  const visibleTests = tests.filter((test) => {
    const isPassed = Boolean(historyByTestId[test.id]?.submitted_at);
    if (isPassed) {
      return false;
    }
    if (test.id === 1) {
      return placementAvailable;
    }
    const progress = progressByTestId[test.id];
    return progress?.ready ?? false;
  });
  const showReady = !placementAvailable && isReadyForVocabTests;
  const reviewBackLabel = reviewSource === "submit" ? "Back to tests" : "Back to history";
  const historyItems = tests
    .filter((test) => test.id !== 1)
    .map((test) => ({
      test,
      history: historyByTestId[test.id],
    }))
    .filter(({ history }) => Boolean(history?.submitted_at));

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <Loader className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
          <p className="text-gray-700">Загрузка тестов...</p>
        </div>
      </div>
    );
  }

  if (showReview && reviewData) {
    return (
      <div className="p-8 max-w-3xl mx-auto">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-800">Review</h2>
            {reviewData.submitted_at && (
              <p className="text-sm text-gray-600">
                Submitted: {new Date(reviewData.submitted_at).toLocaleString()}
              </p>
            )}
          </div>
          <button
            onClick={handleCloseReview}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all"
          >
            {reviewBackLabel}
          </button>
        </div>

        {reviewData.questions.length === 0 ? (
          <div className="bg-white rounded-2xl shadow p-8 text-center">
            <p className="text-gray-600">No history available</p>
          </div>
        ) : (
          <div className="space-y-6">
            {reviewData.questions.map((q, index) => (
              <div key={q.id} className="bg-white rounded-2xl shadow p-6 border border-gray-200">
                <p className="font-semibold text-gray-800 mb-4">
                  {index + 1}. {q.question_text}
                </p>
                <div className="space-y-2">
                  {q.answers.map((a) => {
                    const isSelected = a.id === q.user_answer_id;
                    const isCorrect = a.is_correct;
                    let itemClass = "border-gray-200 bg-gray-50 text-gray-800";
                    if (isCorrect) itemClass = "border-green-500 bg-green-50 text-green-800";
                    if (isSelected && !isCorrect) itemClass = "border-red-500 bg-red-50 text-red-800";
                    if (isSelected && isCorrect) itemClass = "border-green-600 bg-green-100 text-green-800";

                    return (
                      <div key={a.id} className={`w-full p-3 rounded-lg border ${itemClass}`}>
                        <div className="flex items-center justify-between">
                          <span>{a.text}</span>
                          {isSelected && (
                            <span className="text-xs font-semibold">Your answer</span>
                          )}
                          {!isSelected && isCorrect && (
                            <span className="text-xs font-semibold">Correct</span>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  if (!selectedTest) {
    return (
      <div className="p-8 max-w-6xl mx-auto">
        <div className="mb-8">
          <h2 className="mb-2">Тесты</h2>
          <p className="text-gray-600">Проверьте свои знания русского языка</p>
        </div>

        <div className="flex items-center gap-2 mb-6">
          <button
            onClick={() => setActiveTab("tests")}
            className={`px-4 py-2 rounded-lg border transition-all ${activeTab === "tests" ? "bg-blue-600 text-white border-blue-600" : "bg-white text-gray-700 border-gray-300 hover:bg-gray-50"}`}
          >
            Tests
          </button>
          <button
            onClick={() => setActiveTab("history")}
            className={`px-4 py-2 rounded-lg border transition-all ${activeTab === "history" ? "bg-blue-600 text-white border-blue-600" : "bg-white text-gray-700 border-gray-300 hover:bg-gray-50"}`}
          >
            History
          </button>
        </div>

        {activeTab === "tests" && (
          <>
        {/* Learned Words Status */}
        <div className={`mb-8 p-6 rounded-2xl ${showReady ? 'bg-green-50 border border-green-300' : 'bg-blue-50 border border-blue-300'}`}>
          <div className="flex items-center gap-4">
            {showReady ? (
              <CheckCircle className="w-8 h-8 text-green-600" />
            ) : (
              <AlertCircle className="w-8 h-8 text-blue-600" />
            )}
            <div className="flex-1">
              <h3 className={`font-bold ${showReady ? 'text-green-800' : 'text-blue-800'}`}>
                {placementAvailable
                  ? "Complete the placement test to unlock your level"
                  : showReady
                  ? "You are ready for the vocabulary test"
                  : "Learn required words to unlock the test"}
              </h3>
              <p className={`text-sm ${showReady ? 'text-green-700' : 'text-blue-700'}`}>
                {placementAvailable
                  ? "Placement test required"
                  : showReady
                  ? `Learned words: ${learnedSinceLastTest}`
                  : `Learned: ${learnedSinceLastTest}/${requiredLearned}`}
              </p>
            </div>
          </div>
        </div>

        {error && (
          <div className="mb-8 p-4 bg-red-100 border border-red-300 rounded-lg flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <p className="text-sm text-red-700">{error}</p>
          </div>
        )}

        {/* Tests Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {visibleTests.map((test) => {
            const isPlacementTest = test.id === 1;
            const progress = progressByTestId[test.id];
            const canAccessTest = progress?.ready ?? false;
            const testLabel = test.title || test.name || `Тест #${test.id}`;
            
            return (
            <motion.div
              key={test.id}
              whileHover={{ scale: 1.02 }}
              className="bg-white rounded-2xl shadow-lg p-6 border border-gray-200 cursor-pointer hover:shadow-xl transition-all"
              onClick={() => handleStartTest(test)}
            >
              <div className="flex items-start justify-between mb-4">
                <Trophy className="w-8 h-8 text-blue-600" />
                <span className="text-sm text-gray-600">{isPlacementTest ? "Placement Test" : `Тест #${test.id}`}</span>
              </div>
              <h3 className="text-lg font-bold text-gray-800 mb-2">{testLabel}</h3>
              {test.description && (
                <p className="text-sm text-gray-600 mb-4">{test.description}</p>
              )}
              {isPlacementTest && (
                <p className="text-xs text-blue-600 mb-3 font-semibold">Определите ваш уровень</p>
              )}
              <button
                disabled={!canAccessTest}
                className={`w-full py-2 rounded-lg flex items-center justify-center gap-2 font-medium transition-all ${
                  canAccessTest
                    ? "bg-blue-600 text-white hover:bg-blue-700"
                    : "bg-gray-300 text-gray-500 cursor-not-allowed"
                }`}
              >
                <ArrowRight className="w-4 h-4" />
                {isPlacementTest ? "Начать диагностику" : "Начать тест"}
              </button>
            </motion.div>
          );
          })}
        </div>

        {visibleTests.length === 0 && (
          <div className="text-center bg-white rounded-2xl shadow p-8">
            <p className="text-gray-600">Нет доступных тестов</p>
          </div>
        )}
          </>
        )}

        {activeTab === "history" && (
          <div>
            {error && (
              <div className="mb-8 p-4 bg-red-100 border border-red-300 rounded-lg flex items-start gap-3">
                <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
                <p className="text-sm text-red-700">{error}</p>
              </div>
            )}

            {isHistoryLoading ? (
              <div className="flex-1 flex items-center justify-center">
                <div className="text-center">
                  <Loader className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
                  <p className="text-gray-700">Loading history...</p>
                </div>
              </div>
            ) : historyItems.length === 0 ? (
              <div className="text-center bg-white rounded-2xl shadow p-8">
                <p className="text-gray-600">No tests available</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {historyItems.map(({ test, history }) => {
                  const submittedAt = history?.submitted_at;
                  const canOpen = Boolean(submittedAt);

                  return (
                    <div
                      key={test.id}
                      className="bg-white rounded-2xl shadow-lg p-6 border border-gray-200"
                    >
                      <div className="flex items-start justify-between mb-4">
                        <Trophy className="w-8 h-8 text-blue-600" />
                        <span className="text-sm text-gray-600">
                          {test.id === 1 ? "Placement Test" : `Test #${test.id}`}
                        </span>
                      </div>
                      <h3 className="text-lg font-bold text-gray-800 mb-2">{test.title || test.name || `Тест #${test.id}`}</h3>
                      <p className="text-sm text-gray-600 mb-4">
                        {submittedAt
                          ? `Submitted: ${new Date(submittedAt).toLocaleString()}`
                          : "Not completed yet"}
                      </p>
                      <button
                        disabled={!canOpen}
                        onClick={() => history && handleOpenHistory(history)}
                        className={`w-full py-2 rounded-lg flex items-center justify-center gap-2 font-medium transition-all ${
                          canOpen
                            ? "bg-blue-600 text-white hover:bg-blue-700"
                            : "bg-gray-300 text-gray-500 cursor-not-allowed"
                        }`}
                      >
                        View
                      </button>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}

      </div>
    );
  }

  // Test in progress
  if (testCompleted) {
    const correctCount = Object.keys(selectedAnswers).filter((qId) => {
      const question = questions.find((q) => q.id === parseInt(qId));
      if (!question) return false;
      
      const selectedAnswerId = selectedAnswers[parseInt(qId)];
      const selectedAnswer = question.answers.find((a) => a.id === selectedAnswerId);
      return selectedAnswer?.is_correct || false;
    }).length;
    
    const percentage = Math.round((correctCount / questions.length) * 100);

    return (
      <div className="p-8 max-w-2xl mx-auto">
        <div className="text-center">
          <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }} className="mb-6">
            <Trophy className="w-20 h-20 text-yellow-500 mx-auto mb-4" />
          </motion.div>
          <h2 className="text-3xl font-bold text-gray-800 mb-2">Тест завершен!</h2>
          <div className="mb-8 p-6 bg-blue-50 rounded-2xl">
            <p className="text-5xl font-bold text-blue-600 mb-2">
              {percentage}%
            </p>
            <p className="text-gray-700">
              Правильно ответов: {correctCount}/{questions.length}
            </p>
          </div>
          <button
            onClick={handleSubmitTest}
            disabled={isSubmitting}
            className="px-8 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-all disabled:opacity-50 font-medium"
          >
            {isSubmitting ? "Отправка..." : "Отправить результат"}
          </button>
        </div>
      </div>
    );
  }

  // Test in progress - show questions
  if (questions.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Loader className="w-12 h-12 text-blue-600 animate-spin" />
      </div>
    );
  }

  const question = questions[currentQuestion];
  if (!question) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <p className="text-gray-700">Ошибка: вопрос не найден</p>
        </div>
      </div>
    );
  }

  const selectedAnswerId = selectedAnswers[question.id];
  const selectedAnswer = question.answers.find((a) => a.id === selectedAnswerId);
  const isCorrect = selectedAnswer?.is_correct;

  return (
    <div className="p-8 max-w-2xl mx-auto">
      {/* Progress */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-2">
          <h2 className="font-bold text-gray-800">
            Вопрос {currentQuestion + 1} из {questions.length}
          </h2>
          <span className="text-sm text-gray-600">{selectedTest?.title || selectedTest?.name || "Тест"}</span>
        </div>
        <div className="relative w-full h-3 bg-gray-200 rounded-full overflow-hidden">
          <div
            className="absolute inset-y-0 left-0 bg-blue-600 transition-all"
            style={{ width: `${((currentQuestion + 1) / questions.length) * 100}%` }}
          />
        </div>
      </div>

      {/* Question */}
      <div className="bg-white rounded-2xl shadow-lg p-8 mb-8">
        <h3 className="text-xl font-bold text-gray-800 mb-6">
          {question.question_text || 'Вопрос'}
        </h3>

        <div className="space-y-3 mb-8">
          {question.answers && question.answers.length > 0 ? (
            question.answers.map((answer) => (
              <button
                key={answer.id}
                onClick={() => handleSelectAnswer(answer.id)}
                disabled={showResult}
                className={`w-full p-4 rounded-lg text-left transition-all ${
                  selectedAnswerId === answer.id
                    ? isCorrect
                      ? "bg-green-100 border-2 border-green-500"
                      : "bg-red-100 border-2 border-red-500"
                    : "bg-gray-50 border-2 border-gray-200 hover:border-blue-300"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-medium text-gray-800">{answer.text}</span>
                  {selectedAnswerId === answer.id && showResult && (
                    <>
                      {isCorrect ? (
                        <CheckCircle className="w-6 h-6 text-green-600" />
                      ) : (
                        <XCircle className="w-6 h-6 text-red-600" />
                      )}
                    </>
                  )}
                </div>
              </button>
            ))
          ) : (
            <div className="text-center p-4 bg-yellow-100 rounded-lg">
              <p className="text-yellow-800">Варианты ответов не загружены</p>
            </div>
          )}
        </div>

        {showResult && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center">
            <button
              onClick={handleNextQuestion}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all font-medium"
            >
              {currentQuestion === questions.length - 1
                ? "Завершить тест"
                : "Далее"}
            </button>
          </motion.div>
        )}
      </div>
    </div>
  );
}
