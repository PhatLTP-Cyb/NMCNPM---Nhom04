import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'

interface Status {
  status: string
  stage: string | null
  percent: number
  error: string | null
}

const STAGES = [
  { key: 'queued', label: 'Tiếp nhận & tiền xử lý', minPercent: 0 },
  { key: 'extracting', label: 'Bóc tách trích dẫn (LLM)', minPercent: 20 },
  { key: 'verifying', label: 'Đối chiếu nguồn tất định (Lớp 1 / 2 / 3)', minPercent: 50 },
  { key: 'building', label: 'Tổng hợp báo cáo', minPercent: 85 },
]

// S05: hỏi tiến độ mỗi 1,5 giây, tab ẩn thì 5 giây (GĐ-01)
export default function Processing() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [state, setState] = useState<Status | null>(null)
  const [error, setError] = useState('')
  const [elapsed, setElapsed] = useState(0)

  useEffect(() => {
    const start = Date.now()
    const interval = window.setInterval(() => {
      setElapsed(Math.floor((Date.now() - start) / 1000))
    }, 1000)
    return () => clearInterval(interval)
  }, [id])

  useEffect(() => {
    let timer: number
    let alive = true
    async function poll() {
      try {
        const next = await api<Status>(`/checks/${id}/status`)
        if (!alive) return
        setState(next)
        setError('')
        if (next.status === 'completed' || next.status === 'archived') {
          navigate(`/checks/${id}`, { replace: true })
          return
        }
        if (next.status === 'failed') return
      } catch (err) {
        if (!alive) return
        setError((err as Error).message)
      }
      timer = window.setTimeout(poll, document.hidden ? 5000 : 1500)
    }
    poll()
    return () => {
      alive = false
      clearTimeout(timer)
    }
  }, [id, navigate])

  const percent = Math.max(0, Math.min(100, state?.percent ?? 0))
  const isFailed = state?.status === 'failed'

  return (
    <div className="mx-auto max-w-2xl py-4 sm:py-8">
      <div className="card space-y-5">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <h1 className="text-xl font-bold text-slate-900 sm:text-2xl">
              {isFailed ? 'Lượt kiểm tra gặp lỗi' : 'Đang xử lý kiểm chứng'}
            </h1>
            <p className="mt-1 text-sm text-slate-600">
              {state?.stage ?? 'Đang chờ xử lý…'}
            </p>
          </div>
          <span className="rounded-full bg-slate-100 px-3 py-1 font-mono text-xs font-medium text-slate-700">
            {elapsed}s · {percent}%
          </span>
        </div>

        {/* Progress bar */}
        <div
          className="h-3 w-full overflow-hidden rounded-full bg-slate-200"
          role="progressbar"
          aria-valuenow={percent}
          aria-valuemin={0}
          aria-valuemax={100}
        >
          <div
            className={`h-full transition-all duration-500 ${
              isFailed ? 'bg-conflicted' : 'bg-slate-900'
            }`}
            style={{ width: `${percent}%` }}
          />
        </div>

        {/* 4-stage stepper */}
        <ol className="space-y-2.5">
          {STAGES.map((step, idx) => {
            const nextMin = STAGES[idx + 1]?.minPercent ?? 100
            const done = !isFailed && (percent >= nextMin || state?.status === 'completed')
            const active = !isFailed && !done && percent >= step.minPercent
            return (
              <li
                key={step.key}
                className={`flex items-center gap-3 rounded-lg border px-3 py-2.5 text-sm ${
                  done
                    ? 'border-green-200 bg-green-50/60 text-verified'
                    : active
                      ? 'border-slate-900 bg-slate-50 font-medium text-slate-900'
                      : 'border-slate-200 text-slate-400'
                }`}
              >
                <span
                  className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-bold ${
                    done
                      ? 'bg-verified text-white'
                      : active
                        ? 'bg-slate-900 text-white'
                        : 'bg-slate-200 text-slate-500'
                  }`}
                >
                  {done ? '✓' : idx + 1}
                </span>
                <span className="min-w-0 flex-1 break-words">{step.label}</span>
                {active && (
                  <span className="shrink-0 text-xs text-slate-500">Đang chạy…</span>
                )}
              </li>
            )
          })}
        </ol>

        {(state?.error || error) && (
          <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-conflicted">
            {state?.error || error}
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3 text-xs text-slate-500">
          <span>Hệ thống tự cập nhật mỗi 1,5 giây (5 giây khi ẩn tab).</span>
          <div className="flex flex-wrap gap-2">
            {isFailed ? (
              <Link className="btn" to="/checks/new">
                Thử lại
              </Link>
            ) : (
              <Link className="btn-secondary" to="/checks/new">
                Tạo lượt khác
              </Link>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}