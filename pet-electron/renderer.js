// 桌宠渲染进程的 renderer（自己写；动画在 SVG 自带的 <style> 里，这里不重做）
// 职责：按 Python 推来的状态换 SVG、平移 #eyes-js / #body-js / #shadow-js 做眼睛跟随、
//       气泡 DOM、上报命中矩形（命中框配置见 pet/config.py）。
const { ipcRenderer } = require('electron');

const stage = document.getElementById('stage');
const bubble = document.getElementById('bubble');
const bubbleBody = document.getElementById('bubble-body');
const pin = document.getElementById('bubble-pin');

let PET = null;                  // 主进程推来的主题配置：hit_boxes / eye 等
let curArt = '';

function showSvg(file) {
  const t = document.getElementById('sv-' + file.replace(/\.svg$/, ''));
  if (!t) return;
  stage.innerHTML = t.innerHTML;                 // SVG 自带的 <style> 跟着进 DOM，动画才生效
  curArt = file;
}

// 命中框（SVG 用户坐标）→ client 矩形（getScreenCTM 在 Electron 里就是窗口 client 坐标）
function hitBoxFor(file) {
  if (!PET) return null;
  const hb = (PET.hit_box_files || {})[file];
  if (hb) return hb;
  if ((PET.sleeping_hitbox_files || []).includes(file)) return PET.hit_boxes.sleeping;
  if ((PET.wide_hitbox_files || []).includes(file)) return PET.hit_boxes.wide;
  return PET.hit_boxes.default;
}

function bodyBox() {
  const svg = stage.querySelector('svg');
  if (!svg) return null;
  const hb = hitBoxFor(curArt) || [-1, 5, 17, 12];
  const m = svg.getScreenCTM();
  if (!m) return null;
  const x0 = m.a * hb[0] + m.c * hb[1] + m.e;
  const y0 = m.b * hb[0] + m.d * hb[1] + m.f;
  const x1 = m.a * (hb[0] + hb[2]) + m.c * (hb[1] + hb[3]) + m.e;
  const y1 = m.b * (hb[0] + hb[2]) + m.d * (hb[1] + hb[3]) + m.f;
  return [Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0)];
}

function hitRect() {
  const bb = bodyBox();
  if (!bb) return null;
  let xa = bb[0], ya = bb[1], xb = bb[0] + bb[2], yb = bb[1] + bb[3];
  if (bubble.classList.contains('show')) {
    const br = bubble.getBoundingClientRect();
    xa = Math.min(xa, br.left); ya = Math.min(ya, br.top);
    xb = Math.max(xb, br.right); yb = Math.max(yb, br.bottom);
  }
  return [xa - 4, ya - 4, xb - xa + 8, yb - ya + 8];
}

function reportGeom() {
  const svg = stage.querySelector('svg');
  if (!svg) return;
  const r = svg.getBoundingClientRect();
  const h = hitRect();
  if (h) ipcRenderer.send('hit-rect', h);            // 给 Electron main 做光标轮询
  ipcRenderer.send('to-main', { t: 'geom', hit: h || [0, 0, 0, 0], win: [r.left, r.top, r.width, r.height] });
}

// 眼睛跟随：偏移量是 SVG 用户坐标（viewBox 45x45），SVG 自带 transition 负责平滑
function applyEye(p) {
  const svg = stage.querySelector('svg');
  if (!svg) return;
  const e = (PET && PET.eye) || { body_scale: 0.33, shadow_shift: 0.3 };
  const eyes = svg.querySelector('#eyes-js');
  const body = svg.querySelector('#body-js');
  const shadow = svg.querySelector('#shadow-js');
  if (eyes) eyes.style.transform = `translate(${p[0]}px,${p[1]}px)`;
  if (body) body.style.transform = `translate(${p[0] * e.body_scale}px,${p[1] * e.body_scale}px)`;
  if (shadow) shadow.style.transform = `translate(${p[0] * e.shadow_shift}px,0)`;
}

function setBubble(s) {
  const show = s.bubble_visible && s.bubble && !s.mini && !s.dragging;
  bubble.classList.toggle('show', !!show);
  bubble.classList.toggle('brief', s.bubble_mode !== 'detail');
  bubble.classList.toggle('detail', s.bubble_mode === 'detail');
  bubble.classList.toggle('pinned', !!s.pinned);
  pin.classList.toggle('pinned', !!s.pinned);
  if (show) bubbleBody.textContent = s.bubble;
}

// Python 推来的状态（全量，Python 侧已去重）
ipcRenderer.on('state', (e, s) => {
  const artChanged = s.art && s.art !== curArt;
  if (artChanged) showSvg(s.art);
  const svg = stage.querySelector('svg');
  if (svg) svg.style.transform = s.mirror ? 'scaleX(-1)' : '';
  document.body.classList.toggle('mini', !!s.mini);
  document.body.classList.toggle('dragging', !!s.dragging);
  applyEye(s.pupil || [0, 0]);
  setBubble(s);
  if (artChanged) { updateHit(); setTimeout(reportGeom, 40); }   // 换帧后布局变了，重量矩形（mini 贴边靠它）
});

ipcRenderer.on('cfg', (e, c) => { PET = c; updateHit(); reportGeom(); });
ipcRenderer.on("eye", (e, s) => applyEye(s.pupil || [0, 0]));
ipcRenderer.on('ask-geom', () => reportGeom());

// 命中：只有本体框响应按下/拖拽（悬停手型也只看本体）
let bodyRect = [0, 0, 0, 0];
function inBody(x, y) {
  return x >= bodyRect[0] && x <= bodyRect[0] + bodyRect[2] &&
         y >= bodyRect[1] && y <= bodyRect[1] + bodyRect[3];
}
function updateHit() { bodyRect = bodyBox() || [0, 0, 0, 0]; }

// ---- 鼠标交互：本窗永远不接收（setIgnoreMouseEvents(true)）；交互走独立输入窗 hitWin ----
// 输入窗事件经 main 转发成同样的 ev 消息给 Python，本文件不需要任何鼠标监听。

showSvg('clawd-idle-follow');
updateHit();
reportGeom();
