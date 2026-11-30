// Quay clip minh chung BT09: node quay.js <TC-D01|TC-H01|TC-H03|TC-LQ01|all>
// Moi ca: the tieu de (ma TC, phien ban, ket qua mong doi) -> R0 va trang thai ban dau -> cac buoc
// -> doi chieu ket qua thuc te tren man hinh -> the ket luan. Quay lien tuc, khong cat ghep.
const L = require('./lib');
const fs = require('fs');
const path = require('path');
const { sleep, BASE } = L;

const OUT_DIR = process.env.OUT_DIR || path.resolve('out');
const OTP = '123456';
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const mmss = (s) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

function taoCa(page, h, def, info) {
  const checks = [], marks = [];
  let rec = null;
  const nhan = `<span class="tc">${def.id} · v${esc(info.version)}</span>`;
  const t = () => (rec ? rec.now() : 0);

  const cap = (html) => page.evaluate((x) => window.__rec.caption(x), nhan + html);
  async function buoc(so, mota) {
    marks.push({ t: t(), buoc: so, mota });
    await cap(`<b>${esc(so)}</b> · ${esc(mota)}`);
    await sleep(900);
  }
  async function cho(urlPart, fn) {
    const [res] = await Promise.all([page.waitForResponse((r) => r.url().includes(urlPart), { timeout: 15000 }), fn()]);
    await sleep(450);
    return res;
  }
  async function nav(ten) {
    const link = page.locator('header nav a', { hasText: ten });
    const href = await link.getAttribute('href');
    await Promise.all([page.waitForURL((u) => u.pathname === href, { waitUntil: 'networkidle' }), h.bam(link, { sau: 100 })]);
    await page.evaluate(() => document.fonts.ready);
    await sleep(700);
  }
  // Doi chieu: to sang vung lien quan, doc gia tri thuc te, ghi dat/khong dat.
  async function kt(moTa, loc, danhGia, { giu = 2200 } = {}) {
    const b = await h.vaoTam(loc);
    if (b) {
      await h.diChuot(b.x + Math.min(60, b.width * 0.5), b.y + Math.min(b.height * 0.5, 28));
      await page.evaluate((r) => window.__rec.hl(r, 2600), b);
    }
    const text = (await loc.innerText()).replace(/\s+/g, ' ').trim();
    const { ok, thucTe } = await danhGia(text);
    checks.push({ moTa, ok, thucTe, t: t() });
    await cap(`<span class="${ok ? 'ok' : 'ng'}">${ok ? '✔ Khớp' : '✘ Không khớp'}</span> · Mong đợi: ${esc(moTa)} — Thực tế: ${esc(thucTe)}`);
    await sleep(giu);
    return ok;
  }
  const coDu = (...ds) => async (text) => {
    const thieu = ds.filter((d) => !text.includes(d));
    return { ok: !thieu.length, thucTe: thieu.length ? `thiếu "${thieu.join('", "')}" (${text.slice(0, 120)})` : text.slice(0, 150) };
  };

  // ----- Thao tac dung chung -----
  async function tongSo() {
    return page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#tong > div')].map((d) => [d.firstChild.textContent.trim(), +d.querySelector('b').textContent])));
  }
  async function ktTong(mong, moTa) {
    await page.waitForFunction(() => document.querySelectorAll('#tong > div').length > 0);
    return kt(moTa, page.locator('#tong'), async () => {
      const tg = await tongSo();
      const ok = Object.entries(mong).every(([k, v]) => tg[k] === v);
      return { ok, thucTe: Object.entries(mong).map(([k]) => `${k} ${tg[k]}`).join(', ') };
    });
  }
  async function resetR0() {
    await buoc('Tiền điều kiện R0', 'Trạng thái dữ liệu → Reset dữ liệu mẫu → trình duyệt hỏi xác nhận → OK');
    await cho('/api/trang-thai', () => cho('/api/reset', () => h.bam(page.locator('#reset'), { sau: 0 })));
    await sleep(500);
    await kt('báo đã reset, đồng hồ hệ thống 16/11/2026 08:00', page.locator('#kq'), coDu('Đã reset dữ liệu mẫu', '16/11/2026 08:00'));
  }
  async function trangThaiBanDau(mong, maLichNoiBat) {
    await buoc('Trạng thái ban đầu', 'Đối chiếu số liệu và bảng Lịch hẹn sau khi chuẩn bị dữ liệu');
    await ktTong(mong, Object.entries(mong).map(([k, v]) => `${k} ${v}`).join(', '));
    const bang = page.locator('#lich').locator('xpath=ancestor::div[contains(@class,"the")]');
    if (maLichNoiBat) {
      const dong = page.locator('#lich tr', { hasText: maLichNoiBat.ma });
      await h.vaoTam(bang);
      await sleep(600);
      await kt(maLichNoiBat.moTa, dong, coDu(...maLichNoiBat.co));
    } else {
      const b = await h.vaoTam(bang);
      await page.evaluate((r) => window.__rec.hl(r, 2400), b);
      await sleep(2600);
    }
  }
  async function chonBsNgay(ck, bs, ngayYmd, nut) {
    await h.chonSelect(page.locator('#ck'), ck);
    await h.chonSelect(page.locator('#bs'), bs);
    await h.nhapNgay(page.locator('#ngay'), ngayYmd);
    if (nut) await nut();
  }
  const khung = (gio) => page.locator('#luoi button.khung', { hasText: gio });
  async function xemKhungGio(ck, bs, ngay) {
    await chonBsNgay(ck, bs, ngay, () => cho('/api/khung-gio', () => h.bam(page.getByRole('button', { name: 'Xem khung giờ' }))));
  }
  async function xacThucDat(sdt) {
    await h.go(page.locator('#sdt'), sdt);
    await cho('/api/otp', () => h.bam(page.getByRole('button', { name: 'Gửi OTP' })));
    await h.go(page.locator('#otp'), OTP);
    await cho('/api/xac-thuc', () => h.bam(page.getByRole('button', { name: 'Xác thực' })));
  }
  async function nhapBnMoi(hoTen, ngaySinh, gioiTinh) {
    await h.go(page.locator('#hoTen'), hoTen);
    await h.nhapNgay(page.locator('#ngaySinh'), ngaySinh);
    await h.chonSelect(page.locator('#gioiTinh'), gioiTinh);
  }
  async function bamDatLich() {
    await cho('/api/dat-lich', () => h.bam(page.getByRole('button', { name: 'Đặt lịch', exact: true })));
    await sleep(400);
  }
  async function xemLichCuaToi(sdt) {
    await h.go(page.locator('#sdt'), sdt);
    await cho('/api/otp', () => h.bam(page.getByRole('button', { name: 'Gửi OTP' })));
    await h.go(page.locator('#otp'), OTP);
    await cho('/api/lich-cua-toi', () => h.bam(page.getByRole('button', { name: 'Xem lịch hẹn' })));
  }
  async function moHopHuy(ma) {
    await h.bam(page.locator(`#ds button[data-ma="${ma}"]`), { sau: 700 });
  }
  async function dongYHuy() {
    await cho('/api/lich-cua-toi', () => h.bam(page.getByRole('button', { name: 'Đồng ý hủy' })));
  }
  async function xemDsBacSi(ck, bs, ngay) {
    await chonBsNgay(ck, bs, ngay, () => cho('/api/lich-bac-si', () => h.bam(page.getByRole('button', { name: 'Xem danh sách' }))));
  }
  async function locThongBao(ma) {
    await h.go(page.locator('#ma'), ma);
    await cho('/api/thong-bao', () => h.bam(page.getByRole('button', { name: 'Lọc', exact: true })));
  }
  async function xemKhungTrangThai(ck, bs, ngay) {
    await chonBsNgay(ck, bs, ngay, () => cho('/api/trang-thai/khung', () => h.bam(page.locator('#xem-khung'))));
  }
  const dongKhungTT = (gio) => page.locator('#khung tr', { has: page.locator('td:nth-child(2)', { hasText: gio }) });
  async function datDongHo(ymdThm, hienThi) {
    await h.nhapNgayGio(page.locator('#dh-moi'), ymdThm);
    await cho('/api/trang-thai', () => cho('/api/dong-ho', () => h.bam(page.locator('#dat-dh'), { sau: 0 })));
    await sleep(400);
    await kt(`đồng hồ hệ thống ${hienThi}`, page.locator('#kq'), coDu(hienThi));
  }

  return {
    checks, marks, cap, buoc, kt, coDu, nav, cho, ktTong, resetR0, trangThaiBanDau, khung, xemKhungGio, xacThucDat, nhapBnMoi,
    bamDatLich, xemLichCuaToi, moHopHuy, dongYHuy, xemDsBacSi, locThongBao, xemKhungTrangThai, dongKhungTT, datDongHo,
    setRec: (r) => { rec = r; },
  };
}

