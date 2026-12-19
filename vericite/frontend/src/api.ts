export type Role = 'student' | 'lecturer' | 'moderator' | 'admin'
export type Label = 'verified' | 'unverified' | 'conflicted'

export interface Me {
  email: string
  full_name: string
  role: Role
  quota: { daily_limit: number; remaining: number; max_words: number; max_citations: number }
}

export interface Item {
  id: string; order: number; raw_text: string; char_start: number; char_end: number
  label: Label; reason_code: string; reason_title: string; reason_text: string; source_url: string | null
}

export interface Report {
  check_code: string; title: string; status: string; risk_mode: string
  summary: Record<Label | 'total', number>; items: Item[]
}

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message)
  }
}

// ponytail: chỉ giữ access token trong sessionStorage, chưa tự refresh. Người làm U002 thêm /auth/refresh.
export const token = {
  get: () => sessionStorage.getItem('token'),
  set: (value: string | null) =>
    value ? sessionStorage.setItem('token', value) : sessionStorage.removeItem('token'),
}

export async function api<T>(path: string, body?: unknown, method = body ? 'POST' : 'GET'): Promise<T> {
  const headers: Record<string, string> = {}
  if (body) headers['Content-Type'] = 'application/json'
  if (token.get()) headers.Authorization = `Bearer ${token.get()}`
  const res = await fetch(`/api/v1${path}`, { method, headers, body: body ? JSON.stringify(body) : undefined })
  if (!res.ok) {
    const detail = (await res.json().catch(() => null))?.detail
    throw new ApiError(res.status, typeof detail === 'string' ? detail : `Lỗi ${res.status}`)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}
