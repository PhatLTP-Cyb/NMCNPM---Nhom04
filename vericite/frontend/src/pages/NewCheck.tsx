import { useMemo, useRef, useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, type RiskMode } from '../api'
import { useAuth } from '../auth'

const MAX_TITLE_LEN = 150
const MAX_SOURCE_CHARS = 100_000
const MAX_FILE_BYTES = 10 * 1024 * 1024
const MAX_SOURCE_FILES = 10
const ACCEPT = '.pdf,.docx,.txt'

/** Định dạng và dung lượng kiểm ngay ở giao diện (QĐ2, TC10A, TC10B); nội dung do máy chủ đọc. */
function fileProblem(file: File): string | null {
  if (!/\.(pdf|docx|txt)$/i.test(file.name)) return `${file.name}: định dạng không hỗ trợ. Chỉ nhận PDF, DOCX, TXT.`
  if (file.size > MAX_FILE_BYTES)
    return `${file.name}: ${(file.size / 1024 / 1024).toFixed(1).replace('.', ',')} MB vượt giới hạn 10 MB.`
  if (file.size === 0) return `${file.name}: tệp rỗng.`
  return null
}

function sizeLabel(bytes: number): string {
  return bytes < 1024 * 1024
    ? `${Math.max(1, Math.round(bytes / 1024))} KB`
    : `${(bytes / 1024 / 1024).toFixed(1).replace('.', ',')} MB`
}
const SAMPLE_TEXT = [
  'Vaswani, A., Shazeer, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems.',
  'Devlin, J., Chang, M. (2018). BERT: Pre-training of deep bidirectional transformers for language understanding. Proceedings of NAACL-HLT.',
  'Nguyen, V. A. (2023). Mot bai bao khong ton tai. Tap chi Gia Dinh.',
].join('\n')

function countWords(value: string): number {
  const trimmed = value.trim()
  return trimmed ? trimmed.split(/\s+/).length : 0
}

/** Ước lượng nhanh số trích dẫn ở phía client (Tầng 1 tất định, không gọi LLM – TC10). */
function estimateCitations(text: string): number {
  const lines = text
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean)
  if (lines.length === 0) return 0

  let count = 0
  for (const line of lines) {
    if (/^\[\d+\]/.test(line)) {
      count += 1
    } else if (/^\d+[.)]\s+\S/.test(line)) {
      count += 1
    } else if (/\((?:19|20)\d{2}[a-z]?\)/i.test(line)) {
      count += 1
    } else if (/\b10\.\d{4,9}\/[-._;()/:A-Z0-9]+/i.test(line)) {
      count += 1
    }
  }
  return count
}

