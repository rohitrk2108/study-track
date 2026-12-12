import { useEffect, useState } from 'react'
import { FileDown, Flame, TrendingUp } from 'lucide-react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import api from '../api/client'

export default function AnalyticsPage() {
  const [data, setData] = useState(null)
  const [range, setRange] = useState('weekly') // weekly | monthly
  const [exporting, setExporting] = useState(false)

  useEffect(() => {
    api.get('/analytics').then((res) => setData(res.data))
  }, [])

  const handleExportPdf = async () => {
    try {
      setExporting(true)
      const res = await api.get('/reports/export-pdf', { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      const a = document.createElement('a')
      a.href = url
      a.download = 'StudyTrack_Progress_Report.pdf'
      document.body.appendChild(a)
      a.click()
      a.remove()
      window.URL.revokeObjectURL(url)
    } finally {
      setExporting(false)
    }
  }

  if (!data) {
    return <div className="h-72 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
  }

  const { summary, weekly_activity, monthly_activity, subject_progress } = data
  const trendData = range === 'weekly' ? weekly_activity : monthly_activity
  const xKey = range === 'weekly' ? 'day' : 'label'
  const hoursPieData = subject_progress.filter((s) => s.study_hours > 0)

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            Progress Analytics &amp; Reports
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Visual insights into study consistency, subject completion, and completed vs. pending topics.
          </p>
        </div>

        <button
          onClick={handleExportPdf}
          disabled={exporting}
          className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2.5 text-xs font-semibold text-white shadow-sm transition hover:bg-emerald-700 disabled:opacity-60"
        >
          <FileDown className="h-4 w-4" />
          {exporting ? 'Generating PDF Report...' : 'Export Progress Report (PDF)'}
        </button>
      </div>

      {/* Consistency Summary Banner */}
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase text-slate-500">
            <Flame className="h-4 w-4 text-rose-500" />
            Current Study Streak
          </div>
          <p className="mt-2 text-3xl font-extrabold text-slate-900 dark:text-white">
            {summary.current_streak} <span className="text-sm font-medium text-slate-500">days</span>
          </p>
          <p className="mt-1 text-xs text-slate-500">Longest recorded streak: {summary.longest_streak} days</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase text-slate-500">
            <TrendingUp className="h-4 w-4 text-indigo-500" />
            Total Logged Hours
          </div>
          <p className="mt-2 text-3xl font-extrabold text-slate-900 dark:text-white">
            {summary.total_study_hours} <span className="text-sm font-medium text-slate-500">hrs</span>
          </p>
          <p className="mt-1 text-xs text-slate-500">Today: {summary.today_hours}h / {summary.daily_target_hours}h target</p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
          <p className="text-xs font-semibold uppercase text-slate-500">Topics Breakdown</p>
          <p className="mt-2 text-3xl font-extrabold text-emerald-600 dark:text-emerald-400">
            {summary.completed_topics} <span className="text-sm font-medium text-slate-500">/ {summary.total_topics}</span>
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {summary.pending_topics} pending ({summary.overall_completion}% overall mastery)
          </p>
        </div>
      </div>

      {/* Study Hours Trend (Weekly / Monthly Toggle) */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-bold text-slate-900 dark:text-white">Study Hours Trend</h2>
            <p className="text-xs text-slate-500">Daily &amp; {range} consistency report</p>
          </div>
          <div className="inline-flex rounded-xl border border-slate-200 p-1 dark:border-slate-700">
            <button
              onClick={() => setRange('weekly')}
              className={`rounded-lg px-3 py-1 text-xs font-semibold ${
                range === 'weekly' ? 'bg-indigo-600 text-white' : 'text-slate-600 dark:text-slate-300'
              }`}
            >
              7 Days (Weekly)
            </button>
            <button
              onClick={() => setRange('monthly')}
              className={`rounded-lg px-3 py-1 text-xs font-semibold ${
                range === 'monthly' ? 'bg-indigo-600 text-white' : 'text-slate-600 dark:text-slate-300'
              }`}
            >
              30 Days (Monthly)
            </button>
          </div>
        </div>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={trendData}>
              <defs>
                <linearGradient id="studyArea" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#6366f1" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
              <XAxis dataKey={xKey} tick={{ fontSize: 11 }} stroke="#94a3b8" />
              <YAxis unit="h" tick={{ fontSize: 11 }} stroke="#94a3b8" />
              <Tooltip contentStyle={{ borderRadius: '12px', fontSize: '12px' }} />
              <Area type="monotone" dataKey="hours" name="Study Hours" stroke="#6366f1" strokeWidth={2.5} fill="url(#studyArea)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Completed vs Pending Topics + Hours Pie */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="mb-1 text-base font-bold text-slate-900 dark:text-white">
            Completed vs. Pending Topics by Subject
          </h2>
          <p className="mb-4 text-xs text-slate-500">Stacked syllabus completion comparison</p>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={subject_progress}>
                <CartesianGrid strokeDasharray="3 3" stroke="#94a3b8" opacity={0.2} />
                <XAxis dataKey="code" tick={{ fontSize: 10 }} stroke="#94a3b8" />
                <YAxis tick={{ fontSize: 11 }} stroke="#94a3b8" />
                <Tooltip contentStyle={{ borderRadius: '12px', fontSize: '12px' }} />
                <Legend wrapperStyle={{ fontSize: '12px' }} />
                <Bar dataKey="completed_topics" name="Completed" stackId="a" fill="#10b981" />
                <Bar dataKey="pending_topics" name="Pending" stackId="a" fill="#e2e8f0" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="mb-1 text-base font-bold text-slate-900 dark:text-white">Study Hours Distribution</h2>
          <p className="mb-4 text-xs text-slate-500">Time invested across subjects</p>
          <div className="h-72 w-full">
            {hoursPieData.length === 0 ? (
              <div className="flex h-full items-center justify-center text-xs text-slate-500">
                Log study sessions to view subject time distribution.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={hoursPieData}
                    dataKey="study_hours"
                    nameKey="code"
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={95}
                    paddingAngle={3}
                    label={({ code, study_hours }) => `${code} (${study_hours}h)`}
                  >
                    {hoursPieData.map((entry) => (
                      <Cell key={entry.id} fill={entry.color || '#6366f1'} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(val) => [`${val} hrs`, 'Study Time']} />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      {/* 30-Day Consistency Heatmap */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="mb-1 text-base font-bold text-slate-900 dark:text-white">30-Day Study Consistency Matrix</h2>
        <p className="mb-4 text-xs text-slate-500">Each cell represents one day of study activity over the last month</p>
        <div className="grid grid-cols-10 gap-2 sm:grid-cols-15">
          {monthly_activity.map((day) => {
            const level =
              day.minutes >= 120
                ? 'bg-emerald-600 text-white'
                : day.minutes >= 60
                ? 'bg-emerald-400 text-slate-900'
                : day.minutes > 0
                ? 'bg-emerald-200 text-slate-800 dark:bg-emerald-900 dark:text-emerald-200'
                : 'bg-slate-100 text-slate-400 dark:bg-slate-800 dark:text-slate-500'
            return (
              <div
                key={day.date}
                title={`${day.date}: ${day.hours} hrs (${day.sessions} sessions)`}
                className={`flex h-10 flex-col items-center justify-center rounded-lg text-[10px] font-semibold ${level}`}
              >
                <span>{day.date.slice(8)}</span>
                {day.hours > 0 && <span className="text-[9px]">{day.hours}h</span>}
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
