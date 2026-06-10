import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "motion/react";
import {
  ChevronLeft,
  ChevronRight,
  ThumbsUp,
  ThumbsDown,
  Zap,
  Star,
  AlertCircle,
  Loader,
} from "lucide-react";
import { cardService, Word } from "../../services/cardService";

interface CardProgress {
  [wordId: number]: {
    correct_answers: number;
    learned: boolean;
    xp_gained: number;
  };
}

export function Flashcards() {
  const [cards, setCards] = useState<Word[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [cardProgress, setCardProgress] = useState<CardProgress>({});
  const [totalXpGained, setTotalXpGained] = useState(0);
  const [learnedCount, setLearnedCount] = useState(0);

  useEffect(() => {
    loadCards();
  }, []);

  const loadCards = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await cardService.getCards();
      setCards(data);
      if (data.length === 0) {
        setError("Нет карт для практики. Сначала добавьте слова!");
      }
    } catch (err: any) {
      setError(err.message || "Ошибка при загрузке карт");
      console.error("Error loading cards:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleAnswer = async (isCorrect: boolean) => {
    if (!currentCard) return;

    setIsSubmitting(true);
    try {
      const response = isCorrect
        ? await cardService.submitCorrectAnswer(currentCard.id)
        : await cardService.submitWrongAnswer(currentCard.id);

      setCardProgress((prev) => ({
        ...prev,
        [currentCard.id]: {
          correct_answers: response.correct_answers,
          learned: response.learned,
          xp_gained: response.xp_gained,
        },
      }));

      setTotalXpGained((prev) => prev + response.xp_gained);

      if (response.learned) {
        setLearnedCount((prev) => prev + 1);
      }

      // Show brief feedback then move to next card
      setTimeout(() => {
        moveToNextCard();
      }, 350);
    } catch (err: any) {
      setError(err.message || "Ошибка при отправке ответа");
    } finally {
      setIsSubmitting(false);
    }
  };

  const moveToNextCard = () => {
    setIsFlipped(false);
    setCurrentIndex((prev) => (prev + 1) % cards.length);
  };

  const currentCard = cards[currentIndex];
  const currentProgress = currentCard ? cardProgress[currentCard.id] : null;

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <Loader className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
          <p className="text-gray-700">Загрузка карт...</p>
        </div>
      </div>
    );
  }

  if (error && cards.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center p-4">
        <div className="text-center bg-white rounded-2xl shadow-xl p-8 max-w-md">
          <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-gray-800 mb-2">Ошибка</h2>
          <p className="text-gray-600 mb-6">{error}</p>
          <button
            onClick={loadCards}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all"
          >
            Попробовать снова
          </button>
        </div>
      </div>
    );
  }

  if (cards.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center p-4">
        <div className="text-center bg-white rounded-2xl shadow-xl p-8">
          <p className="text-gray-600">Нет карт для практики</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 p-6 flex flex-col">
      {/* Header Stats */}
      <div className="grid grid-cols-3 gap-4 mb-8">
        <div className="bg-white rounded-xl shadow p-4">
          <div className="flex items-center gap-2 mb-2">
            <Star className="w-5 h-5 text-yellow-500" />
            <span className="text-sm text-gray-600">Выучено</span>
          </div>
          <p className="text-2xl font-bold text-gray-800">{learnedCount}</p>
        </div>

        <div className="bg-white rounded-xl shadow p-4">
          <div className="flex items-center gap-2 mb-2">
            <Zap className="w-5 h-5 text-orange-500" />
            <span className="text-sm text-gray-600">XP за сеанс</span>
          </div>
          <p className="text-2xl font-bold text-gray-800">+{totalXpGained}</p>
        </div>

        <div className="bg-white rounded-xl shadow p-4">
          <div className="flex items-center gap-2 mb-2">
            <ChevronRight className="w-5 h-5 text-blue-500" />
            <span className="text-sm text-gray-600">Прогресс</span>
          </div>
          <p className="text-2xl font-bold text-gray-800">
            {currentIndex + 1}/{cards.length}
          </p>
        </div>
      </div>

      {/* Flashcard */}
      <div className="flex-1 flex items-center justify-center">
        <AnimatePresence mode="wait">
          {currentCard && (
            <motion.div
              key={currentCard.id}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              transition={{ duration: 0.3 }}
              className="w-full max-w-2xl"
            >
              {/* Card */}
              <div style={{ perspective: "1200px" }}>
                <motion.div
                  onClick={() => setIsFlipped(!isFlipped)}
                  animate={{ rotateY: isFlipped ? 180 : 0 }}
                  transition={{ duration: 0.6 }}
                  className="relative h-64 cursor-pointer"
                  style={{ transformStyle: "preserve-3d" }}
                >
                  <div
                    className="w-full h-full bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl shadow-2xl p-8 flex flex-col items-center justify-center text-white relative"
                    style={{
                      backfaceVisibility: "hidden",
                      transform: "rotateY(0deg)",
                    }}
                  >
                    <p className="text-sm uppercase tracking-widest text-blue-100 mb-4">
                      Казахский
                    </p>
                    <p className="text-5xl font-bold text-center mb-6">
                      {currentCard.kazakh}
                    </p>
                    <p className="text-sm text-blue-100">Нажми для перевода</p>
                  </div>

                  {/* Flipped side */}
                  <div
                    className="absolute inset-0 w-full h-full bg-gradient-to-br from-green-500 to-emerald-600 rounded-2xl shadow-2xl p-8 flex flex-col items-center justify-center text-white"
                    style={{
                      backfaceVisibility: "hidden",
                      transform: "rotateY(180deg)",
                    }}
                  >
                    <p className="text-sm uppercase tracking-widest text-green-100 mb-4">
                      Русский
                    </p>
                    <p className="text-5xl font-bold text-center mb-6 break-words">
                      {currentCard.russian}
                    </p>
                    <p className="text-sm text-green-100">Нажми назад</p>
                  </div>
                </motion.div>
              </div>

              {/* Progress Bar */}
              <div className="mt-8">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-sm font-medium text-gray-700">
                    Правильные ответы
                  </span>
                  {currentProgress?.learned && (
                    <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full font-bold">
                      ✓ ВЫУЧЕНО
                    </span>
                  )}
                </div>
                <div className="flex gap-1">
                  {[1, 2, 3].map((step) => (
                    <div
                      key={step}
                      className={`flex-1 h-2 rounded-full transition-all ${
                        (currentProgress?.correct_answers || 0) >= step
                          ? "bg-green-500"
                          : "bg-gray-200"
                      }`}
                    />
                  ))}
                </div>
                {currentProgress && (
                  <p className="text-xs text-gray-600 mt-2">
                    {currentProgress.correct_answers}/3 правильных ответов
                  </p>
                )}
              </div>

              {/* Feedback Message */}
              {currentProgress && currentProgress.xp_gained > 0 && (
                <motion.div
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded-xl text-center"
                >
                  <p className="text-sm font-medium text-yellow-800">
                    +{currentProgress.xp_gained} XP 🎉
                  </p>
                </motion.div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Controls */}
      <div className="flex gap-4 justify-center mt-8">
        <button
          onClick={() => setCurrentIndex((prev) => (prev - 1 + cards.length) % cards.length)}
          disabled={isSubmitting}
          className="p-3 bg-white rounded-lg shadow hover:shadow-md transition-all disabled:opacity-50 hover:bg-gray-50"
        >
          <ChevronLeft className="w-6 h-6 text-gray-700" />
        </button>

        <button
          onClick={() => handleAnswer(false)}
          disabled={isSubmitting || isFlipped}
          className="px-6 py-3 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-all disabled:opacity-50 flex items-center gap-2 font-medium"
        >
          <ThumbsDown className="w-5 h-5" />
          Не знаю ({cards.length - learnedCount})
        </button>

        <button
          onClick={() => handleAnswer(true)}
          disabled={isSubmitting || isFlipped}
          className="px-6 py-3 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-all disabled:opacity-50 flex items-center gap-2 font-medium"
        >
          <ThumbsUp className="w-5 h-5" />
          Знаю
        </button>

        <button
          onClick={() => setCurrentIndex((prev) => (prev + 1) % cards.length)}
          disabled={isSubmitting}
          className="p-3 bg-white rounded-lg shadow hover:shadow-md transition-all disabled:opacity-50 hover:bg-gray-50"
        >
          <ChevronRight className="w-6 h-6 text-gray-700" />
        </button>
      </div>

      {/* Loading indicator */}
      {isSubmitting && (
        <div className="absolute inset-0 flex items-center justify-center bg-black/20 rounded-2xl">
          <Loader className="w-8 h-8 text-white animate-spin" />
        </div>
      )}
    </div>
  );
}
