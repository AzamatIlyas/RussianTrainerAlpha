import { createBrowserRouter } from "react-router";
import { Dashboard } from "./components/Dashboard";
import { Flashcards } from "./components/Flashcards";
import { Tests } from "./components/Tests";
import { Grammar } from "./components/Grammar";
import { GrammarTopic } from "./components/GrammarTopic";
import { AIAssistant } from "./components/AIAssistant";
import { Profile } from "./components/Profile";
import { Books } from "./components/Books";
import { Login } from "./components/Login";
import { Register } from "./components/Register";
import { ProtectedLayout } from "./components/ProtectedLayout";

export const router = createBrowserRouter([
  {
    path: "/login",
    Component: Login,
  },
  {
    path: "/register",
    Component: Register,
  },
  {
    path: "/",
    Component: ProtectedLayout,
    children: [
      { index: true, Component: Dashboard },
      { path: "flashcards", Component: Flashcards },
      { path: "tests", Component: Tests },
      { path: "tests/:testId", Component: Tests },
      { path: "grammar", Component: Grammar },
      { path: "grammar/:topicId", Component: GrammarTopic },
      { path: "books", Component: Books },
      { path: "ai-assistant", Component: AIAssistant },
      { path: "profile", Component: Profile },
    ],
  },
]);
