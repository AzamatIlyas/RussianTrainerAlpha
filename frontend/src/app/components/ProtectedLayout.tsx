import { ProtectedRoute } from "./ProtectedRoute";
import { RootLayout } from "./RootLayout";

export function ProtectedLayout() {
  return (
    <ProtectedRoute>
      <RootLayout />
    </ProtectedRoute>
  );
}
