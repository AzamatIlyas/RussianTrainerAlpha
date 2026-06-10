import { useEffect, useState } from "react";
import { Link } from "react-router";
import { BookOpen, CheckCircle, Languages, Loader, Sparkles, Type, Volume2 } from "lucide-react";
import { grammarService, GrammarTheme } from "../../services/grammarService";

interface GrammarTopicUI {
  id: number;
  title: string;
  description?: string;
  icon: typeof BookOpen;
  color: string;
  lessons?: number;
  completed?: number;
  parent_id?: number | null;
}

const getIconAndColor = (id: number, title: string): { icon: typeof BookOpen; color: string } => {
  const titleLower = title.toLowerCase();
  if (titleLower.includes("фонетик") || titleLower.includes("звук")) {
    return { icon: Volume2, color: "bg-blue-500" };
  }
  if (titleLower.includes("алфавит")) {
    return { icon: Type, color: "bg-purple-500" };
  }
  if (titleLower.includes("морфолог")) {
    return { icon: Languages, color: "bg-green-500" };
  }
  if (titleLower.includes("синтакс")) {
    return { icon: Sparkles, color: "bg-orange-500" };
  }
  if (titleLower.includes("лексик")) {
    return { icon: BookOpen, color: "bg-pink-500" };
  }
  return { icon: BookOpen, color: "bg-blue-500" };
};

const buildDescription = (text: string, title: string): string => {
  const firstLine = text
    .split("\n")
    .map((line) => line.trim())
    .find((line) => line.length > 0);
  return firstLine || `Изучите тему «${title}»`;
};

const countLessons = (text: string): number => {
  const paragraphs = text
    .split(/\n\s*\n/)
    .map((p) => p.trim())
    .filter((p) => p.length > 0);
  return paragraphs.length > 0 ? paragraphs.length : 1;
};