// ======================= Kich ban 4 ca =======================
const CA = {
  'TC-D01': {
    so: 1, ten: 'Bệnh nhân mới đặt lịch thành công', cn: 'CN-1 Đặt lịch khám', loai: 'Thành công của chức năng 1',
    yc: 'FR-01, FR-02, FR-03, FR-04, FR-07, FR-09; SC-01 luồng chính; BR-01, BR-06, BR-07, BR-08',
    tdk: 'R0 (reset dữ liệu mẫu). Đồng hồ 16/11/2026 08:00',
    dl: 'Da liễu · BS Đỗ Thanh Tâm · 19/11/2026 · 09:00 · SĐT 0912345678 · OTP 123456 · "Phạm Thị Dung" · 15/03/1995 · Nữ · "Nổi mẩn đỏ ở tay"',
    mong: ['B2: khung 09:00 "Còn chỗ"', 'B3: yêu cầu nhập thông tin bệnh nhân mới', 'B4: đặt thành công LH000005, "Đã xác nhận", BS Đỗ Thanh Tâm, Da liễu, Tại phòng khám, 19/11/2026 09:00',
      'B5: DS bác sĩ đúng 1 lịch 09:00 · LH000005 · Phạm Thị Dung', 'B6: đúng 1 thông báo "Xác nhận đặt lịch" của LH000005', 'B7: bệnh nhân 4, lịch hẹn 5, thông báo 6', 'B8: khung 09:00 "Hết chỗ"'],
    async run(c, page, h) {
      await c.resetR0();
      await c.trangThaiBanDau({ 'Bệnh nhân': 3, 'Lịch hẹn': 4, 'Thông báo': 5 });
      await c.buoc('Bước 1', 'Đặt lịch khám: Da liễu, BS Đỗ Thanh Tâm, 19/11/2026 → Xem khung giờ');
      await c.nav('Đặt lịch khám');
      await c.xemKhungGio('Da liễu', 'Đỗ Thanh Tâm', '2026-11-19');
      await c.buoc('Bước 2', 'Quan sát khung 09:00');
      await c.kt('khung 09:00 "Còn chỗ"', c.khung('09:00'), c.coDu('09:00', 'Còn chỗ'));
      await c.buoc('Bước 3', 'Bấm khung 09:00, nhập SĐT 0912345678 → Gửi OTP → 123456 → Xác thực');
      await h.bam(c.khung('09:00'), { sau: 900 });
      await c.xacThucDat('0912345678');
      await c.kt('yêu cầu nhập thông tin bệnh nhân mới (không hiện "Bệnh nhân cũ")', page.locator('#buoc2'), async (text) => {
        const moi = await page.locator('#bn-moi').isVisible(), cu = await page.locator('#bn-cu').isVisible();
        return { ok: moi && !cu, thucTe: moi && !cu ? 'hiện "Số điện thoại này chưa có hồ sơ. Nhập thông tin bệnh nhân", không có "Bệnh nhân cũ"' : `bn-moi=${moi}, bn-cu=${cu}` };
      });
      await c.buoc('Bước 4', 'Nhập Họ tên, Ngày sinh, Giới tính, Lý do → Đặt lịch');
      await c.nhapBnMoi('Phạm Thị Dung', '1995-03-15', 'Nữ');
      await h.go(page.locator('#lyDo'), 'Nổi mẩn đỏ ở tay');
      await c.bamDatLich();
      await c.kt('đặt thành công LH000005, Đã xác nhận, BS Đỗ Thanh Tâm, Da liễu, Tại phòng khám, 19/11/2026 09:00', page.locator('#kq'),
        c.coDu('Đặt lịch thành công', 'LH000005', 'Đã xác nhận', 'Đỗ Thanh Tâm', 'Da liễu', 'Tại phòng khám', '19/11/2026 09:00'), { giu: 3000 });
      await c.kt('phiếu hẹn ghi mã LH000005', page.locator('#phieu'), c.coDu('LH000005', 'Phạm Thị Dung', '19/11/2026'));
      await c.buoc('Bước 5', 'Danh sách lịch bác sĩ: BS Đỗ Thanh Tâm, 19/11/2026 → Xem danh sách');
      await c.nav('Danh sách lịch bác sĩ');
      await c.xemDsBacSi('Da liễu', 'Đỗ Thanh Tâm', '2026-11-19');
      await c.kt('đúng 1 lịch: 09:00 · LH000005 · Phạm Thị Dung', page.locator('#the-ds'), async (text) => {
        const rows = await page.locator('#ds tr').allInnerTexts();
        const ok = text.includes('Số lịch: 1') && rows.length === 1 && ['09:00', 'LH000005', 'Phạm Thị Dung'].every((s) => rows[0].includes(s));
        return { ok, thucTe: `${rows.length} dòng: ${rows.map((r) => r.replace(/\s+/g, ' ')).join(' | ')}` };
      });
      await c.buoc('Bước 6', 'Nhật ký thông báo: lọc mã LH000005');
      await c.nav('Nhật ký thông báo');
      await c.locThongBao('LH000005');
      await c.kt('đúng 1 thông báo "Xác nhận đặt lịch" có LH000005, Đỗ Thanh Tâm, Da liễu, Tại phòng khám, 19/11/2026 09:00', page.locator('#ds').locator('xpath=ancestor::div[contains(@class,"the")]'), async (text) => {
        const rows = await page.locator('#ds tr').allInnerTexts();
        const ok = rows.length === 1 && ['Xác nhận đặt lịch', 'LH000005', 'Đỗ Thanh Tâm', 'Da liễu', 'Tại phòng khám', '19/11/2026', '09:00'].every((s) => rows[0].includes(s));
        return { ok, thucTe: `${rows.length} thông báo: ${rows.map((r) => r.replace(/\s+/g, ' ').slice(0, 170)).join(' | ')}` };
      }, { giu: 3200 });
      await c.buoc('Bước 7', 'Trạng thái dữ liệu: xem số bệnh nhân, lịch hẹn, thông báo');
      await c.nav('Trạng thái dữ liệu');
      await c.ktTong({ 'Bệnh nhân': 4, 'Lịch hẹn': 5, 'Thông báo': 6 }, 'bệnh nhân 4, lịch hẹn 5, thông báo 6');
      await c.buoc('Bước 8', 'Quay lại Đặt lịch khám, xem khung giờ BS Đỗ Thanh Tâm 19/11/2026');
      await c.nav('Đặt lịch khám');
      await c.xemKhungGio('Da liễu', 'Đỗ Thanh Tâm', '2026-11-19');
      await c.kt('khung 09:00 "Hết chỗ"', c.khung('09:00'), c.coDu('09:00', 'Hết chỗ'));
    },
  },

  'TC-H01': {
    so: 2, ten: 'Hủy lịch thành công', cn: 'CN-2 Hủy lịch khám', loai: 'Thành công của chức năng 2',
    yc: 'FR-06, FR-04, FR-09, FR-02; SC-03 luồng 1a; BR-03, BR-08, BR-09',
    tdk: 'R0. Đồng hồ 16/11/2026 08:00. LH000001 "Đã xác nhận" (BS Lê Minh Hoàng, 18/11/2026 08:00, cách hiện tại 48 giờ)',
    dl: 'SĐT 0901000001 (Nguyễn Văn An) · OTP 123456 · LH000001',
    mong: ['B1: DS bác sĩ có LH000001 lúc 08:00', 'B2: LH000001 "Đã xác nhận" có nút Hủy lịch', 'B3: hộp xác nhận ghi LH000001, BS Lê Minh Hoàng, 18/11/2026 08:00',
      'B4: báo hủy thành công; LH000001 "Bệnh nhân hủy", không còn nút Hủy lịch', 'B5: DS bác sĩ 0 lịch', 'B6: khung 08:00 "Còn chỗ"',
      'B7: 2 thông báo của LH000001: "Xác nhận đặt lịch" + 1 "Hủy lịch bởi bệnh nhân"', 'B8: khung 08:00 đã đặt 0, hiệu lực 0; thông báo 6'],
    async run(c, page, h) {
      await c.resetR0();
      await c.trangThaiBanDau({ 'Bệnh nhân': 3, 'Lịch hẹn': 4, 'Thông báo': 5 },
        { ma: 'LH000001', moTa: 'LH000001 "Đã xác nhận", BS Lê Minh Hoàng, 18/11/2026 08:00', co: ['LH000001', 'Lê Minh Hoàng', '18/11/2026 08:00', 'Đã xác nhận'] });
      await c.buoc('Bước 1', 'Danh sách lịch bác sĩ: BS Lê Minh Hoàng, 18/11/2026');
      await c.nav('Danh sách lịch bác sĩ');
      await c.xemDsBacSi('Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18');
      await c.kt('có LH000001 lúc 08:00', page.locator('#ds tr', { hasText: 'LH000001' }), c.coDu('08:00', 'LH000001'));
      await c.buoc('Bước 2', 'Lịch hẹn của tôi: SĐT 0901000001 → Gửi OTP → 123456 → Xem lịch hẹn');
      await c.nav('Lịch hẹn của tôi');
      await c.xemLichCuaToi('0901000001');
      await c.kt('LH000001 "Đã xác nhận" kèm nút Hủy lịch', page.locator('#ds tr', { hasText: 'LH000001' }), c.coDu('LH000001', 'Đã xác nhận', 'Hủy lịch'));
      await c.buoc('Bước 3', 'Bấm Hủy lịch ở LH000001, đọc hộp xác nhận');
      await c.moHopHuy('LH000001');
      await c.kt('hộp xác nhận ghi LH000001, BS Lê Minh Hoàng, 18/11/2026 08:00', page.locator('.modal'), c.coDu('LH000001', 'Lê Minh Hoàng', '18/11/2026 08:00'), { giu: 2800 });
      await c.buoc('Bước 4', 'Bấm Đồng ý hủy');
      await c.dongYHuy();
      await c.kt('báo hủy thành công LH000001', page.locator('#kq'), c.coDu('Đã hủy lịch LH000001', 'Bệnh nhân hủy'));
      await c.kt('LH000001 "Bệnh nhân hủy", không còn nút Hủy lịch', page.locator('#ds tr', { hasText: 'LH000001' }), async (text) => {
        const nut = await page.locator('#ds tr', { hasText: 'LH000001' }).locator('button').count();
        return { ok: text.includes('Bệnh nhân hủy') && nut === 0, thucTe: `${text}; số nút trên dòng: ${nut}` };
      });
      await c.buoc('Bước 5', 'Danh sách lịch bác sĩ: BS Lê Minh Hoàng, 18/11/2026');
      await c.nav('Danh sách lịch bác sĩ');
      await c.xemDsBacSi('Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18');
      await c.kt('không còn LH000001 (0 lịch)', page.locator('#the-ds'), async (text) => ({
        ok: text.includes('Số lịch: 0') && !text.includes('LH000001'), thucTe: text.slice(0, 140),
      }));
      await c.buoc('Bước 6', 'Đặt lịch khám: xem khung BS Lê Minh Hoàng 18/11/2026');
      await c.nav('Đặt lịch khám');
      await c.xemKhungGio('Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18');
      await c.kt('khung 08:00 "Còn chỗ"', c.khung('08:00'), c.coDu('08:00', 'Còn chỗ'));
      await c.buoc('Bước 7', 'Nhật ký thông báo: lọc LH000001');
      await c.nav('Nhật ký thông báo');
      await c.locThongBao('LH000001');
      await c.kt('2 thông báo: "Xác nhận đặt lịch" và 1 "Hủy lịch bởi bệnh nhân" có LH000001, Lê Minh Hoàng, Nội tổng quát, 18/11/2026 08:00',
        page.locator('#ds').locator('xpath=ancestor::div[contains(@class,"the")]'), async () => {
          const rows = (await page.locator('#ds tr').allInnerTexts()).map((r) => r.replace(/\s+/g, ' '));
          const xn = rows.filter((r) => r.includes('Xác nhận đặt lịch')), huy = rows.filter((r) => r.includes('Hủy lịch bởi bệnh nhân'));
          const ok = rows.length === 2 && xn.length === 1 && huy.length === 1 &&
            ['LH000001', 'Lê Minh Hoàng', 'Nội tổng quát', '18/11/2026', '08:00'].every((s) => huy[0].includes(s));
          return { ok, thucTe: `${rows.length} thông báo: ${rows.map((r) => r.slice(0, 120)).join(' | ')}` };
        }, { giu: 3200 });
      await c.buoc('Bước 8', 'Trạng thái dữ liệu: khung BS Lê Minh Hoàng 18/11/2026 và số thông báo');
      await c.nav('Trạng thái dữ liệu');
      await c.ktTong({ 'Thông báo': 6 }, 'thông báo 6');
      await c.xemKhungTrangThai('Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18');
      await c.kt('khung 08:00: số chỗ đã đặt 0, số lịch hiệu lực 0', c.dongKhungTT('08:00'), async () => {
        const td = await c.dongKhungTT('08:00').locator('td').allInnerTexts();
        return { ok: td[5] === '0' && td[6] === '0', thucTe: `đã đặt ${td[5]}, hiệu lực ${td[6]}, giới hạn ${td[4]}, ${td[7]}` };
      });
    },
  },

  'TC-H03': {
    so: 3, ten: 'Hủy khi còn dưới 24 giờ bị từ chối', cn: 'CN-2 Hủy lịch khám', loai: 'Ngoại lệ / bị từ chối theo quy tắc nghiệp vụ',
    yc: 'FR-06; SC-03 luồng 2a; BR-03; ASM-18',
    tdk: 'R0, sau đó đặt đồng hồ 16/11/2026 08:01. LH000002 (Trần Thị Bình, BS Lê Minh Hoàng, 17/11/2026 08:00) còn 23 giờ 59 phút',
    dl: 'SĐT 0901000002 · OTP 123456 · LH000002',
    mong: ['B1: báo "Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ"', 'B2: LH000002 vẫn "Đã xác nhận"', 'B3: DS bác sĩ vẫn có LH000002 lúc 08:00',
      'B4: chỉ 1 thông báo "Xác nhận đặt lịch", không có thông báo hủy'],
    async run(c, page, h) {
      await c.resetR0();
      await c.buoc('Tiền điều kiện', 'Đặt đồng hồ hệ thống 16/11/2026 08:01 → Đặt đồng hồ');
      await c.datDongHo('2026-11-16T08:01', '16/11/2026 08:01');
      await c.trangThaiBanDau({ 'Bệnh nhân': 3, 'Lịch hẹn': 4, 'Thông báo': 5 },
        { ma: 'LH000002', moTa: 'LH000002 "Đã xác nhận", Trần Thị Bình, 17/11/2026 08:00', co: ['LH000002', 'Trần Thị Bình', '17/11/2026 08:00', 'Đã xác nhận'] });
      await c.buoc('Bước 1', 'Lịch hẹn của tôi: SĐT 0901000002 → Xem lịch hẹn → Hủy lịch LH000002 → Đồng ý hủy');
      await c.nav('Lịch hẹn của tôi');
      await c.xemLichCuaToi('0901000002');
      await c.moHopHuy('LH000002');
      await sleep(800);
      await c.dongYHuy();
      await c.kt('báo "Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ"', page.locator('#kq'), c.coDu('Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ'), { giu: 3000 });
      await c.buoc('Bước 2', 'Xem lại danh sách lịch của bệnh nhân');
      await c.kt('LH000002 vẫn "Đã xác nhận"', page.locator('#ds tr', { hasText: 'LH000002' }), c.coDu('LH000002', 'Đã xác nhận'));
      await c.buoc('Bước 3', 'Danh sách lịch bác sĩ: BS Lê Minh Hoàng, 17/11/2026');
      await c.nav('Danh sách lịch bác sĩ');
      await c.xemDsBacSi('Nội tổng quát', 'Lê Minh Hoàng', '2026-11-17');
      await c.kt('vẫn có LH000002 lúc 08:00', page.locator('#the-ds'), async (text) => {
        const rows = await page.locator('#ds tr', { hasText: 'LH000002' }).allInnerTexts();
        return { ok: rows.length === 1 && rows[0].includes('08:00'), thucTe: text.slice(0, 150) };
      });
      await c.buoc('Bước 4', 'Nhật ký thông báo: lọc LH000002');
      await c.nav('Nhật ký thông báo');
      await c.locThongBao('LH000002');
      await c.kt('chỉ 1 thông báo "Xác nhận đặt lịch", không có thông báo hủy', page.locator('#ds').locator('xpath=ancestor::div[contains(@class,"the")]'), async () => {
        const rows = (await page.locator('#ds tr').allInnerTexts()).map((r) => r.replace(/\s+/g, ' '));
        const ok = rows.length === 1 && rows[0].includes('Xác nhận đặt lịch') && !rows.some((r) => r.includes('Hủy lịch bởi'));
        return { ok, thucTe: `${rows.length} thông báo: ${rows.map((r) => r.slice(0, 120)).join(' | ')}` };
      }, { giu: 3000 });
    },
  },

  'TC-LQ01': {
    so: 4, ten: 'Đặt → hết chỗ → hủy → người khác đặt lại được', cn: 'Liên quan cả hai chức năng', loai: 'Liên quan cả hai chức năng (dữ liệu dùng chung: khung giờ)',
    yc: 'FR-01, FR-02, FR-03, FR-04, FR-06, FR-09; SC-01, SC-02, SC-03 1a; BR-01, BR-08, BR-09',
    tdk: 'R0. Đồng hồ 16/11/2026 08:00',
    dl: 'Da liễu · BS Đỗ Thanh Tâm · 20/11/2026 · 14:00. P1 (mới): 0933000001, "Ngô Minh Khoa", 07/07/1992, Nam. P2: BN02 0901000002 (Trần Thị Bình). OTP 123456',
    mong: ['B1: P1 đặt thành công LH000005', 'B2: khung 14:00 "Hết chỗ", không chọn được', 'B3: P1 hủy → LH000005 "Bệnh nhân hủy"', 'B4: khung 14:00 "Còn chỗ"',
      'B5: P2 đặt thành công LH000006', 'B6: DS bác sĩ đúng 1 lịch 14:00 · LH000006 · Trần Thị Bình',
      'B7: khung 14:00 đã đặt 1 = hiệu lực 1 ≤ giới hạn 1; LH000005 "Bệnh nhân hủy", LH000006 "Đã xác nhận"; thông báo 8'],
    async run(c, page, h) {
      await c.resetR0();
      await c.trangThaiBanDau({ 'Bệnh nhân': 3, 'Lịch hẹn': 4, 'Thông báo': 5 });
      await c.buoc('Bước 1', 'P1 (bệnh nhân mới) đặt khung BS Đỗ Thanh Tâm 20/11/2026 14:00');
      await c.nav('Đặt lịch khám');
      await c.xemKhungGio('Da liễu', 'Đỗ Thanh Tâm', '2026-11-20');
      await c.kt('trước khi đặt: khung 14:00 "Còn chỗ"', c.khung('14:00'), c.coDu('14:00', 'Còn chỗ'), { giu: 1600 });
      await h.bam(c.khung('14:00'), { sau: 900 });
      await c.xacThucDat('0933000001');
      await c.nhapBnMoi('Ngô Minh Khoa', '1992-07-07', 'Nam');
      await c.bamDatLich();
      await c.kt('P1 đặt thành công LH000005', page.locator('#kq'), c.coDu('Đặt lịch thành công', 'LH000005', 'Ngô Minh Khoa', '20/11/2026 14:00'), { giu: 2800 });
      await c.buoc('Bước 2', 'Vai P2: bấm Xem khung giờ BS Đỗ Thanh Tâm 20/11/2026');
      await c.cho('/api/khung-gio', () => h.bam(page.getByRole('button', { name: 'Xem khung giờ' })));
      await c.kt('khung 14:00 "Hết chỗ", không chọn được', c.khung('14:00'), async (text) => {
        const tat = await c.khung('14:00').isDisabled();
        return { ok: text.includes('Hết chỗ') && tat, thucTe: `${text}${tat ? ' (nút bị vô hiệu)' : ' (vẫn bấm được)'}` };
      });
      await c.buoc('Bước 3', 'P1 vào Lịch hẹn của tôi: hủy LH000005 → Đồng ý hủy');
      await c.nav('Lịch hẹn của tôi');
      await c.xemLichCuaToi('0933000001');
      await c.moHopHuy('LH000005');
      await sleep(600);
      await c.dongYHuy();
      await c.kt('LH000005 "Bệnh nhân hủy"', page.locator('#ds tr', { hasText: 'LH000005' }), c.coDu('LH000005', 'Bệnh nhân hủy'));
      await c.buoc('Bước 4', 'Xem lại khung giờ BS Đỗ Thanh Tâm 20/11/2026');
      await c.nav('Đặt lịch khám');
      await c.xemKhungGio('Da liễu', 'Đỗ Thanh Tâm', '2026-11-20');
      await c.kt('khung 14:00 "Còn chỗ"', c.khung('14:00'), c.coDu('14:00', 'Còn chỗ'));
      await c.buoc('Bước 5', 'P2 (Trần Thị Bình, 0901000002) đặt khung 14:00');
      await h.bam(c.khung('14:00'), { sau: 900 });
      await c.xacThucDat('0901000002');
      await c.kt('nhận ra bệnh nhân cũ Trần Thị Bình', page.locator('#bn-cu'), c.coDu('Bệnh nhân cũ', 'Trần Thị Bình'), { giu: 1600 });
      await c.bamDatLich();
      await c.kt('P2 đặt thành công LH000006', page.locator('#kq'), c.coDu('Đặt lịch thành công', 'LH000006', 'Trần Thị Bình', '20/11/2026 14:00'), { giu: 2800 });
      await c.buoc('Bước 6', 'Danh sách lịch bác sĩ: BS Đỗ Thanh Tâm, 20/11/2026');
      await c.nav('Danh sách lịch bác sĩ');
      await c.xemDsBacSi('Da liễu', 'Đỗ Thanh Tâm', '2026-11-20');
      await c.kt('đúng 1 lịch: 14:00 · LH000006 · Trần Thị Bình', page.locator('#the-ds'), async (text) => {
        const rows = await page.locator('#ds tr').allInnerTexts();
        const ok = text.includes('Số lịch: 1') && rows.length === 1 && ['14:00', 'LH000006', 'Trần Thị Bình'].every((s) => rows[0].includes(s));
        return { ok, thucTe: `${rows.length} dòng: ${rows.map((r) => r.replace(/\s+/g, ' ')).join(' | ')}` };
      });
      await c.buoc('Bước 7', 'Trạng thái dữ liệu: khung BS Đỗ Thanh Tâm 20/11/2026, bảng Lịch hẹn, số thông báo');
      await c.nav('Trạng thái dữ liệu');
      await c.ktTong({ 'Lịch hẹn': 6, 'Thông báo': 8 }, 'lịch hẹn 6, thông báo 8 (5 + đặt P1 + hủy P1 + đặt P2)');
      await c.xemKhungTrangThai('Da liễu', 'Đỗ Thanh Tâm', '2026-11-20');
      await c.kt('khung 14:00: đã đặt 1 = hiệu lực 1, không vượt giới hạn 1', c.dongKhungTT('14:00'), async () => {
        const td = await c.dongKhungTT('14:00').locator('td').allInnerTexts();
        return { ok: td[4] === '1' && td[5] === '1' && td[6] === '1', thucTe: `giới hạn ${td[4]}, đã đặt ${td[5]}, hiệu lực ${td[6]}, ${td[7]}` };
      });
      await c.kt('LH000005 "Bệnh nhân hủy"', page.locator('#lich tr', { hasText: 'LH000005' }), c.coDu('LH000005', 'Ngô Minh Khoa', 'Bệnh nhân hủy'), { giu: 1800 });
      await c.kt('LH000006 "Đã xác nhận"', page.locator('#lich tr', { hasText: 'LH000006' }), c.coDu('LH000006', 'Trần Thị Bình', 'Đã xác nhận'), { giu: 1800 });
    },
  },
};

