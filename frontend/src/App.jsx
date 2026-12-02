import { lazy, Suspense } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import AuthProvider from "./features/auth/AuthProvider";
import LoginPage from "./features/auth/LoginPage";
import ProtectedRoute from "./features/auth/ProtectedRoute";
import RegisterPage from "./features/auth/RegisterPage";
import ExpensesRoute from "./features/expenses/ExpensesRoute";
import PollsRoute from "./features/polls/PollsRoute";
import JoinPage from "./features/trips/JoinPage";
import SchedulePage from "./features/trips/SchedulePage";
import TripPage from "./features/trips/TripPage";
import TripsPage from "./features/trips/TripsPage";
import AppLayout from "./layout/AppLayout";

const IdeasRoute = lazy(() => import("./features/ideas/IdeasRoute"));

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Suspense fallback={<p>Завантаження...</p>}>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route element={<ProtectedRoute />}>
              <Route element={<AppLayout />}>
                <Route path="/trips" element={<TripsPage />} />
                <Route path="/trips/:id" element={<TripPage />}>
                  <Route index element={<Navigate to="ideas" replace />} />
                  <Route path="ideas" element={<IdeasRoute />} />
                  <Route path="polls" element={<PollsRoute />} />
                  <Route path="schedule" element={<SchedulePage />} />
                  <Route path="expenses" element={<ExpensesRoute />} />
                </Route>
              </Route>
              <Route path="/join/:code" element={<JoinPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/trips" replace />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    </AuthProvider>
  );
}