// 桌宠渲染进程的 renderer：按主题配置换帧、眼睛跟随、气泡 DOM、命中框上报、装扮(accessory)挂载点。
// 主题数据由主进程推送（cfg 消息 → window.PET.theme）；文件名/坐标全部来自主题配置，代码不写死。
const { ipcRenderer } = require('electron');

const stage = document.getElementById('stage');
const bubble = document.getElementById('bubble');
const bubbleBody = document.getElementById('bubble-body');
const pin = document.getElementById('bubble-pin');
const accessoryLayer = document.getElementById('accessories');   // 装扮层挂载点（预留）

let PET = null;                  // 主题配置 { theme, bubble, accessories }
let curArt = '';                 // 当前 SVG 的模板 id

function theme() { return (PET && PET.theme) || {}; }
function hitBoxConfig() { return theme().hitBoxes || {}; }

// 主题配置的命中框：按文件优先，其次 wide/sleeping 名单，最后 default
function hitBoxFor(file) {
  const hb = hitBoxConfig();
  const base = file.includes('/') ? file.split('/').pop() : file;
  if (hb.perFile && hb.perFile[base]) return hb.perFile[base];
  if ((hb.sleepingFiles || []).includes(base)) return hb.sleeping;
  if ((hb.wideFiles || []).includes(base)) return hb.wide;
  return hb.default;
}

function showSvg(file) {
  const tpl = document.getElementById('sv-' + file.replace(/\.svg$/, '').replace(/\//g, '-'));
  if (!tpl) return;
  stage.innerHTML = tpl.innerHTML;                 // SVG 自带的 <style> 跟着进 DOM，动画才生效
  curArt = file;
}

function bodyBox() {
  const svg = stage.querySelector('svg');
  if (!svg) return null;
  const hb = hitBoxFor(curArt);
  if (!hb) return null;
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
  if (h) ipcRenderer.send('hit-rect', h);
  ipcRenderer.send('to-main', { t: 'geom', hit: h || [0, 0, 0, 0], win: [r.left, r.top, r.width, r.height] });
}

// 眼睛跟随：偏移量是 SVG 用户坐标（主题配置给出上限与身体/阴影系数）
function applyEye(p) {
  const svg = stage.querySelector('svg');
  if (!svg) return;
  const e = theme().eye || { bodyScale: 0.33, shadowShift: 0.3 };
  const eyes = svg.querySelector('#eyes-js');
  const body = svg.querySelector('#body-js');
  const shadow = svg.querySelector('#shadow-js');
  if (eyes) eyes.style.transform = `translate(${p[0]}px,${p[1]}px)`;
  if (body) body.style.transform = `translate(${p[0] * e.bodyScale}px,${p[1] * e.bodyScale}px)`;
  if (shadow) shadow.style.transform = `translate(${p[0] * e.shadowShift}px,0)`;
}

function applyBubbleStyle() {
  const b = (PET && PET.bubble) || {};
  if (b.bg) bubble.style.background = b.bg;
  if (b.fg) bubble.style.color = b.fg;
  if (b.stroke) bubble.style.borderColor = b.stroke;
  if (b.radius != null) bubble.style.borderRadius = b.radius + 'px';
  if (b.padding) bubble.style.padding = b.padding.join(' ') + 'px';
  if (b.fontSize) bubble.style.fontSize = b.fontSize + 'px';
  if (b.lineHeight) bubble.style.lineHeight = b.lineHeight + 'px';
  if (b.pin) pin.textContent = b.pin;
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

// ---- 装扮层（预留）：按主题配置的 accessories 过滤出当前该显示的，挂到 accessoryLayer ----
// 每项：{ id, file, slot, x, y, scale, z, when: { always | states:[...] | random: {chance} } }
function accessoryAllowed(acc, state) {
  const w = acc.when || { always: true };
  if (w.always) return true;
  if (w.states && w.states.includes(state)) return true;
  if (w.random && Math.random() < (w.random.chance || 0)) return true;
  return false;
}
function renderAccessories(state) {
  if (!accessoryLayer) return;
  const list = (PET && PET.accessories) || [];
  accessoryLayer.innerHTML = '';
  for (const acc of list.filter((a) => accessoryAllowed(a, state))) {
    const tpl = document.getElementById('sv-' + String(acc.file).replace(/\.svg$/, '').replace(/\//g, '-'));
    if (!tpl) continue;
    const holder = document.createElement('div');
    holder.className = 'accessory';
    holder.dataset.slot = acc.slot || 'body';
    holder.innerHTML = tpl.innerHTML;
    holder.style.position = 'absolute';
    holder.style.left = (acc.x || 0) + 'px';
    holder.style.top = (acc.y || 0) + 'px';
    if (acc.scale) holder.style.transform = `scale(${acc.scale})`;
    if (acc.z != null) holder.style.zIndex = acc.z;
    accessoryLayer.appendChild(holder);
  }
}

// 主进程推来的状态（全量，Python 侧已去重）
ipcRenderer.on('state', (e, s) => {
  const artChanged = s.art && s.art !== curArt;
  if (artChanged) showSvg(s.art);
  const svg = stage.querySelector('svg');
  if (svg) svg.style.transform = s.mirror ? 'scaleX(-1)' : '';
  document.body.classList.toggle('mini', !!s.mini);
  document.body.classList.toggle('dragging', !!s.dragging);
  applyEye(s.pupil || [0, 0]);
  setBubble(s);
  renderAccessories(s.state || 'idle');
  if (artChanged) { updateHit(); setTimeout(reportGeom, 40); }   // 换帧后布局变了，重量矩形（mini 贴边靠它）
});

ipcRenderer.on('cfg', (e, c) => {
  PET = c;
  applyBubbleStyle();
  updateHit();
  reportGeom();
});
ipcRenderer.on('eye', (e, s) => applyEye(s.pupil || [0, 0]));
ipcRenderer.on('ask-geom', () => reportGeom());

// 命中：只有本体框响应按下/拖拽（悬停手型也只看本体）
let bodyRect = [0, 0, 0, 0];
function inBody(x, y) {
  return x >= bodyRect[0] && x <= bodyRect[0] + bodyRect[2] &&
         y >= bodyRect[1] && y <= bodyRect[1] + bodyRect[3];
}
function updateHit() { bodyRect = bodyBox() || [0, 0, 0, 0]; }

// ---- 鼠标交互：本窗永远不接收（setIgnoreMouseEvents(true)）；交互走独立输入窗 hitWin ----
showSvg('clawd-idle-follow');
updateHit();
reportGeom();
