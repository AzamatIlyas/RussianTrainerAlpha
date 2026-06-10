import { useEffect, useState } from "react";
import { Link } from "react-router";
import { BookOpen, FileText, Sparkles, Trophy, Zap, Target } from "lucide-react";
import { userService, UserStats } from "../../services/userService";

export function Dashboard() {
  const [stats, setStats] = useState<UserStats | null>(null);

  useEffect(() => {
    const loadStats = async () => {
      try {
        const data = await userService.getStats();
        setStats(data);
      } catch (error) {
        console.error("Failed to load dashboard stats:", error);
      }
    };

    loadStats();
  }, []);

  const userLevel = stats?.level || "—";
  const xp = stats?.xp ?? 0;
  const wordsLearned = stats?.words_learned ?? 0;
  const testsCompleted = stats?.tests_completed ?? 0;
  const streak = stats?.streak_days ?? 0;

  const levelOrder = ["A1", "A2", "B1", "B2", "C1", "C2"];
  const levelXpCaps: Record<string, number> = {
    A1: 1000,
    A2: 2500,
    B1: 5000,
    B2: 10000,
    C1: 20000,
    C2: 20000,
  };

  const nextLevelName = levelOrder.includes(userLevel)
    ? levelOrder[levelOrder.indexOf(userLevel) + 1] || null
    : null;
  const xpToNext = levelXpCaps[userLevel] ?? 1000;
  const remainingXp = Math.max(xpToNext - xp, 0);

  const xpPercentage = xpToNext > 0 ? Math.min((xp / xpToNext) * 100, 100) : 0;

  const quickActions = [
    {
      title: "Изучать слова",
      description: "Карточки для запоминания",
      icon: BookOpen,
      color: "bg-blue-500",
      link: "/flashcards",
    },
    {
      title: "Пройти тест",
      description: "Проверьте свои знания",
      icon: FileText,
      color: "bg-green-500",
      link: "/tests",
    },
    {
      title: "Правила языка",
      description: "Фонетика, грамматика",
      icon: Sparkles,
      color: "bg-purple-500",
      link: "/grammar",
    },
  ];

  return (
    <div className="p-8 max-w-7xl mx-auto">
      {/* Welcome Section */}
      <div className="mb-8">
        <h2 className="mb-2">Добро пожаловать!</h2>
        <p className="text-gray-600">Продолжайте изучение русского языка</p>
      </div>

      {/* Level and Progress */}
      <div className="bg-white rounded-2xl shadow-lg p-6 mb-8 border border-gray-200">
        <div className="flex items-center justify-between mb-4">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <Trophy className="w-8 h-8 text-yellow-500" />
              <div>
                <p className="text-sm text-gray-600">Текущий уровень</p>
                <h3 className="font-bold text-blue-600">{userLevel}</h3>
              </div>
            </div>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-600">Опыт (XP)</p>
            <p className="font-bold">
              {xp} / {xpToNext}
            </p>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="relative w-full h-4 bg-gray-200 rounded-full overflow-hidden">
          <div
            className="absolute inset-y-0 left-0 bg-gradient-to-r from-blue-500 to-indigo-600 transition-all duration-500"
            style={{ width: `${xpPercentage}%` }}
          />
        </div>
        {nextLevelName && (
          <p className="text-sm text-gray-600 mt-2">
            До уровня {nextLevelName} осталось {remainingXp} XP
          </p>
        )}
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-xl shadow-md p-6 border border-gray-200">
          <div className="flex items-center gap-4">
            <div className="bg-blue-100 p-3 rounded-lg">
              <BookOpen className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600">Слов изучено</p>
              <p className="font-bold">{wordsLearned}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-md p-6 border border-gray-200">
          <div className="flex items-center gap-4">
            <div className="bg-green-100 p-3 rounded-lg">
              <Target className="w-6 h-6 text-green-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600">Тестов пройдено</p>
              <p className="font-bold">{testsCompleted}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-md p-6 border border-gray-200">
          <div className="flex items-center gap-4">
            <div className="bg-orange-100 p-3 rounded-lg">
              <Zap className="w-6 h-6 text-orange-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600">Дней подряд</p>
              <p className="font-bold">{streak} 🔥</p>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div>
        <h3 className="mb-4">Быстрые действия</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {quickActions.map((action) => {
            const Icon = action.icon;
            return (
              <Link
                key={action.link}
                to={action.link}
                className="bg-white rounded-xl shadow-md p-6 border border-gray-200 hover:shadow-xl transition-all hover:-translate-y-1"
              >
                <div className={`${action.color} w-12 h-12 rounded-lg flex items-center justify-center mb-4`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
                <h4 className="mb-2">{action.title}</h4>
                <p className="text-sm text-gray-600">{action.description}</p>
              </Link>
            );
          })}
        </div>
      </div>
    </div>
  );
}
