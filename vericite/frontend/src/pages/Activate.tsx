import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api } from '../api'

// S19 – Kích hoạt tài khoản (U016): mở từ liên kết trong email, hoặc xin gửi lại liên kết.
export default function Activate() {
  const [params] = useSearchParams()
  const token = params.get('token')
  const [state, setState] = useState<'idle' | 'working' | 'ok' | 'error'>(token ? 'working' : 'idle')
  const [message, setMessage] = useState('')
  const [email, setEmail] = useState('')
  const [resent, setResent] = useState('')
  const called = useRef(false)

  useEffect(() => {
    // Liên kết chỉ dùng một lần: StrictMode chạy effect hai lần nên phải chặn lần gọi thứ hai
    if (!token || called.current) return
    called.current = true
    api<{ message: string }>('/auth/activate', { token })
      .then((res) => {
        setState('ok')
        setMessage(res.message)
      })
      .catch((err) => {
        setState('error')
        setMessage((err as Error).message)
      })
  }, [token])

  async function resend(e: FormEvent) {
    e.preventDefault()
    setResent('')
    try {
      const res = await api<{ message: string }>('/auth/resend-activation', { email: email.trim() })
      setResent(res.message)
    } catch (err) {
      setResent((err as Error).message)
    }
  }

  return (
    <div className="mx-auto max-w-md py-6 sm:py-10">
      <div className="card space-y-5">
        <h1 className="text-center text-2xl font-bold text-slate-900">Kích hoạt tài khoản</h1>

        {state === 'working' && <p className="text-center text-sm text-slate-600">Đang kích hoạt…</p>}
        {state === 'ok' && (
          <div className="space-y-4 text-center">
            <p role="status" className="rounded-lg border border-green-200 bg-green-50 px-3 py-2 text-sm text-verified">
              {message}
            </p>
            <Link to="/login" className="btn w-full">Đăng nhập</Link>
          </div>
        )}
        {state === 'error' && (
          <p role="alert" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-conflicted">
            {message}
          </p>
        )}

        {state !== 'ok' && state !== 'working' && (
          <form onSubmit={resend} className="space-y-3">
            <p className="text-sm text-slate-600">Nhập email đã đăng ký để nhận liên kết kích hoạt mới (hiệu lực 24 giờ).</p>
            <label htmlFor="resend-email" className="block text-sm font-medium text-slate-900">Email</label>
            <input
              id="resend-email"
              className="field"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
            {resent && <p role="status" className="text-sm text-slate-700">{resent}</p>}
            <button className="btn w-full" disabled={!email.trim()}>Gửi lại liên kết</button>
          </form>
        )}
      </div>
    </div>
  )
}
