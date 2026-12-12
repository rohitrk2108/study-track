import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { BookOpenCheck, CheckCircle2, GraduationCap, Moon, Sparkles, Sun } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'

export default function AuthPage() {
  const { login, register, loginDemo } = useAuth()
  const { dark, toggleTheme } = useTheme()
  const navigate = useNavigate()

  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    college: 'VTU Engineering',
    branch: 'Computer Science & Engineering',
    semester: 3,
    daily_target_hours: 3,
    load_sample_syllabus: true,
  })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      if (mode === 'login') {
        await login(form.email, form.password)
      } else {
        await register({
          ...form,
          semester: Number(form.semester),
          daily_target_hours: Number(form.daily_target_hours),
        })
      }
      navigate('/')
    } catch (err) {
      setError(err?.response?.data?.detail || 'Authentication failed. Please check your details.')
    } finally {
      setBusy(false)
    }
  }

  const handleDemo = async () => {
    setError('')
    setBusy(true)
    try {
      await loginDemo()
      navigate('/')
    } catch {
      setError('Could not sign into demo account. Ensure backend API is running.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="relative flex min-h-screen flex-col bg-slate-50 dark:bg-slate-950 lg:flex-row">
      <button
        onClick={toggleTheme}
        className="absolute right-5 top-5 z-20 rounded-xl border border-slate-200 bg-white p-2.5 text-slate-600 shadow-sm transition hover:bg-slate-100 dark:border-slate-800 dark:bg-slate-900 dark:text-amber-400"
      >
        {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
      </button>

      {/* Left Hero */}
      <div className="flex flex-1 flex-col justify-between bg-gradient-to-br from-indigo-600 via-indigo-700 to-violet-800 p-8 text-white lg:p-14">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-white/15 backdrop-blur-md">
            <GraduationCap className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight">StudyTrack</h1>
            <p className="text-xs text-indigo-200">Engineering Academic Companion</p>
          </div>
        </div>

        <div className="my-10 max-w-lg space-y-6">
          <span className="inline-flex items-center gap-2 rounded-full bg-white/15 px-3.5 py-1 text-xs font-semibold backdrop-blur">
            <Sparkles className="h-3.5 w-3.5 text-amber-300" />
            Built for Engineering Students
          </span>
          <h2 className="text-3xl font-extrabold leading-tight sm:text-4xl">
            Master every module, lab, and deadline before exam day.
          </h2>
          <p className="text-sm leading-relaxed text-indigo-100">
            Upload your college syllabus PDF to automatically extract subjects, modules, topics, and practical
            experiments. Track daily study hours, maintain streaks, and export PDF progress reports.
          </p>

          <div className="grid gap-3 pt-2 sm:grid-cols-2">
            {[
              'Auto PDF Syllabus Extraction',
              'Module & Lab Experiment Tracking',
              'Smart Exam-Prioritized Planner',
              'Recharts Analytics & PDF Export',
            ].map((feat) => (
              <div key={feat} className="flex items-center gap-2 text-xs font-medium text-indigo-100">
                <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-300" />
                <span>{feat}</span>
              </div>
            ))}
          </div>
        </div>

        <p className="text-xs text-indigo-200/80">
          Pre-loaded demo includes 9 VTU 2025 Scheme Semester 3 CSE subjects & labs.
        </p>
      </div>

      {/* Right Auth Form */}
      <div className="flex flex-1 items-center justify-center p-6 sm:p-10">
        <div className="w-full max-w-md rounded-3xl border border-slate-200 bg-white p-7 shadow-xl shadow-slate-200/50 dark:border-slate-800 dark:bg-slate-900 dark:shadow-none">
          <div className="mb-6 flex rounded-xl bg-slate-100 p-1 dark:bg-slate-800">
            <button
              type="button"
              onClick={() => setMode('login')}
              className={`flex-1 rounded-lg py-2 text-sm font-semibold transition ${
                mode === 'login'
                  ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-950 dark:text-white'
                  : 'text-slate-500 hover:text-slate-700 dark:text-slate-400'
              }`}
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={() => setMode('register')}
              className={`flex-1 rounded-lg py-2 text-sm font-semibold transition ${
                mode === 'register'
                  ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-950 dark:text-white'
                  : 'text-slate-500 hover:text-slate-700 dark:text-slate-400'
              }`}
            >
              Create Account
            </button>
          </div>

          {error && (
            <div className="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs font-medium text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'register' && (
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                  Full Name
                </label>
                <input
                  type="text"
                  required
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  placeholder="e.g., Aarav Sharma"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
            )}

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                Email Address
              </label>
              <input
                type="email"
                required
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                placeholder="you@college.edu"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 dark:border-slate-700 dark:bg-slate-800"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                Password
              </label>
              <input
                type="password"
                required
                minLength={6}
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                placeholder="Minimum 6 characters"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 dark:border-slate-700 dark:bg-slate-800"
              />
            </div>

            {mode === 'register' && (
              <>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      Semester
                    </label>
                    <input
                      type="number"
                      min={1}
                      max={8}
                      value={form.semester}
                      onChange={(e) => setForm({ ...form, semester: e.target.value })}
                      className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-800"
                    />
                  </div>
                  <div>
                    <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      Daily Target (hrs)
                    </label>
                    <input
                      type="number"
                      step="0.5"
                      min={1}
                      max={14}
                      value={form.daily_target_hours}
                      onChange={(e) => setForm({ ...form, daily_target_hours: e.target.value })}
                      className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-800"
                    />
                  </div>
                </div>

                <label className="flex cursor-pointer items-center gap-2.5 rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs dark:border-slate-800 dark:bg-slate-800/60">
                  <input
                    type="checkbox"
                    checked={form.load_sample_syllabus}
                    onChange={(e) => setForm({ ...form, load_sample_syllabus: e.target.checked })}
                    className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                  />
                  <span className="text-slate-600 dark:text-slate-300">
                    Load sample VTU Semester 3 CSE syllabus (9 subjects)
                  </span>
                </label>
              </>
            )}

            <button
              type="submit"
              disabled={busy}
              className="w-full rounded-xl bg-indigo-600 py-2.5 text-sm font-semibold text-white shadow-md shadow-indigo-500/20 transition hover:bg-indigo-700 disabled:opacity-60"
            >
              {busy ? 'Please wait...' : mode === 'login' ? 'Sign In to StudyTrack' : 'Create Student Account'}
            </button>
          </form>

          <div className="my-5 flex items-center gap-3">
            <div className="h-px flex-1 bg-slate-200 dark:bg-slate-800" />
            <span className="text-[11px] font-medium uppercase tracking-wider text-slate-400">or explore instantly</span>
            <div className="h-px flex-1 bg-slate-200 dark:bg-slate-800" />
          </div>

          <button
            type="button"
            onClick={handleDemo}
            disabled={busy}
            className="flex w-full items-center justify-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50/70 py-2.5 text-sm font-semibold text-indigo-700 transition hover:bg-indigo-100 dark:border-indigo-500/30 dark:bg-indigo-500/10 dark:text-indigo-300 dark:hover:bg-indigo-500/20"
          >
            <BookOpenCheck className="h-4 w-4" />
            Try Demo Account (VTU Sem 3 Seeded)
          </button>
        </div>
      </div>
    </div>
  )
}
