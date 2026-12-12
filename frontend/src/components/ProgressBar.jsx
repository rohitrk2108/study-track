export function ProgressBar({ value = 0, color = '#6366f1', height = 'h-2', className = '' }) {
  const clamped = Math.max(0, Math.min(100, Number(value) || 0))
  return (
    <div className={`w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800 ${height} ${className}`}>
      <div
        className="h-full rounded-full transition-all duration-500 ease-out"
        style={{ width: `${clamped}%`, backgroundColor: color }}
      />
    </div>
  )
}
