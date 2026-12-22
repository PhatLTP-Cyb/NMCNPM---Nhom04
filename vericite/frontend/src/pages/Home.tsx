import { useEffect, useMemo, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { api, ApiError, type GuestCheckResult, type GuestQuota, type Label } from '../api'
import { useAuth } from '../auth'
import { LABELS } from './Report'

const SAMPLE_LINES = [
  'Vaswani, A., Shazeer, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems.',
  'Devlin, J., Chang, M. (2018). BERT: Pre-training of deep bidirectional transformers for language understanding. Proceedings of NAACL-HLT.',
  'Nguyen, V. A. (2023). Mot bai bao khong ton tai. Tap chi Gia Dinh.',
].join('\n')

function countInputCitations(text: string): number {
  return text
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean).length
}

const STEPS = [
  {
    step: '1',
    title: 'LLM chỉ bóc tách',
    desc: 'Mô hình ngôn ngữ tách trích dẫn, câu trích và vị trí nguyên văn; không gửi thông tin cá nhân.',
  },
  {
    step: '2',
    title: 'Đối chiếu tất định',
    desc: 'Kiểm chứng độc lập qua CSDL học thuật (Lớp 1) và tài liệu nguồn gốc bằng RapidFuzz (Lớp 2).',
  },
  {
    step: '3',
    title: 'Báo cáo 3 nhãn minh bạch',
    desc: 'Kết luận rõ ràng: Đã xác minh, Chưa xác minh được hoặc Mâu thuẫn với nguồn kèm mã lý do.',
  },
]

