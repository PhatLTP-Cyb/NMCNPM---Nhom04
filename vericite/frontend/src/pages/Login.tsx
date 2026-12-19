import { useState, type FormEvent } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'

// S03
export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const from = useLocation().state?.from ?? '/checks/new'
  const [error, setError] = useState('')

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    try {
      await login(String(form.get('email')), String(form.get('password')))
      navigate(from, { replace: true })
    } catch (err) {
      setError((err as Error).message)
    }
  }

  return (
    <form onSubmit={submit} className="mx-auto max-w-sm space-y-3">
      <h1 className="text-2xl font-semibold">Đăng nhập</h1>
      <label className="block">Email<input className="field" name="email" type="email" required /></label>
      <label className="block">Mật khẩu<input className="field" name="password" type="password" required /></label>
      {error && <p role="alert" className="text-conflicted">{error}</p>}
      <button className="btn w-full">Đăng nhập</button>
    </form>
  )
}
