import { useState } from 'react'
import { Link, Route, Routes, useLocation } from 'react-router-dom'
import { ROLE_LABELS, type Role } from './api'
import { Guard, useAuth } from './auth'
import Activate from './pages/Activate'
import History from './pages/History'
import Home from './pages/Home'
import Login from './pages/Login'
import NewCheck from './pages/NewCheck'
import Processing from './pages/Processing'
import Register from './pages/Register'
import Report from './pages/Report'

const ALL: Role[] = ['student', 'lecturer', 'moderator', 'admin']
const USER: Role[] = ['student', 'lecturer']

function Todo({ screen, title }: { screen: string; title: string }) {
  return (
    <div className="card space-y-2">
      <h1 className="text-xl font-bold text-slate-900 sm:text-2xl">{title}</h1>
      <p className="text-sm text-slate-500" title={screen}>Chức năng này chưa có trong bản hiện tại.</p>
      <Link className="btn-secondary mt-2" to="/">Về trang chủ</Link>
    </div>
  )
}

// [đường dẫn, mã màn hình, tên, vai được vào (bỏ trống = công khai), đưa lên menu]
const PAGES: [string, string, string, Role[]?, boolean?][] = [
  ['/reset-password', 'S20', 'Đặt lại mật khẩu'],
  ['/checks/:id/items/:itemId/feedback', 'S07', 'Báo kết quả sai', USER],
  ['/checks/:id/pdf', 'S08', 'Xem trước bản PDF', USER],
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
  const location = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)

  const menuLinks = [
    ...(me ? [{ path: '/checks/new', title: 'Kiểm tra mới' }] : []),
    ...(me && USER.includes(me.role) ? [{ path: '/history', title: 'Lịch sử' }] : []),
    ...PAGES.filter(([, , , roles, menu]) => menu && me && roles?.includes(me.role)).map(([path, , title]) => ({
      path,
      title,
    })),
  ]

  const isActive = (path: string) =>
    path === '/' ? location.pathname === '/' : location.pathname.startsWith(path)

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 text-slate-900 overflow-x-clip">
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur">
        <nav className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-5 min-w-0">
            <Link
              to="/"
              className="flex shrink-0 items-center gap-2 font-bold tracking-tight text-slate-900"
              onClick={() => setMenuOpen(false)}
            >
              <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-slate-900 text-xs font-bold text-white">
                VC
              </span>
              <span className="text-base sm:text-lg">VeriCite</span>
            </Link>

            {/* Desktop menu */}
            <div className="hidden items-center gap-1 md:flex">
              {menuLinks.map(({ path, title }) => (
                <Link
                  key={path}
                  to={path}
                  className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
                    isActive(path)
                      ? 'bg-slate-900 text-white'
                      : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                  }`}
                >
                  {title}
                </Link>
              ))}
            </div>
          </div>

          {/* Desktop auth area */}
          <div className="hidden items-center gap-3 md:flex">
            {me ? (
              <>
                <div className="flex items-center gap-2 text-xs text-slate-600">
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 font-medium text-slate-700">
                    {ROLE_LABELS[me.role]}
                  </span>
                  <span className="max-w-[180px] truncate" title={me.email}>
                    {me.email}
                  </span>
                </div>
                <button
                  type="button"
                  className="btn-secondary px-3 py-1.5 text-xs"
                  onClick={logout}
                >
                  Đăng xuất
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="text-sm font-medium text-slate-700 hover:text-slate-900">
                  Đăng nhập
                </Link>
                <Link to="/register" className="btn px-3 py-1.5 text-xs">
                  Đăng ký
                </Link>
              </>
            )}
          </div>

          {/* Mobile menu toggle */}
          <button
            type="button"
            aria-label="Mở menu điều hướng"
            aria-expanded={menuOpen}
            className="btn-secondary px-2.5 py-1.5 text-xs md:hidden"
            onClick={() => setMenuOpen((v) => !v)}
          >
            {menuOpen ? 'Đóng' : 'Menu'}
          </button>
        </nav>

        {/* Mobile dropdown menu */}
        {menuOpen && (
          <div className="border-t border-slate-200 bg-white px-4 py-3 md:hidden">
            <div className="flex flex-col gap-1">
              <Link
                to="/"
                onClick={() => setMenuOpen(false)}
                className={`rounded-lg px-3 py-2 text-sm font-medium ${
                  isActive('/') ? 'bg-slate-900 text-white' : 'text-slate-700 hover:bg-slate-100'
                }`}
              >
                Trang chủ
              </Link>
              {menuLinks.map(({ path, title }) => (
                <Link
                  key={path}
                  to={path}
                  onClick={() => setMenuOpen(false)}
                  className={`rounded-lg px-3 py-2 text-sm font-medium ${
                    isActive(path) ? 'bg-slate-900 text-white' : 'text-slate-700 hover:bg-slate-100'
                  }`}
                >
                  {title}
                </Link>
              ))}
            </div>
            <div className="mt-3 border-t border-slate-100 pt-3">
              {me ? (
                <div className="space-y-2">
                  <div className="flex flex-wrap items-center gap-2 text-xs text-slate-600">
                    <span className="rounded-full bg-slate-100 px-2 py-0.5 font-medium text-slate-700">
                      {ROLE_LABELS[me.role]}
                    </span>
                    <span className="break-all">{me.email}</span>
                  </div>
                  <button
                    type="button"
                    className="btn-secondary w-full"
                    onClick={() => {
                      setMenuOpen(false)
                      logout()
                    }}
                  >
                    Đăng xuất
                  </button>
                </div>
              ) : (
                <div className="grid grid-cols-2 gap-2">
                  <Link to="/login" className="btn-secondary" onClick={() => setMenuOpen(false)}>
                    Đăng nhập
                  </Link>
                  <Link to="/register" className="btn" onClick={() => setMenuOpen(false)}>
                    Đăng ký
                  </Link>
                </div>
              )}
            </div>
          </div>
        )}
      </header>

      <main className="mx-auto w-full max-w-6xl flex-1 px-3 py-4 sm:px-4 sm:py-6">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/activate" element={<Activate />} />
          <Route path="/history" element={<Guard roles={USER}><History /></Guard>} />
          <Route path="/checks/new" element={<Guard roles={ALL}><NewCheck /></Guard>} />
          <Route path="/checks/:id/processing" element={<Guard roles={ALL}><Processing /></Guard>} />
          <Route path="/checks/:id" element={<Guard roles={ALL}><Report /></Guard>} />
          {PAGES.map(([path, screen, title, roles]) => {
            const page = <Todo screen={screen} title={title} />
            return <Route key={path} path={path} element={roles ? <Guard roles={roles}>{page}</Guard> : page} />
          })}
          <Route
            path="*"
            element={
              <div className="card space-y-3 text-sm text-slate-600">
                <p>Không tìm thấy trang.</p>
                <Link className="btn-secondary" to="/">Về trang chủ</Link>
              </div>
            }
          />
        </Routes>
      </main>

      <footer className="border-t border-slate-200 bg-white px-4 py-4 text-center text-xs text-slate-500">
        VeriCite · Kiểm chứng trích dẫn học thuật · Nhóm 04 NMCNPM
      </footer>
    </div>
  )
}