function theMoDau(id, d, info, env) {
  return `<div class="eb">BT09 · Nhóm 04 · Clip ${d.so} · ${esc(d.loai)}</div>
  <h1>${id} · ${esc(d.ten)}</h1>
  <div class="meta"><span>Phiên bản app <b>${esc(info.version)}</b></span><span>Chức năng: <b>${esc(d.cn)}</b></span>
    <span>Môi trường: ${esc(env)}</span><span>Ngày quay: ${esc(new Date().toLocaleDateString('vi-VN'))}</span>
    <span>Đặc tả căn cứ: v1.0</span><span>Thực thi: thao tác tự động bằng kịch bản (Playwright)</span></div>
  <div class="g">
    <div class="bx"><h3>Yêu cầu liên quan</h3>${esc(d.yc)}<h3 style="margin-top:8px">Tiền điều kiện</h3>${esc(d.tdk)}<h3 style="margin-top:8px">Dữ liệu kiểm thử</h3>${esc(d.dl)}</div>
    <div class="bx"><h3>Kết quả mong đợi</h3><ul>${d.mong.map((m) => `<li>${esc(m)}</li>`).join('')}</ul></div>
  </div>`;
}

function theKetLuan(id, d, info, checks) {
  const dat = checks.length && checks.every((x) => x.ok);
  const nho = checks.length > 10 ? ' nho' : '';
  return `<div class="dau"><div><div class="eb">${id} · Phiên bản app ${esc(info.version)} · Đối chiếu kết quả thực tế</div>
  <h1>${esc(d.ten)}</h1></div><div class="v ${dat ? 'pass' : 'fail'}">Kết luận: ${dat ? 'ĐẠT' : 'KHÔNG ĐẠT'}</div></div>
  <div class="bx${nho}"><table><tr><th>#</th><th>Kết quả mong đợi</th><th>Thực tế quan sát</th><th></th></tr>
  ${checks.map((x, i) => `<tr><td>${i + 1}</td><td>${esc(x.moTa)}</td><td>${esc(x.thucTe.length > 100 ? x.thucTe.slice(0, 98) + '…' : x.thucTe)}</td><td class="${x.ok ? 'pass' : 'fail'}">${x.ok ? '✔' : '✘'}</td></tr>`).join('')}
  </table></div>`;
}

