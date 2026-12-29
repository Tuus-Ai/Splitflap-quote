// 桌宠渲染进程的 renderer（自己写）：切 SVG、拖拽、命中上报。
const { ipcRenderer } = require('electron');

const stage = document.getElementById('stage');
const bubble = document.getElementById('bubble');
const bubbleBody = document.getElementById('bubble-body');

function showSvg(name) {
  const t = document.getElementById('sv-' + name.replace('.svg', ''));
  if (!t) return;
  stage.innerHTML = t.innerHTML;
}

function reportGeom() {
  const svg = stage.querySelector('svg');
  if (!svg) return;
  const r = svg.getBoundingClientRect();
  const m = svg.getScreenCTM();
  // 命中：原版 hitBoxes default（本体）
  const hb = [-1, 5, 17, 12];
  const x0 = m.a * hb[0] + m.c * hb[1] + m.e;
  const y0 = m.b * hb[0] + m.d * hb[1] + m.f;
  const x1 = m.a * (hb[0] + hb[2]) + m.c * (hb[1] + hb[3]) + m.e;
  const y1 = m.b * (hb[0] + hb[2]) + m.d * (hb[1] + hb[3]) + m.f;
  const hit = [Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0)];
  ipcRenderer.send('to-main', { t: 'geom', char: hit, win: [r.left, r.top, r.width, r.height] });
}

// 命中：只有本体区响应鼠标，其余穿透
let bodyRect = [0, 0, 0, 0];
function inBody(x, y) {
  return x >= bodyRect[0] && x <= bodyRect[0] + bodyRect[2] &&
         y >= bodyRect[1] && y <= bodyRect[1] + bodyRect[3];
}
function updateHit() {
  const svg = stage.querySelector('svg');
  if (!svg) return;
  const m = svg.getScreenCTM();
  const hb = [-1, 5, 17, 12];
  const x0 = m.a * hb[0] + m.c * hb[1] + m.e;
  const y0 = m.b * hb[0] + m.d * hb[1] + m.f;
  const x1 = m.a * (hb[0] + hb[2]) + m.c * (hb[1] + hb[3]) + m.e;
  const y1 = m.b * (hb[0] + hb[2]) + m.d * (hb[1] + hb[3]) + m.f;
  // inBody 用 client 坐标：screen 坐标减窗口的屏幕原点
  const ox = window.screenX || 0, oy = window.screenY || 0;
  bodyRect = [Math.min(x0, x1) - ox, Math.min(y0, y1) - oy, Math.abs(x1 - x0), Math.abs(y1 - y0)];
}

// 拖拽（本体按下 → 窗口跟着鼠标走）
let down = false, moved = false, sx = 0, sy = 0;
window.addEventListener('mousedown', (e) => {
  if (e.button !== 0) return;
  if (!inBody(e.clientX, e.clientY)) return;
  down = true; moved = false; sx = e.screenX; sy = e.screenY;
  document.body.classList.add('grabbing');
  ipcRenderer.send('to-main', { t: 'ev', type: 'press', x: e.screenX, y: e.screenY });
});
let hitOn = null;
window.addEventListener('mousemove', (e) => {
  const on = !down && inBody(e.clientX, e.clientY);
  document.body.classList.toggle('grabbable', on);
  if (on !== hitOn) { hitOn = on; ipcRenderer.send('set-hit', on); }   // 本体上开鼠标，离开穿透
  if (!down) return;
  if (Math.abs(e.screenX - sx) + Math.abs(e.screenY - sy) > 3) moved = true;
  if (moved) ipcRenderer.send('drag-window', e.screenX - sx, e.screenY - sy);
});
window.addEventListener('mouseup', (e) => {
  if (!down) return;
  down = false;
  document.body.classList.remove('grabbing');
  ipcRenderer.send('to-main', { t: 'ev', type: 'release', x: e.screenX, y: e.screenY, moved });
});
window.addEventListener('contextmenu', (e) => e.preventDefault());   // pet 右键无菜单

// Python 推来的状态
ipcRenderer.on('state', (e, s) => {
  if (s.art && s.art !== curArt) { showSvg(s.art); curArt = s.art; updateHit(); setTimeout(reportGeom, 40); }
  if (s.bubble !== undefined) {
    bubble.classList.toggle('show', !!s.bubble);
    if (s.bubble) bubbleBody.textContent = s.bubble;
  }
});
let curArt = '';
showSvg('clawd-idle-follow');
updateHit();
reportGeom();
