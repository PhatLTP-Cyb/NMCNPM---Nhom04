import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'

interface Status { status: string; stage: string | null; percent: number; error: string | null }

// S05: hỏi tiến độ mỗi 1,5 giây, tab ẩn thì 5 giây (GĐ-01)
export default function Processing() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [state, setState] = useState<Status | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let timer: number
    let alive = true
    async function poll() {
      try {
        const next = await api<Status>(`/checks/${id}/status`)
        if (!alive) return
        setState(next)
        setError('')
        if (next.status === 'completed') return navigate(`/checks/${id}`, { replace: true })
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

  return (
    <div className="space-y-3">
      <h1 className="text-2xl font-semibold">Đang xử lý</h1>
      <progress className="w-full" max={100} value={state?.percent ?? 0} />
      <p>{state?.stage ?? 'Đang chờ xử lý'} · {state?.percent ?? 0}%</p>
      {(state?.error || error) && <p role="alert" className="text-conflicted">{state?.error || error}</p>}
      {state?.status === 'failed' && <Link className="underline" to="/checks/new">Thử lại</Link>}
    </div>
  )
}
