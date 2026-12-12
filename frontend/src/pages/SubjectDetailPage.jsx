import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, BookMarked, Clock, FlaskConical, Plus, Save, Trash2 } from 'lucide-react'
import api from '../api/client'
import { ProgressBar } from '../components/ProgressBar'

export default function SubjectDetailPage() {
  const { id } = useParams()
  const [subject, setSubject] = useState(null)
  const [activeModId, setActiveModId] = useState(null)
  const [notes, setNotes] = useState('')
  const [revStatus, setRevStatus] = useState('not_started')
  const [examDate, setExamDate] = useState('')
  const [savingMeta, setSavingMeta] = useState(false)
  const [savedNotice, setSavedNotice] = useState('')
  const [newTopicTitle, setNewTopicTitle] = useState('')
  const [newTopicDiff, setNewTopicDiff] = useState('medium')

  const loadSubject = async () => {
    const res = await api.get(`/subjects/${id}`)
    setSubject(res.data)
    setNotes(res.data.personal_notes || '')
    setRevStatus(res.data.revision_status || 'not_started')
    setExamDate(res.data.exam_date || '')
    if (!activeModId && res.data.modules?.length) {
      setActiveModId(res.data.modules[0].id)
    }
  }

  useEffect(() => {
    loadSubject()
  }, [id])

  const handleSaveMeta = async () => {
    setSavingMeta(true)
    await api.put(`/subjects/${id}`, {
      personal_notes: notes,
      revision_status: revStatus,
      exam_date: examDate || null,
    })
    setSavingMeta(false)
    setSavedNotice('Saved notes & revision status!')
    setTimeout(() => setSavedNotice(''), 2500)
    loadSubject()
  }

  const handleToggleTopic = async (topic) => {
    await api.put(`/topics/${topic.id}`, { is_completed: !topic.is_completed })
    loadSubject()
  }

  const handleTopicStatusChange = async (topicId, status) => {
    await api.put(`/topics/${topicId}`, { status })
    loadSubject()
  }

  const handleTopicRevisionChange = async (topicId, revision_status) => {
    await api.put(`/topics/${topicId}`, { revision_status })
    loadSubject()
  }

  const handleAddTopic = async (e) => {
    e.preventDefault()
    if (!newTopicTitle.trim() || !activeModId) return
    await api.post('/topics', {
      module_id: activeModId,
      title: newTopicTitle.trim(),
      difficulty: newTopicDiff,
    })
    setNewTopicTitle('')
    loadSubject()
  }

  const handleDeleteTopic = async (topicId) => {
    await api.delete(`/topics/${topicId}`)
    loadSubject()
  }

  if (!subject) {
    return <div className="h-64 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
  }

  const activeModule = subject.modules.find((m) => m.id === activeModId) || subject.modules[0]

  return (
    <div className="space-y-6">
      <Link
        to="/syllabus"
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-indigo-600 dark:text-slate-400"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Syllabus
      </Link>

      {/* Subject Hero Card */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span
                className="rounded-lg px-2.5 py-1 text-xs font-bold text-white"
                style={{ backgroundColor: subject.color }}
              >
                {subject.code}
              </span>
              <span className="rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-semibold uppercase text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                {subject.subject_type} · {subject.credits} Credits · Scheme {subject.scheme}
              </span>
            </div>
            <h1 className="mt-2.5 text-2xl font-bold text-slate-900 dark:text-white">{subject.name}</h1>
          </div>

          <div className="flex flex-wrap items-center gap-4">
            <div className="rounded-xl bg-slate-50 px-4 py-2.5 text-center dark:bg-slate-800/70">
              <p className="text-[11px] font-semibold uppercase text-slate-500">Progress</p>
              <p className="text-xl font-extrabold text-indigo-600 dark:text-indigo-400">
                {subject.progress_percentage}%
              </p>
            </div>
            <div className="rounded-xl bg-slate-50 px-4 py-2.5 text-center dark:bg-slate-800/70">
              <p className="text-[11px] font-semibold uppercase text-slate-500">Topics</p>
              <p className="text-xl font-extrabold text-slate-900 dark:text-white">
                {subject.completed_topics}/{subject.total_topics}
              </p>
            </div>
            <div className="rounded-xl bg-slate-50 px-4 py-2.5 text-center dark:bg-slate-800/70">
              <p className="text-[11px] font-semibold uppercase text-slate-500">Study Hours</p>
              <p className="flex items-center justify-center gap-1 text-xl font-extrabold text-emerald-600 dark:text-emerald-400">
                <Clock className="h-4 w-4" />
                {subject.study_hours}h
              </p>
            </div>
          </div>
        </div>

        <ProgressBar value={subject.progress_percentage} color={subject.color} height="h-2.5" className="mt-5" />
      </div>

      {/* Module Progress Strip */}
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {subject.modules.map((mod) => {
          const isSelected = activeModule?.id === mod.id
          return (
            <button
              key={mod.id}
              onClick={() => setActiveModId(mod.id)}
              className={`rounded-2xl border p-4 text-left transition ${
                isSelected
                  ? 'border-indigo-500 bg-indigo-50/70 shadow-sm dark:border-indigo-400 dark:bg-indigo-500/15'
                  : 'border-slate-200 bg-white hover:border-slate-300 dark:border-slate-800 dark:bg-slate-900'
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1 text-[11px] font-bold uppercase text-indigo-600 dark:text-indigo-400">
                  {mod.module_type === 'practical' ? (
                    <FlaskConical className="h-3.5 w-3.5" />
                  ) : (
                    <BookMarked className="h-3.5 w-3.5" />
                  )}
                  {mod.module_type}
                </span>
                <span className="text-xs font-bold text-slate-700 dark:text-slate-200">
                  {mod.progress_percentage}%
                </span>
              </div>
              <p className="mt-1.5 line-clamp-1 text-sm font-bold text-slate-900 dark:text-white">{mod.title}</p>
              <ProgressBar value={mod.progress_percentage} color={subject.color} className="mt-2.5" />
              <p className="mt-1.5 text-[11px] text-slate-500">
                {mod.completed_topics} of {mod.total_topics} completed · {mod.target_hours}h target
              </p>
            </button>
          )
        })}
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Active Module Topics / Experiments */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 lg:col-span-2">
          {activeModule ? (
            <>
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3 dark:border-slate-800">
                <div>
                  <h2 className="text-base font-bold text-slate-900 dark:text-white">{activeModule.title}</h2>
                  <p className="text-xs text-slate-500">
                    {activeModule.completed_topics}/{activeModule.total_topics} items completed
                  </p>
                </div>
              </div>

              <div className="space-y-2">
                {activeModule.topics.map((topic) => (
                  <div
                    key={topic.id}
                    className="flex flex-col gap-2 rounded-xl border border-slate-100 bg-slate-50/70 p-3 dark:border-slate-800 dark:bg-slate-800/40 sm:flex-row sm:items-center sm:justify-between"
                  >
                    <label className="flex flex-1 cursor-pointer items-start gap-3">
                      <input
                        type="checkbox"
                        checked={topic.is_completed}
                        onChange={() => handleToggleTopic(topic)}
                        className="mt-0.5 h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                      />
                      <div>
                        <p
                          className={`text-sm font-medium ${
                            topic.is_completed
                              ? 'text-slate-400 line-through'
                              : 'text-slate-900 dark:text-slate-100'
                          }`}
                        >
                          {topic.title}
                        </p>
                        <div className="mt-1 flex flex-wrap gap-2 text-[11px] text-slate-500">
                          <span className="capitalize">Difficulty: {topic.difficulty}</span>
                          <span>· Est: {topic.estimated_hours}h</span>
                        </div>
                      </div>
                    </label>

                    <div className="flex flex-wrap items-center gap-2">
                      <select
                        value={topic.status}
                        onChange={(e) => handleTopicStatusChange(topic.id, e.target.value)}
                        className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-xs dark:border-slate-700 dark:bg-slate-900"
                      >
                        <option value="not_started">Not Started</option>
                        <option value="in_progress">In Progress</option>
                        <option value="completed">Completed</option>
                      </select>

                      <select
                        value={topic.revision_status}
                        onChange={(e) => handleTopicRevisionChange(topic.id, e.target.value)}
                        className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-xs dark:border-slate-700 dark:bg-slate-900"
                      >
                        <option value="none">No Revision</option>
                        <option value="needs_revision">Needs Revision</option>
                        <option value="revised">Revised ✓</option>
                      </select>

                      <button
                        onClick={() => handleDeleteTopic(topic.id)}
                        className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600 dark:hover:bg-rose-500/15"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>

              <form onSubmit={handleAddTopic} className="mt-4 flex flex-wrap gap-2">
                <input
                  type="text"
                  value={newTopicTitle}
                  onChange={(e) => setNewTopicTitle(e.target.value)}
                  placeholder="Add new topic or practical experiment..."
                  className="flex-1 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2 text-xs outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-800"
                />
                <select
                  value={newTopicDiff}
                  onChange={(e) => setNewTopicDiff(e.target.value)}
                  className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs dark:border-slate-700 dark:bg-slate-800"
                >
                  <option value="easy">Easy</option>
                  <option value="medium">Medium</option>
                  <option value="hard">Hard</option>
                </select>
                <button
                  type="submit"
                  className="inline-flex items-center gap-1 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  <Plus className="h-3.5 w-3.5" />
                  Add
                </button>
              </form>
            </>
          ) : (
            <p className="text-sm text-slate-500">No modules found for this subject.</p>
          )}
        </div>

        {/* Personal Notes & Revision Panel */}
        <div className="space-y-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="text-base font-bold text-slate-900 dark:text-white">Notes &amp; Revision Status</h2>

          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">
              Subject Revision Status
            </label>
            <select
              value={revStatus}
              onChange={(e) => setRevStatus(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="not_started">Not Started</option>
              <option value="first_pass">First Pass Complete</option>
              <option value="revised">Revised Once</option>
              <option value="mastered">Exam Ready / Mastered</option>
            </select>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">
              Target SEE Exam Date
            </label>
            <input
              type="date"
              value={examDate}
              onChange={(e) => setExamDate(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
            />
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">
              Personal Subject Notes &amp; Formulas
            </label>
            <textarea
              rows={7}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Write key formulas, textbook chapters, GATE tips, or lab viva notes..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs leading-relaxed outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-800"
            />
          </div>

          <button
            onClick={handleSaveMeta}
            disabled={savingMeta}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 py-2.5 text-xs font-semibold text-white hover:bg-indigo-700"
          >
            <Save className="h-4 w-4" />
            {savingMeta ? 'Saving...' : 'Save Notes & Status'}
          </button>

          {savedNotice && (
            <p className="text-center text-xs font-semibold text-emerald-600 dark:text-emerald-400">{savedNotice}</p>
          )}
        </div>
      </div>
    </div>
  )
}