// S04: dán văn bản hoặc tải tệp PDF/DOCX/TXT; tài liệu nguồn dạng dán hoặc nhiều tệp (U004, U005)
export default function NewCheck() {
  const navigate = useNavigate()
  const { me } = useAuth()
  const [title, setTitle] = useState('')
  const [text, setText] = useState('')
  const [sourceText, setSourceText] = useState('')
  const [inputMode, setInputMode] = useState<'paste' | 'file'>('paste')
  const [file, setFile] = useState<File | null>(null)
  const [sourceFiles, setSourceFiles] = useState<File[]>([])
  const [fileError, setFileError] = useState('')
  const autoTitle = useRef('')
  const [mode, setMode] = useState<RiskMode>('normal')
  const [consent, setConsent] = useState(false)
  const [error, setError] = useState('')
  const [sending, setSending] = useState(false)

  const maxWords = me?.quota.max_words ?? 10_000
  const maxCitations = me?.quota.max_citations ?? 50
  const remaining = me?.quota.remaining ?? null
  const dailyLimit = me?.quota.daily_limit ?? null

  const usingFile = inputMode === 'file'
  const words = useMemo(() => (usingFile ? 0 : countWords(text)), [text, usingFile])
  const sourceWords = useMemo(() => countWords(sourceText), [sourceText])
  const estimatedCitations = useMemo(() => (usingFile ? 0 : estimateCitations(text)), [text, usingFile])

  const overWords = words > maxWords
  const overCitations = estimatedCitations > maxCitations
  const overSourceWords = sourceWords > maxWords
  const overSourceChars = sourceText.length > MAX_SOURCE_CHARS
  const outOfQuota = remaining !== null && remaining <= 0

  const canSubmit =
    !sending &&
    consent &&
    title.trim().length > 0 &&
    (usingFile ? file !== null : words > 0) &&
    !fileError &&
    !overWords &&
    !overCitations &&
    !overSourceWords &&
    !overSourceChars &&
    !outOfQuota

  async function submit(e: FormEvent) {
    e.preventDefault()
    setError('')

    if (outOfQuota) {
      setError('Bạn đã dùng hết lượt kiểm tra hôm nay.')
      return
    }
    if (!title.trim()) {
      setError('Vui lòng nhập tiêu đề lượt kiểm tra.')
      return
    }
    if (usingFile && !file) {
      setError('Vui lòng chọn tệp cần kiểm tra.')
      return
    }
    if (fileError) {
      setError(fileError)
      return
    }
    if (!usingFile && words === 0) {
      setError('Vui lòng nhập văn bản cần kiểm tra.')
      return
    }
    if (overWords) {
      setError(`Văn bản vượt giới hạn: ${words.toLocaleString('vi-VN')}/${maxWords.toLocaleString('vi-VN')} từ.`)
      return
    }
    if (overCitations) {
      setError(
        `Phát hiện khoảng ${estimatedCitations} trích dẫn, vượt giới hạn ${maxCitations} trích dẫn/lượt.`,
      )
      return
    }
    if (overSourceWords) {
      setError(
        `Tài liệu nguồn vượt giới hạn: ${sourceWords.toLocaleString('vi-VN')}/${maxWords.toLocaleString('vi-VN')} từ.`,
      )
      return
    }
    if (overSourceChars) {
      setError(`Tài liệu nguồn vượt quá ${MAX_SOURCE_CHARS.toLocaleString('vi-VN')} ký tự.`)
      return
    }
    if (!consent) {
      setError('Vui lòng đánh dấu đồng ý gửi văn bản tới LLM trước khi kiểm tra.')
      return
    }

    setSending(true)
    try {
      const payload: {
        title: string
        text: string
        source_text?: string
        risk_mode: RiskMode
        llm_consent: boolean
      } = {
        title: title.trim(),
        text,
        risk_mode: mode,
        llm_consent: consent,
      }
      if (sourceText.trim()) {
        payload.source_text = sourceText
      }
      let body: unknown = payload
      if (usingFile || sourceFiles.length > 0) {
        const form = new FormData()
        form.append('title', payload.title)
        form.append('risk_mode', mode)
        form.append('llm_consent', String(consent))
        if (usingFile && file) form.append('file', file)
        else form.append('text', text)
        if (payload.source_text) form.append('source_text', payload.source_text)
        sourceFiles.forEach((f) => form.append('sources', f))
        body = form
      }
      const { id } = await api<{ id: string }>('/checks', body)
      navigate(`/checks/${id}/processing`)
    } catch (err) {
      setError((err as Error).message)
      setSending(false)
    }
  }

  function pickFile(picked: File | null) {
    setError('')
    setFile(picked)
    const problem = picked ? fileProblem(picked) : null
    setFileError(problem ?? '')
    // Tiêu đề lấy từ tên tệp hợp lệ; chỉ ghi đè khi người dùng chưa tự gõ tiêu đề
    if (picked && !problem && (!title.trim() || title === autoTitle.current)) {
      autoTitle.current = picked.name.replace(/\.[^.]+$/, '').slice(0, MAX_TITLE_LEN)
      setTitle(autoTitle.current)
    }
  }

  function addSources(list: FileList | null) {
    if (!list) return
    setError('')
    const picked = Array.from(list)
    const bad = picked.map(fileProblem).find(Boolean)
    if (bad) {
      setError(bad)
      return
    }
    const merged = [...sourceFiles, ...picked.filter((f) => !sourceFiles.some((s) => s.name === f.name))]
    if (merged.length > MAX_SOURCE_FILES) {
      setError(`Tối đa ${MAX_SOURCE_FILES} tệp tài liệu nguồn mỗi lượt.`)
      return
    }
    setSourceFiles(merged)
  }

  function fillSample() {
    setInputMode('paste')
    if (!title.trim()) setTitle('Bài mẫu kiểm chứng 3 nhãn')
    setText(SAMPLE_TEXT)
    setError('')
  }

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Kiểm tra mới</h1>
          <p className="mt-1 text-sm text-slate-600">
            Dán văn bản hoặc tải tệp cần kiểm chứng trích dẫn, kèm tài liệu nguồn đối chiếu nếu có.
          </p>
        </div>
        {remaining !== null && dailyLimit !== null && (
          <div
            className={`shrink-0 rounded-lg border px-3 py-2 text-xs sm:text-sm ${
              outOfQuota
                ? 'border-red-200 bg-red-50 text-conflicted'
                : 'border-slate-200 bg-white text-slate-700'
            }`}
          >
            Hạn mức hôm nay: <strong>{remaining}/{dailyLimit}</strong> lượt còn lại
          </div>
        )}
      </div>

      {outOfQuota && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-conflicted">
          Bạn đã dùng hết lượt kiểm tra hôm nay. Hạn mức sẽ được đặt lại vào ngày mai.
        </div>
      )}

      <form onSubmit={submit} noValidate className="card space-y-5">
        {/* Title */}
        <div className="space-y-1.5">
          <div className="flex items-center justify-between gap-2 text-sm">
            <label htmlFor="check-title" className="font-medium text-slate-900">
              Tiêu đề <span className="text-conflicted">*</span>
            </label>
            <span className="text-xs text-slate-500">
              {title.length}/{MAX_TITLE_LEN} ký tự
            </span>
          </div>
          <input
            id="check-title"
            className="field"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            maxLength={MAX_TITLE_LEN}
            placeholder="Ví dụ: Chương 2 – Tổng quan tài liệu"
            required
          />
        </div>

        {/* Nội dung cần kiểm tra: dán hoặc tải tệp */}
        <div className="space-y-3">
          <div role="tablist" aria-label="Cách nhập nội dung" className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-1 text-sm">
            {([['paste', 'Dán văn bản'], ['file', 'Tải tệp']] as const).map(([value, label]) => (
              <button
                key={value}
                type="button"
                role="tab"
                aria-selected={inputMode === value}
                onClick={() => { setInputMode(value); setError('') }}
                className={`cursor-pointer rounded-md px-3 py-1.5 font-medium transition ${
                  inputMode === value ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          {usingFile ? (
            <div className="space-y-1.5">
              <p className="text-sm font-medium text-slate-900">
                Tệp cần kiểm tra <span className="text-conflicted">*</span>
              </p>
              <label
                htmlFor="check-file"
                className={`flex cursor-pointer flex-wrap items-center gap-3 rounded-lg border border-dashed bg-slate-50 p-3 text-sm hover:border-slate-400 focus-within:ring-2 focus-within:ring-slate-300 ${
                  fileError ? 'border-conflicted' : 'border-slate-300'
                }`}
              >
                <input
                  id="check-file"
                  type="file"
                  accept={ACCEPT}
                  className="sr-only"
                  onChange={(e) => pickFile(e.target.files?.[0] ?? null)}
                />
                <span className="rounded-md bg-slate-900 px-3 py-1.5 font-medium text-white">Chọn tệp</span>
                <span className="min-w-0 truncate text-slate-700">
                  {file ? `${file.name} (${sizeLabel(file.size)})` : 'Chưa chọn tệp'}
                </span>
              </label>
              {file && !fileError && (
                <p className="text-xs text-slate-600">Số từ và số trích dẫn được đếm khi gửi.</p>
              )}
              {fileError && (
                <p role="alert" className="text-xs font-medium text-conflicted">{fileError}</p>
              )}
              <p className="text-xs text-slate-500">
                PDF có lớp văn bản, DOCX hoặc TXT; tối đa 10 MB, {maxWords.toLocaleString('vi-VN')} từ, {maxCitations} trích dẫn. PDF scan chưa được hỗ trợ.
              </p>
            </div>
          ) : (
            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
                <label htmlFor="check-text" className="font-medium text-slate-900">
                  Văn bản cần kiểm tra <span className="text-conflicted">*</span>
                </label>
                <div className="flex flex-wrap items-center gap-3 text-xs">
                  <button
                    type="button"
                    onClick={fillSample}
                    className="cursor-pointer font-medium text-sky-700 underline underline-offset-2 hover:text-sky-900"
                  >
                    Điền 3 dòng mẫu
                  </button>
                  <span className={overWords ? 'font-semibold text-conflicted' : 'text-slate-500'}>
                    {words.toLocaleString('vi-VN')}/{maxWords.toLocaleString('vi-VN')} từ
                  </span>
                  <span className={overCitations ? 'font-semibold text-conflicted' : 'text-slate-500'}>
                    ~{estimatedCitations}/{maxCitations} trích dẫn
                  </span>
                </div>
              </div>
              <textarea
                id="check-text"
                className={`field h-56 font-mono text-xs leading-relaxed sm:text-sm ${
                  overWords || overCitations ? 'border-conflicted focus:border-conflicted focus:ring-red-200' : ''
                }`}
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Dán nội dung bài viết hoặc danh mục tài liệu tham khảo (APA, IEEE, ...)..."
                required
              />
              {overWords && (
                <p role="alert" className="text-xs font-medium text-conflicted">
                  Vượt giới hạn số từ: {words.toLocaleString('vi-VN')}/{maxWords.toLocaleString('vi-VN')} từ.
                  Vui lòng rút gọn văn bản.
                </p>
              )}
              {overCitations && (
                <p role="alert" className="text-xs font-medium text-conflicted">
                  Ước lượng khoảng {estimatedCitations} trích dẫn, vượt giới hạn {maxCitations} trích dẫn/lượt.
                  Hệ thống không gọi LLM và không trừ hạn mức.
                </p>
              )}
            </div>
          )}
        </div>

        {/* Source text for Layer 2 */}
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
            <label htmlFor="check-source-text" className="font-medium text-slate-900">
              Tài liệu nguồn đối chiếu <span className="font-normal text-slate-500">(tùy chọn – Lớp 2)</span>
            </label>
            <span
              className={`text-xs ${
                overSourceWords || overSourceChars ? 'font-semibold text-conflicted' : 'text-slate-500'
              }`}
            >
              {sourceWords.toLocaleString('vi-VN')}/{maxWords.toLocaleString('vi-VN')} từ
              {sourceText.length > 0 && ` · ${sourceText.length.toLocaleString('vi-VN')}/${MAX_SOURCE_CHARS.toLocaleString('vi-VN')} ký tự`}
            </span>
          </div>
          <textarea
            id="check-source-text"
            className={`field h-36 text-sm leading-relaxed ${
              overSourceWords || overSourceChars
                ? 'border-conflicted focus:border-conflicted focus:ring-red-200'
                : ''
            }`}
            value={sourceText}
            onChange={(e) => setSourceText(e.target.value)}
            placeholder="Dán nội dung tài liệu gốc để đối chiếu nguyên văn các câu trích trong ngoặc kép (ngưỡng 90% thường / 95% nghiêm ngặt)..."
          />
          <p className="text-xs text-slate-500">
            Để trống nếu chỉ cần kiểm tra trích dẫn học thuật qua Lớp 1.
          </p>
          <div className="flex flex-wrap items-center gap-2">
            <label className="btn-secondary cursor-pointer text-sm">
              <input
                type="file"
                multiple
                accept={ACCEPT}
                className="sr-only"
                onChange={(e) => {
                  addSources(e.target.files)
                  e.target.value = ''
                }}
              />
              + Thêm tệp nguồn
            </label>
            <span className="text-xs text-slate-500">PDF có lớp văn bản, DOCX, TXT; mỗi tệp tối đa 10 MB, tối đa {MAX_SOURCE_FILES} tệp.</span>
          </div>
          {sourceFiles.length > 0 && (
            <ul className="divide-y divide-slate-100 rounded-lg border border-slate-200 text-sm">
              {sourceFiles.map((f) => (
                <li key={f.name} className="flex items-center justify-between gap-3 px-3 py-2">
                  <span className="min-w-0 truncate text-slate-800" title={f.name}>
                    {f.name} <span className="text-xs text-slate-500">({sizeLabel(f.size)})</span>
                  </span>
                  <button
                    type="button"
                    onClick={() => setSourceFiles(sourceFiles.filter((s) => s !== f))}
                    className="shrink-0 cursor-pointer text-xs font-medium text-slate-500 hover:text-conflicted"
                    aria-label={`Bỏ tệp ${f.name}`}
                  >
                    Bỏ
                  </button>
                </li>
              ))}
            </ul>
          )}
          {overSourceWords && (
            <p role="alert" className="text-xs font-medium text-conflicted">
              Tài liệu nguồn vượt giới hạn {maxWords.toLocaleString('vi-VN')} từ ({sourceWords.toLocaleString('vi-VN')} từ).
            </p>
          )}
          {overSourceChars && (
            <p role="alert" className="text-xs font-medium text-conflicted">
              Tài liệu nguồn vượt giới hạn {MAX_SOURCE_CHARS.toLocaleString('vi-VN')} ký tự.
            </p>
          )}
        </div>

        {/* Risk mode */}
        <fieldset className="space-y-2">
          <legend className="text-sm font-medium text-slate-900">Chế độ rủi ro</legend>
          <div className="grid gap-2.5 sm:grid-cols-2">
            <label
              className={`flex cursor-pointer items-start gap-2.5 rounded-lg border p-3 text-sm transition ${
                mode === 'normal'
                  ? 'border-slate-900 bg-slate-50 ring-1 ring-slate-900'
                  : 'border-slate-200 hover:border-slate-300'
              }`}
            >
              <input
                type="radio"
                name="risk_mode"
                value="normal"
                checked={mode === 'normal'}
                onChange={() => setMode('normal')}
                className="mt-1"
              />
              <span>
                <span className="block font-semibold text-slate-900">Thông thường</span>
                <span className="block text-xs text-slate-600">
                  Ngưỡng khớp câu trích Lớp 2 là 90%. Phù hợp kiểm tra nháp hàng ngày.
                </span>
              </span>
            </label>

            <label
              className={`flex cursor-pointer items-start gap-2.5 rounded-lg border p-3 text-sm transition ${
                mode === 'strict_academic'
                  ? 'border-conflicted bg-red-50/50 ring-1 ring-conflicted'
                  : 'border-slate-200 hover:border-slate-300'
              }`}
            >
              <input
                type="radio"
                name="risk_mode"
                value="strict_academic"
                checked={mode === 'strict_academic'}
                onChange={() => setMode('strict_academic')}
                className="mt-1"
              />
              <span>
                <span className="block font-semibold text-slate-900">Học thuật nghiêm ngặt</span>
                <span className="block text-xs text-slate-600">
                  Nâng ngưỡng câu trích lên 95% và ưu tiên xếp <em>Mâu thuẫn</em>, <em>Chưa xác minh</em> lên đầu báo cáo.
                </span>
              </span>
            </label>
          </div>
        </fieldset>

        {/* Consent */}
        <label className="flex cursor-pointer items-start gap-2.5 rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs leading-relaxed text-slate-700 sm:text-sm">
          <input
            type="checkbox"
            checked={consent}
            onChange={(e) => setConsent(e.target.checked)}
            className="mt-0.5 h-4 w-4 shrink-0"
          />
          <span>
            Tôi đồng ý gửi văn bản tới dịch vụ LLM để bóc tách trích dẫn.{' '}
            <span className="text-slate-500">
              Hệ thống không gửi họ tên, email, MSSV; việc kết luận đúng/sai do các lớp đối chiếu tất định quyết định.
            </span>
          </span>
        </label>

        {error && (
          <p role="alert" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-conflicted">
            {error}
          </p>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
          <span className="text-xs text-slate-500">
            Lượt lỗi hệ thống không bị trừ hạn mức.
          </span>
          <button className="btn w-full sm:w-auto" disabled={!canSubmit}>
            {sending ? 'Đang gửi yêu cầu…' : 'Bắt đầu kiểm tra'}
          </button>
        </div>
      </form>
    </div>
  )
}