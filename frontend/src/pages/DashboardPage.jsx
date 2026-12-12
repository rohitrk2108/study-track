import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  ArrowRight,
  BookOpen,
  CalendarClock,
  CheckCircle2,
  Circle,
  Clock,
  Flame,
  Layers,
  ListChecks,
  Plus,
  Sparkles,
  Target,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import api from '../api/client'
import { ProgressBar } from '../components/ProgressBar'

export default function DashboardPage() {
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [todayTasks, setTodayTasks] = useState([])
  const [loading, setLoading] = useState(true)

  const loadDashboard = async () => {
    try {
      const todayStr = new Date().toISOString().slice(0, 10)
      const [dashRes, tasksRes] = await Promise.all([
        api.get('/dashboard'),
        api.get('/planner/tasks', { params: { target_date: todayStr } }),
      ])
      setData(dashRes.data)
      setTodayTasks(tasksRes.data)
    } catch {
      // handled silently
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  const toggleTask = async (task) => {
    await api.put(`/planner/tasks/${task.id}`, { is_completed: !task.is_completed })
    loadDashboard()
  }

  if (loading || !data) {
    return (
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[...Array(8)].map((_, i) => (
          <div key={i} className="h-28 animate-pulse rounded-2xl bg-slate-200/70 dark:bg-slate-800/70" />
        ))}
      </div>
    )
  }

  const { summary, weekly_activity, subject_progress, upcoming_deadlines, notifications } = data

  const kpis = [
    {
      label: 'Total Subjects',
      value: summary.total_subjects,
      sub: 'Theory, IPCC & Labs',
      icon: BookOpen,
      accent: 'text-indigo-600 bg-indigo-50 dark:bg-indigo-500/15 dark:text-indigo-300',
    },
    {
      label: 'Syllabus Completion',
      value: `${summary.overall_completion}%`,
      sub: `${summary.completed_topics} of ${summary.total_topics} topics`,
      icon: Target,
      accent: 'text-emerald-600 bg-emerald-50 dark:bg-emerald-500/15 dark:text-emerald-300',
    },
    {
      label: 'Pending Topics',
      value: summary.pending_topics,
      sub: `${summary.in_progress_topics} in progress`,
      icon: Layers,
      accent: 'text-amber-600 bg-amber-50 dark:bg-amber-500/15 dark:text-amber-300',
    },
    {
      label: 'Total Study Hours',
      value: `${summary.total_study_hours}h`,
      sub: `Streak: ${summary.current_streak} day(s) 🔥`,
      icon: Flame,
      accent: 'text-rose-600 bg-rose-50 dark:bg-rose-500/15 dark:text-rose-300',
    },
  ]

  return (
    <div className="space-y-6">
      {/* Header Row */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">Academic Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Track your engineering syllabus completion, daily targets, and exam readiness.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => navigate('/logs')}
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-indigo-700"
          >
            <Plus className="h-4 w-4" />
            Log Today&apos;s Study
          </button>
          <button
            onClick={() => navigate('/planner')}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            <Sparkles className="h-4 w-4 text-amber-500" />
            Smart Plan
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {kpis.map(({ label, value, sub, icon: Icon, accent }) => (
          <div
            key={label}
            className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  {label}
                </p>
                <p className="mt-2 text-2xl font-extrabold text-slate-900 dark:text-white">{value}</p>
                <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">{sub}</p>
              </div>
              <div className={`rounded-xl p-2.5 ${accent}`}>
                <Icon className="h-5 w-5" />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Today's Study Progress + Overall Syllabus Banner */}
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Clock className="h-4 w-4 text-indigo-500" />
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">Today&apos;s Study Target</h2>
            </div>
            <span className="text-xs font-semibold text-indigo-600 dark:text-indigo-400">
              {summary.today_hours}h / {summary.daily_target_hours}h ({summary.today_progress_percentage}%)
            </span>
          </div>
          <ProgressBar value={summary.today_progress_percentage} color="#6366f1" height="h-3" className="mt-3" />
          <div className="mt-3 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
            <span>{summary.today_minutes} minutes logged today</span>
            <span>Best streak: {summary.longest_streak} days</span>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <ListChecks className="h-4 w-4 text-emerald-500" />
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">Overall Syllabus Mastery</h2>
            </div>
            <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400">
              {summary.completed_topics} Done · {summary.pending_topics} Left
            </span>
          </div>
          <ProgressBar value={summary.overall_completion} color="#10b981" height="h-3" className="mt-3" />
          <div className="mt-3 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
            <span>{summary.total_topics} total syllabus topics &amp; labs</span>
            <Link to="/syllabus" className="font-semibold text-indigo-600 hover:underline dark:text-indigo-400">
              Manage Syllabus →
            </Link>
          </div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">Weekly Study Activity</h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">Study hours over the past 7 days</p>
            </div>
            <Link to="/analytics" className="text-xs font-semibold text-indigo-600 hover:underline dark:text-indigo-400">
              Full Analytics
            </Link>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={weekly_activity}>
                <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                <XAxis dataKey="day" tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <YAxis tick={{ fontSize: 12 }} stroke="#94a3b8" unit="h" />
                <Tooltip
                  contentStyle={{
                    borderRadius: '12px',
                    border: '1px solid #e2e8f0',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="hours" name="Study Hours" fill="#6366f1" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">Subject-Wise Completion</h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">Percentage completed per subject</p>
            </div>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={subject_progress} layout="vertical" margin={{ left: 10, right: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                <XAxis type="number" domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} stroke="#94a3b8" />
                <YAxis type="category" dataKey="code" width={88} tick={{ fontSize: 11 }} stroke="#94a3b8" />
                <Tooltip
                  formatter={(val) => [`${val}%`, 'Completed']}
                  contentStyle={{ borderRadius: '12px', border: '1px solid #e2e8f0', fontSize: '12px' }}
                />
                <Bar dataKey="progress_percentage" radius={[0, 6, 6, 0]}>
                  {subject_progress.map((entry) => (
                    <Cell key={entry.id} fill={entry.color || '#6366f1'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Bottom Grid: Subject Cards + Today's Checklist + Deadlines */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Subject Quick Cards */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-bold text-slate-900 dark:text-white">Your Subjects</h2>
            <Link to="/syllabus" className="text-xs font-semibold text-indigo-600 hover:underline dark:text-indigo-400">
              View All
            </Link>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            {subject_progress.map((subj) => (
              <Link
                key={subj.id}
                to={`/subjects/${subj.id}`}
                className="group rounded-xl border border-slate-200 p-3.5 transition hover:border-indigo-300 hover:bg-slate-50/70 dark:border-slate-800 dark:hover:border-indigo-500/40 dark:hover:bg-slate-800/50"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <span
                        className="h-2.5 w-2.5 shrink-0 rounded-full"
                        style={{ backgroundColor: subj.color }}
                      />
                      <span className="text-xs font-bold text-slate-500 dark:text-slate-400">{subj.code}</span>
                      <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                        {subj.subject_type}
                      </span>
                    </div>
                    <p className="mt-1 truncate text-sm font-semibold text-slate-900 group-hover:text-indigo-600 dark:text-white dark:group-hover:text-indigo-400">
                      {subj.name}
                    </p>
                  </div>
                  <ArrowRight className="h-4 w-4 shrink-0 text-slate-400 transition group-hover:translate-x-0.5 group-hover:text-indigo-500" />
                </div>
                <ProgressBar value={subj.progress_percentage} color={subj.color} className="mt-3" />
                <div className="mt-2 flex items-center justify-between text-[11px] text-slate-500 dark:text-slate-400">
                  <span>
                    {subj.completed_topics}/{subj.total_topics} topics ({subj.progress_percentage}%)
                  </span>
                  <span>{subj.study_hours}h studied</span>
                </div>
              </Link>
            ))}
          </div>
        </div>

        {/* Today's Checklist & Upcoming Deadlines */}
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">Today&apos;s Checklist</h2>
              <Link to="/planner" className="text-xs font-semibold text-indigo-600 hover:underline dark:text-indigo-400">
                Open Planner
              </Link>
            </div>
            <div className="space-y-2">
              {todayTasks.length === 0 ? (
                <p className="py-3 text-xs text-slate-500 dark:text-slate-400">
                  No tasks scheduled for today. Visit Smart Planner to auto-generate one!
                </p>
              ) : (
                todayTasks.slice(0, 5).map((task) => (
                  <button
                    key={task.id}
                    onClick={() => toggleTask(task)}
                    className="flex w-full items-start gap-2.5 rounded-xl border border-slate-100 p-2.5 text-left transition hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/60"
                  >
                    {task.is_completed ? (
                      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-500" />
                    ) : (
                      <Circle className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
                    )}
                    <div className="min-w-0 flex-1">
                      <p
                        className={`truncate text-xs font-medium ${
                          task.is_completed
                            ? 'text-slate-400 line-through'
                            : 'text-slate-800 dark:text-slate-200'
                        }`}
                      >
                        {task.title}
                      </p>
                      <p className="text-[11px] text-slate-400">
                        {task.subject_code || 'General'} · {task.estimated_minutes}m
                      </p>
                    </div>
                  </button>
                ))
              )}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="mb-3 flex items-center gap-2">
              <CalendarClock className="h-4 w-4 text-amber-500" />
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">Upcoming Exams &amp; Deadlines</h2>
            </div>
            <div className="space-y-2.5">
              {upcoming_deadlines.slice(0, 4).map((dl) => (
                <div
                  key={dl.id}
                  className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2.5 dark:bg-slate-800/60"
                >
                  <div className="min-w-0 pr-2">
                    <p className="truncate text-xs font-semibold text-slate-800 dark:text-slate-100">{dl.title}</p>
                    <p className="text-[11px] text-slate-500 dark:text-slate-400">
                      {dl.subject_code || 'General'} · {dl.due_date}
                    </p>
                  </div>
                  <span
                    className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-bold ${
                      dl.days_remaining <= 7
                        ? 'bg-rose-100 text-rose-700 dark:bg-rose-500/20 dark:text-rose-300'
                        : 'bg-amber-100 text-amber-700 dark:bg-amber-500/20 dark:text-amber-300'
                    }`}
                  >
                    {dl.days_remaining <= 0 ? 'Due' : `${dl.days_remaining}d`}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Active Smart Alerts Bar */}
      {notifications.length > 0 && (
        <div className="rounded-2xl border border-indigo-100 bg-indigo-50/50 p-4 dark:border-indigo-500/20 dark:bg-indigo-950/20">
          <p className="text-xs font-bold uppercase tracking-wider text-indigo-700 dark:text-indigo-300">
            Active Reminders ({notifications.length})
          </p>
          <div className="mt-2 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {notifications.slice(0, 3).map((n) => (
              <div key={n.id} className="rounded-xl bg-white/80 p-3 text-xs shadow-sm dark:bg-slate-900/80">
                <p className="font-semibold text-slate-900 dark:text-white">{n.title}</p>
                <p className="mt-0.5 text-slate-600 dark:text-slate-400">{n.message}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