async function quayMotCa(id, env) {
  const d = CA[id];
  const { browser, page } = await L.moTrinhDuyet();
  const h = L.taoNguoiThao(page);
  const info = await (await fetch(BASE + '/api/info')).json();
  const c = taoCa(page, h, { ...d, id }, info);
  await page.goto(BASE + '/trang-thai.html');
  await page.waitForLoadState('networkidle');
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate((html) => window.__rec.card(html), theMoDau(id, d, info, env));
  await sleep(500);
  const ten = `BT09_Nhom04_Clip${d.so}_${id}_v${info.version}`;
  const rec = await L.batDauGhi(page, path.join('frames', id));
  c.setRec(rec);
  c.marks.push({ t: 0, buoc: 'Mở đầu', mota: 'Mã test case, phiên bản app, kết quả mong đợi' });
  await sleep(14000);
  await page.evaluate(() => window.__rec.hideCard());
  await sleep(700);
  await d.run(c, page, h);
  c.marks.push({ t: rec.now(), buoc: 'Kết luận', mota: 'Bảng đối chiếu và kết luận' });
  await page.evaluate(() => window.__rec.caption(''));
  await page.evaluate((html) => window.__rec.card(html), theKetLuan(id, d, info, c.checks));
  await sleep(9000);
  const r = await rec.dung();
  await browser.close();
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const out = path.join(OUT_DIR, ten + '.mp4');
  L.maHoa(r, out, rec.t0);
  const ket = { id, ten: ten + '.mp4', version: info.version, env, dat: c.checks.every((x) => x.ok), checks: c.checks, marks: c.marks, thoiLuong: r.tEnd - rec.t0 };
  fs.writeFileSync(path.join('frames', id + '.json'), JSON.stringify(ket, null, 2));
  console.log(`${id}: ${ket.dat ? 'ĐẠT' : 'KHÔNG ĐẠT'} · ${mmss(ket.thoiLuong)} · ${out}`);
  for (const x of c.checks) if (!x.ok) console.log('  ✘', x.moTa, '→', x.thucTe);
  return ket;
}

(async () => {
  const arg = process.argv[2] || 'all';
  const ids = arg === 'all' ? Object.keys(CA) : arg.split(',');
  const { browser } = await L.moTrinhDuyet();
  const env = `Windows 11 · Chrome ${browser.version().split('.')[0]} · Node ${process.version} · ${BASE}`;
  await browser.close();
  for (const id of ids) await quayMotCa(id, env);
})().catch((e) => { console.error(e); process.exit(1); });
