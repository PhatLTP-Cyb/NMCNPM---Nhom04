import { useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'

// S03
export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const from = (useLocation().state as { from?: string } | null)?.from ?? '/checks/new'
  const [error, setError] = useState('')
  const [sending, setSending] = useState(false)
  const [showPassword, setShowPassword] = useState(false)

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setError('')
    setSending(true)
    const form = new FormData(e.currentTarget)
    try {
      await login(String(form.get('email')).trim(), String(form.get('password')))
      navigate(from, { replace: true })
    } catch (err) {
      setError((err as Error).message)
      setSending(false)
    }
  }

  return (
    <div className="mx-auto max-w-md py-6 sm:py-10">
      <div className="card space-y-5">
        <div className="space-y-1 text-center">
          <h1 className="text-2xl font-bold text-slate-900">Đăng nhập VeriCite</h1>
          <p className="text-sm text-slate-600">
            Kiểm chứng trích dẫn học thuật do AI tạo ra.
          </p>
        </div>

        <form onSubmit={submit} className="space-y-4">
          <div className="space-y-1">
            <label htmlFor="login-email" className="block text-sm font-medium text-slate-900">
              Email
            </label>
            <input
              id="login-email"
              className="field"
              name="email"
              type="email"
              autoComplete="email"
              placeholder="ban@truong.edu.vn"
              required
            />
          </div>

          <div className="space-y-1">
            <div className="flex items-center justify-between text-sm">
              <label htmlFor="login-password" className="font-medium text-slate-900">
                Mật khẩu
              </label>
            </div>
            <div className="relative">
              <input
                id="login-password"
                className="field pr-14"
                name="password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="current-password"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword((v) => !v)}
                className="absolute inset-y-0 right-2 flex cursor-pointer items-center text-xs font-medium text-slate-500 hover:text-slate-800"
              >
                {showPassword ? 'Ẩn' : 'Hiện'}
              </button>
            </div>
          </div>

          {error && (
            <p role="alert" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-conflicted">
              {error}
              {error.includes('chưa kích hoạt') && (
                <>
                  {' '}
                  <Link to="/activate" className="font-semibold underline">Gửi lại liên kết kích hoạt</Link>
                </>
              )}
            </p>
          )}

          <button className="btn w-full" disabled={sending}>
            {sending ? 'Đang đăng nhập…' : 'Đăng nhập'}
          </button>
        </form>

        <div className="border-t border-slate-100 pt-4 text-center text-sm text-slate-600">
          Chưa có tài khoản?{' '}
          <Link to="/register" className="font-medium text-slate-900 underline hover:text-sky-700">
            Đăng ký ngay
          </Link>
        </div>
        <p className="text-center text-xs text-slate-500">
          Sai mật khẩu 5 lần liên tiếp sẽ tạm khóa tài khoản 15 phút.
        </p>
      </div>
    </div>
  )
}