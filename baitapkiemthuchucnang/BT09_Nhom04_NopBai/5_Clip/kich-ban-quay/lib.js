// Thu vien quay clip: con tro gia lap (hien thi chuot di chuyen), phu de, the tieu de,
// ghi man hinh bang CDP screencast va ma hoa MP4 bang ffmpeg.
const { chromium } = require('playwright-core');
const ffmpeg = require('ffmpeg-static');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const BASE = process.env.BASE || 'http://localhost:3000';

// Script chen vao moi trang: ve con tro, vong click, phu de, the tieu de, khung to sang.
const INIT = String.raw`(() => {
  if (window.__rec) return;
  const S = { get: (k) => { try { return sessionStorage.getItem(k); } catch { return null; } },
              set: (k, v) => { try { sessionStorage.setItem(k, v); } catch {} } };
  const css = ${'`'}
    #__cur{position:fixed;left:0;top:0;width:0;height:0;z-index:2147483647;pointer-events:none}
    #__cur .halo{position:absolute;left:-19px;top:-19px;width:38px;height:38px;border-radius:50%;background:rgba(250,204,21,.38);transition:transform .12s}
    #__cur svg{position:absolute;left:-4px;top:-3px;width:28px;height:28px;filter:drop-shadow(1px 2px 2px rgba(0,0,0,.35));transition:transform .08s;transform-origin:4px 3px}
    #__cur.down svg{transform:scale(.84)}
    #__cur.down .halo{transform:scale(.7);background:rgba(239,68,68,.45)}
    .__rp{position:fixed;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;border:3px solid rgba(239,68,68,.95);background:rgba(239,68,68,.18);z-index:2147483646;pointer-events:none;animation:__rp .6s ease-out forwards}
    @keyframes __rp{from{transform:scale(.25);opacity:1}to{transform:scale(1.5);opacity:0}}
    #__cap{position:fixed;left:50%;bottom:12px;transform:translateX(-50%);max-width:94%;z-index:2147483645;pointer-events:none;
      background:rgba(15,23,42,.9);color:#fff;font:600 16px/1.45 'Be Vietnam Pro',system-ui,sans-serif;padding:8px 16px;border-radius:10px;box-shadow:0 4px 18px rgba(0,0,0,.28);text-align:center}
    #__cap .tc{color:#fde68a;margin-right:8px;font-weight:700}
    #__cap .ok{color:#86efac}#__cap .ng{color:#fca5a5}
    .__hl{position:fixed;z-index:2147483644;pointer-events:none;border:3px solid #f59e0b;border-radius:8px;box-shadow:0 0 0 4px rgba(245,158,11,.25);animation:__hl .35s ease-out}
    @keyframes __hl{from{opacity:0;transform:scale(1.04)}to{opacity:1;transform:scale(1)}}
    #__card{position:fixed;inset:0;z-index:2147483640;background:linear-gradient(135deg,#0b2a3d,#12445c);color:#f8fafc;display:flex;align-items:center;justify-content:center;
      font-family:'Be Vietnam Pro',system-ui,sans-serif;transition:opacity .6s;padding:28px 40px;box-sizing:border-box}
    #__card .k{width:100%;max-width:1160px}
    #__card .eb{font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:#7dd3fc;font-weight:700}
    #__card h1{font-size:30px;margin:4px 0 10px;line-height:1.2;color:#fff}
    #__card .meta{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;color:#cbd5e1;margin-bottom:12px}
    #__card .meta b{color:#fde68a}
    #__card .g{display:grid;grid-template-columns:1fr 1.25fr;gap:14px}
    #__card .bx{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px;font-size:13.5px;line-height:1.5}
    #__card .bx h3{margin:0 0 4px;font-size:13px;color:#7dd3fc;text-transform:uppercase;letter-spacing:.06em}
    #__card ul{margin:0;padding-left:18px}
    #__card table{width:100%;border-collapse:collapse;font-size:13.5px}
    #__card td,#__card th{padding:5px 8px;border-bottom:1px solid rgba(255,255,255,.12);text-align:left;vertical-align:top}
    #__card th{color:#7dd3fc;font-size:12px;text-transform:uppercase}
    #__card table,#__card thead,#__card tbody,#__card tr,#__card td,#__card th{background:transparent!important;color:inherit}
    #__card th{color:#7dd3fc!important}#__card td.pass{color:#4ade80!important;font-weight:800}#__card td.fail{color:#f87171!important;font-weight:800}
    #__card .v{font-size:34px;font-weight:800;margin:0;white-space:nowrap}
    #__card .dau{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin-bottom:10px}
    #__card .dau h1{margin-bottom:0}
    #__card .bx.nho table{font-size:12px}#__card .bx.nho td,#__card .bx.nho th{padding:3px 7px}
    #__card .pass{color:#4ade80}#__card .fail{color:#f87171}
  ${'`'};
  let x = +(S.get('__mx') || 640), y = +(S.get('__my') || 360), cur, cap;
  const place = () => { if (cur) cur.style.transform = 'translate(' + x + 'px,' + y + 'px)'; };
  function ripple(px, py) {
    const r = document.createElement('div'); r.className = '__rp'; r.style.left = px + 'px'; r.style.top = py + 'px';
    document.documentElement.appendChild(r); setTimeout(() => r.remove(), 700);
  }
  function mount() {
    if (document.getElementById('__cur')) return;
    const root = document.documentElement;
    const st = document.createElement('style'); st.textContent = css; root.appendChild(st);
    cap = document.createElement('div'); cap.id = '__cap'; root.appendChild(cap);
    const c = S.get('__cap'); cap.innerHTML = c || ''; cap.style.display = c ? 'block' : 'none';
    cur = document.createElement('div'); cur.id = '__cur';
    cur.innerHTML = '<div class="halo"></div><svg viewBox="0 0 28 28"><path d="M4 3 L4 23 L9.2 18.2 L12.8 26 L16.2 24.5 L12.6 16.9 L19.6 16.9 Z" fill="#fff" stroke="#111" stroke-width="1.7" stroke-linejoin="round"/></svg>';
    root.appendChild(cur); place();
  }
  window.addEventListener('mousemove', (e) => { x = e.clientX; y = e.clientY; S.set('__mx', x); S.set('__my', y); place(); }, true);
  window.addEventListener('mousedown', (e) => { cur && cur.classList.add('down'); ripple(e.clientX, e.clientY); }, true);
  window.addEventListener('mouseup', () => { cur && cur.classList.remove('down'); }, true);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
  window.__rec = {
    ripple,
    caption(html) { S.set('__cap', html || ''); mount(); cap.innerHTML = html || ''; cap.style.display = html ? 'block' : 'none'; },
    hl(r, ms) {
      const d = document.createElement('div'); d.className = '__hl';
      Object.assign(d.style, { left: (r.x - 6) + 'px', top: (r.y - 6) + 'px', width: (r.width + 12) + 'px', height: (r.height + 12) + 'px' });
      document.documentElement.appendChild(d); setTimeout(() => d.remove(), ms || 1800);
    },
    card(html) {
      mount(); let c = document.getElementById('__card');
      if (!c) { c = document.createElement('div'); c.id = '__card'; document.documentElement.insertBefore(c, cur); }
      c.innerHTML = '<div class="k">' + html + '</div>'; c.style.opacity = '1';
    },
    hideCard() { const c = document.getElementById('__card'); if (!c) return; c.style.opacity = '0'; setTimeout(() => c.remove(), 650); },
  };
})();`;

// ---------- Ghi man hinh ----------
async function batDauGhi(page, dir) {
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const cdp = await page.context().newCDPSession(page);
  const frames = [];
  let n = 0;
  cdp.on('Page.screencastFrame', async ({ data, metadata, sessionId }) => {
    const f = path.join(dir, `f${String(n++).padStart(6, '0')}.jpg`);
    fs.writeFileSync(f, Buffer.from(data, 'base64'));
    frames.push({ f, t: metadata.timestamp });
    try { await cdp.send('Page.screencastFrameAck', { sessionId }); } catch {}
  });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
  const t0 = Date.now() / 1000;
  return {
    t0,
    frames,
    now: () => Date.now() / 1000 - t0,
    async dung() {
      await sleep(400);
      const tEnd = Date.now() / 1000;
      await cdp.send('Page.stopScreencast').catch(() => {});
      await sleep(300);
      return { frames, tEnd };
    },
  };
}

function maHoa({ frames, tEnd }, out, t0) {
  if (!frames.length) throw new Error('Khong co khung hinh');
  const dir = path.dirname(frames[0].f);
  const lines = ['ffconcat version 1.0'];
  // Khung dau keo dai tu luc bat dau ghi (t0) de moc thoi gian khop dong ho cua kich ban.
  const lead = Math.max(0, frames[0].t - t0);
  for (let i = 0; i < frames.length; i++) {
    const next = i + 1 < frames.length ? frames[i + 1].t : tEnd;
    let d = Math.max(0.001, next - frames[i].t);
    if (i === 0) d += lead;
    lines.push(`file '${path.basename(frames[i].f)}'`, `duration ${d.toFixed(4)}`);
  }
  lines.push(`file '${path.basename(frames[frames.length - 1].f)}'`);
  fs.writeFileSync(path.join(dir, 'list.txt'), lines.join('\n'));
  execFileSync(ffmpeg, ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt',
    '-vf', 'fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=white,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-movflags', '+faststart', path.resolve(out)], { cwd: dir, stdio: 'inherit' });
}

// ---------- Dieu khien trinh duyet ----------
async function moTrinhDuyet() {
  const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--lang=vi'] });
  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5, locale: 'vi-VN', timezoneId: 'Asia/Ho_Chi_Minh',
  });
  await context.addInitScript({ content: INIT });
  const page = await context.newPage();
  page.on('dialog', async (d) => { await sleep(1300); await d.accept(); });
  return { browser, context, page };
}

function taoNguoiThao(page) {
  let mx = 640, my = 360;
  const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

  async function diChuot(x, y, ms) {
    const dist = Math.hypot(x - mx, y - my);
    if (dist < 1) return;
    const dur = ms ?? Math.min(950, 280 + dist * 0.75);
    const steps = Math.max(10, Math.round(dur / 16));
    const sx = mx, sy = my;
    const cx = (sx + x) / 2 + (y - sy) * 0.1, cy = (sy + y) / 2 - (x - sx) * 0.1; // duong cong nhe
    for (let i = 1; i <= steps; i++) {
      const t = ease(i / steps), u = 1 - t;
      await page.mouse.move(u * u * sx + 2 * u * t * cx + t * t * x, u * u * sy + 2 * u * t * cy + t * t * y);
      await sleep(dur / steps);
    }
    mx = x; my = y;
  }

  async function vaoTam(loc) {
    await loc.waitFor({ state: 'visible', timeout: 10000 });
    const b = await loc.boundingBox();
    const vh = 720, top = 70, bottom = vh - 70;
    if (!b || b.y < top || b.y + b.height > bottom) {
      await loc.evaluate((el) => el.scrollIntoView({ behavior: 'smooth', block: 'center' }));
      let last = -1;
      for (let i = 0; i < 40; i++) {
        await sleep(60);
        const y = await page.evaluate(() => scrollY);
        if (y === last) break;
        last = y;
      }
      await sleep(150);
    }
    return loc.boundingBox();
  }

  async function chiVao(loc, { fx = 0.5, fy = 0.5 } = {}) {
    const b = await vaoTam(loc);
    const x = b.x + b.width * fx, y = b.y + b.height * fy;
    await diChuot(x, y);
    return { x, y, b };
  }

  async function bam(loc, opt = {}) {
    await chiVao(loc, opt);
    await sleep(opt.truoc ?? 180);
    await page.mouse.down(); await sleep(80); await page.mouse.up();
    await sleep(opt.sau ?? 500);
  }

  async function go(loc, text, opt = {}) {
    await bam(loc, { sau: 200, fx: opt.fx ?? 0.5 });
    if (opt.xoa) { await page.keyboard.press('Control+A'); await page.keyboard.press('Backspace'); }
    await page.keyboard.type(text, { delay: opt.delay ?? 75 });
    await sleep(opt.sau ?? 350);
  }

  async function chonSelect(loc, chuaChu) {
    const { x, y } = await chiVao(loc);
    await sleep(150);
    await page.evaluate(([px, py]) => window.__rec.ripple(px, py), [x, y]);
    const labels = await loc.locator('option').allTextContents();
    const label = labels.find((t) => t.includes(chuaChu));
    if (!label) throw new Error(`Khong co lua chon "${chuaChu}" trong ${labels.join(' | ')}`);
    await sleep(250);
    await loc.selectOption({ label });
    await sleep(450);
  }

  // Nhap ngay (input type=date, dinh dang hien thi dd/mm/yyyy).
  async function nhapNgay(loc, ymd) {
    const [y, m, d] = ymd.split('-');
    await bam(loc, { fx: 0.12, sau: 200 });
    await page.keyboard.type(d + m + y, { delay: 110 });
    await sleep(300);
    if ((await loc.inputValue()) !== ymd) { await loc.fill(ymd); await loc.dispatchEvent('change'); }
    await sleep(300);
  }

  async function nhapNgayGio(loc, ymdThm) {
    await bam(loc, { fx: 0.1, sau: 200 });
    const [ymd, hm] = ymdThm.split('T');
    const [y, m, d] = ymd.split('-');
    await page.keyboard.type(d + m + y + hm.replace(':', ''), { delay: 110 });
    await sleep(300);
    if ((await loc.inputValue()) !== ymdThm) { await loc.fill(ymdThm); await loc.dispatchEvent('change'); }
    await sleep(300);
  }

  async function lanXuong(px) {
    const steps = Math.ceil(Math.abs(px) / 90);
    for (let i = 0; i < steps; i++) { await page.mouse.wheel(0, Math.sign(px) * 90); await sleep(28); }
    await sleep(350);
  }

  return { diChuot, chiVao, bam, go, chonSelect, nhapNgay, nhapNgayGio, vaoTam, lanXuong, pos: () => [mx, my] };
}

module.exports = { sleep, BASE, batDauGhi, maHoa, moTrinhDuyet, taoNguoiThao };
