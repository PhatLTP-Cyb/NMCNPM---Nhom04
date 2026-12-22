import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, Navigate, useParams } from 'react-router-dom'
import { api, type DiffToken, type Item, type Label, type Report as ReportData } from '../api'
import { useAuth } from '../auth'

export const LABELS: Record<
  Label,
  { name: string; icon: string; text: string; border: string; left: string; bg: string; badge: string; mark: string; priority: number }
> = {
  conflicted: {
    name: 'Mâu thuẫn với nguồn',
    icon: '!',
    text: 'text-conflicted',
    border: 'border-conflicted',
    left: 'border-l-conflicted',
    bg: 'bg-red-50/70',
    badge: 'bg-red-100 text-conflicted border-red-200',
    mark: 'bg-red-100 text-red-950 border-b-2 border-conflicted hover:bg-red-200/80',
    priority: 0,
  },
  unverified: {
    name: 'Chưa xác minh được',
    icon: '?',
    text: 'text-unverified',
    border: 'border-unverified',
    left: 'border-l-unverified',
    bg: 'bg-amber-50/70',
    badge: 'bg-amber-100 text-unverified border-amber-200',
    mark: 'bg-amber-100 text-amber-950 border-b-2 border-unverified hover:bg-amber-200/80',
    priority: 1,
  },
  verified: {
    name: 'Đã xác minh',
    icon: '✓',
    text: 'text-verified',
    border: 'border-verified',
    left: 'border-l-verified',
    bg: 'bg-green-50/70',
    badge: 'bg-green-100 text-verified border-green-200',
    mark: 'bg-green-100 text-green-950 border-b-2 border-verified hover:bg-green-200/80',
    priority: 2,
  },
}

const LABEL_ORDER: Label[] = ['conflicted', 'unverified', 'verified']

type FilterValue = 'all' | Label

interface TextSegment {
  key: string
  text: string
  item?: Item
}

function formatDateTime(value?: string | null): string | null {
  if (!value) return null
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return value
  return d.toLocaleString('vi-VN', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  })
}

const ITEM_TYPES: Record<string, string> = { citation: 'Trích dẫn', quote: 'Câu trích', claim: 'Nhận định' }

function parseLayer(item: Item): string | null {
  if (item.verification_layer) return `Lớp ${item.verification_layer}`
  const m = /^L([123])-/i.exec(item.reason_code)
  return m ? `Lớp ${m[1]}` : null
}

/** Xếp theo mức cảnh báo (PA03 S06): Mâu thuẫn, Chưa xác minh, Đã xác minh; cùng nhãn thì theo severity_rank rồi vị trí. */
function sortBySeverity(items: Item[]): Item[] {
  return [...items].sort(
    (a, b) =>
      LABELS[a.label].priority - LABELS[b.label].priority ||
      (a.severity_rank ?? 5) - (b.severity_rank ?? 5) ||
      a.order - b.order,
  )
}

/** Câu trích Lớp 2: tô sáng từ bị sửa so với tài liệu nguồn (QĐ6). */
function DiffView({ tokens }: { tokens: DiffToken[] }) {
  return (
    <p className="leading-relaxed break-words">
      {tokens.map((t, i) => {
        if (t.op === 'equal') return <span key={i}>{t.text} </span>
        return (
          <span key={i}>
            {t.submitted && (
              <del className="rounded bg-red-100 px-0.5 text-red-900" title="Câu trích đã viết">
                {t.submitted}
              </del>
            )}
            {t.submitted && t.source && ' '}
            {t.source && (
              <ins className="rounded bg-green-100 px-0.5 text-green-900 no-underline" title="Tài liệu nguồn">
                {t.source}
              </ins>
            )}{' '}
          </span>
        )
      })}
    </p>
  )
}

function buildHighlightedSegments(text: string, items: Item[]): TextSegment[] {
  const sorted = [...items]
    .filter(
      (i) =>
        Number.isInteger(i.char_start) &&
        Number.isInteger(i.char_end) &&
        i.char_start >= 0 &&
        i.char_end > i.char_start &&
        i.char_start < text.length,
    )
    .sort((a, b) => a.char_start - b.char_start || a.char_end - b.char_end)

  const segments: TextSegment[] = []
  let cursor = 0

  for (const item of sorted) {
    const start = Math.max(item.char_start, cursor)
    const end = Math.min(item.char_end, text.length)
    if (start >= end) continue

    if (start > cursor) {
      segments.push({ key: `txt-${cursor}-${start}`, text: text.slice(cursor, start) })
    }
    segments.push({
      key: `item-${item.id}-${start}-${end}`,
      text: text.slice(start, end),
      item,
    })
    cursor = end
  }

  if (cursor < text.length) {
    segments.push({ key: `txt-${cursor}-${text.length}`, text: text.slice(cursor) })
  }
  return segments
}

