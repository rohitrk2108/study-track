import { useEffect, useMemo, useState } from 'react'
import { Calendar as CalendarIcon, ChevronLeft, ChevronRight, Clock, List, Plus, Trash2 } from 'lucide-react'
import api from '../api/client'

export default function DailyLogPage() {
  const [subjects, setSubjects] = useState([])
  const [selectedSubjectDetail, setSelectedSubjectDetail] = useState(null)
  const [logs, setLogs] = useState([])
  const [deadlines, setDeadlines] = useState([])
  const [filterSubject, setFilterSubject] = useState('')
  const [viewMode, setViewMode] = useState('list') // list | calendar
  const [calMonth, setCalMonth] = useState(() => {
    const now = new Date()
    return new Date(now.getFullYear(), now.getMonth(), 1)
  })
  const [submitting, setSubmitting] = useState(false)
  const [successMsg, setSuccessMsg] = useState('')

  const [form, setForm] = useState({
    study_date: new Date().toISOString().slice(0, 10),
    subject_id: '',
    module_id: '',
    topic_id: '',
    duration_minutes: 60,
    status: 'in_progress',
    notes: '',
    achievements: '',
    pending_tasks: '',
  })

  const loadBase = async () => {
    const [subjRes, logRes, dlRes] = await Promise.all([
      api.get('/subjects'),
      api.get('/logs', { params: filterSubject ? { subject_id: filterSubject } : {} }),
      api.get('/deadlines'),
    ])
    setSubjects(subjRes.data)
    setLogs(logRes.data)
    setDeadlines(dlRes.data)
    if (!form.subject_id && subjRes.data.length > 0) {
      const firstId = String(subjRes.data[0].id)
      setForm((f) => ({ ...f, subject_id: firstId }))
      const det = await api.get(`/subjects/${firstId}`)
      setSelectedSubjectDetail(det.data)
    }
  }

  useEffect(() => {
    loadBase()
  }, [filterSubject])

  const handleSubjectChange = async (sid) => {
    setForm((f) => ({ ...f, subject_id: sid, module_id: '', topic_id: '' }))
    if (!sid) {
      setSelectedSubjectDetail(null)
      return
    }
    const res = await api.get(`/subjects/${sid}`)
    setSelectedSubjectDetail(res.data)
  }

  const handleModuleChange = (mid) => {
    setForm((f) => ({ ...f, module_id: mid, topic_id: '' }))
  }

  const availableModules = selectedSubjectDetail?.modules || []
  const availableTopics = useMemo(() => {
    if (!form.module_id) {
      return availableModules.flatMap((m) => m.topics)
    }
    const mod = availableModules.find((m) => String(m.id) === String(form.module_id))
    return mod?.topics || []
  }, [availableModules, form.module_id])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.subject_id) return
    setSubmitting(true)
    setSuccessMsg('')
    try {
      await api.post('/logs', {
        subject_id: Number(form.subject_id),
        module_id: form.module_id ? Number(form.module_id) : null,
        topic_id: form.topic_id ? Number(form.topic_id) : null,
        study_date: form.study_date,
        duration_minutes: Number(form.duration_minutes),
        status: form.status,
        notes: form.notes,
        achievements: form.achievements,
        pending_tasks: form.pending_tasks,
      })
      setForm((f) => ({ ...f, notes: '', achievements: '', pending_tasks: '' }))
      setSuccessMsg('Study session logged and syllabus progress updated!')
      setTimeout(() => setSuccessMsg(''), 3000)
      await loadBase()
    } finally {
      setSubmitting(false)
    }
  }

  const handleDeleteLog = async (id) => {
    await api.delete(`/logs/${id}`)
    await loadBase()
  }

  // Calendar builder
  const calendarCells = useMemo(() => {
    const year = calMonth.getFullYear()
    const month = calMonth.getMonth()
    const firstDay = new Date(year, month, 1).getDay()
    const daysInMonth = new Date(year, month + 1, 0).getDate()
    const cells = []
    for (let i = 0; i < firstDay; i++) cells.push(null)
    for (let d = 1; d <= daysInMonth; d++) {
      const iso = `${year}-${String(month + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`
      const dayLogs = logs.filter((l) => l.study_date === iso)
      const dayDeadlines = deadlines.filter((dl) => dl.due_date === iso)
      const totalMins = dayLogs.reduce((acc, l) => acc + l.duration_minutes, 0)
      cells.push({ day: d, iso, dayLogs, dayDeadlines, totalMins })
    }
    return cells
  }, [calMonth, logs, deadlines])

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">Daily Study Log &amp; Calendar</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Record what you studied today, track notes &amp; achievements, and view your study calendar.
          </p>
        </div>

        <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1 dark:border-slate-800 dark:bg-slate-900">
          <button
            onClick={() => setViewMode('list')}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              viewMode === 'list' ? 'bg-indigo-600 text-white' : 'text-slate-600 dark:text-slate-300'
            }`}
          >
            <List className="h-3.5 w-3.5" />
            Records
          </button>
          <button
            onClick={() => setViewMode('calendar')}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              viewMode === 'calendar' ? 'bg-indigo-600 text-white' : 'text-slate-600 dark:text-slate-300'
            }`}
          >
            <CalendarIcon className="h-3.5 w-3.5" />
            Calendar View
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Study Log Form */}
        <form
          onSubmit={handleSubmit}
          className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
        >
          <h2 className="flex items-center gap-2 text-base font-bold text-slate-900 dark:text-white">
            <Plus className="h-4 w-4 text-indigo-500" />
            Record Study Session
          </h2>

          {successMsg && (
            <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs font-semibold text-emerald-700 dark:border-emerald-500/30 dark:bg-emerald-500/15 dark:text-emerald-300">
              {successMsg}
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold">Date</label>
              <input
                type="date"
                required
                value={form.study_date}
                onChange={(e) => setForm({ ...form, study_date: e.target.value })}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">Duration (mins)</label>
              <input
                type="number"
                min={5}
                max={720}
                required
                value={form.duration_minutes}
                onChange={(e) => setForm({ ...form, duration_minutes: e.target.value })}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold">Subject</label>
            <select
              required
              value={form.subject_id}
              onChange={(e) => handleSubjectChange(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="">Select subject...</option>
              {subjects.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.code} – {s.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold">Module / Lab Section</label>
            <select
              value={form.module_id}
              onChange={(e) => handleModuleChange(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="">All modules / General</option>
              {availableModules.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.title}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold">Topic / Experiment Studied</label>
            <select
              value={form.topic_id}
              onChange={(e) => setForm({ ...form, topic_id: e.target.value })}
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="">General study / revision</option>
              {availableTopics.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.is_completed ? '✓ ' : ''}
                  {t.title}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold">Topic Status Update</label>
            <select
              value={form.status}
              onChange={(e) => setForm({ ...form, status: e.target.value })}
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="not_started">Not Started</option>
              <option value="in_progress">In Progress</option>
              <option value="completed">Completed (marks topic done)</option>
            </select>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold">What You Learned (Notes)</label>
            <textarea
              rows={2}
              value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
              placeholder="Key concepts, formulas, or code implemented..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 p-2.5 text-xs dark:border-slate-700 dark:bg-slate-800"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold">Daily Achievement</label>
              <input
                type="text"
                value={form.achievements}
                onChange={(e) => setForm({ ...form, achievements: e.target.value })}
                placeholder="Solved 10 problems"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">Pending Next</label>
              <input
                type="text"
                value={form.pending_tasks}
                onChange={(e) => setForm({ ...form, pending_tasks: e.target.value })}
                placeholder="Revise derivations"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-xl bg-indigo-600 py-2.5 text-xs font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:opacity-60"
          >
            {submitting ? 'Saving...' : 'Save Study Log'}
          </button>
        </form>

        {/* Historical Records OR Calendar View */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 lg:col-span-2">
          {viewMode === 'list' ? (
            <>
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-base font-bold text-slate-900 dark:text-white">
                  Historical Study Records ({logs.length})
                </h2>
                <select
                  value={filterSubject}
                  onChange={(e) => setFilterSubject(e.target.value)}
                  className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs dark:border-slate-700 dark:bg-slate-800"
                >
                  <option value="">All Subjects</option>
                  {subjects.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.code} – {s.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-3">
                {logs.length === 0 ? (
                  <p className="py-10 text-center text-xs text-slate-500">No study records yet. Log your first session!</p>
                ) : (
                  logs.map((log) => (
                    <div
                      key={log.id}
                      className="rounded-xl border border-slate-100 bg-slate-50/70 p-4 dark:border-slate-800 dark:bg-slate-800/40"
                    >
                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <span
                              className="rounded-md px-2 py-0.5 text-[11px] font-bold text-white"
                              style={{ backgroundColor: log.subject_color }}
                            >
                              {log.subject_code}
                            </span>
                            <span className="text-xs font-semibold text-slate-500">{log.study_date}</span>
                            <span className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                              <Clock className="h-3 w-3" />
                              {log.duration_minutes} mins
                            </span>
                            <span
                              className={`rounded-full px-2 py-0.5 text-[10px] font-bold uppercase ${
                                log.status === 'completed'
                                  ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-300'
                                  : log.status === 'in_progress'
                                  ? 'bg-amber-100 text-amber-700 dark:bg-amber-500/20 dark:text-amber-300'
                                  : 'bg-slate-200 text-slate-700 dark:bg-slate-700 dark:text-slate-300'
                              }`}
                            >
                              {log.status.replace('_', ' ')}
                            </span>
                          </div>
                          <p className="mt-1.5 text-sm font-bold text-slate-900 dark:text-white">
                            {log.topic_title || log.module_title || log.subject_name}
                          </p>
                        </div>
                        <button
                          onClick={() => handleDeleteLog(log.id)}
                          className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600 dark:hover:bg-rose-500/15"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>

                      {log.notes && (
                        <p className="mt-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300">{log.notes}</p>
                      )}
                      {(log.achievements || log.pending_tasks) && (
                        <div className="mt-2.5 flex flex-wrap gap-3 text-[11px]">
                          {log.achievements && (
                            <span className="text-emerald-700 dark:text-emerald-400">
                              <strong>Done:</strong> {log.achievements}
                            </span>
                          )}
                          {log.pending_tasks && (
                            <span className="text-amber-700 dark:text-amber-400">
                              <strong>Next:</strong> {log.pending_tasks}
                            </span>
                          )}
                        </div>
                      )}
                    </div>
                  ))
                )}
              </div>
            </>
          ) : (
            <div>
              <div className="mb-4 flex items-center justify-between">
                <h2 className="text-base font-bold text-slate-900 dark:text-white">
                  {calMonth.toLocaleString('default', { month: 'long', year: 'numeric' })}
                </h2>
                <div className="flex gap-1.5">
                  <button
                    onClick={() => setCalMonth(new Date(calMonth.getFullYear(), calMonth.getMonth() - 1, 1))}
                    className="rounded-lg border border-slate-200 p-1.5 hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
                  >
                    <ChevronLeft className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => setCalMonth(new Date(calMonth.getFullYear(), calMonth.getMonth() + 1, 1))}
                    className="rounded-lg border border-slate-200 p-1.5 hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
                  >
                    <ChevronRight className="h-4 w-4" />
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-7 gap-1.5 text-center text-[11px] font-bold uppercase text-slate-400">
                {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map((d) => (
                  <div key={d} className="py-1">
                    {d}
                  </div>
                ))}
              </div>
              <div className="mt-1 grid grid-cols-7 gap-1.5">
                {calendarCells.map((cell, idx) =>
                  !cell ? (
                    <div key={`empty-${idx}`} className="h-20 rounded-xl bg-slate-50/40 dark:bg-slate-950/30" />
                  ) : (
                    <div
                      key={cell.iso}
                      className={`flex h-20 flex-col justify-between rounded-xl border p-2 text-xs ${
                        cell.totalMins > 0
                          ? 'border-indigo-200 bg-indigo-50/70 dark:border-indigo-500/30 dark:bg-indigo-500/15'
                          : 'border-slate-100 bg-slate-50/60 dark:border-slate-800 dark:bg-slate-800/30'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-slate-700 dark:text-slate-200">{cell.day}</span>
                        {cell.dayDeadlines.length > 0 && (
                          <span className="h-2 w-2 rounded-full bg-rose-500" title={cell.dayDeadlines[0].title} />
                        )}
                      </div>
                      <div className="space-y-0.5">
                        {cell.totalMins > 0 && (
                          <p className="truncate text-[10px] font-semibold text-indigo-700 dark:text-indigo-300">
                            {(cell.totalMins / 60).toFixed(1)}h studied
                          </p>
                        )}
                        {cell.dayDeadlines.slice(0, 1).map((dl) => (
                          <p key={dl.id} className="truncate text-[10px] font-semibold text-rose-600 dark:text-rose-400">
                            {dl.title}
                          </p>
                        ))}
                      </div>
                    </div>
                  )
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
