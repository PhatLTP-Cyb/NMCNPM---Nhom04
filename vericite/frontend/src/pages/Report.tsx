import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { api, type Label, type Report as ReportData } from '../api'

export const LABELS: Record<Label, { name: string; text: string; border: string }> = {
  conflicted: { name: 'Mâu thuẫn với nguồn', text: 'text-conflicted', border: 'border-conflicted' },
  unverified: { name: 'Chưa xác minh được', text: 'text-unverified', border: 'border-unverified' },
  verified: { name: 'Đã xác minh', text: 'text-verified', border: 'border-verified' },
}

// S06 (S11 là bản co giãn trên điện thoại, S18 là biến thể chế độ nghiêm ngặt của cùng trang này)
export default function Report() {
  const { id } = useParams()
  const [report, setReport] = useState<ReportData | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api<ReportData>(`/checks/${id}`).then(setReport).catch((e) => setError(e.message))
  }, [id])

  if (error) return <p role="alert" className="text-conflicted">{error}</p>
  if (!report) return <p>Đang tải…</p>

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">{report.title}</h1>
      <p className="text-slate-500">Mã lượt: {report.check_code}</p>
      <div className="grid gap-2 sm:grid-cols-3">
        {Object.entries(LABELS).map(([key, label]) => (
          <div key={key} className={`rounded border p-3 ${label.border} ${label.text}`}>
            <b className="text-2xl">{report.summary[key as Label] ?? 0}</b> {label.name}
          </div>
        ))}
      </div>
      {report.items.length === 0 && <p>Không tìm thấy trích dẫn nào trong văn bản.</p>}
      <ol className="space-y-2">
        {report.items.map((item) => (
          <li key={item.id} className={`rounded border-l-4 bg-white p-3 shadow-sm ${LABELS[item.label].border}`}>
            <p className={`font-semibold ${LABELS[item.label].text}`}>
              #{item.order} · {LABELS[item.label].name} · {item.reason_code}
            </p>
            <p>{item.raw_text}</p>
            <p className="text-sm text-slate-600">{item.reason_title}. {item.reason_text}</p>
            {item.source_url && (
              <a className="text-sm underline" href={item.source_url} target="_blank" rel="noreferrer">Mở nguồn đối chiếu</a>
            )}
          </li>
        ))}
      </ol>
    </div>
  )
}