function percent(count: number, total: number): number {
  if (total <= 0) return 0
  return Math.round((count / total) * 100)
}

function ItemCard({
  item,
  checkId,
  selected,
  canFeedback,
  onSelect,
  cardRef,
}: {
  item: Item
  checkId?: string
  selected: boolean
  canFeedback: boolean
  onSelect: (id: string) => void
  cardRef: (el: HTMLLIElement | null) => void
}) {
  const style = LABELS[item.label]
  const layer = parseLayer(item)
  const detail = item.verification_detail
  const tokens = detail?.diff_tokens ?? []
  const hasDiff = tokens.some((t) => t.op !== 'equal')

  return (
    <li
      ref={cardRef}
      id={`item-card-${item.id}`}
      onClick={() => onSelect(item.id)}
      className={`min-w-0 cursor-pointer rounded-xl border border-l-4 bg-white p-3.5 shadow-sm transition sm:p-4 ${style.left} ${
        selected ? 'border-slate-200 ring-2 ring-slate-900/40' : 'border-slate-200 hover:shadow-md'
      }`}
    >
      <div className="flex flex-wrap items-center gap-1.5 text-xs">
        <span className="font-mono font-semibold text-slate-500">#{item.order}</span>
        <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 font-semibold ${style.badge}`}>
          <span aria-hidden="true">{style.icon}</span>
          {style.name}
        </span>
        {item.item_type && (
          <span className="rounded bg-slate-100 px-2 py-0.5 font-medium text-slate-700">
            {ITEM_TYPES[item.item_type] ?? item.item_type}
          </span>
        )}
        {layer && (
          <span className="rounded bg-slate-100 px-2 py-0.5 font-medium text-slate-700">
            {layer}
          </span>
        )}
        <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-slate-600 break-all">
          {item.reason_code}
        </span>
        <span className="ml-auto font-mono text-[11px] text-slate-400">
          [{item.char_start}–{item.char_end}]
        </span>
      </div>

      <p className="mt-2.5 text-sm font-medium text-slate-900 break-words whitespace-pre-wrap">
        {item.raw_text}
      </p>

      <div className="mt-2 rounded-lg bg-slate-50 p-2.5 text-xs text-slate-700 sm:text-sm">
        <p className="font-semibold text-slate-800">{item.reason_title}</p>
        <p className="mt-0.5 text-slate-600 break-words">{item.reason_text}</p>
      </div>

      {item.verification_layer === 2 && detail && (
        <div className="mt-2 space-y-1.5 rounded-lg border border-slate-200 p-2.5 text-xs text-slate-700 sm:text-sm">
          <p className="font-semibold text-slate-800">
            {item.similarity_score != null && `${Math.round(item.similarity_score)}%`}
            {detail.page_number != null && ` · trang ${detail.page_number}`}
            {detail.paragraph_index != null && `, đoạn ${detail.paragraph_index}`}
            {detail.threshold_applied != null && (
              <span className="font-normal text-slate-500"> (ngưỡng {detail.threshold_applied}%)</span>
            )}
          </p>
          {hasDiff ? (
            <>
              <p className="text-slate-500">
                So với tài liệu nguồn: <del className="bg-red-100 px-0.5">đã viết</del>{' '}
                <ins className="bg-green-100 px-0.5 no-underline">bản gốc</ins>
              </p>
              <DiffView tokens={tokens} />
            </>
          ) : (
            detail.matched_excerpt && (
              <p className="break-words text-slate-600">Trích đoạn gốc: “{detail.matched_excerpt}”</p>
            )
          )}
        </div>
      )}

      <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2 text-xs sm:text-sm">
        {item.source_url && (
          <a
            className="font-medium text-sky-700 underline underline-offset-2 hover:text-sky-900 break-all"
            href={item.source_url}
            target="_blank"
            rel="noreferrer"
            onClick={(e) => e.stopPropagation()}
          >
            Mở nguồn đối chiếu ↗
          </a>
        )}
        {canFeedback && checkId && (
          <button
            type="button"
            disabled
            title="Báo kết quả sai (U010) chưa có trong bản này"
            className="ml-auto inline-flex min-h-11 items-center text-slate-400 underline underline-offset-2"
            onClick={(e) => e.stopPropagation()}
          >
            Báo kết quả sai
          </button>
        )}
      </div>
    </li>
  )
}

// S06 (S11 là bản co giãn trên điện thoại 360px, S18 là biến thể chế độ học thuật nghiêm ngặt của cùng trang này)
export default function Report() {
  const { id } = useParams()
  const { me } = useAuth()
  const [report, setReport] = useState<ReportData | null>(null)
  const [error, setError] = useState('')
  const [filter, setFilter] = useState<FilterValue>('all')
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [showSource, setShowSource] = useState(true)
  const cardRefs = useRef<Record<string, HTMLLIElement | null>>({})

  useEffect(() => {
    setReport(null)
    setError('')
    setFilter('all')
    setSelectedId(null)
    api<ReportData>(`/checks/${id}`).then(setReport).catch((e) => setError(e.message))
  }, [id])

  const isStrict = report?.risk_mode === 'strict_academic'
  const canUserActions = me?.role === 'student' || me?.role === 'lecturer'

  const counts = useMemo(() => {
    if (!report) return { conflicted: 0, unverified: 0, verified: 0, total: 0 }
    const conflicted = report.summary?.conflicted ?? report.items.filter((i) => i.label === 'conflicted').length
    const unverified = report.summary?.unverified ?? report.items.filter((i) => i.label === 'unverified').length
    const verified = report.summary?.verified ?? report.items.filter((i) => i.label === 'verified').length
    const total = report.summary?.total ?? report.items.length
    return { conflicted, unverified, verified, total }
  }, [report])

  // Cả hai chế độ đều xếp theo mức cảnh báo (PA03 S06, TC16); S18 chia thêm nhóm "Cần xử lý khẩn cấp"
  const filteredItems = useMemo(() => {
    if (!report) return []
    const base = filter === 'all' ? report.items : report.items.filter((i) => i.label === filter)
    return sortBySeverity(base)
  }, [report, filter])

  const urgentItems = useMemo(
    () => filteredItems.filter((i) => i.label === 'conflicted' || i.label === 'unverified'),
    [filteredItems],
  )
  const verifiedItems = useMemo(
    () => filteredItems.filter((i) => i.label === 'verified'),
    [filteredItems],
  )

  const highlightedSegments = useMemo(() => {
    if (!report?.text) return []
    const sourceItems = filter === 'all' ? report.items : report.items.filter((i) => i.label === filter)
    return buildHighlightedSegments(report.text, sourceItems)
  }, [report, filter])

  function handleSelectFromText(itemId: string) {
    setSelectedId(itemId)
    const el = cardRefs.current[itemId]
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }

  if (error) {
    return (
      <div className="card space-y-3 border-red-200 bg-red-50">
        <p role="alert" className="font-medium text-conflicted">{error}</p>
        <Link className="btn-secondary" to="/checks/new">Quay lại Kiểm tra mới</Link>
      </div>
    )
  }
  if (!report) {
    return (
      <div className="card text-sm text-slate-600">Đang tải báo cáo…</div>
    )
  }

  if (['initialized', 'queued', 'extracting', 'verifying'].includes(report.status)) {
    return <Navigate to={`/checks/${id}/processing`} replace />
  }
  if (report.status === 'failed') {
    return (
      <div className="card space-y-3 border-red-200 bg-red-50">
        <p role="alert" className="font-medium text-conflicted">
          Lượt {report.check_code} gặp lỗi khi xử lý và không bị tính vào hạn mức.
        </p>
        <Link className="btn-secondary" to="/checks/new">Tạo lượt kiểm tra mới</Link>
      </div>
    )
  }

  const verifiedAt = formatDateTime(report.verified_at)

  return (
    <div className="min-w-0 space-y-4">
      {/* Header */}
      <header className="card min-w-0 space-y-3">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div className="min-w-0 space-y-1">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="rounded bg-slate-100 px-2 py-0.5 font-mono font-semibold text-slate-700">
                {report.check_code}
              </span>
              <span
                className={`rounded-full px-2.5 py-0.5 font-semibold ${
                  isStrict
                    ? 'bg-red-100 text-conflicted border border-red-200'
                    : 'bg-slate-100 text-slate-700 border border-slate-200'
                }`}
              >
                {isStrict ? 'Học thuật nghiêm ngặt (ngưỡng câu trích 95%)' : 'Thông thường (ngưỡng câu trích 90%)'}
              </span>
            </div>
            <h1 className="text-xl font-bold text-slate-900 break-words sm:text-2xl">{report.title}</h1>
            <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500">
              {verifiedAt && <span>Hoàn tất: {verifiedAt}</span>}
              {report.submission_file && <span>Tệp kiểm tra: {report.submission_file}</span>}
              <span>
                Tài liệu nguồn:{' '}
                {report.source_files?.length
                  ? report.source_files.join(', ')
                  : report.files_purged
                    ? 'đã tự xóa sau 30 ngày'
                    : 'Không cung cấp'}
              </span>
              {report.llm_model_version && <span>Mô hình: {report.llm_model_version}</span>}
              {report.prompt_version && <span>Prompt: {report.prompt_version}</span>}
            </div>
            {!!report.unreadable_source_files?.length && (
              <p role="status" className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-900 sm:text-sm">
                Không đọc được nội dung văn bản từ {report.unreadable_source_files.join(', ')} (tài liệu scan chưa được hỗ trợ).
                Câu trích cần đối chiếu với tệp này được ghi <em>Chưa xác minh được</em>; hãy tải bản có lớp văn bản rồi kiểm tra lại.
              </p>
            )}
          </div>

          <div className="flex flex-wrap gap-2 shrink-0">
            <Link to="/checks/new" className="btn-secondary">
              Kiểm tra mới
            </Link>
            {canUserActions && (
              <button type="button" className="btn" disabled title="Xuất PDF (U007) chưa có trong bản này">
                Xuất PDF
              </button>
            )}
          </div>
        </div>

        {isStrict && (
          <div
            role="status"
            className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-900 sm:text-sm"
          >
            <strong>Chế độ Học thuật nghiêm ngặt:</strong> ngưỡng khớp câu trích nâng lên 95%. Các mục{' '}
            <strong>Mâu thuẫn với nguồn</strong> và <strong>Chưa xác minh được</strong> được xếp ở nhóm ưu tiên trên đầu
            và không ẩn mục nào.
          </div>
        )}
      </header>

      {/* Summary Bar */}
      <section aria-label="Tóm tắt kết quả" className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
        <button
          type="button"
          onClick={() => setFilter('all')}
          className={`min-w-0 cursor-pointer rounded-xl border bg-white p-3 text-left transition ${
            filter === 'all' ? 'border-slate-900 ring-2 ring-slate-900/10' : 'border-slate-200 hover:border-slate-300'
          }`}
        >
          <p className="text-xs font-medium text-slate-500">Tổng số mục</p>
          <p className="mt-1 text-2xl font-bold text-slate-900">{counts.total}</p>
        </button>

        {LABEL_ORDER.map((key) => {
          const style = LABELS[key]
          const count = counts[key]
          const active = filter === key
          return (
            <button
              key={key}
              type="button"
              onClick={() => setFilter(active ? 'all' : key)}
              className={`min-w-0 cursor-pointer rounded-xl border p-3 text-left transition ${style.bg} ${
                active ? `${style.border} ring-2 ring-slate-900/10` : 'border-slate-200 hover:border-slate-300'
              }`}
            >
              <p className={`text-xs font-medium ${style.text}`}>
                <span aria-hidden="true">{style.icon} </span>
                {style.name}
              </p>
              <p className={`mt-1 flex items-baseline gap-1.5 text-2xl font-bold ${style.text}`}>
                {count}
                <span className="text-xs font-medium opacity-80">({percent(count, counts.total)}%)</span>
              </p>
            </button>
          )
        })}
      </section>

      {/* Filter Pills */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap gap-1.5" role="group" aria-label="Lọc theo nhãn">
          <button
            type="button"
            onClick={() => setFilter('all')}
            aria-pressed={filter === 'all'}
            className={`cursor-pointer rounded-full border px-3 py-1 text-xs font-medium transition sm:text-sm ${
              filter === 'all'
                ? 'border-slate-900 bg-slate-900 text-white'
                : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-100'
            }`}
          >
            Tất cả ({counts.total})
          </button>
          {LABEL_ORDER.map((key) => {
            const style = LABELS[key]
            const active = filter === key
            return (
              <button
                key={key}
                type="button"
                onClick={() => setFilter(key)}
                aria-pressed={active}
                className={`cursor-pointer rounded-full border px-3 py-1 text-xs font-medium transition sm:text-sm ${
                  active
                    ? 'border-slate-900 bg-slate-900 text-white'
                    : `${style.badge} hover:opacity-90`
                }`}
              >
                {style.name} ({counts[key]})
              </button>
            )
          })}
        </div>

        {report.text && (
          <button
            type="button"
            className="text-xs font-medium text-slate-600 underline underline-offset-2 lg:hidden"
            onClick={() => setShowSource((v) => !v)}
          >
            {showSource ? 'Ẩn văn bản gốc' : 'Hiện văn bản gốc'}
          </button>
        )}
      </div>

      {/* Two-column synchronized layout (stacks vertically on mobile / 360px = S11) */}
      <div className={`grid min-w-0 gap-4 ${report.text ? 'lg:grid-cols-12' : ''}`}>
        {report.text && showSource && (
          <section
            aria-label="Văn bản gốc tô màu"
            className="min-w-0 lg:col-span-5"
          >
            <div className="card min-w-0 space-y-2 lg:sticky lg:top-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-sm font-semibold text-slate-900">Văn bản gốc tô màu</h2>
                <span className="text-xs text-slate-500">Nhấp đoạn tô màu để xem chi tiết</span>
              </div>
              <div className="max-h-[28rem] overflow-y-auto rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm leading-relaxed text-slate-800 whitespace-pre-wrap break-words lg:max-h-[calc(100vh-14rem)]">
                {highlightedSegments.map((seg) => {
                  if (!seg.item) return <span key={seg.key}>{seg.text}</span>
                  const style = LABELS[seg.item.label]
                  const isSelected = selectedId === seg.item.id
                  return (
                    <mark
                      key={seg.key}
                      role="button"
                      tabIndex={0}
                      title={`#${seg.item.order} · ${style.name} · ${seg.item.reason_code}`}
                      onClick={() => handleSelectFromText(seg.item!.id)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          e.preventDefault()
                          handleSelectFromText(seg.item!.id)
                        }
                      }}
                      className={`cursor-pointer rounded-sm px-0.5 text-inherit transition ${style.mark} ${
                        isSelected ? 'ring-2 ring-slate-900' : ''
                      }`}
                    >
                      {seg.text}
                    </mark>
                  )
                })}
              </div>
            </div>
          </section>
        )}

        <section
          aria-label="Danh sách chi tiết trích dẫn"
          className={`min-w-0 space-y-4 ${report.text && showSource ? 'lg:col-span-7' : ''}`}
        >
          {report.items.length === 0 ? (
            <div className="card text-sm text-slate-600">
              Không tìm thấy trích dẫn nào trong văn bản.
            </div>
          ) : filteredItems.length === 0 ? (
            <div className="card flex flex-wrap items-center justify-between gap-2 text-sm text-slate-600">
              <span>Không có mục nào thuộc nhãn đang lọc.</span>
              <button type="button" className="btn-secondary" onClick={() => setFilter('all')}>
                Hiện tất cả
              </button>
            </div>
          ) : isStrict && filter === 'all' ? (
            <>
              {urgentItems.length > 0 && (
                <div className="space-y-2.5">
                  <h2 className="text-sm font-bold text-conflicted">
                    Cần xử lý khẩn cấp ({urgentItems.length})
                  </h2>
                  <ol className="space-y-2.5">
                    {urgentItems.map((item) => (
                      <ItemCard
                        key={item.id}
                        item={item}
                        checkId={id}
                        selected={selectedId === item.id}
                        canFeedback={canUserActions}
                        onSelect={setSelectedId}
                        cardRef={(el) => {
                          cardRefs.current[item.id] = el
                        }}
                      />
                    ))}
                  </ol>
                </div>
              )}
              {verifiedItems.length > 0 && (
                <div className="space-y-2.5">
                  <h2 className="text-sm font-bold text-verified">
                    Đã xác minh ({verifiedItems.length})
                  </h2>
                  <ol className="space-y-2.5">
                    {verifiedItems.map((item) => (
                      <ItemCard
                        key={item.id}
                        item={item}
                        checkId={id}
                        selected={selectedId === item.id}
                        canFeedback={canUserActions}
                        onSelect={setSelectedId}
                        cardRef={(el) => {
                          cardRefs.current[item.id] = el
                        }}
                      />
                    ))}
                  </ol>
                </div>
              )}
            </>
          ) : (
            <ol className="space-y-2.5">
              {filteredItems.map((item) => (
                <ItemCard
                  key={item.id}
                  item={item}
                  checkId={id}
                  selected={selectedId === item.id}
                  canFeedback={canUserActions}
                  onSelect={setSelectedId}
                  cardRef={(el) => {
                    cardRefs.current[item.id] = el
                  }}
                />
              ))}
            </ol>
          )}
        </section>
      </div>
    </div>
  )
}