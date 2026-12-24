import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, type HistoryPage, type HistoryRow } from '../api'
import { LABELS } from './Report'

const PAGE_SIZE = 20
const STATUS: Record<string, string> = {
  initialized: 'Đang tạo',
  queued: 'Đang chờ',
  extracting: 'Đang xử lý',
  verifying: 'Đang xử lý',
  completed: 'Hoàn tất',
  archived: 'Hoàn tất',
  failed: 'Lỗi xử lý',
}

function fileState(row: HistoryRow): string {
  if (row.files_purged) return 'Tệp đã tự xóa sau 30 ngày · còn báo cáo'
  if (!row.file_count) return 'Không có tệp nguồn'
  const days = row.files_expire_at
    ? Math.max(0, Math.ceil((new Date(row.files_expire_at).getTime() - Date.now()) / 86_400_000))
    : 30
  return `${row.file_count} tệp · tự xóa sau ${days} ngày`
}

// S09 – Lịch sử kiểm tra (U008): chỉ lượt của chính người dùng, mới nhất trước.
export default function History() {
  const [page, setPage] = useState(1)
  const [data, setData] = useState<HistoryPage | null>(null)
  const [error, setError] = useState('')
  const [confirmId, setConfirmId] = useState<string | null>(null)
  const [deleting, setDeleting] = useState(false)

  const load = useCallback(() => {
    api<HistoryPage>(`/checks?page=${page}&page_size=${PAGE_SIZE}`)
      .then((d) => {
        setData(d)
        setError('')
      })
      .catch((e) => setError((e as Error).message))
  }, [page])

  useEffect(load, [load])

  async function remove(id: string) {
    setDeleting(true)
    try {
      await api(`/checks/${id}`, undefined, 'DELETE')
      setConfirmId(null)
      if (data && data.items.length === 1 && page > 1) setPage(page - 1)
      else load()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setDeleting(false)
    }
  }

  const pages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Lịch sử kiểm tra</h1>
          <p className="mt-1 text-sm text-slate-600">
            {data ? `${data.total} lượt` : 'Đang tải…'} · Tệp tải lên tự xóa sau 30 ngày, báo cáo vẫn được giữ.
          </p>
        </div>
        <Link to="/checks/new" className="btn">Kiểm tra mới</Link>
      </div>

      {error && (
        <p role="alert" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-conflicted">{error}</p>
      )}

      {data && data.items.length === 0 && (
        <div className="card space-y-3 text-center text-sm text-slate-600">
          <p>Bạn chưa có lượt kiểm tra nào.</p>
          <Link to="/checks/new" className="btn">Tạo lượt kiểm tra đầu tiên</Link>
        </div>
      )}

      {data && data.items.length > 0 && (
        <ul className="space-y-2.5">
          {data.items.map((row) => {
            const done = row.status === 'completed' || row.status === 'archived'
            return (
              <li key={row.id} className="card min-w-0 space-y-3 p-4 sm:p-4">
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div className="min-w-0 space-y-1">
                    <div className="flex flex-wrap items-center gap-2 text-xs text-slate-500">
                      <span className="rounded bg-slate-100 px-2 py-0.5 font-mono font-semibold text-slate-700">{row.check_code}</span>
                      <span>{new Date(row.created_at).toLocaleString('vi-VN')}</span>
                      <span className={row.risk_mode === 'strict_academic' ? 'font-semibold text-conflicted' : ''}>
                        {row.risk_mode === 'strict_academic' ? 'Học thuật nghiêm ngặt' : 'Thông thường'}
                      </span>
                      <span className={row.status === 'failed' ? 'font-semibold text-conflicted' : ''}>{STATUS[row.status] ?? row.status}</span>
                    </div>
                    <Link
                      to={done ? `/checks/${row.id}` : `/checks/${row.id}/processing`}
                      className="block break-words text-base font-semibold text-slate-900 hover:underline"
                    >
                      {row.title}
                    </Link>
                    <p className="text-xs text-slate-500">{fileState(row)}</p>
                  </div>

                  {done && (
                    <div className="flex shrink-0 gap-1.5 text-xs font-semibold" aria-label="Số mục theo nhãn">
                      {(['verified', 'unverified', 'conflicted'] as const).map((key) => (
                        <span key={key} className={`rounded-full border px-2.5 py-1 ${LABELS[key].badge}`} title={LABELS[key].name}>
                          {LABELS[key].icon} {row.summary?.[key] ?? 0}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="flex flex-wrap items-center justify-end gap-2 border-t border-slate-100 pt-3">
                  {confirmId === row.id ? (
                    <>
                      <span className="mr-auto text-sm text-conflicted">Xóa vĩnh viễn báo cáo và tệp của lượt này?</span>
                      <button type="button" className="btn-secondary" onClick={() => setConfirmId(null)} disabled={deleting}>Hủy</button>
                      <button
                        type="button"
                        className="btn bg-conflicted hover:bg-red-800"
                        onClick={() => remove(row.id)}
                        disabled={deleting}
                      >
                        {deleting ? 'Đang xóa…' : 'Xóa vĩnh viễn'}
                      </button>
                    </>
                  ) : (
                    <>
                      <Link to={done ? `/checks/${row.id}` : `/checks/${row.id}/processing`} className="btn-secondary">
                        {done ? 'Mở báo cáo' : 'Xem tiến độ'}
                      </Link>
                      <button
                        type="button"
                        className="btn-secondary border-red-200 text-conflicted hover:bg-red-50"
                        onClick={() => setConfirmId(row.id)}
                      >
                        Xóa
                      </button>
                    </>
                  )}
                </div>
              </li>
            )
          })}
        </ul>
      )}

      {pages > 1 && (
        <nav className="flex items-center justify-center gap-3 text-sm" aria-label="Phân trang">
          <button type="button" className="btn-secondary" disabled={page <= 1} onClick={() => setPage(page - 1)}>Trước</button>
          <span className="text-slate-600">Trang {page}/{pages}</span>
          <button type="button" className="btn-secondary" disabled={page >= pages} onClick={() => setPage(page + 1)}>Sau</button>
        </nav>
      )}
    </div>
  )
}
