export type Role = 'student' | 'lecturer' | 'moderator' | 'admin'
export type Label = 'verified' | 'unverified' | 'conflicted'
export type RiskMode = 'normal' | 'strict_academic'

export interface Quota {
  daily_limit: number
  remaining: number
  max_words: number
  max_citations: number
}

export interface Me {
  id?: string
  email: string
  full_name: string
  role: Role
  quota: Quota
}

export interface DiffToken {
  op: 'equal' | 'replace' | 'delete' | 'insert'
  text?: string
  submitted?: string
  source?: string
}

export interface VerificationDetail {
  source_filename?: string
  page_number?: number
  paragraph_index?: number
  matched_excerpt?: string
  threshold_applied?: number
  diff_tokens?: DiffToken[]
}

export interface Item {
  id: string
  order: number
  severity_rank?: number
  item_type?: 'citation' | 'quote' | 'claim'
  verification_layer?: number
  similarity_score?: number | null
  verification_detail?: VerificationDetail | null
  raw_text: string
  char_start: number
  char_end: number
  label: Label
  reason_code: string
  reason_title: string
  reason_text: string
  source_url: string | null
}

export interface Report {
  id?: string
  check_code: string
  title: string
  status: string
  risk_mode: RiskMode | string
  summary: Record<Label | 'total', number>
  text?: string | null
  llm_model_version?: string | null
  prompt_version?: string | null
  verified_at?: string | null
  source_files?: string[]
  unreadable_source_files?: string[]
  submission_file?: string | null
  files_purged?: boolean
  items: Item[]
}

export interface HistoryRow {
  id: string
  check_code: string
  title: string
  created_at: string
  risk_mode: RiskMode
  status: string
  summary: Partial<Record<Label | 'total', number>>
  file_count: number
  files_expire_at: string | null
  files_purged: boolean
}

export interface HistoryPage {
  total: number
  page: number
  page_size: number
  items: HistoryRow[]
}

export interface GuestQuota {
  daily_limit: number
  remaining: number
  max_citations?: number
}

export interface GuestCheckItem {
  order?: number
  raw_text: string
  label: Label
  reason_code?: string
  reason_title?: string
  reason_text?: string
  source_url?: string | null
}

export interface GuestCheckResult {
  remaining?: number
  summary?: Partial<Record<Label | 'total', number>>
  items: GuestCheckItem[]
}

export const ROLE_LABELS: Record<Role, string> = {
  student: 'Sinh viên',
  lecturer: 'Giảng viên',
  moderator: 'Kiểm duyệt viên',
  admin: 'Quản trị viên',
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
  const isForm = body instanceof FormData // trình duyệt tự đặt multipart boundary
  if (body && !isForm) headers['Content-Type'] = 'application/json'
  if (token.get()) headers.Authorization = `Bearer ${token.get()}`
  const payload = isForm ? body : body ? JSON.stringify(body) : undefined
  const res = await fetch(`/api/v1${path}`, { method, headers, body: payload })
  if (!res.ok) {
    const detail = (await res.json().catch(() => null))?.detail
    throw new ApiError(res.status, typeof detail === 'string' ? detail : `Lỗi ${res.status}`)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}