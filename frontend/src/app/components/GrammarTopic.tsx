import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import { ArrowLeft, BookOpen, CheckCircle, Loader, PlayCircle } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { grammarService, GrammarQuestion, GrammarThemeDetail } from "../../services/grammarService";

export function GrammarTopic() {
  const { topicId } = useParams<{ topicId: string }>();
  const [showQuiz, setShowQuiz] = useState(false);
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState<string | null>(null);
  const [quizScore, setQuizScore] = useState(0);
  const [quizCompleted, setQuizCompleted] = useState(false);
  const [questions, setQuestions] = useState<GrammarQuestion[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [topicTitle, setTopicTitle] = useState("Тема");
  const [themeContent, setThemeContent] = useState("");

  useEffect(() => {
    setShowQuiz(false);
    setQuizCompleted(false);
    setCurrentQuestion(0);
    setSelectedAnswer(null);
    setQuizScore(0);
    loadTheme();
  }, [topicId]);

  const loadTheme = async () => {
    if (!topicId) return;

    try {
      setError(null);
      setIsLoading(true);
      const themeId = parseInt(topicId, 10) || 1;

      let theme: GrammarThemeDetail | null = null;
      try {
        theme = await grammarService.getTheme(themeId);
        setTopicTitle(theme.title);
        setThemeContent(theme.text_content || "");
      } catch {
        setTopicTitle(`Тема ${themeId}`);
        setThemeContent("");
      }

      if (theme?.questions && theme.questions.length > 0) {
        setQuestions(theme.questions);
      } else {
        try {
          const questionData = await grammarService.getQuestions(themeId);
          setQuestions(questionData);
        } catch {
          setQuestions([]);
        }
      }
    } catch (err: any) {
      setError(err.message || "Не удалось загрузить тему");
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Loader className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  if (!topicId) {
    return (
      <div className="p-8">
        <p>Тема не найдена</p>
        <Link to="/grammar" className="text-blue-600 hover:underline">
          Вернуться к правилам
        </Link>
      </div>
    );
  }

  const quizQuestion = questions[currentQuestion];

  const handleCheckAnswer = () => {
    if (!quizQuestion) return;

    if (selectedAnswer === quizQuestion.correct_answer) {
      setQuizScore(quizScore + 1);
    }

    if (currentQuestion < questions.length - 1) {
      setCurrentQuestion(currentQuestion + 1);
      setSelectedAnswer(null);
    } else {
      setQuizCompleted(true);
    }
  };

  if (quizCompleted) {
    const percentage = questions.length > 0 ? (quizScore / questions.length) * 100 : 0;

    return (
      <div className="p-8 max-w-3xl mx-auto">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="bg-white rounded-2xl shadow-xl p-8 text-center border border-gray-200"
        >
          <div className="w-24 h-24 bg-green-100 rounded-full mx-auto mb-6 flex items-center justify-center">
            <CheckCircle className="w-12 h-12 text-green-600" />
          </div>
          <h2 className="mb-4">Тест завершен!</h2>
          <p className="mb-2">Ваш результат:</p>
          <p className="font-bold text-blue-600 mb-6">
            {quizScore} из {questions.length} ({percentage.toFixed(0)}%)
          </p>
          <div className="space-y-3">
            <Link
              to="/grammar"
              className="block px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all"
            >
              Назад к правилам
            </Link>
          </div>
        </motion.div>
      </div>
    );
  }

  if (showQuiz) {
    if (!quizQuestion) {
      return (
        <div className="p-8 max-w-3xl mx-auto">
          <div className="bg-white rounded-2xl shadow-xl p-8 border border-gray-200 text-center">
            <p className="text-gray-700">Нет вопросов для теста</p>
            <Link to="/grammar" className="text-blue-600 hover:underline">
              Назад к правилам
            </Link>
          </div>
        </div>
      );
    }

    const options = [
      quizQuestion.correct_answer,
      quizQuestion.wrong_answer1,
      quizQuestion.wrong_answer2,
      quizQuestion.wrong_answer3,
    ].sort(() => Math.random() - 0.5);

    return (
      <div className="p-8 max-w-3xl mx-auto">
        <div className="mb-6">
          <h2 className="mb-2">Тест: {topicTitle}</h2>
          <p className="text-gray-600">
            Вопрос {currentQuestion + 1} из {questions.length}
          </p>
        </div>

        <div className="bg-white rounded-2xl shadow-xl p-8 border border-gray-200">
          <h3 className="mb-6">{quizQuestion.question_text}</h3>

          <div className="space-y-3 mb-6">
            {options.map((option, index) => (
              <button
                key={index}
                onClick={() => setSelectedAnswer(option)}
                className={`w-full p-4 rounded-lg border-2 text-left transition-all ${
                  selectedAnswer === option
                    ? "border-blue-600 bg-blue-50"
                    : "border-gray-200 hover:border-blue-400"
                }`}
              >
                {option}
              </button>
            ))}
          </div>

          <button
            onClick={handleCheckAnswer}
            disabled={selectedAnswer === null}
            className={`w-full px-6 py-3 rounded-lg transition-all ${
              selectedAnswer === null
                ? "bg-gray-300 text-gray-500 cursor-not-allowed"
                : "bg-blue-600 text-white hover:bg-blue-700"
            }`}
          >
            {currentQuestion < questions.length - 1 ? "Следующий вопрос" : "Завершить тест"}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <Link to="/grammar" className="flex items-center gap-2 text-blue-600 hover:text-blue-700 mb-6">
        <ArrowLeft className="w-4 h-4" />
        Назад к правилам
      </Link>

      <div className="mb-6">
        <h2 className="mb-2">{topicTitle}</h2>
        <p className="text-gray-600">Правила и объяснения к теме</p>
      </div>

      <AnimatePresence mode="wait">
        <motion.div
          key={topicId}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -20 }}
          className="bg-white rounded-2xl shadow-xl p-8 mb-6 border border-gray-200"
        >
          <div className="flex items-center gap-3 mb-6">
            <BookOpen className="w-8 h-8 text-blue-600" />
            <h3>Правило</h3>
          </div>

          <div className="text-gray-700 leading-relaxed whitespace-pre-line">
            {themeContent ? themeContent : "Правило пока не добавлено."}
          </div>
        </motion.div>
      </AnimatePresence>

      <button
        onClick={() => setShowQuiz(true)}
        disabled={questions.length === 0}
        className={`w-full flex items-center justify-center gap-2 px-6 py-3 rounded-lg transition-all shadow-md ${
          questions.length === 0
            ? "bg-gray-300 text-gray-500 cursor-not-allowed"
            : "bg-blue-600 text-white hover:bg-blue-700"
        }`}
      >
        Пройти тест
        <PlayCircle className="w-5 h-5" />
      </button>

      {questions.length === 0 && (
        <p className="mt-3 text-sm text-gray-600 text-center">Тест пока недоступен</p>
      )}

      {error && (
        <div className="mt-4 p-4 bg-yellow-100 border border-yellow-300 text-yellow-700 rounded-lg">
          {error}
        </div>
      )}
    </div>
  );
}
