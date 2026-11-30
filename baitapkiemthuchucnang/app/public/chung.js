// Ham dung chung cho moi trang.
const TRANG = [
  ['/dat-lich.html', 'Đặt lịch khám'],
  ['/lich-cua-toi.html', 'Lịch hẹn của tôi'],
  ['/bac-si.html', 'Danh sách lịch bác sĩ'],
  ['/thong-bao.html', 'Nhật ký thông báo'],
  ['/trang-thai.html', 'Trạng thái dữ liệu'],
];

async function api(method, url, body) {
  const res = await fetch(url, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({ loi: 'Phản hồi không hợp lệ từ máy chủ' }));
  if (!res.ok) { const e = new Error(data.loi || 'Lỗi'); Object.assign(e, data); throw e; }
  return data;
}

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
const ngayVN = (ymd) => (ymd ? ymd.slice(0, 10).split('-').reverse().join('/') : '');
const thoiDiemVN = (s) => (s ? `${ngayVN(s.slice(0, 10))} ${s.slice(11, 16)}` : '');
const $ = (sel) => document.querySelector(sel);

function hopThongBao(el, loai, html) {
  el.className = 'hop ' + loai;
  el.innerHTML = html;
  el.hidden = !html;
}

async function capNhatDauTrang() {
  try {
    const info = await api('GET', '/api/info');
    $('#phien-ban').textContent = info.version;
    $('#dong-ho').textContent = thoiDiemVN(info.dongHo);
    return info;
  } catch { return null; }
}

// Font Be Vietnam Pro (du dau tieng Viet).
document.head.insertAdjacentHTML('beforeend',
  '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>' +
  '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap">');

function veDauTrang() {
  const lien = ([href, ten]) => `<a href="${href}" class="${location.pathname === href ? 'dang-o' : ''}"${location.pathname === href ? ' aria-current="page"' : ''}>${ten}</a>`;
  // Nhom theo vai: benh nhan | phong kham | kiem thu
  const nav = [TRANG.slice(0, 2), TRANG.slice(2, 4), TRANG.slice(4)].map((n) => n.map(lien).join('')).join('<span class="tach" aria-hidden="true"></span>');
  document.body.insertAdjacentHTML('afterbegin', `
    <header class="dau-trang"><div class="trong">
      <a class="logo" href="/"><span class="logo-dau" aria-hidden="true">
        <svg viewBox="0 0 20 20"><path d="M8 3h4v5h5v4h-5v5H8v-5H3V8h5z" fill="#fff"/></svg></span>Phòng khám An Tâm</a>
      <div class="moi-truong">
        <span>Phiên bản app <b id="phien-ban">…</b></span>
        <span>Đồng hồ hệ thống: <b id="dong-ho">…</b></span>
      </div>
      <nav aria-label="Chức năng">${nav}</nav>
    </div></header>`);
  capNhatDauTrang();
}

// Bo chon chuyen khoa -> bac si dung chung cho cac trang.
async function napChonBacSi(selCk, selBs, coTatCaCk = true) {
  const dm = await api('GET', '/api/danh-muc');
  selCk.innerHTML = (coTatCaCk ? '<option value="">-- Tất cả chuyên khoa --</option>' : '') +
    dm.chuyenKhoa.map((c) => `<option value="${c.ma_chuyen_khoa}">${esc(c.ten)}</option>`).join('');
  const loc = () => {
    const ds = dm.bacSi.filter((b) => !selCk.value || b.ma_chuyen_khoa === selCk.value);
    selBs.innerHTML = '<option value="">-- Chọn bác sĩ --</option>' +
      ds.map((b) => `<option value="${b.ma_bac_si}">BS ${esc(b.ho_ten)} (${esc(b.chuyen_khoa)})</option>`).join('');
  };
  selCk.onchange = loc;
  loc();
  return dm;
}

document.addEventListener('DOMContentLoaded', veDauTrang);

// Chu cai dau cua ten (anh dai dien bac si).
const chuDau = (ten) => String(ten || '').trim().split(/\s+/).slice(-1)[0].charAt(0).toUpperCase();
const THU = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
