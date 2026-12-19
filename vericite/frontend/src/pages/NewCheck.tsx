import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'

// S04 (mới có dán văn bản; tải tệp và tài liệu nguồn: U004, U005)
export default function NewCheck() {
  const navigate = useNavigate()
  const [title, setTitle] = useState('')
  const [text, setText] = useState('')
  const [mode, setMode] = useState('normal')
  const [consent, setConsent] = useState(false)
  const [error, setError] = useState('')
  const [sending, setSending] = useState(false)
  const words = text.trim() ? text.trim().split(/\s+/).length : 0

  async function submit(e: FormEvent) {
    e.preventDefault()
    setSending(true)
    try {
      const { id } = await api<{ id: string }>('/checks', { title, text, risk_mode: mode, llm_consent: consent })
      navigate(`/checks/${id}/processing`)
    } catch (err) {
      setError((err as Error).message)
      setSending(false)
    }
  }

  return (
    <form onSubmit={submit} className="space-y-3">
      <h1 className="text-2xl font-semibold">Kiểm tra mới</h1>
      <label className="block">Tiêu đề
        <input className="field" value={title} onChange={(e) => setTitle(e.target.value)} maxLength={150} required />
      </label>
      <label className="block">Văn bản ({words}/10.000 từ)
        <textarea className="field h-60" value={text} onChange={(e) => setText(e.target.value)} required />
      </label>
      <label className="block">Chế độ rủi ro
        <select className="field" value={mode} onChange={(e) => setMode(e.target.value)}>
          <option value="normal">Thông thường</option>
          <option value="strict_academic">Học thuật nghiêm ngặt</option>
        </select>
      </label>
      <label className="flex gap-2">
        <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
        Tôi đồng ý gửi văn bản tới LLM để bóc tách trích dẫn.
      </label>
      {error && <p role="alert" className="text-conflicted">{error}</p>}
      <button className="btn" disabled={!consent || !title || !words || words > 10000 || sending}>Bắt đầu kiểm tra</button>
    </form>
  )
}