// S01: Trang chủ và Dùng thử cho Khách vãng lai (U003, TC08)
export default function Home() {
  const { me } = useAuth()
  const [quota, setQuota] = useState<GuestQuota | null>(null)
  const [guestUnavailable, setGuestUnavailable] = useState(false)
  const [text, setText] = useState('')
  const [result, setResult] = useState<GuestCheckResult | null>(null)
  const [error, setError] = useState('')
  const [sending, setSending] = useState(false)

  const maxCitations = quota?.max_citations ?? 5
  const lineCount = useMemo(() => countInputCitations(text), [text])
  const overLimit = lineCount > maxCitations
  const outOfQuota = quota !== null && quota.remaining <= 0

  useEffect(() => {
    api<GuestQuota>('/guest/quota')
      .then((q) => {
        setQuota(q)
        setGuestUnavailable(false)
      })
      .catch((err) => {
        if (err instanceof ApiError && (err.status === 501 || err.status === 404)) {
          setGuestUnavailable(true)
        }
      })
  }, [])

  async function submitTrial(e: FormEvent) {
    e.preventDefault()
    setError('')
    setResult(null)
    if (lineCount === 0) {
      setError('Vui lòng dán ít nhất 1 trích dẫn để dùng thử.')
      return
    }
    if (overLimit) {
      setError(`Chế độ dùng thử chỉ cho phép tối đa ${maxCitations} trích dẫn/lượt.`)
      return
    }
    if (outOfQuota) {
      setError('Bạn đã dùng hết 3 lượt dùng thử hôm nay. Vui lòng đăng ký để tiếp tục.')
      return
    }

    setSending(true)
    try {
      const res = await api<GuestCheckResult>('/guest/checks', { text })
      setResult(res)
      if (typeof res.remaining === 'number') {
        setQuota((prev) => ({
          daily_limit: prev?.daily_limit ?? 3,
          remaining: res.remaining!,
          max_citations: prev?.max_citations ?? 5,
        }))
      } else {
        setQuota((prev) =>
          prev ? { ...prev, remaining: Math.max(0, prev.remaining - 1) } : prev,
        )
      }
    } catch (err) {
      if (err instanceof ApiError && (err.status === 501 || err.status === 404)) {
        setGuestUnavailable(true)
        setError('API dùng thử chưa được bật trên máy chủ. Vui lòng đăng nhập để kiểm tra đầy đủ.')
      } else {
        setError((err as Error).message)
      }
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="space-y-8 py-2 sm:py-4">
      {/* Hero */}
      <section className="card space-y-5 bg-gradient-to-br from-white to-slate-50">
        <div className="max-w-2xl space-y-3">
          <span className="inline-block rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
            Kiểm chứng trích dẫn học thuật
          </span>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
            Phát hiện trích dẫn AI bịa đặt bằng nguồn đối chiếu tất định
          </h1>
          <p className="text-sm leading-relaxed text-slate-600 sm:text-base">
            VeriCite dùng LLM để bóc tách trích dẫn, sau đó kiểm chứng độc lập trên CrossRef và tài liệu nguồn gốc.
            Mỗi mục được gán đúng 1 trong 3 nhãn minh bạch kèm mã lý do và liên kết nguồn.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          {(['verified', 'unverified', 'conflicted'] as Label[]).map((key) => (
            <span
              key={key}
              className={`rounded-full border px-3 py-1 text-xs font-semibold ${LABELS[key].badge}`}
            >
              {LABELS[key].icon} {LABELS[key].name}
            </span>
          ))}
        </div>

        <div className="flex flex-wrap gap-3">
          {me ? (
            <Link to="/checks/new" className="btn">
              Bắt đầu kiểm tra mới
            </Link>
          ) : (
            <>
              <Link to="/login" className="btn">
                Đăng nhập
              </Link>
              <Link to="/register" className="btn-secondary">
                Đăng ký miễn phí
              </Link>
            </>
          )}
        </div>
      </section>

      {/* How it works */}
      <section id="cach-hoat-dong" className="space-y-3">
        <h2 className="text-lg font-bold text-slate-900">Cách hoạt động</h2>
        <div className="grid gap-3 sm:grid-cols-3">
          {STEPS.map((item) => (
            <div key={item.step} className="card space-y-2 p-4">
              <span className="inline-flex h-7 w-7 items-center justify-center rounded-full bg-slate-900 text-xs font-bold text-white">
                {item.step}
              </span>
              <h3 className="text-sm font-semibold text-slate-900">{item.title}</h3>
              <p className="text-xs leading-relaxed text-slate-600 sm:text-sm">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Guest Trial Box (TC08) */}
      <section id="dung-thu" className="card space-y-4">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h2 className="text-lg font-bold text-slate-900">Dùng thử nhanh (không cần đăng nhập)</h2>
            <p className="mt-0.5 text-xs text-slate-600 sm:text-sm">
              Kiểm tra Lớp 1 tối đa {maxCitations} trích dẫn/lượt, 3 lượt/ngày. Không lưu lịch sử và khóa xuất PDF.
            </p>
          </div>
          {quota && (
            <span className="shrink-0 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700">
              Còn lại: <strong>{quota.remaining}/{quota.daily_limit}</strong> lượt hôm nay
            </span>
          )}
        </div>

        {guestUnavailable && (
          <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-unverified sm:text-sm">
            Chức năng dùng thử nhanh đang chờ API <code>/api/v1/guest/checks</code>. Trong lúc chờ, bạn có thể{' '}
            <Link to="/login" className="font-semibold underline">đăng nhập</Link> để kiểm tra đầy đủ tính năng.
          </div>
        )}

        <form onSubmit={submitTrial} className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <label htmlFor="guest-text" className="font-medium text-slate-700">
              Dán mỗi trích dẫn trên 1 dòng
            </label>
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => {
                  setText(SAMPLE_LINES)
                  setError('')
                }}
                className="cursor-pointer font-medium text-sky-700 underline hover:text-sky-900"
              >
                Điền 3 dòng mẫu
              </button>
              <span className={overLimit ? 'font-semibold text-conflicted' : 'text-slate-500'}>
                {lineCount}/{maxCitations} trích dẫn
              </span>
            </div>
          </div>

          <textarea
            id="guest-text"
            className={`field h-36 font-mono text-xs leading-relaxed sm:text-sm ${
              overLimit ? 'border-conflicted focus:border-conflicted focus:ring-red-200' : ''
            }`}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Dán tối đa 5 trích dẫn (APA, IEEE, DOI...)"
          />

          {overLimit && (
            <p role="alert" className="text-xs font-medium text-conflicted">
              Đã vượt giới hạn {maxCitations} trích dẫn dùng thử. Vui lòng rút gọn hoặc đăng nhập để kiểm tra tối đa 50 trích dẫn/lượt.
            </p>
          )}
          {error && (
            <p role="alert" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-conflicted">
              {error}
            </p>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-slate-500">
              Cần lưu lịch sử hoặc xuất báo cáo PDF?{' '}
              <Link to="/register" className="underline hover:text-slate-900">Đăng ký tài khoản</Link>.
            </span>
            <button
              type="submit"
              className="btn w-full sm:w-auto"
              disabled={sending || overLimit || outOfQuota || lineCount === 0}
            >
              {sending ? 'Đang kiểm tra…' : 'Kiểm tra dùng thử'}
            </button>
          </div>
        </form>

        {result && (
          <div className="space-y-3 border-t border-slate-200 pt-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-sm font-bold text-slate-900">
                Kết quả dùng thử ({result.items.length} mục)
              </h3>
              <span className="rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-600">
                Không lưu lịch sử · Xuất PDF đã khóa
              </span>
            </div>
            <ol className="space-y-2">
              {result.items.map((item, idx) => {
                const style = LABELS[item.label] ?? LABELS.unverified
                return (
                  <li
                    key={idx}
                    className={`rounded-lg border border-l-4 border-slate-200 bg-white p-3 text-sm ${style.left}`}
                  >
                    <div className="flex flex-wrap items-center gap-1.5 text-xs">
                      <span className="font-mono font-semibold text-slate-500">#{item.order ?? idx + 1}</span>
                      <span className={`rounded-full border px-2 py-0.5 font-semibold ${style.badge}`}>
                        {style.icon} {style.name}
                      </span>
                      {item.reason_code && (
                        <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-slate-600">
                          {item.reason_code}
                        </span>
                      )}
                    </div>
                    <p className="mt-1.5 font-medium text-slate-900 break-words">{item.raw_text}</p>
                    {(item.reason_title || item.reason_text) && (
                      <p className="mt-1 text-xs text-slate-600">
                        {item.reason_title && <strong>{item.reason_title}. </strong>}
                        {item.reason_text}
                      </p>
                    )}
                    {item.source_url && (
                      <a
                        className="mt-1 inline-block text-xs font-medium text-sky-700 underline break-all"
                        href={item.source_url}
                        target="_blank"
                        rel="noreferrer"
                      >
                        Mở nguồn đối chiếu ↗
                      </a>
                    )}
                  </li>
                )
              })}
            </ol>
          </div>
        )}
      </section>
    </div>
  )
}