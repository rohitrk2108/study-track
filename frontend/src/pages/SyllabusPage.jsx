import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  BookOpen,
  Check,
  ChevronDown,
  ChevronRight,
  Edit3,
  ExternalLink,
  FileUp,
  Loader2,
  Plus,
  Sparkles,
  Trash2,
} from 'lucide-react'
import api from '../api/client'
import { ProgressBar } from '../components/ProgressBar'

export default function SyllabusPage() {
  const [subjects, setSubjects] = useState([])
  const [expanded, setExpanded] = useState({})
  const [subjectDetails, setSubjectDetails] = useState({})
  const [loading, setLoading] = useState(true)

  // PDF upload & preview
  const [uploading, setUploading] = useState(false)
  const [parsedPreview, setParsedPreview] = useState(null)
  const [importing, setImporting] = useState(false)
  const [banner, setBanner] = useState('')

  // Add Subject modal
  const [showAddSubj, setShowAddSubj] = useState(false)
  const [newSubj, setNewSubj] = useState({
    code: '',
    name: '',
    subject_type: 'theory',
    credits: 4,
    semester: 3,
    color: '#6366f1',
  })

  // Inline topic add / edit
  const [newTopicText, setNewTopicText] = useState({})
  const [editingTopic, setEditingTopic] = useState(null)

  const fetchSubjects = async () => {
    try {
      const res = await api.get('/subjects')
      setSubjects(res.data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchSubjects()
  }, [])

  const toggleExpand = async (subjId) => {
    const next = !expanded[subjId]
    setExpanded((prev) => ({ ...prev, [subjId]: next }))
    if (next && !subjectDetails[subjId]) {
      const res = await api.get(`/subjects/${subjId}`)
      setSubjectDetails((prev) => ({ ...prev, [subjId]: res.data }))
    }
  }

  const refreshSubject = async (subjId) => {
    const [listRes, detRes] = await Promise.all([api.get('/subjects'), api.get(`/subjects/${subjId}`)])
    setSubjects(listRes.data)
    setSubjectDetails((prev) => ({ ...prev, [subjId]: detRes.data }))
  }

  const handlePdfUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    setBanner('')
    try {
      const formData = new FormData()
      formData.append('file', file)
      const res = await api.post('/syllabus/upload-pdf', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setParsedPreview(res.data)
    } catch (err) {
      setBanner(err?.response?.data?.detail || 'Failed to parse PDF file.')
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  const handleConfirmImport = async () => {
    if (!parsedPreview?.subjects?.length) return
    setImporting(true)
    try {
      const res = await api.post('/syllabus/import', { subjects: parsedPreview.subjects })
      setBanner(`Imported ${res.data.imported_count} subject(s) from ${parsedPreview.filename}!`)
      setParsedPreview(null)
      await fetchSubjects()
    } finally {
      setImporting(false)
    }
  }

  const handleLoadSample = async () => {
    setBanner('')
    const res = await api.post('/syllabus/load-sample')
    setBanner(res.data.message)
    await fetchSubjects()
  }

  const handleCreateSubject = async (e) => {
    e.preventDefault()
    await api.post('/subjects', {
      ...newSubj,
      credits: Number(newSubj.credits),
      semester: Number(newSubj.semester),
    })
    setNewSubj({ code: '', name: '', subject_type: 'theory', credits: 4, semester: 3, color: '#6366f1' })
    setShowAddSubj(false)
    await fetchSubjects()
  }

  const handleDeleteSubject = async (subjId) => {
    if (!window.confirm('Delete this subject and all its modules/topics?')) return
    await api.delete(`/subjects/${subjId}`)
    await fetchSubjects()
  }

  const handleToggleTopic = async (subjId, topic) => {
    await api.put(`/topics/${topic.id}`, { is_completed: !topic.is_completed })
    await refreshSubject(subjId)
  }

  const handleAddTopic = async (subjId, moduleId) => {
    const title = (newTopicText[moduleId] || '').trim()
    if (!title) return
    await api.post('/topics', { module_id: moduleId, title, difficulty: 'medium' })
    setNewTopicText((prev) => ({ ...prev, [moduleId]: '' }))
    await refreshSubject(subjId)
  }

  const handleSaveTopicEdit = async (subjId) => {
    if (!editingTopic || !editingTopic.title.trim()) return
    await api.put(`/topics/${editingTopic.id}`, {
      title: editingTopic.title,
      difficulty: editingTopic.difficulty,
      status: editingTopic.status,
    })
    setEditingTopic(null)
    await refreshSubject(subjId)
  }

  const handleDeleteTopic = async (subjId, topicId) => {
    await api.delete(`/topics/${topicId}`)
    await refreshSubject(subjId)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            Syllabus Manager &amp; PDF Extractor
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Upload your university syllabus PDF to auto-extract subjects, modules, topics &amp; practical experiments.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={handleLoadSample}
            className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-semibold text-indigo-700 transition hover:bg-indigo-100 dark:border-indigo-500/30 dark:bg-indigo-500/15 dark:text-indigo-300"
          >
            <Sparkles className="h-3.5 w-3.5" />
            Load VTU Sem 3 Sample
          </button>
          <button
            onClick={() => setShowAddSubj(true)}
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-indigo-700"
          >
            <Plus className="h-3.5 w-3.5" />
            Add Subject
          </button>
        </div>
      </div>

      {banner && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs font-semibold text-emerald-800 dark:border-emerald-500/30 dark:bg-emerald-500/15 dark:text-emerald-300">
          {banner}
        </div>
      )}

      {/* PDF Upload Dropzone */}
      <label className="flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-indigo-300 bg-indigo-50/40 p-7 text-center transition hover:border-indigo-500 hover:bg-indigo-50/80 dark:border-indigo-500/30 dark:bg-indigo-950/20 dark:hover:border-indigo-400">
        <input type="file" accept="application/pdf" onChange={handlePdfUpload} className="hidden" />
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-100 text-indigo-600 dark:bg-indigo-500/20 dark:text-indigo-300">
          {uploading ? <Loader2 className="h-6 w-6 animate-spin" /> : <FileUp className="h-6 w-6" />}
        </div>
        <p className="mt-3 text-sm font-bold text-slate-900 dark:text-white">
          {uploading ? 'Extracting subjects, modules & topics from PDF...' : 'Click to upload Syllabus PDF'}
        </p>
        <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
          Automatically detects Course Codes, Modules 1–5, Topics, Tutorials, and Practical Experiments.
        </p>
      </label>

      {/* Parsed PDF Preview */}
      {parsedPreview && (
        <div className="rounded-2xl border border-indigo-200 bg-white p-5 shadow-md dark:border-indigo-500/30 dark:bg-slate-900">
          <div className="flex flex-col gap-3 border-b border-slate-200 pb-4 dark:border-slate-800 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                Extracted Preview: {parsedPreview.filename}
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Found {parsedPreview.subjects.length} subject(s) across {parsedPreview.raw_chars.toLocaleString()} extracted characters.
              </p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setParsedPreview(null)}
                className="rounded-xl border border-slate-200 px-3.5 py-2 text-xs font-semibold text-slate-600 dark:border-slate-700 dark:text-slate-300"
              >
                Cancel
              </button>
              <button
                onClick={handleConfirmImport}
                disabled={importing}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-700"
              >
                <Check className="h-4 w-4" />
                {importing ? 'Saving...' : 'Import Into StudyTrack'}
              </button>
            </div>
          </div>

          <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {parsedPreview.subjects.map((s, idx) => (
              <div key={idx} className="rounded-xl border border-slate-200 p-3.5 dark:border-slate-800">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-indigo-600 dark:text-indigo-400">{s.code}</span>
                  <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-semibold uppercase dark:bg-slate-800">
                    {s.subject_type}
                  </span>
                </div>
                <p className="mt-1 text-sm font-semibold text-slate-900 dark:text-white">{s.name}</p>
                <p className="mt-1.5 text-xs text-slate-500">
                  {s.modules.length} module(s) ·{' '}
                  {s.modules.reduce((acc, m) => acc + (m.topics?.length || 0), 0)} topic(s)
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Subject List */}
      {loading ? (
        <div className="space-y-3">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-20 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
          ))}
        </div>
      ) : subjects.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center dark:border-slate-800 dark:bg-slate-900">
          <BookOpen className="mx-auto h-10 w-10 text-slate-400" />
          <h3 className="mt-3 text-base font-bold text-slate-900 dark:text-white">No subjects yet</h3>
          <p className="mt-1 text-xs text-slate-500">
            Upload a syllabus PDF above, add a subject manually, or load the VTU Semester 3 sample syllabus.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {subjects.map((subj) => {
            const isOpen = !!expanded[subj.id]
            const detail = subjectDetails[subj.id]
            return (
              <div
                key={subj.id}
                className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900"
              >
                <div className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
                  <button
                    onClick={() => toggleExpand(subj.id)}
                    className="flex flex-1 items-center gap-3 text-left"
                  >
                    {isOpen ? (
                      <ChevronDown className="h-5 w-5 shrink-0 text-slate-400" />
                    ) : (
                      <ChevronRight className="h-5 w-5 shrink-0 text-slate-400" />
                    )}
                    <span
                      className="h-3.5 w-3.5 shrink-0 rounded-full"
                      style={{ backgroundColor: subj.color }}
                    />
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs font-bold text-indigo-600 dark:text-indigo-400">{subj.code}</span>
                        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-[10px] font-semibold uppercase text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                          {subj.subject_type} · {subj.credits} Cr
                        </span>
                      </div>
                      <h3 className="truncate text-sm font-bold text-slate-900 dark:text-white">{subj.name}</h3>
                    </div>
                  </button>

                  <div className="flex items-center gap-4">
                    <div className="w-36">
                      <div className="mb-1 flex justify-between text-[11px] font-semibold text-slate-500">
                        <span>
                          {subj.completed_topics}/{subj.total_topics}
                        </span>
                        <span>{subj.progress_percentage}%</span>
                      </div>
                      <ProgressBar value={subj.progress_percentage} color={subj.color} />
                    </div>
                    <Link
                      to={`/subjects/${subj.id}`}
                      className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
                    >
                      Open
                      <ExternalLink className="h-3 w-3" />
                    </Link>
                    <button
                      onClick={() => handleDeleteSubject(subj.id)}
                      className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600 dark:hover:bg-rose-500/15"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>

                {isOpen && detail && (
                  <div className="border-t border-slate-100 bg-slate-50/70 p-4 dark:border-slate-800 dark:bg-slate-950/40">
                    <div className="space-y-4">
                      {detail.modules.map((mod) => (
                        <div
                          key={mod.id}
                          className="rounded-xl border border-slate-200 bg-white p-3.5 dark:border-slate-800 dark:bg-slate-900"
                        >
                          <div className="mb-2.5 flex items-center justify-between gap-2">
                            <div>
                              <h4 className="text-xs font-bold text-slate-900 dark:text-white">{mod.title}</h4>
                              <p className="text-[11px] text-slate-500">
                                {mod.completed_topics}/{mod.total_topics} completed ({mod.progress_percentage}%) · Target {mod.target_hours}h
                              </p>
                            </div>
                            <span className="rounded-md bg-indigo-50 px-2 py-0.5 text-[10px] font-semibold uppercase text-indigo-700 dark:bg-indigo-500/15 dark:text-indigo-300">
                              {mod.module_type}
                            </span>
                          </div>

                          <div className="space-y-1.5">
                            {mod.topics.map((topic) => (
                              <div
                                key={topic.id}
                                className="flex items-center justify-between gap-2 rounded-lg px-2 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800/60"
                              >
                                {editingTopic?.id === topic.id ? (
                                  <div className="flex flex-1 flex-wrap items-center gap-2">
                                    <input
                                      value={editingTopic.title}
                                      onChange={(e) => setEditingTopic({ ...editingTopic, title: e.target.value })}
                                      className="flex-1 rounded-lg border border-indigo-400 bg-white px-2.5 py-1 text-xs dark:bg-slate-800"
                                    />
                                    <select
                                      value={editingTopic.difficulty}
                                      onChange={(e) => setEditingTopic({ ...editingTopic, difficulty: e.target.value })}
                                      className="rounded-lg border border-slate-200 px-2 py-1 text-xs dark:border-slate-700 dark:bg-slate-800"
                                    >
                                      <option value="easy">Easy</option>
                                      <option value="medium">Medium</option>
                                      <option value="hard">Hard</option>
                                    </select>
                                    <button
                                      onClick={() => handleSaveTopicEdit(subj.id)}
                                      className="rounded-lg bg-indigo-600 px-2.5 py-1 text-xs font-semibold text-white"
                                    >
                                      Save
                                    </button>
                                  </div>
                                ) : (
                                  <>
                                    <label className="flex flex-1 cursor-pointer items-center gap-2.5">
                                      <input
                                        type="checkbox"
                                        checked={topic.is_completed}
                                        onChange={() => handleToggleTopic(subj.id, topic)}
                                        className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                                      />
                                      <span
                                        className={`text-xs ${
                                          topic.is_completed
                                            ? 'text-slate-400 line-through'
                                            : 'text-slate-800 dark:text-slate-200'
                                        }`}
                                      >
                                        {topic.title}
                                      </span>
                                    </label>
                                    <div className="flex items-center gap-1.5">
                                      <span
                                        className={`rounded-full px-2 py-0.5 text-[10px] font-semibold capitalize ${
                                          topic.difficulty === 'hard'
                                            ? 'bg-rose-100 text-rose-700 dark:bg-rose-500/20 dark:text-rose-300'
                                            : topic.difficulty === 'easy'
                                            ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-300'
                                            : 'bg-amber-100 text-amber-700 dark:bg-amber-500/20 dark:text-amber-300'
                                        }`}
                                      >
                                        {topic.difficulty}
                                      </span>
                                      <button
                                        onClick={() => setEditingTopic({ ...topic })}
                                        className="rounded p-1 text-slate-400 hover:text-indigo-600"
                                      >
                                        <Edit3 className="h-3.5 w-3.5" />
                                      </button>
                                      <button
                                        onClick={() => handleDeleteTopic(subj.id, topic.id)}
                                        className="rounded p-1 text-slate-400 hover:text-rose-600"
                                      >
                                        <Trash2 className="h-3.5 w-3.5" />
                                      </button>
                                    </div>
                                  </>
                                )}
                              </div>
                            ))}
                          </div>

                          <div className="mt-2.5 flex gap-2">
                            <input
                              type="text"
                              value={newTopicText[mod.id] || ''}
                              onChange={(e) => setNewTopicText((p) => ({ ...p, [mod.id]: e.target.value }))}
                              onKeyDown={(e) => e.key === 'Enter' && handleAddTopic(subj.id, mod.id)}
                              placeholder="Add a topic or experiment..."
                              className="flex-1 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-800"
                            />
                            <button
                              onClick={() => handleAddTopic(subj.id, mod.id)}
                              className="rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-700 dark:bg-indigo-600"
                            >
                              Add
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}

      {/* Add Subject Modal */}
      {showAddSubj && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm">
          <form
            onSubmit={handleCreateSubject}
            className="w-full max-w-md space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900"
          >
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">Add New Subject</h2>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="mb-1 block text-xs font-semibold">Course Code</label>
                <input
                  required
                  value={newSubj.code}
                  onChange={(e) => setNewSubj({ ...newSubj, code: e.target.value })}
                  placeholder="1BCS302"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold">Type</label>
                <select
                  value={newSubj.subject_type}
                  onChange={(e) => setNewSubj({ ...newSubj, subject_type: e.target.value })}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                >
                  <option value="theory">Theory</option>
                  <option value="ipcc">IPCC (Theory + Lab)</option>
                  <option value="practical">Practical / Lab</option>
                  <option value="project">Project</option>
                </select>
              </div>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold">Subject Name</label>
              <input
                required
                value={newSubj.name}
                onChange={(e) => setNewSubj({ ...newSubj, name: e.target.value })}
                placeholder="Object Oriented Programming with Java"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="mb-1 block text-xs font-semibold">Credits</label>
                <input
                  type="number"
                  min={1}
                  max={6}
                  value={newSubj.credits}
                  onChange={(e) => setNewSubj({ ...newSubj, credits: e.target.value })}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold">Semester</label>
                <input
                  type="number"
                  min={1}
                  max={8}
                  value={newSubj.semester}
                  onChange={(e) => setNewSubj({ ...newSubj, semester: e.target.value })}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold">Color</label>
                <input
                  type="color"
                  value={newSubj.color}
                  onChange={(e) => setNewSubj({ ...newSubj, color: e.target.value })}
                  className="h-9 w-full cursor-pointer rounded-xl border border-slate-200 bg-slate-50 p-1 dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowAddSubj(false)}
                className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold dark:border-slate-700"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Create Subject
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