export function Grammar() {
  const [themes, setThemes] = useState<GrammarTopicUI[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadThemes();
  }, []);

  const loadThemes = async () => {
    try {
      setError(null);
      setIsLoading(true);
      const data = await grammarService.getThemes();

      const themesUI: GrammarTopicUI[] = data.map((theme: GrammarTheme) => {
        const { icon, color } = getIconAndColor(theme.id, theme.title);
        const text = theme.text_content || "";
        return {
          id: theme.id,
          title: theme.title,
          description: buildDescription(text, theme.title),
          icon,
          color,
          lessons: countLessons(text),
          completed: 0,
          parent_id: theme.parent_id ?? null,
        };
      });

      const byId = new Map(themesUI.map((theme) => [theme.id, theme]));
      const normalizedThemes = themesUI.map((theme) => {
        if (theme.parent_id && byId.has(theme.parent_id)) {
          const parent = byId.get(theme.parent_id)!;
          return {
            ...theme,
            icon: parent.icon,
            color: parent.color,
          };
        }
        return theme;
      });

      setThemes(normalizedThemes);
    } catch (err: any) {
      setError(err.message || "Не удалось загрузить темы");
      const demoData: GrammarTopicUI[] = [
        {
          id: 1,
          title: "Фонетика",
          description: "Звуки русского языка, произношение и ударение",
          icon: Volume2,
          color: "bg-blue-500",
          lessons: 3,
          completed: 0,
        },
        {
          id: 2,
          title: "Лексика",
          description: "Словарный состав, значения слов, фразеологизмы",
          icon: BookOpen,
          color: "bg-pink-500",
          lessons: 3,
          completed: 0,
        },
      ];
      setThemes(demoData);
    } finally {
      setIsLoading(false);
    }
  };

  const parentThemes = themes.filter((t) => t.parent_id == null);
  const childThemes = themes.filter((t) => t.parent_id != null);
  const childMap = new Map<number, GrammarTopicUI[]>();
  for (const child of childThemes) {
    const parentId = child.parent_id as number;
    if (!childMap.has(parentId)) {
      childMap.set(parentId, []);
    }
    childMap.get(parentId)!.push(child);
  }

  const parentIds = new Set(parentThemes.map((p) => p.id));
  const parentsWithChildren = parentThemes.filter((p) => (childMap.get(p.id) || []).length > 0);
  const standaloneParents = parentThemes.filter((p) => (childMap.get(p.id) || []).length === 0);
  const orphanChildren = childThemes.filter((c) => !parentIds.has(c.parent_id as number));

  const renderCard = (topic: GrammarTopicUI) => {
    const Icon = topic.icon;
    const progress = topic.lessons && topic.completed ? (topic.completed / topic.lessons) * 100 : 0;

    return (
      <Link
        key={topic.id}
        to={`/grammar/${topic.id}`}
        className="bg-white rounded-xl shadow-md hover:shadow-xl transition-all hover:-translate-y-1 overflow-hidden border border-gray-200"
      >
        <div className={`${topic.color} p-6`}>
          <Icon className="w-10 h-10 text-white mb-3" />
          <h3 className="text-white mb-1">{topic.title}</h3>
        </div>

        <div className="p-6">
          <p className="text-sm text-gray-600 mb-4">{topic.description}</p>

          <div className="space-y-3">
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">Уроков: {topic.lessons || 0}</span>
              <span className="font-medium text-blue-600">
                {topic.completed || 0} / {topic.lessons || 0}
              </span>
            </div>

            <div className="relative w-full h-2 bg-gray-200 rounded-full overflow-hidden">
              <div
                className={`absolute inset-y-0 left-0 ${topic.color} transition-all duration-500`}
                style={{ width: `${progress}%` }}
              />
            </div>

            {topic.completed === topic.lessons && topic.lessons !== undefined && (
              <div className="flex items-center gap-2 text-green-600 text-sm font-medium">
                <CheckCircle className="w-4 h-4" />
                Завершено
              </div>
            )}
          </div>
        </div>
      </Link>
    );
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <Loader className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <div className="mb-8">
        <h2 className="mb-2">Правила русского языка</h2>
        <p className="text-gray-600">Изучайте грамматику, фонетику и другие разделы языка</p>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-yellow-100 border border-yellow-300 text-yellow-700 rounded-lg">
          {error}
        </div>
      )}

      {parentsWithChildren.length === 0 && standaloneParents.length === 0 && orphanChildren.length === 0 ? (
        <div className="text-center bg-white rounded-2xl shadow p-8">
          <p className="text-gray-600">Темы пока не добавлены</p>
        </div>
      ) : (
        <div className="space-y-10">
          {parentsWithChildren.map((parent) => (
            <div key={parent.id}>
              <div className="mb-4">
                <h3 className="text-xl font-bold text-gray-800">{parent.title}</h3>
                {parent.description && <p className="text-gray-600">{parent.description}</p>}
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {(childMap.get(parent.id) || []).map((child) => renderCard(child))}
              </div>
            </div>
          ))}

          {(standaloneParents.length > 0 || orphanChildren.length > 0) && (
            <div>
              <div className="mb-4">
                <h3 className="text-xl font-bold text-gray-800">Другие темы</h3>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {standaloneParents.map((topic) => renderCard(topic))}
                {orphanChildren.map((topic) => renderCard(topic))}
              </div>
            </div>
          )}
        </div>
      )}

      <div className="mt-12 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-2xl p-8 border border-blue-200">
        <h3 className="mb-4">Советы по изучению</h3>
        <ul className="space-y-3 text-gray-700">
          <li className="flex items-start gap-3">
            <span className="text-blue-600 font-bold">-</span>
            <span>Изучайте правила последовательно, начиная с фонетики</span>
          </li>
          <li className="flex items-start gap-3">
            <span className="text-blue-600 font-bold">-</span>
            <span>После каждого урока проходите тест для закрепления</span>
          </li>
          <li className="flex items-start gap-3">
            <span className="text-blue-600 font-bold">-</span>
            <span>Практикуйте новые правила с помощью карточек и упражнений</span>
          </li>
        </ul>
      </div>
    </div>
  );
}
