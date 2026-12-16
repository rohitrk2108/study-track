import { useCallback, useEffect, useState } from 'react'
import {
  Activity,
  BookOpen,
  CalendarClock,
  Clock,
  Code2,
  Database,
  Download,
  Edit3,
  ExternalLink,
  Eye,
  KeyRound,
  RefreshCw,
  Search,
  ShieldAlert,
  ShieldCheck,
  Terminal,
  Trash2,
  Users,
  X,
} from 'lucide-react'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'

const TABLE_NAMES = ['users', 'subjects', 'modules', 'topics', 'study_logs', 'planner_tasks', 'deadlines']

const getBackendBaseUrl = () => {
  if (typeof window !== 'undefined' && window.location.port === '5173') {
    return 'http://127.0.0.1:8001'
  }
  return ''
}

function formatBytes(bytes) {
  if (bytes == null) return 'N/A'
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

function formatCellValue(value) {
  if (value === null || value === undefined || value === '') return '—'
  if (typeof value === 'boolean') return value ? 'true' : 'false'
  const text = String(value)
  return text.length > 72 ? `${text.slice(0, 72)}…` : text
}

export default function OwnerConsolePage() {
  const { user, claimOwner } = useAuth()
  const [setupKey, setSetupKey] = useState('')
  const [claimBusy, setClaimBusy] = useState(false)
  const [claimError, setClaimError] = useState('')

  const [tab, setTab] = useState('users')
  const [overview, setOverview] = useState(null)
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  // User inspector & editor
  const [inspectedData, setInspectedData] = useState(null)
  const [inspectTab, setInspectTab] = useState('subjects')
  const [editingUser, setEditingUser] = useState(null)
  const [userForm, setUserForm] = useState({})

  // Table explorer
  const [activeTable, setActiveTable] = useState('users')
  const [tableData, setTableData] = useState({ columns: [], editable_fields: [], total: 0, rows: [] })
  const [tableSearch, setTableSearch] = useState('')
  const [tableUserFilter, setTableUserFilter] = useState('')
  const [tableLoading, setTableLoading] = useState(false)
  const [editingRow, setEditingRow] = useState(null)
  const [rowForm, setRowForm] = useState({})
  const [exportingJson, setExportingJson] = useState(false)

  const loadOwnerCore = useCallback(async () => {
    if (!user?.is_owner) {
      setLoading(false)
      return
    }
    setLoading(true)
    setError('')
    try {
      const [overviewRes, usersRes] = await Promise.all([api.get('/owner/overview'), api.get('/owner/users')])
      setOverview(overviewRes.data)
      setUsers(usersRes.data.users || [])
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load owner console data.')
    } finally {
      setLoading(false)
    }
  }, [user?.is_owner])

  const loadTable = useCallback(
    async (tableName = activeTable, search = tableSearch, userId = tableUserFilter) => {
      if (!user?.is_owner) return
      setTableLoading(true)
      try {
        const params = { limit: 150 }
        if (search.trim()) params.search = search.trim()
        if (userId) params.user_id = Number(userId)
        const res = await api.get(`/owner/tables/${tableName}`, { params })
        setTableData(res.data)
      } catch (err) {
        setError(err?.response?.data?.detail || `Failed to load table '${tableName}'.`)
      } finally {
        setTableLoading(false)
      }
    },
    [user?.is_owner, activeTable, tableSearch, tableUserFilter]
  )

  useEffect(() => {
    loadOwnerCore()
  }, [loadOwnerCore])

  useEffect(() => {
    if (user?.is_owner && tab === 'explorer') {
      loadTable(activeTable, tableSearch, tableUserFilter)
    }
  }, [user?.is_owner, tab, activeTable, tableUserFilter, loadTable])

  const handleClaimOwner = async (e) => {
    e.preventDefault()
    setClaimError('')
    setClaimBusy(true)
    try {
      await claimOwner(setupKey)
      setSetupKey('')
      setNotice('Owner access unlocked.')
    } catch (err) {
      setClaimError(err?.response?.data?.detail || 'Failed to verify owner setup key.')
    } finally {
      setClaimBusy(false)
    }
  }

  const handleInspectUser = async (targetUserId) => {
    setError('')
    try {
      const res = await api.get(`/owner/users/${targetUserId}/data`)
      setInspectedData(res.data)
      setInspectTab('subjects')
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load user workspace data.')
    }
  }

  const openUserEdit = (u) => {
    setEditingUser(u)
    setUserForm({
      name: u.name,
      college: u.college,
      branch: u.branch,
      semester: u.semester,
      daily_target_hours: u.daily_target_hours,
      role: u.role,
      new_password: '',
    })
  }

  const handleSaveUser = async (e) => {
    e.preventDefault()
    if (!editingUser) return
    setError('')
    try {
      const payload = {
        name: userForm.name,
        college: userForm.college,
        branch: userForm.branch,
        semester: Number(userForm.semester),
        daily_target_hours: Number(userForm.daily_target_hours),
        role: userForm.role,
      }
      if (userForm.new_password.trim()) {
        payload.new_password = userForm.new_password.trim()
      }
      await api.patch(`/owner/users/${editingUser.id}`, payload)
      setEditingUser(null)
      setNotice(`Updated user ${editingUser.email}.`)
      await loadOwnerCore()
      if (tab === 'explorer') await loadTable()
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to update user.')
    }
  }

  const handleDeleteUser = async (target) => {
    if (!window.confirm(`Delete user "${target.email}" and ALL their subjects, logs, and tasks?`)) return
    setError('')
    try {
      await api.delete(`/owner/users/${target.id}`)
      setNotice(`Deleted user ${target.email}.`)
      if (inspectedData?.user?.id === target.id) setInspectedData(null)
      await loadOwnerCore()
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to delete user.')
    }
  }

  const openRowEdit = (row) => {
    setEditingRow(row)
    const initial = {}
    for (const field of tableData.editable_fields || []) {
      initial[field] = row[field] ?? ''
    }
    setRowForm(initial)
  }

  const handleSaveRow = async (e) => {
    e.preventDefault()
    if (!editingRow) return
    setError('')
    try {
      await api.patch(`/owner/tables/${activeTable}/${editingRow.id}`, rowForm)
      setEditingRow(null)
      setNotice(`Updated ${activeTable} #${editingRow.id}.`)
      await Promise.all([loadTable(), loadOwnerCore()])
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to update row.')
    }
  }

  const handleDeleteRow = async (rowId) => {
    if (!window.confirm(`Delete row #${rowId} from ${activeTable}?`)) return
    setError('')
    try {
      await api.delete(`/owner/tables/${activeTable}/${rowId}`)
      setNotice(`Deleted ${activeTable} #${rowId}.`)
      await Promise.all([loadTable(), loadOwnerCore()])
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to delete row.')
    }
  }

  const handleExportJson = async () => {
    setExportingJson(true)
    setError('')
    try {
      const res = await api.get('/owner/export-json', { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/json' }))
      const a = document.createElement('a')
      a.href = url
      a.download = `studytrack_owner_backup_${new Date().toISOString().slice(0, 10)}.json`
      document.body.appendChild(a)
      a.click()
      a.remove()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to export database backup.')
    } finally {
      setExportingJson(false)
    }
  }

  if (!user?.is_owner) {
    return (
      <div className="mx-auto max-w-xl py-8">
        <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-4 flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-amber-500/15 text-amber-600 dark:text-amber-300">
              <ShieldAlert className="h-6 w-6" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-900 dark:text-white">Owner Access Required</h1>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Signed in as <span className="font-medium">{user?.email}</span> ({user?.role || 'student'})
              </p>
            </div>
          </div>

          <p className="mb-5 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            Enter your server <code className="rounded bg-slate-100 px-1.5 py-0.5 text-xs dark:bg-slate-800">OWNER_SETUP_KEY</code>{' '}
            to unlock the Owner &amp; Developer Console, or configure{' '}
            <code className="rounded bg-slate-100 px-1.5 py-0.5 text-xs dark:bg-slate-800">OWNER_EMAILS</code> in your
            backend environment.
          </p>

          {claimError && (
            <div className="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs font-medium text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
              {claimError}
            </div>
          )}

          <form onSubmit={handleClaimOwner} className="space-y-4">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-700 dark:text-slate-300">
                Owner Setup Key
              </label>
              <div className="relative">
                <KeyRound className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
                <input
                  type="password"
                  required
                  value={setupKey}
                  onChange={(e) => setSetupKey(e.target.value)}
                  placeholder="Enter OWNER_SETUP_KEY from backend .env"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2.5 pl-10 pr-3.5 text-sm outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
            </div>
            <button
              type="submit"
              disabled={claimBusy}
              className="w-full rounded-xl bg-indigo-600 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60"
            >
              {claimBusy ? 'Verifying...' : 'Unlock Owner Access'}
            </button>
          </form>
        </div>
      </div>
    )
  }

  const counts = overview?.counts || {}
  const system = overview?.system || {}
  const backendBase = getBackendBaseUrl()

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="inline-flex items-center gap-2 rounded-full bg-amber-500/15 px-3 py-1 text-xs font-semibold text-amber-700 dark:text-amber-300">
            <ShieldCheck className="h-3.5 w-3.5" />
            Owner &amp; Developer Access
          </div>
          <h1 className="mt-2 text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            Owner Console &amp; Data Explorer
          </h1>
          <p className="mt-0.5 text-sm text-slate-500 dark:text-slate-400">
            Inspect every account, manage all database tables, export full backups, and access API developer tools.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => {
              loadOwnerCore()
              if (tab === 'explorer') loadTable()
            }}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Refresh
          </button>
          <button
            onClick={handleExportJson}
            disabled={exportingJson}
            className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-emerald-700 disabled:opacity-60"
          >
            <Download className="h-3.5 w-3.5" />
            {exportingJson ? 'Exporting...' : 'Export Full JSON'}
          </button>
          <a
            href={`${backendBase}/docs`}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-indigo-700"
          >
            <Code2 className="h-3.5 w-3.5" />
            API Docs
            <ExternalLink className="h-3 w-3" />
          </a>
        </div>
      </div>

      {error && (
        <div className="flex items-center justify-between rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs font-medium text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
          <span>{error}</span>
          <button onClick={() => setError('')} className="ml-3 hover:opacity-75">
            <X className="h-4 w-4" />
          </button>
        </div>
      )}

      {notice && (
        <div className="flex items-center justify-between rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs font-medium text-emerald-700 dark:border-emerald-500/30 dark:bg-emerald-500/10 dark:text-emerald-300">
          <span>{notice}</span>
          <button onClick={() => setNotice('')} className="ml-3 hover:opacity-75">
            <X className="h-4 w-4" />
          </button>
        </div>
      )}

      {/* Platform KPIs */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        {[
          {
            label: 'Total Users',
            value: counts.users ?? 0,
            sub: `${counts.owners ?? 0} owner account(s)`,
            icon: Users,
            tone: 'text-indigo-600 bg-indigo-500/10 dark:text-indigo-300',
          },
          {
            label: 'Subjects / Modules',
            value: `${counts.subjects ?? 0} / ${counts.modules ?? 0}`,
            sub: 'Across all users',
            icon: BookOpen,
            tone: 'text-violet-600 bg-violet-500/10 dark:text-violet-300',
          },
          {
            label: 'Syllabus Topics',
            value: `${counts.completed_topics ?? 0} / ${counts.topics ?? 0}`,
            sub: 'Completed / total',
            icon: Database,
            tone: 'text-emerald-600 bg-emerald-500/10 dark:text-emerald-300',
          },
          {
            label: 'Logged Study Hours',
            value: `${counts.total_study_hours ?? 0} h`,
            sub: `${counts.study_logs ?? 0} study logs`,
            icon: Clock,
            tone: 'text-amber-600 bg-amber-500/10 dark:text-amber-300',
          },
          {
            label: 'Planner & Deadlines',
            value: `${counts.planner_tasks ?? 0} / ${counts.deadlines ?? 0}`,
            sub: 'Tasks / exams & assignments',
            icon: CalendarClock,
            tone: 'text-rose-600 bg-rose-500/10 dark:text-rose-300',
          },
        ].map(({ label, value, sub, icon: Icon, tone }) => (
          <div
            key={label}
            className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400">{label}</span>
              <span className={`rounded-lg p-1.5 ${tone}`}>
                <Icon className="h-4 w-4" />
              </span>
            </div>
            <p className="mt-2 text-xl font-bold text-slate-900 dark:text-white">{loading ? '…' : value}</p>
            <p className="mt-0.5 text-[11px] text-slate-500 dark:text-slate-400">{sub}</p>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-3 dark:border-slate-800">
        {[
          { id: 'users', label: 'Users & Workspaces', icon: Users },
          { id: 'explorer', label: 'All Data Explorer', icon: Database },
          { id: 'developer', label: 'Developer & System Info', icon: Terminal },
        ].map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold transition ${
              tab === id
                ? 'bg-indigo-600 text-white shadow-sm'
                : 'bg-white text-slate-600 hover:bg-slate-100 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800'
            }`}
          >
            <Icon className="h-3.5 w-3.5" />
            {label}
          </button>
        ))}
      </div>

      {/* Users & Workspaces Tab */}
      {tab === 'users' && (
        <div className="space-y-4">
          <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs dark:divide-slate-800">
              <thead className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:bg-slate-800/60 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">ID &amp; User</th>
                  <th className="px-4 py-3">Role</th>
                  <th className="px-4 py-3">Academic</th>
                  <th className="px-4 py-3">Subjects / Topics</th>
                  <th className="px-4 py-3">Logs / Hours</th>
                  <th className="px-4 py-3">Planner / Deadlines</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {users.map((u) => (
                  <tr key={u.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40">
                    <td className="px-4 py-3">
                      <div className="font-semibold text-slate-900 dark:text-white">
                        #{u.id} · {u.name}
                      </div>
                      <div className="text-[11px] text-slate-500 dark:text-slate-400">{u.email}</div>
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className={`inline-flex rounded-full px-2 py-0.5 text-[10px] font-bold uppercase ${
                          u.is_owner
                            ? 'bg-amber-500/15 text-amber-700 dark:text-amber-300'
                            : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
                        }`}
                      >
                        {u.role}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      <div>Sem {u.semester} · {u.daily_target_hours}h/day</div>
                      <div className="text-[11px] text-slate-400">{u.college}</div>
                    </td>
                    <td className="px-4 py-3 text-slate-700 dark:text-slate-200">
                      {u.subject_count} subjects · {u.completed_topics}/{u.topic_count} topics
                    </td>
                    <td className="px-4 py-3 text-slate-700 dark:text-slate-200">
                      {u.study_log_count} logs · {u.total_study_hours} hrs
                    </td>
                    <td className="px-4 py-3 text-slate-700 dark:text-slate-200">
                      {u.planner_task_count} tasks · {u.deadline_count} deadlines
                    </td>
                    <td className="px-4 py-3 text-right">
                      <div className="inline-flex items-center gap-1.5">
                        <button
                          onClick={() => handleInspectUser(u.id)}
                          className="inline-flex items-center gap-1 rounded-lg bg-indigo-50 px-2.5 py-1.5 text-[11px] font-semibold text-indigo-700 hover:bg-indigo-100 dark:bg-indigo-500/15 dark:text-indigo-300"
                        >
                          <Eye className="h-3.5 w-3.5" />
                          Inspect Data
                        </button>
                        <button
                          onClick={() => openUserEdit(u)}
                          className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
                          title="Edit user / role / password"
                        >
                          <Edit3 className="h-3.5 w-3.5" />
                        </button>
                        {u.id !== user.id && (
                          <button
                            onClick={() => handleDeleteUser(u)}
                            className="rounded-lg border border-rose-200 p-1.5 text-rose-600 hover:bg-rose-50 dark:border-rose-500/30 dark:text-rose-400 dark:hover:bg-rose-500/10"
                            title="Delete user"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
                {!loading && users.length === 0 && (
                  <tr>
                    <td colSpan={7} className="px-4 py-8 text-center text-slate-500">
                      No users found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Database Explorer Tab */}
      {tab === 'explorer' && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
            <div className="flex flex-wrap gap-1.5">
              {TABLE_NAMES.map((tbl) => (
                <button
                  key={tbl}
                  onClick={() => setActiveTable(tbl)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                    activeTable === tbl
                      ? 'bg-indigo-600 text-white'
                      : 'bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700'
                  }`}
                >
                  {tbl}
                </button>
              ))}
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <select
                value={tableUserFilter}
                onChange={(e) => setTableUserFilter(e.target.value)}
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs outline-none dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="">All Users</option>
                {users.map((u) => (
                  <option key={u.id} value={u.id}>
                    #{u.id} {u.name} ({u.email})
                  </option>
                ))}
              </select>

              <form
                onSubmit={(e) => {
                  e.preventDefault()
                  loadTable(activeTable, tableSearch, tableUserFilter)
                }}
                className="flex items-center gap-1.5"
              >
                <div className="relative">
                  <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-400" />
                  <input
                    type="text"
                    value={tableSearch}
                    onChange={(e) => setTableSearch(e.target.value)}
                    placeholder={`Search ${activeTable}...`}
                    className="rounded-xl border border-slate-200 bg-slate-50 py-1.5 pl-8 pr-3 text-xs outline-none focus:border-indigo-500 dark:border-slate-700 dark:bg-slate-800"
                  />
                </div>
                <button
                  type="submit"
                  className="rounded-xl bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white dark:bg-indigo-600"
                >
                  Filter
                </button>
              </form>
            </div>
          </div>

          <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between border-b border-slate-200 px-4 py-2.5 text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
              <span>
                Table: <strong className="text-slate-900 dark:text-white">{activeTable}</strong> · {tableData.total}{' '}
                row(s)
              </span>
              {tableLoading && <span>Loading...</span>}
            </div>
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs dark:divide-slate-800">
              <thead className="bg-slate-50 text-[11px] font-semibold uppercase text-slate-500 dark:bg-slate-800/60 dark:text-slate-400">
                <tr>
                  {(tableData.columns || []).map((col) => (
                    <th key={col} className="whitespace-nowrap px-3.5 py-2.5">
                      {col}
                    </th>
                  ))}
                  <th className="px-3.5 py-2.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {(tableData.rows || []).map((row) => (
                  <tr key={row.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                    {(tableData.columns || []).map((col) => (
                      <td key={col} className="max-w-xs whitespace-nowrap px-3.5 py-2.5 text-slate-700 dark:text-slate-200">
                        {formatCellValue(row[col])}
                      </td>
                    ))}
                    <td className="whitespace-nowrap px-3.5 py-2.5 text-right">
                      <div className="inline-flex items-center gap-1">
                        <button
                          onClick={() => openRowEdit(row)}
                          className="rounded-lg border border-slate-200 p-1 text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
                          title="Edit row"
                        >
                          <Edit3 className="h-3.5 w-3.5" />
                        </button>
                        {!(activeTable === 'users' && row.id === user.id) && (
                          <button
                            onClick={() => handleDeleteRow(row.id)}
                            className="rounded-lg border border-rose-200 p-1 text-rose-600 hover:bg-rose-50 dark:border-rose-500/30 dark:text-rose-400 dark:hover:bg-rose-500/10"
                            title="Delete row"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
                {!tableLoading && (tableData.rows || []).length === 0 && (
                  <tr>
                    <td colSpan={(tableData.columns?.length || 1) + 1} className="px-4 py-8 text-center text-slate-500">
                      No rows match the current filter.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Developer & System Info Tab */}
      {tab === 'developer' && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
              <Database className="h-4 w-4 text-indigo-500" />
              Environment &amp; Database Diagnostics
            </h2>
            <dl className="mt-4 space-y-2.5 text-xs">
              {[
                ['Active Owner', system.owner_email],
                ['Database Dialect', system.database_dialect],
                ['Database Target', system.database_target],
                ['SQLite Size', formatBytes(system.sqlite_size_bytes)],
                ['Configured OWNER_EMAILS', String(system.owner_emails_configured ?? 0)],
                ['OWNER_SETUP_KEY Set', system.owner_setup_key_configured ? 'Yes' : 'No'],
                ['Project Workspace', system.workspace_path],
              ].map(([k, v]) => (
                <div
                  key={k}
                  className="flex flex-col justify-between gap-1 rounded-xl bg-slate-50 px-3 py-2 sm:flex-row sm:items-center dark:bg-slate-800/60"
                >
                  <dt className="font-medium text-slate-500 dark:text-slate-400">{k}</dt>
                  <dd className="break-all font-mono text-[11px] font-semibold text-slate-800 dark:text-slate-200">
                    {v || '—'}
                  </dd>
                </div>
              ))}
            </dl>

            <div className="mt-5 flex flex-wrap gap-2">
              {[
                ['Swagger UI (/docs)', `${backendBase}/docs`],
                ['ReDoc (/redoc)', `${backendBase}/redoc`],
                ['OpenAPI JSON', `${backendBase}/openapi.json`],
                ['Health Check', `${backendBase}/api/health`],
              ].map(([label, href]) => (
                <a
                  key={label}
                  href={href}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
                >
                  {label}
                  <ExternalLink className="h-3 w-3" />
                </a>
              ))}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <h2 className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-white">
              <Activity className="h-4 w-4 text-emerald-500" />
              Recent Study Activity (All Users)
            </h2>
            <div className="mt-4 max-h-80 space-y-2.5 overflow-y-auto">
              {(overview?.recent_logs || []).length === 0 ? (
                <p className="py-6 text-center text-xs text-slate-500">No study logs recorded across accounts yet.</p>
              ) : (
                overview.recent_logs.map((log) => (
                  <div
                    key={log.id}
                    className="rounded-xl border border-slate-100 bg-slate-50/70 p-3 text-xs dark:border-slate-800 dark:bg-slate-800/50"
                  >
                    <div className="flex items-center justify-between font-semibold text-slate-900 dark:text-white">
                      <span>
                        {log.user_name} ({log.user_email})
                      </span>
                      <span className="text-indigo-600 dark:text-indigo-400">
                        {log.duration_minutes} min · {log.study_date}
                      </span>
                    </div>
                    <p className="mt-1 text-[11px] text-slate-600 dark:text-slate-300">
                      {log.subject_code} {log.subject_name} · Status: {log.status}
                    </p>
                    {log.notes && <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">{log.notes}</p>}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* Inspect User Modal */}
      {inspectedData && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-sm">
          <div className="flex max-h-[85vh] w-full max-w-4xl flex-col rounded-3xl border border-slate-200 bg-white shadow-2xl dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between border-b border-slate-200 px-6 py-4 dark:border-slate-800">
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  Workspace Data: {inspectedData.user?.name} ({inspectedData.user?.email})
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  {inspectedData.subjects?.length || 0} subjects · {inspectedData.study_logs?.length || 0} logs ·{' '}
                  {inspectedData.planner_tasks?.length || 0} tasks · {inspectedData.deadlines?.length || 0} deadlines
                </p>
              </div>
              <button
                onClick={() => setInspectedData(null)}
                className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="flex gap-2 border-b border-slate-200 px-6 py-2.5 dark:border-slate-800">
              {[
                ['subjects', `Subjects (${inspectedData.subjects?.length || 0})`],
                ['study_logs', `Study Logs (${inspectedData.study_logs?.length || 0})`],
                ['planner_tasks', `Planner (${inspectedData.planner_tasks?.length || 0})`],
                ['deadlines', `Deadlines (${inspectedData.deadlines?.length || 0})`],
              ].map(([id, label]) => (
                <button
                  key={id}
                  onClick={() => setInspectTab(id)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                    inspectTab === id
                      ? 'bg-indigo-600 text-white'
                      : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>

            <div className="flex-1 space-y-3 overflow-y-auto p-6 text-xs">
              {inspectTab === 'subjects' &&
                (inspectedData.subjects?.length ? (
                  inspectedData.subjects.map((sub) => (
                    <div
                      key={sub.id}
                      className="rounded-2xl border border-slate-200 p-4 dark:border-slate-800 dark:bg-slate-950/40"
                    >
                      <div className="flex items-center justify-between font-semibold text-slate-900 dark:text-white">
                        <span>
                          {sub.code} — {sub.name}
                        </span>
                        <span className="text-slate-500">
                          {sub.subject_type} · {sub.credits} cr · {sub.modules?.length || 0} modules
                        </span>
                      </div>
                      <div className="mt-2 space-y-2">
                        {(sub.modules || []).map((mod) => (
                          <div key={mod.id} className="rounded-xl bg-slate-50 p-2.5 dark:bg-slate-800/60">
                            <div className="font-medium text-slate-800 dark:text-slate-200">
                              {mod.title} ({mod.topics?.length || 0} topics)
                            </div>
                            <ul className="mt-1 list-disc space-y-0.5 pl-4 text-[11px] text-slate-600 dark:text-slate-400">
                              {(mod.topics || []).map((t) => (
                                <li key={t.id}>
                                  [{t.is_completed ? 'DONE' : t.status}] {t.title}
                                </li>
                              ))}
                            </ul>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-center text-slate-500">No subjects uploaded for this user.</p>
                ))}

              {inspectTab === 'study_logs' && (
                <pre className="overflow-x-auto rounded-2xl bg-slate-950 p-4 text-[11px] text-slate-100">
                  {JSON.stringify(inspectedData.study_logs || [], null, 2)}
                </pre>
              )}
              {inspectTab === 'planner_tasks' && (
                <pre className="overflow-x-auto rounded-2xl bg-slate-950 p-4 text-[11px] text-slate-100">
                  {JSON.stringify(inspectedData.planner_tasks || [], null, 2)}
                </pre>
              )}
              {inspectTab === 'deadlines' && (
                <pre className="overflow-x-auto rounded-2xl bg-slate-950 p-4 text-[11px] text-slate-100">
                  {JSON.stringify(inspectedData.deadlines || [], null, 2)}
                </pre>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Edit User Modal */}
      {editingUser && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-sm">
          <form
            onSubmit={handleSaveUser}
            className="w-full max-w-md space-y-3 rounded-3xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900 dark:text-white">
                Manage User #{editingUser.id}
              </h3>
              <button type="button" onClick={() => setEditingUser(null)} className="text-slate-400 hover:text-slate-600">
                <X className="h-5 w-5" />
              </button>
            </div>
            <p className="text-xs text-slate-500">{editingUser.email}</p>

            {[
              ['name', 'Name', 'text'],
              ['college', 'College', 'text'],
              ['branch', 'Branch', 'text'],
            ].map(([field, label, type]) => (
              <div key={field}>
                <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">{label}</label>
                <input
                  type={type}
                  value={userForm[field] ?? ''}
                  onChange={(e) => setUserForm({ ...userForm, [field]: e.target.value })}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs outline-none dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
            ))}

            <div className="grid grid-cols-3 gap-2">
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">Role</label>
                <select
                  value={userForm.role}
                  onChange={(e) => setUserForm({ ...userForm, role: e.target.value })}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs outline-none dark:border-slate-700 dark:bg-slate-800"
                >
                  <option value="student">student</option>
                  <option value="owner">owner</option>
                </select>
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">Semester</label>
                <input
                  type="number"
                  min={1}
                  max={8}
                  value={userForm.semester}
                  onChange={(e) => setUserForm({ ...userForm, semester: e.target.value })}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs outline-none dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">Target hrs</label>
                <input
                  type="number"
                  step="0.5"
                  min={0.5}
                  max={16}
                  value={userForm.daily_target_hours}
                  onChange={(e) => setUserForm({ ...userForm, daily_target_hours: e.target.value })}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 text-xs outline-none dark:border-slate-700 dark:bg-slate-800"
                />
              </div>
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">
                Reset Password (optional)
              </label>
              <input
                type="password"
                minLength={6}
                placeholder="Leave blank to keep existing password"
                value={userForm.new_password || ''}
                onChange={(e) => setUserForm({ ...userForm, new_password: e.target.value })}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs outline-none dark:border-slate-700 dark:bg-slate-800"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setEditingUser(null)}
                className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-600 dark:border-slate-700 dark:text-slate-300"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Save Changes
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Edit Table Row Modal */}
      {editingRow && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-sm">
          <form
            onSubmit={handleSaveRow}
            className="max-h-[85vh] w-full max-w-lg space-y-3 overflow-y-auto rounded-3xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900 dark:text-white">
                Edit {activeTable} #{editingRow.id}
              </h3>
              <button type="button" onClick={() => setEditingRow(null)} className="text-slate-400 hover:text-slate-600">
                <X className="h-5 w-5" />
              </button>
            </div>

            {Object.keys(rowForm).map((field) => {
              const val = rowForm[field]
              const isBool = typeof editingRow[field] === 'boolean'
              return (
                <div key={field}>
                  <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-300">{field}</label>
                  {isBool ? (
                    <select
                      value={String(val)}
                      onChange={(e) => setRowForm({ ...rowForm, [field]: e.target.value === 'true' })}
                      className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs outline-none dark:border-slate-700 dark:bg-slate-800"
                    >
                      <option value="true">true</option>
                      <option value="false">false</option>
                    </select>
                  ) : (
                    <input
                      type="text"
                      value={val ?? ''}
                      onChange={(e) => setRowForm({ ...rowForm, [field]: e.target.value })}
                      className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs outline-none dark:border-slate-700 dark:bg-slate-800"
                    />
                  )}
                </div>
              )
            })}

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setEditingRow(null)}
                className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-600 dark:border-slate-700 dark:text-slate-300"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                Save Row
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
