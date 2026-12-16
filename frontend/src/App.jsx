import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { AuthProvider, useAuth } from './context/AuthContext'
import { ThemeProvider } from './context/ThemeContext'
import AnalyticsPage from './pages/AnalyticsPage'
import AuthPage from './pages/AuthPage'
import DailyLogPage from './pages/DailyLogPage'
import DashboardPage from './pages/DashboardPage'
import OwnerConsolePage from './pages/OwnerConsolePage'
import PlannerPage from './pages/PlannerPage'
import SubjectDetailPage from './pages/SubjectDetailPage'
import SyllabusPage from './pages/SyllabusPage'

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 dark:bg-slate-950">
        <div className="h-10 w-10 animate-spin rounded-full border-4 border-indigo-500 border-t-transparent" />
      </div>
    )
  }
  if (!user) return <Navigate to="/auth" replace />
  return children
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <Routes>
          <Route path="/auth" element={<AuthPage />} />
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route index element={<DashboardPage />} />
            <Route path="syllabus" element={<SyllabusPage />} />
            <Route path="subjects/:id" element={<SubjectDetailPage />} />
            <Route path="logs" element={<DailyLogPage />} />
            <Route path="planner" element={<PlannerPage />} />
            <Route path="analytics" element={<AnalyticsPage />} />
            <Route path="owner" element={<OwnerConsolePage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </ThemeProvider>
  )
}
