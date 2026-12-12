import { useEffect, useState } from 'react'
import {
  CalendarClock,
  CheckCircle2,
  Circle,
  Plus,
  RefreshCw,
  Sparkles,
  Target,
  Trash2,
} from 'lucide-react'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'

export default function PlannerPage() {
  const { user, updateProfile } = useAuth()
  const [targetDate, setTargetDate] = useState(new Date().toISOString().slice(0, 10))
  const [tasks, setTasks] = useState([])
  const [deadlines, setDeadlines] = useState([])
  const [subjects, setSubjects] = useState([])
  const [targetHours, setTargetHours] = useState(user?.daily_target_hours || 3)
  const [notice, setNotice] = useState('')

  const [newTask, setNewTask] = useState({
    title: '',
    subject_id: '',
    priority: 'medium',
    estimated_minutes: 45,
    task_type: 'study',
  })

  const [newDeadline, setNewDeadline] = useState({
    title: '',
    subject_id: '',
    deadline_type: 'exam',
    due_date: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10),
    description: '',
  })

  const loadPlanner = async () => {
    const [taskRes, dlRes, subjRes] = await Promise.all([
      api.get('/planner/tasks', { params: { target_date: targetDate } }),
      api.get('/deadlines'),
      api.get('/subjects'),
    ])
    setTasks(taskRes.data)
    setDeadlines(dlRes.data)
    setSubjects(subjRes.data)
  }

  useEffect(() => {
    loadPlanner()
  }, [targetDate])

  const handleSaveTarget = async () => {
    await updateProfile({ daily_target_hours: Number(targetHours) })
    setNotice(`Daily study target updated to ${targetHours} hrs/day!`)
    setTimeout(() => setNotice(''), 2500)
  }

  const handleGeneratePlan = async () => {
    const res = await api.post('/planner/generate', {
      target_date: targetDate,
      target_hours: Number(targetHours),
    })
    setTasks(res.data)
    setNotice('Smart study plan generated from difficult & incomplete syllabus topics!')
    setTimeout(() => setNotice(''), 3000)
  }

  const handleRescheduleUnfinished = async () => {
    const res = await api.post('/planner/reschedule-unfinished', {
      from_before_date: targetDate,
      to_date: targetDate,
    })
    setNotice(`Rescheduled ${res.data.rescheduled_count} unfinished task(s) to ${targetDate}.`)
    setTimeout(() => setNotice(''), 3000)
    await loadPlanner()
  }

  const handleToggleTask = async (task) => {
    await api.put(`/planner/tasks/${task.id}`, { is_completed: !task.is_completed })
    await loadPlanner()
  }

  const handleAddTask = async (e) => {
    e.preventDefault()
    if (!newTask.title.trim()) return
    await api.post('/planner/tasks', {
      ...newTask,
      subject_id: newTask.subject_id ? Number(newTask.subject_id) : null,
      estimated_minutes: Number(newTask.estimated_minutes),
      scheduled_date: targetDate,
    })
    setNewTask({ title: '', subject_id: '', priority: 'medium', estimated_minutes: 45, task_type: 'study' })
    await loadPlanner()
  }

  const handleDeleteTask = async (id) => {
    await api.delete(`/planner/tasks/${id}`)
    await loadPlanner()
  }

  const handleAddDeadline = async (e) => {
    e.preventDefault()
    if (!newDeadline.title.trim()) return
    await api.post('/deadlines', {
      ...newDeadline,
      subject_id: newDeadline.subject_id ? Number(newDeadline.subject_id) : null,
    })
    setNewDeadline({
      title: '',
      subject_id: '',
      deadline_type: 'exam',
      due_date: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10),
      description: '',
    })
    await loadPlanner()
  }

  const handleToggleDeadline = async (dl) => {
    await api.put(`/deadlines/${dl.id}`, { is_completed: !dl.is_completed })
    await loadPlanner()
  }

  const handleDeleteDeadline = async (id) => {
    await api.delete(`/deadlines/${id}`)
    await loadPlanner()
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">Smart Study Planner</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Prioritize hard &amp; incomplete topics, reschedule unfinished tasks, and track exam deadlines.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <input
            type="date"
            value={targetDate}
            onChange={(e) => setTargetDate(e.target.value)}
            className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold dark:border-slate-700 dark:bg-slate-900"
          />
          <button
            onClick={handleRescheduleUnfinished}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
          >
            <RefreshCw className="h-3.5 w-3.5 text-amber-500" />
            Reschedule Unfinished
          </button>
          <button
            onClick={handleGeneratePlan}
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-indigo-700"
          >
            <Sparkles className="h-3.5 w-3.5" />
            Auto-Generate Plan
          </button>
        </div>
      </div>

      {notice && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-xs font-semibold text-emerald-700 dark:border-emerald-500/30 dark:bg-emerald-500/15 dark:text-emerald-300">
          {notice}
        </div>
      )}

      {/* Daily Study Target Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-indigo-50 p-2.5 text-indigo-600 dark:bg-indigo-500/15 dark:text-indigo-300">
            <Target className="h-5 w-5" />
          </div>
          <div>
            <p className="text-sm font-bold text-slate-900 dark:text-white">Daily Study Target</p>
            <p className="text-xs text-slate-500">Used by the smart planner &amp; daily target notifications</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <input
            type="number"
            step="0.5"
            min="0.5"
            max="16"
            value={targetHours}
            onChange={(e) => setTargetHours(e.target.value)}
            className="w-24 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm font-semibold dark:border-slate-700 dark:bg-slate-800"
          />
          <span className="text-xs text-slate-500">hrs/day</span>
          <button
            onClick={handleSaveTarget}
            className="rounded-xl bg-slate-900 px-3.5 py-2 text-xs font-semibold text-white hover:bg-slate-700 dark:bg-indigo-600"
          >
            Update
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Daily Checklist */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="mb-4 text-base font-bold text-slate-900 dark:text-white">
            Daily Task Checklist ({targetDate})
          </h2>

          <div className="space-y-2.5">
            {tasks.length === 0 ? (
              <p className="py-6 text-center text-xs text-slate-500">
                No tasks on this date yet. Click &ldquo;Auto-Generate Plan&rdquo; or add a custom task below.
              </p>
            ) : (
              tasks.map((task) => (
                <div
                  key={task.id}
                  className="flex items-start justify-between gap-2 rounded-xl border border-slate-100 bg-slate-50/70 p-3 dark:border-slate-800 dark:bg-slate-800/40"
                >
                  <button
                    onClick={() => handleToggleTask(task)}
                    className="flex flex-1 items-start gap-2.5 text-left"
                  >
                    {task.is_completed ? (
                      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-500" />
                    ) : (
                      <Circle className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
                    )}
                    <div>
                      <p
                        className={`text-sm font-semibold ${
                          task.is_completed ? 'text-slate-400 line-through' : 'text-slate-900 dark:text-white'
                        }`}
                      >
                        {task.title}
                      </p>
                      <div className="mt-1 flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
                        {task.subject_code && (
                          <span
                            className="rounded px-1.5 py-0.5 font-bold text-white"
                            style={{ backgroundColor: task.subject_color }}
                          >
                            {task.subject_code}
                          </span>
                        )}
                        <span
                          className={`rounded-full px-2 py-0.5 font-bold uppercase ${
                            task.priority === 'high'
                              ? 'bg-rose-100 text-rose-700 dark:bg-rose-500/20 dark:text-rose-300'
                              : task.priority === 'medium'
                              ? 'bg-amber-100 text-amber-700 dark:bg-amber-500/20 dark:text-amber-300'
                              : 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-300'
                          }`}
                        >
                          {task.priority}
                        </span>
                        <span>{task.estimated_minutes}m</span>
                      </div>
                    </div>
                  </button>
                  <button
                    onClick={() => handleDeleteTask(task.id)}
                    className="rounded p-1 text-slate-400 hover:text-rose-600"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))
            )}
          </div>

          <form onSubmit={handleAddTask} className="mt-5 space-y-2.5 border-t border-slate-100 pt-4 dark:border-slate-800">
            <p className="text-xs font-bold uppercase tracking-wider text-slate-400">Add Custom Task</p>
            <input
              type="text"
              required
              value={newTask.title}
              onChange={(e) => setNewTask({ ...newTask, title: e.target.value })}
              placeholder="e.g., Solve 2024 SEE Paper Module 3 questions"
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
            />
            <div className="grid grid-cols-3 gap-2">
              <select
                value={newTask.subject_id}
                onChange={(e) => setNewTask({ ...newTask, subject_id: e.target.value })}
                className="rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="">General</option>
                {subjects.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.code}
                  </option>
                ))}
              </select>
              <select
                value={newTask.priority}
                onChange={(e) => setNewTask({ ...newTask, priority: e.target.value })}
                className="rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="high">High Priority</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
              <button
                type="submit"
                className="inline-flex items-center justify-center gap-1 rounded-xl bg-indigo-600 px-3 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                <Plus className="h-3.5 w-3.5" />
                Add Task
              </button>
            </div>
          </form>
        </div>

        {/* Exams & Assignment Deadlines */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-4 flex items-center gap-2">
            <CalendarClock className="h-4 w-4 text-amber-500" />
            <h2 className="text-base font-bold text-slate-900 dark:text-white">Exams &amp; Assignment Deadlines</h2>
          </div>

          <div className="space-y-2.5">
            {deadlines.map((dl) => (
              <div
                key={dl.id}
                className="flex items-start justify-between gap-2 rounded-xl border border-slate-100 bg-slate-50/70 p-3 dark:border-slate-800 dark:bg-slate-800/40"
              >
                <button
                  onClick={() => handleToggleDeadline(dl)}
                  className="flex flex-1 items-start gap-2.5 text-left"
                >
                  {dl.is_completed ? (
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-500" />
                  ) : (
                    <Circle className="mt-0.5 h-4 w-4 shrink-0 text-amber-500" />
                  )}
                  <div>
                    <p
                      className={`text-sm font-semibold ${
                        dl.is_completed ? 'text-slate-400 line-through' : 'text-slate-900 dark:text-white'
                      }`}
                    >
                      {dl.title}
                    </p>
                    <p className="mt-0.5 text-[11px] text-slate-500">
                      {dl.subject_code || 'General'} · {dl.deadline_type.replace('_', ' ').toUpperCase()} · Due {dl.due_date} (
                      {dl.days_remaining <= 0 ? 'Today/Past' : `${dl.days_remaining} days left`})
                    </p>
                  </div>
                </button>
                <button
                  onClick={() => handleDeleteDeadline(dl.id)}
                  className="rounded p-1 text-slate-400 hover:text-rose-600"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>

          <form onSubmit={handleAddDeadline} className="mt-5 space-y-2.5 border-t border-slate-100 pt-4 dark:border-slate-800">
            <p className="text-xs font-bold uppercase tracking-wider text-slate-400">Add Exam / Deadline</p>
            <input
              type="text"
              required
              value={newDeadline.title}
              onChange={(e) => setNewDeadline({ ...newDeadline, title: e.target.value })}
              placeholder="e.g., Internal Assessment Test 2"
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
            />
            <div className="grid grid-cols-3 gap-2">
              <select
                value={newDeadline.subject_id}
                onChange={(e) => setNewDeadline({ ...newDeadline, subject_id: e.target.value })}
                className="rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="">General</option>
                {subjects.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.code}
                  </option>
                ))}
              </select>
              <select
                value={newDeadline.deadline_type}
                onChange={(e) => setNewDeadline({ ...newDeadline, deadline_type: e.target.value })}
                className="rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="exam">SEE Exam</option>
                <option value="ia_test">IA Test</option>
                <option value="lab_test">Lab Test</option>
                <option value="assignment">Assignment</option>
              </select>
              <input
                type="date"
                required
                value={newDeadline.due_date}
                onChange={(e) => setNewDeadline({ ...newDeadline, due_date: e.target.value })}
                className="rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
            <button
              type="submit"
              className="w-full rounded-xl bg-amber-600 py-2 text-xs font-semibold text-white hover:bg-amber-700"
            >
              Add Exam / Deadline
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
