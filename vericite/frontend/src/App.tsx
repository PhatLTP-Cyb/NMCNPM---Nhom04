import { Link, Route, Routes } from 'react-router-dom'
import type { Role } from './api'
import { Guard, useAuth } from './auth'
import Login from './pages/Login'
import NewCheck from './pages/NewCheck'
import Processing from './pages/Processing'
import Report from './pages/Report'

const ALL: Role[] = ['student', 'lecturer', 'moderator', 'admin']
const USER: Role[] = ['student', 'lecturer']

function Todo({ screen, title }: { screen: string; title: string }) {
  return (
    <div>
      <h1 className="text-2xl font-semibold">{title}</h1>
      <p className="text-slate-500">Màn hình {screen} chưa cài đặt.</p>
    </div>
  )
}

// [đường dẫn, mã màn hình, tên, vai được vào (bỏ trống = công khai), đưa lên menu]
const PAGES: [string, string, string, Role[]?, boolean?][] = [
  ['/', 'S01', 'Trang chủ và Dùng thử'],
  ['/register', 'S02', 'Đăng ký tài khoản'],
  ['/activate', 'S19', 'Kích hoạt tài khoản'],
  ['/reset-password', 'S20', 'Đặt lại mật khẩu'],
  ['/checks/:id/items/:itemId/feedback', 'S07', 'Báo kết quả sai', USER],
  ['/checks/:id/pdf', 'S08', 'Xem trước bản PDF', USER],
  ['/history', 'S09', 'Lịch sử', USER, true],
  ['/batches', 'S10', 'Hàng loạt', ['lecturer'], true],
  ['/moderation/feedbacks', 'S12', 'Duyệt báo lỗi', ['moderator'], true],
  ['/moderation/citations', 'S13', 'Kho trích dẫn', ['moderator'], true],
  ['/admin/users', 'S14', 'Người dùng', ['admin'], true],
  ['/admin/quotas', 'S15', 'Hạn mức', ['admin'], true],
  ['/admin/stats', 'S16', 'Thống kê', ['admin'], true],
  ['/forbidden', 'S17', 'Không có quyền truy cập'],
  ['/account/delete', 'S21', 'Xóa tài khoản', ALL],
]

export default function App() {
  const { me, logout } = useAuth()
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <nav className="flex flex-wrap items-center gap-4 border-b bg-white px-4 py-3">
        <Link to="/" className="font-bold">VeriCite</Link>
        {me && <Link to="/checks/new">Kiểm tra mới</Link>}
        {PAGES.filter(([, , , roles, menu]) => menu && me && roles?.includes(me.role)).map(([path, , title]) => (
          <Link key={path} to={path}>{title}</Link>
        ))}
        <span className="ml-auto">
          {me ? <button className="cursor-pointer underline" onClick={logout}>Đăng xuất ({me.email})</button>
            : <Link to="/login">Đăng nhập</Link>}
        </span>
      </nav>
      <main className="mx-auto max-w-3xl p-4">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/checks/new" element={<Guard roles={ALL}><NewCheck /></Guard>} />
          <Route path="/checks/:id/processing" element={<Guard roles={ALL}><Processing /></Guard>} />
          <Route path="/checks/:id" element={<Guard roles={ALL}><Report /></Guard>} />
          {PAGES.map(([path, screen, title, roles]) => {
            const page = <Todo screen={screen} title={title} />
            return <Route key={path} path={path} element={roles ? <Guard roles={roles}>{page}</Guard> : page} />
          })}
          <Route path="*" element={<p>Không tìm thấy trang.</p>} />
        </Routes>
      </main>
    </div>
  )
}
