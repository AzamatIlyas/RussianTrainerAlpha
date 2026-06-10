import { useEffect, useState } from "react";
import { BookOpen, Target, Zap, Star, Loader, RefreshCw, Award } from "lucide-react";
import { authService, User } from "../../services/authService";
import { userService, UserStats, Achievement } from "../../services/userService";

export function Profile() {
  const [user, setUser] = useState<User | null>(null);
  const [stats, setStats] = useState<UserStats | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);

  useEffect(() => {
    loadUserData();
  }, []);

  const loadUserData = async () => {
    try {
      setIsLoading(true);
      // Get current logged-in user
      const currentUser = await authService.getCurrentUser();
      setUser(currentUser);

      const statsData = await userService.getStats();
      setStats(statsData);
    } catch (error) {
      console.error("Failed to load user data:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleRefresh = async () => {
    try {
      setIsRefreshing(true);
      await loadUserData();
    } finally {
      setIsRefreshing(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <Loader className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
          <p className="text-gray-700">Загрузка профиля...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-600 mb-4">Ошибка загрузки профиля</p>
          <button
            onClick={handleRefresh}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Попробовать снова
          </button>
        </div>
      </div>
    );
  }

  const levelXpCaps: Record<string, number> = {
    A1: 1000,
    A2: 2500,
    B1: 5000,
    B2: 10000,
    C1: 20000,
    C2: 20000,
  };

  const userStats = {
    name: user.first_name || "Студент",
    lastName: user.last_name || "",
    email: user.email || "",
    level: stats?.level || "—",
    xp: stats?.xp ?? 0,
    wordsLearned: stats?.words_learned ?? 0,
    testsCompleted: stats?.tests_completed ?? 0,
    streak: stats?.streak_days ?? 0,
  };

  const xpToNext = levelXpCaps[userStats.level] ?? 1000;
  const xpPercentage = xpToNext > 0 ? Math.min((userStats.xp / xpToNext) * 100, 100) : 0;

  const achievements: Achievement[] = stats?.achievements || [];

  const getAchievementIcon = (code: string) => {
    if (code.includes("word")) return BookOpen;
    if (code.includes("test")) return Target;
    if (code.includes("streak")) return Zap;
    if (code.includes("xp")) return Star;
    return Award;
  };

  const levelInfo = [
    { level: "A1", name: "Начальный", xp: "0-1000", completed: false },
    { level: "A2", name: "Элементарный", xp: "1000-2500", completed: false },
    { level: "B1", name: "Средний", xp: "2500-5000", completed: false },
    { level: "B2", name: "Продвинутый", xp: "5000-10000", completed: false },
    { level: "C1", name: "Высокий", xp: "10000-20000", completed: false },
    { level: "C2", name: "Профессиональный", xp: "20000+", completed: false },
  ];

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h2 className="mb-2">Профиль</h2>
          <p className="text-gray-600">Ваш прогресс и достижения</p>
        </div>
        <button
          onClick={handleRefresh}
          disabled={isRefreshing}
          className="flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg transition-all disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin' : ''}`} />
          {isRefreshing ? 'Обновление...' : 'Обновить'}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Profile Info */}
        <div className="lg:col-span-1 space-y-6">
          {/* Profile Card */}
          <div className="bg-white rounded-2xl shadow-lg p-6 border border-gray-200">
            <div className="w-24 h-24 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full mx-auto mb-4 flex items-center justify-center">
              <span className="font-bold text-white text-3xl">
                {userStats.name.charAt(0).toUpperCase()}
              </span>
            </div>
            <h3 className="text-center mb-1 font-bold">{userStats.name} {userStats.lastName}</h3>
            <p className="text-center text-xs text-gray-600 mb-4">
              {userStats.email}
            </p>

            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-4 border border-blue-200">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-gray-700">Уровень</span>
                <span className="font-bold text-blue-600">{userStats.level}</span>
              </div>
              <div className="relative w-full h-3 bg-gray-200 rounded-full overflow-hidden mb-2">
                <div
                  className="absolute inset-y-0 left-0 bg-gradient-to-r from-blue-500 to-indigo-600 transition-all"
                  style={{ width: `${xpPercentage}%` }}
                />
              </div>
              <p className="text-xs text-gray-600 text-center">
                {userStats.xp} / {xpToNext} XP
              </p>
            </div>
          </div>

          {/* Quick Stats */}
          <div className="bg-white rounded-2xl shadow-lg p-6 border border-gray-200">
            <h3 className="mb-4">Статистика</h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Изучено слов</span>
                <span className="font-bold text-blue-600">{userStats.wordsLearned}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Тестов пройдено</span>
                <span className="font-bold text-green-600">{userStats.testsCompleted}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Дней подряд</span>
                <span className="font-bold text-orange-600">{userStats.streak} 🔥</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column - Achievements & Levels */}
        <div className="lg:col-span-2 space-y-6">
          {/* Achievements */}
          <div className="bg-white rounded-2xl shadow-lg p-6 border border-gray-200">
            <h3 className="mb-6">Достижения</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {achievements.map((achievement) => {
                const Icon = getAchievementIcon(achievement.code);
                return (
                  <div
                    key={achievement.code}
                    className={`p-4 rounded-xl border-2 transition-all ${
                      achievement.achieved
                        ? "bg-gradient-to-br from-yellow-50 to-orange-50 border-yellow-300"
                        : "bg-gray-50 border-gray-200 opacity-50"
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <div
                        className={`w-12 h-12 rounded-lg flex items-center justify-center flex-shrink-0 ${
                          achievement.achieved ? "bg-yellow-500" : "bg-gray-400"
                        }`}
                      >
                        <Icon className="w-6 h-6 text-white" />
                      </div>
                      <div className="flex-1">
                        <h4 className="text-sm font-bold mb-1">{achievement.title}</h4>
                        <p className="text-xs text-gray-600 mb-1">{achievement.description}</p>
                        {achievement.target && (
                          <p className="text-xs text-gray-500">
                            {achievement.current ?? 0} / {achievement.target}
                          </p>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Level Progression */}
          <div className="bg-white rounded-2xl shadow-lg p-6 border border-gray-200">
            <h3 className="mb-6">Уровни владения языком</h3>
            <div className="space-y-3">
              {levelInfo.map((level, index) => {
                const isCurrent = level.level === userStats.level;
                return (
                  <div
                    key={level.level}
                    className={`p-4 rounded-lg border-2 transition-all ${
                      isCurrent
                        ? "bg-blue-50 border-blue-500"
                        : "bg-gray-50 border-gray-200"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div
                          className={`w-10 h-10 rounded-lg flex items-center justify-center font-bold ${
                            isCurrent
                              ? "bg-blue-600 text-white"
                              : "bg-gray-300 text-gray-600"
                          }`}
                        >
                          {level.level}
                        </div>
                        <div>
                          <p className="font-medium">{level.name}</p>
                          <p className="text-sm text-gray-600">{level.xp} XP</p>
                        </div>
                      </div>
                      {isCurrent && (
                        <span className="px-3 py-1 bg-blue-600 text-white text-xs rounded-full font-medium">
                          Текущий
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
