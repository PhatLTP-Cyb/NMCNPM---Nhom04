import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { api, token, type Me, type Role } from './api'

interface Auth {
  me: Me | null
  loading: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => Promise<void>
}

const Context = createContext<Auth>(null!)
export const useAuth = () => useContext(Context)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [me, setMe] = useState<Me | null>(null)
  const [loading, setLoading] = useState(!!token.get())
  const load = () => api<Me>('/users/me').then(setMe)

  useEffect(() => {
    if (token.get()) load().catch(() => token.set(null)).finally(() => setLoading(false))
  }, [])

  const login = async (email: string, password: string) => {
    const res = await api<{ access_token: string }>('/auth/login', { email, password })
    token.set(res.access_token)
    await load()
  }
  const logout = async () => {
    await api('/auth/logout', undefined, 'POST').catch(() => {})
    token.set(null)
    setMe(null)
  }
  return <Context.Provider value={{ me, loading, login, logout }}>{children}</Context.Provider>
}

/** Chặn route ở giao diện chỉ để tiện dùng; quyền thật do máy chủ kiểm tra. */
export function Guard({ roles, children }: { roles: Role[]; children: ReactNode }) {
  const { me, loading } = useAuth()
  const location = useLocation()
  if (loading) return <p>Đang tải…</p>
  if (!me) return <Navigate to="/login" state={{ from: location.pathname }} replace />
  if (!roles.includes(me.role)) return <Navigate to="/forbidden" replace />
  return children
}
