import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'

const MIN_PASSWORD = 8

// S02 – Đăng ký tài khoản (U001). Kiểm tra ở đây chỉ để báo sớm; máy chủ kiểm tra lại theo QĐ9.
export default function Register() {
  const [form, setForm] = useState({ full_name: '', email: '', password: '', confirm: '' })
  const [agree, setAgree] = useState(false)
  const [errors, setErrors] = useState<Partial<Record<keyof typeof form | 'agree', string>>>({})
  const [serverError, setServerError] = useState('')
  const [done, setDone] = useState('')
  const [sending, setSending] = useState(false)

  const set = (key: keyof typeof form) => (e: { target: { value: string } }) =>
    setForm((f) => ({ ...f, [key]: e.target.value }))

  function validate() {
    const next: typeof errors = {}
    if (!form.full_name.trim()) next.full_name = 'Vui lòng nhập họ và tên'
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.email.trim())) next.email = 'Email không hợp lệ'
    if (form.password.length < MIN_PASSWORD) next.password = `Mật khẩu phải có ít nhất ${MIN_PASSWORD} ký tự`
    if (form.confirm !== form.password) next.confirm = 'Mật khẩu xác nhận không trùng khớp'
    if (!agree) next.agree = 'Vui lòng đồng ý với điều khoản sử dụng'
    setErrors(next)
    return Object.keys(next).length === 0
  }

  async function submit(e: FormEvent) {
    e.preventDefault()
    setServerError('')
    if (!validate()) return
    setSending(true)
    try {
      const res = await api<{ message: string }>('/auth/register', {
        full_name: form.full_name.trim(),
        email: form.email.trim(),
        password: form.password,
      })
      setDone(res.message)
    } catch (err) {
      const message = (err as Error).message
      if (message.startsWith('Mật khẩu')) setErrors({ password: message })
      else setServerError(message)
    } finally {
      setSending(false)
    }
  }

  if (done) {
    return (
      <div className="mx-auto max-w-md py-6 sm:py-10">
        <div className="card space-y-4 text-center">
          <h1 className="text-2xl font-bold text-slate-900">Kiểm tra hộp thư</h1>
          <p role="status" className="text-sm text-slate-700">{done}</p>
          <p className="text-xs text-slate-500">
            Không nhận được thư? <Link to="/activate" className="underline hover:text-slate-900">Gửi lại liên kết kích hoạt</Link>
          </p>
          <Link to="/login" className="btn w-full">Đến trang đăng nhập</Link>
        </div>
      </div>
    )
  }

  const field = (key: keyof typeof form, label: string, type: string, autoComplete: string, hint?: string) => (
    <div className="space-y-1">
      <label htmlFor={`reg-${key}`} className="block text-sm font-medium text-slate-900">{label}</label>
      <input
        id={`reg-${key}`}
        className={`field ${errors[key] ? 'border-conflicted focus:border-conflicted' : ''}`}
        type={type}
        autoComplete={autoComplete}
        value={form[key]}
        onChange={set(key)}
        aria-invalid={!!errors[key]}
        aria-describedby={errors[key] ? `reg-${key}-error` : undefined}
      />
      {errors[key] ? (
        <p id={`reg-${key}-error`} className="text-xs font-medium text-conflicted">{errors[key]}</p>
      ) : (
        hint && <p className="text-xs text-slate-500">{hint}</p>
      )}
    </div>
  )

  return (
    <div className="mx-auto max-w-md py-6 sm:py-10">
      <div className="card space-y-5">
        <div className="space-y-1 text-center">
          <h1 className="text-2xl font-bold text-slate-900">Tạo tài khoản VeriCite</h1>
          <p className="text-sm text-slate-600">Tài khoản mới là tài khoản Sinh viên, dùng được sau khi kích hoạt qua email.</p>
        </div>

        <form onSubmit={submit} noValidate className="space-y-4">
          {field('full_name', 'Họ và tên', 'text', 'name')}
          {field('email', 'Email', 'email', 'email')}
          {field('password', 'Mật khẩu', 'password', 'new-password', `Ít nhất ${MIN_PASSWORD} ký tự, tránh mật khẩu phổ biến như 12345678`)}
          {field('confirm', 'Xác nhận mật khẩu', 'password', 'new-password')}

          <div className="space-y-1">
            <label className="flex cursor-pointer items-start gap-2.5 text-sm text-slate-700">
              <input type="checkbox" className="mt-0.5 h-4 w-4 shrink-0" checked={agree} onChange={(e) => setAgree(e.target.checked)} />
              <span>Tôi đồng ý với điều khoản sử dụng dịch vụ VeriCite.</span>
            </label>
            {errors.agree && <p className="text-xs font-medium text-conflicted">{errors.agree}</p>}
          </div>

          {serverError && (
            <p role="alert" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-conflicted">
              {serverError}
            </p>
          )}

          <button className="btn w-full" disabled={sending}>
            {sending ? 'Đang tạo tài khoản…' : 'Tạo tài khoản'}
          </button>
        </form>

        <div className="border-t border-slate-100 pt-4 text-center text-sm text-slate-600">
          Đã có tài khoản?{' '}
          <Link to="/login" className="font-medium text-slate-900 underline hover:text-sky-700">Đăng nhập</Link>
        </div>
      </div>
    </div>
  )
}
