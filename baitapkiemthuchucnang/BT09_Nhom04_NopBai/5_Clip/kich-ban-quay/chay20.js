// Chay tu dong 20 test case con lai (khong quay clip), chup anh minh chung moi diem doi chieu.
// node chay20.js <thu-muc-anh> [TC-D02,TC-D03,...]
const { chromium } = require('playwright-core');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const BASE = 'http://localhost:3000';
const APP = String.raw`C:\Documents\3. Thirdyear\NMCNPM\baitapkiemthuchucnang\app`;
const ANH = path.resolve(process.argv[2] || 'anh');
const OTP = '123456';
const MSG = {
  SDT: 'Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 0', OTP: 'Mã OTP không đúng',
  KLV: 'Bác sĩ không làm việc vào ngày này', HAN_DAT: 'Chỉ nhận đặt lịch trước ít nhất 24 giờ và không quá 14 ngày',
  HET_CHO: 'Khung giờ đã hết chỗ', TRUNG: 'Bạn đã có lịch khác vào cùng thời điểm', CUNG_BS: 'Bạn đã có lịch với bác sĩ này trong ngày',
  HAN_HUY: 'Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ', KHONG_CO: 'Không có lịch hẹn nào',
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const gon = (s) => String(s || '').replace(/\s+/g, ' ').trim();
const coMaLich = (s) => /LH\d{6}/.test(s);

let ctx, checks, tcId, nShot;

async function ck(p, loc, buoc, moTa, ok, thucTe) {
  ok = !!ok;
  const f = `${tcId}_${String(++nShot).padStart(2, '0')}.jpg`;
  await p.bringToFront();
  await sleep(150);
  try { if (loc) await loc.first().scrollIntoViewIfNeeded({ timeout: 2000 }); } catch {}
  await p.screenshot({ path: path.join(ANH, f), type: 'jpeg', quality: 80, timeout: 10000 });
  checks.push({ buoc, moTa, ok, thucTe: gon(thucTe), anh: f });
  console.log(`  ${ok ? '✔' : '✘'} ${buoc}: ${moTa} → ${gon(thucTe).slice(0, 140)}`);
}

async function trang(p, duong) {
  if (new URL(p.url() === 'about:blank' ? BASE : p.url()).pathname !== duong || true) {
    await p.goto(BASE + duong);
    await p.waitForLoadState('networkidle');
  }
}
const cho = async (p, part, fn) => { const [r] = await Promise.all([p.waitForResponse((x) => x.url().includes(part)), fn()]); await sleep(250); return r; };
async function chon(p, sel, chu) {
  await p.waitForFunction(([s, c]) => [...document.querySelectorAll(s + ' option')].some((o) => o.textContent.includes(c)), [sel, chu]);
  const label = (await p.locator(sel + ' option').allTextContents()).find((t) => t.includes(chu));
  await p.selectOption(sel, { label });
}
async function chonBsNgay(p, ck_, bs, ngay) { await chon(p, '#ck', ck_); await chon(p, '#bs', bs); await p.fill('#ngay', ngay); }

async function r0(p) {
  await trang(p, '/trang-thai.html');
  p.once('dialog', (d) => d.accept());
  await cho(p, '/api/reset', () => p.click('#reset'));
  await p.waitForFunction(() => (document.querySelector('#kq')?.textContent || '').includes('Đã reset'));
}
async function datDongHo(p, v) {
  await trang(p, '/trang-thai.html');
  await p.fill('#dh-moi', v);
  await cho(p, '/api/dong-ho', () => p.click('#dat-dh'));
  await p.waitForFunction(() => (document.querySelector('#kq')?.textContent || '').includes('Đã đặt đồng hồ'));
  return gon(await p.locator('#kq').innerText());
}
async function trangThai(p) {
  await trang(p, '/trang-thai.html');
  await p.waitForFunction(() => document.querySelectorAll('#tong > div').length > 0);
  const tong = await p.evaluate(() => Object.fromEntries([...document.querySelectorAll('#tong > div')].map((d) => [d.firstChild.textContent.trim(), +d.querySelector('b').textContent])));
  const lich = (await p.locator('#lich tr').allInnerTexts()).map(gon);
  return { tong, lich, s: `Bệnh nhân ${tong['Bệnh nhân']}, Lịch hẹn ${tong['Lịch hẹn']}, Thông báo ${tong['Thông báo']}` };
}
async function khungTT(p, ck_, bs, ngay, gio) {
  await trang(p, '/trang-thai.html');
  await chonBsNgay(p, ck_, bs, ngay);
  await cho(p, '/api/trang-thai/khung', () => p.click('#xem-khung'));
  const td = await p.locator('#khung tr', { has: p.locator('td:nth-child(2)', { hasText: gio }) }).locator('td').allInnerTexts();
  return { gioiHan: td[4], daDat: td[5], hieuLuc: td[6], khop: td[7], s: `${gio}: giới hạn ${td[4]}, đã đặt ${td[5]}, hiệu lực ${td[6]}, ${td[7]}` };
}
async function xemKhung(p, ck_, bs, ngay) {
  await trang(p, '/dat-lich.html');
  await chonBsNgay(p, ck_, bs, ngay);
  await cho(p, '/api/khung-gio', () => p.click('#xem'));
  return dsKhung(p);
}
async function dsKhung(p) {
  const ds = await p.evaluate(() => [...document.querySelectorAll('#luoi button.khung')].map((b) => {
    const gio = b.querySelector('b').textContent; return { gio, tt: b.textContent.replace(gio, '').trim(), tat: b.disabled };
  }));
  const luoi = gon(await p.locator('#luoi').innerText());
  const theo = Object.fromEntries(ds.map((k) => [k.gio, k.tt]));
  const dem = {}; ds.forEach((k) => (dem[k.tt] = (dem[k.tt] || 0) + 1));
  const tom = ds.length ? `${ds.length} khung (${Object.entries(dem).map(([k, v]) => `${v} "${k}"`).join(', ')})` : luoi;
  return { ds, theo, luoi, tom };
}
async function chonKhung(p, gio) { await p.locator('#luoi button.khung', { hasText: gio }).click(); await sleep(200); }
async function xacThuc(p, sdt, otp = OTP) {
  await p.fill('#sdt', sdt);
  await cho(p, '/api/otp', () => p.click('#gui-otp'));
  await p.fill('#otp', otp);
  await cho(p, '/api/xac-thuc', () => p.click('#xac-thuc'));
}
async function datLich(p) {
  await cho(p, '/api/dat-lich', () => p.click('#dat'));
  await sleep(700);
  const kq = gon(await p.locator('#kq').innerText());
  const loi = await p.evaluate(() => Object.fromEntries([...document.querySelectorAll('.loi-truong')].map((e) => [e.dataset.truong, e.textContent.trim()]).filter(([, v]) => v)));
  return { kq, loi, flag: Object.keys(loi).sort().join(','), s: kq + (Object.keys(loi).length ? ' | lỗi trường: ' + Object.entries(loi).map(([k, v]) => `${k}: ${v}`).join('; ') : '') };
}
async function nhapBn(p, hoTen, ngaySinh, gioiTinh) {
  await p.fill('#hoTen', hoTen); await p.fill('#ngaySinh', ngaySinh); await p.selectOption('#gioiTinh', { value: gioiTinh });
}
async function lichCuaToi(p, sdt, otp = OTP) {
  await trang(p, '/lich-cua-toi.html');
  await p.fill('#sdt', sdt);
  await cho(p, '/api/otp', () => p.click('#gui-otp'));
  await p.fill('#otp', otp);
  await cho(p, '/api/lich-cua-toi', () => p.click('#xem'));
}
const dongLich = (p, ma) => p.locator('#ds tr', { hasText: ma });
async function huy(p, ma, dongY = true) {
  await dongLich(p, ma).locator('button').click();
  await p.waitForSelector('#modal:not([hidden])');
  const nd = gon(await p.locator('#modal-nd').innerText());
  if (dongY) await cho(p, '/api/lich-cua-toi', () => p.click('#dong-y'));
  else { await p.click('#khong'); await sleep(300); }
  return { nd, kq: gon(await p.locator('#kq').innerText()), kqHien: await p.locator('#kq').isVisible() };
}
async function dsBacSi(p, ck_, bs, ngay) {
  await trang(p, '/bac-si.html');
  await chonBsNgay(p, ck_, bs, ngay);
  await cho(p, '/api/lich-bac-si', () => p.click('#xem'));
  const tieuDe = gon(await p.locator('#tieu-de').innerText());
  const rows = (await p.locator('#ds tr').allInnerTexts()).map(gon).filter((r) => r !== 'Không có lịch nào');
  return { tieuDe, rows, s: `${tieuDe} | ${rows.join(' | ') || 'Không có lịch nào'}` };
}
async function thongBao(p, ma) {
  await trang(p, '/thong-bao.html');
  await p.fill('#ma', ma);
  await cho(p, '/api/thong-bao', () => p.click('#loc'));
  const rows = (await p.locator('#ds tr').allInnerTexts()).map(gon).filter((r) => r !== 'Không có thông báo');
  return { rows, s: `${rows.length} thông báo: ${rows.map((r) => r.slice(0, 110)).join(' | ')}` };
}
const chiCon = (k, gio, ttGio, ttKhac) => k.ds.length === 12 && k.theo[gio] === ttGio && k.ds.filter((x) => x.gio !== gio).every((x) => x.tt === ttKhac);
const tatCa = (k, tt) => k.ds.length === 12 && k.ds.every((x) => x.tt === tt);

// ======================= 20 test case =======================
const TC = {
  async 'TC-D02'(p, p2) {
    await r0(p);
    await xemKhung(p, 'Răng Hàm Mặt', 'Vũ Ngọc Lan', '2026-11-21'); await chonKhung(p, '08:00'); await xacThuc(p, '0901000003');
    const cu = gon(await p.locator('#bn-cu').innerText()), cuHien = await p.locator('#bn-cu').isVisible(), oMoi = await p.locator('#hoTen').isVisible();
    await ck(p, p.locator('#buoc2'), 'B2', 'hiện "Bệnh nhân cũ" Lê Văn Cường, 03/01/1978, Nam; không có ô nhập Họ tên, Ngày sinh, Giới tính',
      cuHien && !oMoi && ['Bệnh nhân cũ', 'Lê Văn Cường', '03/01/1978', 'Nam'].every((s) => cu.includes(s)), `${cu}; ô nhập bệnh nhân mới: ${oMoi ? 'có' : 'không'}`);
    const d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B3', 'đặt thành công, mã LH000005', d.kq.includes('Đặt lịch thành công') && d.kq.includes('LH000005'), d.s);
    const t = await trangThai(p2);
    const cuong = t.lich.filter((r) => r.includes('Lê Văn Cường') && r.includes('Đã xác nhận'));
    await ck(p2, p2.locator('#lich'), 'B4', 'số bệnh nhân vẫn 3; LH000005 thuộc BN03; BN03 có 2 lịch "Đã xác nhận" (LH000004, LH000005)',
      t.tong['Bệnh nhân'] === 3 && cuong.length === 2 && cuong.some((r) => r.includes('LH000004')) && cuong.some((r) => r.includes('LH000005')),
      `${t.s}; lịch của Lê Văn Cường: ${cuong.map((r) => r.slice(0, 60)).join(' | ')}`);
  },

  async 'TC-D03'(p, p2) {
    await r0(p);
    await xemKhung(p, 'Da liễu', 'Đỗ Thanh Tâm', '2026-11-19'); await chonKhung(p, '08:00'); await xacThuc(p, '0912000001');
    await ck(p, p.locator('#bn-moi'), 'B1', 'hệ thống yêu cầu thông tin bệnh nhân mới', await p.locator('#bn-moi').isVisible(), (await p.locator('#bn-moi').isVisible()) ? 'hiện ô nhập Họ tên, Ngày sinh, Giới tính' : 'không hiện');
    await nhapBn(p, '', '', '');
    let d = await datLich(p);
    await ck(p, p.locator('#buoc2'), 'B2', 'báo lỗi nêu đủ 3 trường Họ tên, Ngày sinh, Giới tính; không có mã lịch', d.flag === 'gioiTinh,hoTen,ngaySinh' && !coMaLich(d.kq), d.s);
    await nhapBn(p, 'Hồ Văn Em', '2000-01-01', '');
    d = await datLich(p);
    const kqb = d.kq.toLowerCase();
    await ck(p, p.locator('#buoc2'), 'B3', 'báo lỗi chỉ nêu Giới tính', d.flag === 'gioiTinh' && !kqb.includes('họ tên') && !kqb.includes('ngày sinh') && !coMaLich(d.kq), d.s);
    await nhapBn(p, '   ', '2000-01-01', 'Nam');
    d = await datLich(p);
    const kqc = d.kq.toLowerCase();
    await ck(p, p.locator('#buoc2'), 'B4', 'báo lỗi chỉ nêu Họ tên', d.flag === 'hoTen' && !kqc.includes('giới tính') && !kqc.includes('ngày sinh') && !coMaLich(d.kq), d.s);
    let t = await trangThai(p2);
    await ck(p2, p2.locator('#tong'), 'B5', 'bệnh nhân 3, lịch hẹn 4, thông báo 5 (không đổi)', t.tong['Bệnh nhân'] === 3 && t.tong['Lịch hẹn'] === 4 && t.tong['Thông báo'] === 5, t.s);
    await nhapBn(p, 'Hồ Văn Em', '2000-01-01', 'Nam');
    d = await datLich(p);
    t = await trangThai(p2);
    await ck(p, p.locator('#kq'), 'B6', 'đặt thành công LH000005; bệnh nhân 4', d.kq.includes('Đặt lịch thành công') && d.kq.includes('LH000005') && t.tong['Bệnh nhân'] === 4, `${d.kq.slice(0, 90)}; ${t.s}`);
  },

  async 'TC-D04'(p, p2) {
    await r0(p);
    await xemKhung(p, 'Da liễu', 'Đỗ Thanh Tâm', '2026-11-19'); await chonKhung(p, '08:00');
    for (const [b, sdt] of [['B1', '090100000'], ['B2', '09010000ab']]) {
      await p.fill('#sdt', sdt);
      await cho(p, '/api/otp', () => p.click('#gui-otp'));
      const m = gon(await p.locator('#msg-otp').innerText());
      await ck(p, p.locator('#msg-otp'), b, `SĐT ${sdt}: báo "${MSG.SDT}"; không hiện mã OTP`, m.includes(MSG.SDT) && !m.includes('Mã OTP (giả lập)'), m);
    }
    await xacThuc(p, '0912000002');
    await ck(p, p.locator('#bn-moi'), 'B3', 'xác thực thành công, yêu cầu thông tin bệnh nhân mới', await p.locator('#bn-moi').isVisible(), gon(await p.locator('#msg-otp').innerText()));
    await nhapBn(p, 'Hồ Văn Em', '2026-11-17', 'Nam');
    let d = await datLich(p);
    await ck(p, p.locator('#buoc2'), 'B4', 'báo ngày sinh không được sau ngày hiện tại; không tạo lịch', d.flag === 'ngaySinh' && !coMaLich(d.kq), d.s);
    await nhapBn(p, 'A', '2000-01-01', 'Nam');
    d = await datLich(p);
    await ck(p, p.locator('#buoc2'), 'B5', 'báo họ tên phải từ 2 đến 100 ký tự; không tạo lịch', d.flag === 'hoTen' && /2/.test(d.loi.hoTen || '') && /100/.test(d.loi.hoTen || '') && !coMaLich(d.kq), d.s);
    const t = await trangThai(p2);
    await ck(p2, p2.locator('#tong'), 'B6', 'bệnh nhân 3, lịch hẹn 4, thông báo 5', t.tong['Bệnh nhân'] === 3 && t.tong['Lịch hẹn'] === 4 && t.tong['Thông báo'] === 5, t.s);
  },

  async 'TC-D05'(p, p2) {
    await r0(p);
    await xemKhung(p, 'Da liễu', 'Đỗ Thanh Tâm', '2026-11-19'); await chonKhung(p, '08:00');
    await xacThuc(p, '0901000001', '654321');
    const m = gon(await p.locator('#msg-otp').innerText());
    await ck(p, p.locator('#msg-otp'), 'B1', `báo "${MSG.OTP}"`, m.includes(MSG.OTP), m);
    const cu = await p.locator('#bn-cu').isVisible(), nut = await p.locator('#dat').isVisible();
    await ck(p, p.locator('#buoc2'), 'B2', 'không hiện "Bệnh nhân cũ", không đặt được lịch', !cu && !nut, `"Bệnh nhân cũ": ${cu ? 'hiện' : 'không hiện'}; nút Đặt lịch: ${nut ? 'hiện' : 'không hiện'}`);
    const t = await trangThai(p2);
    await ck(p2, p2.locator('#tong'), 'B3', 'lịch hẹn 4', t.tong['Lịch hẹn'] === 4, t.s);
  },

  async 'TC-D06'(p) {
    await r0(p);
    let k = await xemKhung(p, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18');
    await ck(p, p.locator('#the-khung'), 'B1', 'BS01 18/11: 12 khung; 08:00 "Hết chỗ"; 11 khung còn lại "Còn chỗ"', chiCon(k, '08:00', 'Hết chỗ', 'Còn chỗ'), `${k.tom}; 08:00 ${k.theo['08:00']}`);
    k = await xemKhung(p, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-17');
    await ck(p, p.locator('#the-khung'), 'B2', 'BS01 17/11: 08:00 "Hết chỗ"; 11 khung còn lại "Còn chỗ"', chiCon(k, '08:00', 'Hết chỗ', 'Còn chỗ'), `${k.tom}; 08:00 ${k.theo['08:00']}`);
    k = await xemKhung(p, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-16');
    await ck(p, p.locator('#the-khung'), 'B3', 'BS01 16/11: cả 12 khung "Ngoài thời hạn đặt", không bấm chọn được', tatCa(k, 'Ngoài thời hạn đặt') && k.ds.every((x) => x.tat), `${k.tom}; bị vô hiệu: ${k.ds.filter((x) => x.tat).length}/${k.ds.length}`);
    k = await xemKhung(p, 'Nhi', 'Nguyễn Quốc Bảo', '2026-11-19');
    await ck(p, p.locator('#the-khung'), 'B4', 'BS03 19/11: 09:00 "Còn chỗ" (LH000003 đã hủy không chiếm chỗ); cả 12 khung "Còn chỗ"', tatCa(k, 'Còn chỗ'), `${k.tom}; 09:00 ${k.theo['09:00']}`);
  },

  async 'TC-D07'(p) {
    await r0(p);
    let k = await xemKhung(p, 'Tai Mũi Họng', 'Hoàng Gia Huy', '2026-11-18');
    await ck(p, p.locator('#the-khung'), 'B1', `BS05 18/11: báo "${MSG.KLV}"; không có khung nào chọn được`, k.luoi.includes(MSG.KLV) && k.ds.every((x) => x.tat), k.tom);
    k = await xemKhung(p, 'Tai Mũi Họng', 'Hoàng Gia Huy', '2026-11-19');
    await ck(p, p.locator('#the-khung'), 'B2', 'BS05 19/11 (đối chứng): 12 khung "Còn chỗ"', tatCa(k, 'Còn chỗ'), k.tom);
    k = await xemKhung(p, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-22');
    await ck(p, p.locator('#the-khung'), 'B3', `BS01 22/11 (Chủ nhật): báo "${MSG.KLV}"`, k.luoi.includes(MSG.KLV) && k.ds.every((x) => x.tat), k.tom);
  },

  async 'TC-D08'(p, p2, p3) {
    await r0(p);
    for (const [q, sdt] of [[p, '0901000001'], [p2, '0901000002']]) {
      await xemKhung(q, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-19'); await chonKhung(q, '08:00'); await xacThuc(q, sdt);
    }
    const d1 = await datLich(p);
    await ck(p, p.locator('#kq'), 'B3', 'tab 1 đặt thành công LH000005', d1.kq.includes('Đặt lịch thành công') && d1.kq.includes('LH000005'), d1.s);
    const d2 = await datLich(p2);
    await sleep(500);
    const k = await dsKhung(p2);
    await ck(p2, p2.locator('#kq'), 'B4', `tab 2 báo "${MSG.HET_CHO}"; danh sách khung tải lại, 08:00 "Hết chỗ"; không có mã lịch`,
      d2.kq.includes(MSG.HET_CHO) && !coMaLich(d2.kq) && k.theo['08:00'] === 'Hết chỗ', `${d2.kq}; khung 08:00: ${k.theo['08:00']}`);
    const ds = await dsBacSi(p3, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-19');
    await ck(p3, p3.locator('#the-ds'), 'B5', 'đúng 1 lịch: 08:00 · LH000005 · Nguyễn Văn An', ds.rows.length === 1 && ['08:00', 'LH000005', 'Nguyễn Văn An'].every((s) => ds.rows[0].includes(s)), ds.s);
    const t = await trangThai(p3);
    await ck(p3, p3.locator('#tong'), 'B6', 'lịch hẹn 5, thông báo 6', t.tong['Lịch hẹn'] === 5 && t.tong['Thông báo'] === 6, t.s);
  },

  async 'TC-D09'(p) {
    await r0(p);
    const out = execFileSync(process.execPath, ['tools/dong-thoi.js'], { cwd: APP, encoding: 'utf8' });
    const ok = (out.match(/THÀNH CÔNG – mã lịch LH\d{6}/g) || []).length, tc = (out.match(/TỪ CHỐI – .*hết chỗ/gi) || []).length;
    fs.writeFileSync(path.join(ANH, 'TC-D09_npm-run-dong-thoi.txt'), '> npm run dong-thoi\n' + out);
    await trang(p, '/trang-thai.html');
    await ck(p, null, 'B2', 'đúng 1 yêu cầu thành công (có mã lịch), 1 yêu cầu báo hết chỗ', ok === 1 && tc === 1, out.split('\n').filter((l) => /THÀNH CÔNG|TỪ CHỐI/.test(l)).join(' | ') + ' (đầu ra lưu ở TC-D09_npm-run-dong-thoi.txt)');
    const kt = await khungTT(p, 'Răng Hàm Mặt', 'Vũ Ngọc Lan', '2026-11-20', '09:00');
    await ck(p, p.locator('#khung'), 'B3', 'khung 09:00: số chỗ đã đặt 1, số lịch hiệu lực 1, giới hạn 1', kt.daDat === '1' && kt.hieuLuc === '1' && kt.gioiHan === '1', kt.s);
    const ds = await dsBacSi(p, 'Răng Hàm Mặt', 'Vũ Ngọc Lan', '2026-11-20');
    await ck(p, p.locator('#the-ds'), 'B4', 'đúng 1 lịch lúc 09:00', ds.rows.length === 1 && ds.rows[0].startsWith('09:00'), ds.s);
  },

  async 'TC-D10'(p, p2) {
    await r0(p);
    let k = await xemKhung(p, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-17');
    const truoc = k.theo['08:00'];
    await chonKhung(p, '08:00'); await xacThuc(p, '0901000001');
    const dh = await datDongHo(p2, '2026-11-16T08:01');
    await ck(p2, p2.locator('#kq'), 'B1-2', 'tab A: khung 08:00 "Còn chỗ" trước khi đổi giờ; tab B: đồng hồ 16/11/2026 08:01', truoc === 'Còn chỗ' && dh.includes('16/11/2026 08:01'), `khung 08:00 ban đầu: ${truoc}; ${dh}`);
    const d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B3', `báo "${MSG.HAN_DAT}"; không có mã lịch`, d.kq.includes(MSG.HAN_DAT) && !coMaLich(d.kq), d.s);
    k = await xemKhung(p, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-17');
    await ck(p, p.locator('#the-khung'), 'B4', '08:00 "Ngoài thời hạn đặt"; 08:20 "Còn chỗ"', k.theo['08:00'] === 'Ngoài thời hạn đặt' && k.theo['08:20'] === 'Còn chỗ', `08:00 ${k.theo['08:00']}; 08:20 ${k.theo['08:20']}`);
    const t = await trangThai(p2);
    await ck(p2, p2.locator('#tong'), 'Sau B4', 'số lịch hẹn vẫn 4', t.tong['Lịch hẹn'] === 4, t.s);
  },

  async 'TC-D11'(p) {
    await r0(p);
    const k = await xemKhung(p, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-17');
    await ck(p, p.locator('#the-khung'), 'B1', 'BS02 17/11: 08:00 "Còn chỗ"', k.theo['08:00'] === 'Còn chỗ', `08:00 ${k.theo['08:00']}`);
    await chonKhung(p, '08:00'); await xacThuc(p, '0901000001');
    const d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B2', 'đặt thành công LH000005, 17/11/2026 08:00', d.kq.includes('Đặt lịch thành công') && d.kq.includes('LH000005') && d.kq.includes('17/11/2026 08:00'), d.s);
  },

  async 'TC-D12'(p) {
    await r0(p);
    let k = await xemKhung(p, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-30');
    await ck(p, p.locator('#the-khung'), 'B1', 'BS02 30/11: 08:00 "Còn chỗ"; 08:20 đến 15:40 (11 khung) "Ngoài thời hạn đặt"', chiCon(k, '08:00', 'Còn chỗ', 'Ngoài thời hạn đặt'), `${k.tom}; 08:00 ${k.theo['08:00']}`);
    k = await xemKhung(p, 'Nội tổng quát', 'Phạm Thu Hà', '2026-12-01');
    await ck(p, p.locator('#the-khung'), 'B2', 'BS02 01/12: cả 12 khung "Ngoài thời hạn đặt"', tatCa(k, 'Ngoài thời hạn đặt'), k.tom);
    await xemKhung(p, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-30'); await chonKhung(p, '08:00'); await xacThuc(p, '0901000001');
    const d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B3', 'đặt thành công LH000005, 30/11/2026 08:00', d.kq.includes('Đặt lịch thành công') && d.kq.includes('LH000005') && d.kq.includes('30/11/2026 08:00'), d.s);
  },

  async 'TC-D13'(p, p2) {
    await r0(p);
    await xemKhung(p, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-18'); await chonKhung(p, '08:00'); await xacThuc(p, '0901000001');
    const d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B1', `báo "${MSG.TRUNG}"; không có mã lịch`, d.kq.includes(MSG.TRUNG) && !coMaLich(d.kq), d.s);
    const t = await trangThai(p2);
    const k = await xemKhung(p, 'Nội tổng quát', 'Phạm Thu Hà', '2026-11-18');
    await ck(p, p.locator('#the-khung'), 'B2', 'lịch hẹn 4, thông báo 5; khung BS02 18/11 08:00 vẫn "Còn chỗ"', t.tong['Lịch hẹn'] === 4 && t.tong['Thông báo'] === 5 && k.theo['08:00'] === 'Còn chỗ', `${t.s}; 08:00 ${k.theo['08:00']}`);
  },

  async 'TC-D14'(p, p2) {
    await r0(p);
    await xemKhung(p, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18'); await chonKhung(p, '09:00'); await xacThuc(p, '0901000001');
    let d = await datLich(p);
    const t = await trangThai(p2);
    await ck(p, p.locator('#kq'), 'B1', `báo "${MSG.CUNG_BS}"; không tạo lịch`, d.kq.includes(MSG.CUNG_BS) && !coMaLich(d.kq) && t.tong['Lịch hẹn'] === 4, `${d.kq}; ${t.s}`);
    await xemKhung(p, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-19'); await chonKhung(p, '09:00'); await xacThuc(p, '0901000001');
    d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B2', 'BS01 19/11 09:00 (đối chứng): đặt thành công LH000005', d.kq.includes('Đặt lịch thành công') && d.kq.includes('LH000005'), d.s);
  },

  async 'TC-H02'(p, p2) {
    await r0(p);
    await lichCuaToi(p, '0901000001');
    const h = await huy(p, 'LH000001', false);
    const modal = await p.locator('#modal').isVisible();
    await ck(p, dongLich(p, 'LH000001'), 'B1', 'hộp xác nhận đóng, không có thông báo hủy thành công', !modal && !(h.kqHien && h.kq.includes('Đã hủy')), `hộp xác nhận: ${modal ? 'còn mở' : 'đã đóng'}; thông báo: ${h.kqHien ? h.kq : 'không có'}`);
    const dong = gon(await dongLich(p, 'LH000001').innerText()), nut = await dongLich(p, 'LH000001').locator('button').count();
    const t = await trangThai(p2);
    await ck(p, dongLich(p, 'LH000001'), 'B2', 'LH000001 vẫn "Đã xác nhận" và còn nút Hủy lịch; thông báo 5', dong.includes('Đã xác nhận') && nut === 1 && t.tong['Thông báo'] === 5, `${dong}; ${t.s}`);
  },

  async 'TC-H04'(p, p2) {
    await r0(p);
    await lichCuaToi(p, '0901000002');
    const h = await huy(p, 'LH000002');
    const dong = gon(await dongLich(p, 'LH000002').innerText());
    const t = await trangThai(p2);
    await ck(p, p.locator('#kq'), 'B1', 'hủy thành công; LH000002 "Bệnh nhân hủy"; tổng thông báo 6', h.kq.includes('Đã hủy lịch LH000002') && dong.includes('Bệnh nhân hủy') && t.tong['Thông báo'] === 6, `${h.kq}; ${t.s}`);
  },

  async 'TC-H05'(p, p2) {
    await r0(p);
    const dh = await datDongHo(p, '2026-11-18T09:00');
    await lichCuaToi(p, '0901000001');
    const h = await huy(p, 'LH000001');
    await ck(p, p.locator('#kq'), 'B1', `(${dh}) báo "${MSG.HAN_HUY}"`, h.kq.includes(MSG.HAN_HUY), h.kq);
    const dong = gon(await dongLich(p, 'LH000001').innerText());
    const t = await trangThai(p2);
    await ck(p, dongLich(p, 'LH000001'), 'B2', 'LH000001 vẫn "Đã xác nhận"; số thông báo vẫn 5', dong.includes('Đã xác nhận') && t.tong['Thông báo'] === 5, `${dong}; ${t.s}`);
  },

  async 'TC-H06'(p) {
    await r0(p);
    await lichCuaToi(p, '0901000002');
    const rows = (await p.locator('#ds tr').allInnerTexts()).map(gon);
    const n2 = await dongLich(p, 'LH000002').locator('button').count(), n3 = await dongLich(p, 'LH000003').locator('button').count();
    const r2 = rows.find((r) => r.includes('LH000002')) || '', r3 = rows.find((r) => r.includes('LH000003')) || '';
    await ck(p, p.locator('#the-ds'), 'B1', 'đúng 2 lịch: LH000002 "Đã xác nhận" có nút Hủy lịch; LH000003 "Bệnh nhân hủy" không có nút; không có LH000001, LH000004',
      rows.length === 2 && r2.includes('Đã xác nhận') && n2 === 1 && r3.includes('Bệnh nhân hủy') && n3 === 0 && !rows.some((r) => /LH000001|LH000004/.test(r)),
      `${rows.length} lịch: ${rows.join(' | ')}; nút: LH000002 ${n2}, LH000003 ${n3}`);
  },

  async 'TC-H07'(p) {
    await r0(p);
    await lichCuaToi(p, '0901000001', '111111');
    let kq = gon(await p.locator('#kq').innerText()), bang = await p.locator('#the-ds').isVisible();
    await ck(p, p.locator('#kq'), 'B1', `(a) 0901000001 + OTP 111111: báo "${MSG.OTP}"; không hiện bảng lịch`, kq.includes(MSG.OTP) && !bang, `${kq}; bảng lịch: ${bang ? 'hiện' : 'không hiện'}`);
    await lichCuaToi(p, '0999999999');
    kq = gon(await p.locator('#kq').innerText()); bang = await p.locator('#the-ds').isVisible();
    await ck(p, p.locator('#kq'), 'B2', `(b) 0999999999 + OTP 123456: báo "${MSG.KHONG_CO}"`, kq.includes(MSG.KHONG_CO), `${kq}; bảng lịch: ${bang ? 'hiện' : 'không hiện'}`);
  },

  async 'TC-LQ02'(p, p2) {
    await r0(p);
    await xemKhung(p, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18'); await chonKhung(p, '09:00'); await xacThuc(p, '0901000001');
    let d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B1', `báo "${MSG.CUNG_BS}"`, d.kq.includes(MSG.CUNG_BS) && !coMaLich(d.kq), d.s);
    await lichCuaToi(p, '0901000001');
    await huy(p, 'LH000001');
    const dong = gon(await dongLich(p, 'LH000001').innerText());
    await ck(p, dongLich(p, 'LH000001'), 'B2', 'LH000001 "Bệnh nhân hủy"', dong.includes('Bệnh nhân hủy'), dong);
    await xemKhung(p, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18'); await chonKhung(p, '09:00'); await xacThuc(p, '0901000001');
    d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B3', 'đặt thành công LH000005', d.kq.includes('Đặt lịch thành công') && d.kq.includes('LH000005'), d.s);
    const ds = await dsBacSi(p2, 'Nội tổng quát', 'Lê Minh Hoàng', '2026-11-18');
    const t = await trangThai(p);
    await ck(p2, p2.locator('#the-ds'), 'B4', 'đúng 1 lịch: 09:00 · LH000005 · Nguyễn Văn An; thông báo tổng 7',
      ds.rows.length === 1 && ['09:00', 'LH000005', 'Nguyễn Văn An'].every((s) => ds.rows[0].includes(s)) && t.tong['Thông báo'] === 7, `${ds.s}; ${t.s}`);
  },

  async 'TC-LQ03'(p, p2) {
    await r0(p);
    await xemKhung(p, 'Nhi', 'Nguyễn Quốc Bảo', '2026-11-18'); await chonKhung(p, '14:00'); await xacThuc(p, '0901000003');
    const d = await datLich(p);
    await ck(p, p.locator('#kq'), 'B1', 'đặt thành công LH000005', d.kq.includes('Đặt lịch thành công') && d.kq.includes('LH000005'), d.s);
    const dh1 = await datDongHo(p2, '2026-11-17T14:01');
    await lichCuaToi(p, '0901000003');
    let h = await huy(p, 'LH000005');
    let dong = gon(await dongLich(p, 'LH000005').innerText());
    await ck(p, p.locator('#kq'), 'B2-3', `(${dh1}) báo "${MSG.HAN_HUY}"; LH000005 vẫn "Đã xác nhận"`, h.kq.includes(MSG.HAN_HUY) && dong.includes('Đã xác nhận'), `${h.kq}; ${dong}`);
    const dh2 = await datDongHo(p2, '2026-11-17T14:00');
    await lichCuaToi(p, '0901000003');
    h = await huy(p, 'LH000005');
    dong = gon(await dongLich(p, 'LH000005').innerText());
    await ck(p, p.locator('#kq'), 'B4', `(${dh2}) hủy thành công; LH000005 "Bệnh nhân hủy"`, h.kq.includes('Đã hủy lịch LH000005') && dong.includes('Bệnh nhân hủy'), `${h.kq}; ${dong}`);
  },
};

(async () => {
  fs.mkdirSync(ANH, { recursive: true });
  const ids = process.argv[3] ? process.argv[3].split(',') : Object.keys(TC);
  const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--lang=vi'] });
  const info = await (await fetch(BASE + '/api/info')).json();
  const ketQua = [];
  for (const id of ids) {
    tcId = id; checks = []; nShot = 0;
    console.log(id);
    ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, locale: 'vi-VN' });
    const [p, p2, p3] = [await ctx.newPage(), await ctx.newPage(), await ctx.newPage()];
    let loi = null;
    try { await TC[id](p, p2, p3); } catch (e) { loi = e.message.split('\n')[0]; console.log('  LỖI KỊCH BẢN:', loi); await p.screenshot({ path: path.join(ANH, `${id}_loi.jpg`), type: 'jpeg', quality: 80 }).catch(() => {}); }
    await ctx.close();
    ketQua.push({ id, version: info.version, chrome: browser.version(), ngay: new Date().toLocaleDateString('vi-VN'), checks, loi, dat: !loi && checks.length > 0 && checks.every((c) => c.ok) });
  }
  await browser.close();
  fs.writeFileSync(path.join(path.dirname(ANH), 'ket-qua-20.json'), JSON.stringify(ketQua, null, 2));
  console.log('\nTỔNG:', ketQua.map((k) => `${k.id} ${k.loi ? 'LỖI KỊCH BẢN' : k.dat ? 'Đạt' : 'Không đạt'}`).join(' · '));
})().catch((e) => { console.error(e); process.exit(1); });
