// 桌宠 web 层逻辑（自己写；动画在 SVG 自带的 <style> 里，这里不重做）
// 职责：按 Python 推来的状态换 SVG、平移 #eyes-js / #body-js / #shadow-js 做眼睛跟随、
//       气泡 DOM、上报元素矩形与命中矩形（原版 hitBoxes）、把鼠标事件回传给 Python。

var api = null;
function getApi() {
  if (!api) api = window.pywebview ? window.pywebview.api : null;
  return api;
}

var els = {
  stage: document.getElementById('stage'),
  bubble: document.getElementById('bubble'),
  bubbleBody: document.getElementById('bubble-body'),
  pin: document.getElementById('bubble-pin')
};

var cur = { name: null, lay: null };
var mouse = { down: false, moved: false, sx: 0, sy: 0 };
var bodyRect = [0, 0, 0, 0];      // 本体命中框（client 坐标），只在里面才响应按下/拖拽

function showSvg(file) {
  var t = document.getElementById('sv-' + file.replace(/\.svg$/, ''));
  if (!t) return;
  els.stage.innerHTML = t.innerHTML;      // SVG 自带的 <style> 跟着进 DOM，动画才生效
  cur.name = file;
  var svg = els.stage.querySelector('svg');
  if (svg) {
    svg._eyes = svg.querySelector('#eyes-js');
    svg._body = svg.querySelector('#body-js');
    svg._shadow = svg.querySelector('#shadow-js');
  }
}

// 原版 hitBoxes（SVG 用户坐标）→ 页面上的矩形
function hitRect(svg, file) {
  var P = window.PET || {};
  var hb = (P.hit_box_files || {})[file];
  if (!hb) {
    if ((P.sleeping_hitbox_files || []).indexOf(file) >= 0) hb = P.hit_boxes.sleeping;
    else if ((P.wide_hitbox_files || []).indexOf(file) >= 0) hb = P.hit_boxes.wide;
    else hb = P.hit_boxes.default;
  }
  var m = svg.getScreenCTM();
  if (!m || !hb) return [0, 0, 0, 0];
  var x0 = m.a * hb[0] + m.c * hb[1] + m.e, y0 = m.b * hb[0] + m.d * hb[1] + m.f;
  var x1 = m.a * (hb[0] + hb[2]) + m.c * (hb[1] + hb[3]) + m.e;
  var y1 = m.b * (hb[0] + hb[2]) + m.d * (hb[1] + hb[3]) + m.f;
  return [Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0)];
}

function reportGeometry() {
  var a = getApi();
  if (!a) return;
  var svg = els.stage.querySelector('svg');
  var info = [window.screenX, window.screenY, window.devicePixelRatio, innerWidth, innerHeight];
  if (!svg) { a.report_geometry([0, 0, 0, 0], [0, 0, 0, 0], info, null); return; }
  var r = svg.getBoundingClientRect();
  // getScreenCTM 在这个 WebView2 里返回的是 client/视口坐标（和 getBoundingClientRect 同系），
  // 别再减 window.screenX/screenY —— 减了会让 inBody 判断偏移、mini 贴边时点不到本体。
  bodyRect = hitRect(svg, cur.name);
  var bub = null;
  if (els.bubble.classList.contains('show')) {
    var br = els.bubble.getBoundingClientRect();
    bub = [br.left, br.top, br.width, br.height];
  }
  a.report_geometry([r.left, r.top, r.width, r.height], hitRect(svg, cur.name), info, bub);
}

// 眼睛跟随：偏移量是 SVG 用户坐标（viewBox 45x45），SVG 自带 transition 负责平滑
function applyEye(p) {
  var svg = els.stage.querySelector('svg');
  if (!svg) return;
  var e = (window.PET || {}).eye || { body_scale: 0.33, shadow_shift: 0.3 };
  if (svg._eyes) svg._eyes.style.transform = 'translate(' + p[0] + 'px,' + p[1] + 'px)';
  if (svg._body) svg._body.style.transform =
    'translate(' + (p[0] * e.body_scale) + 'px,' + (p[1] * e.body_scale) + 'px)';
  if (svg._shadow) svg._shadow.style.transform =
    'translate(' + (p[0] * e.shadow_shift) + 'px,0)';
}

function setBubble(s) {
  var show = s.bubble_visible && s.bubble && !s.mini && !s.dragging;
  els.bubble.classList.toggle('show', !!show);
  els.bubble.classList.toggle('brief', s.bubble_mode !== 'detail');   // 固定宽度：简略 1 行 / 详细 2 行
  els.bubble.classList.toggle('detail', s.bubble_mode === 'detail');
  els.bubble.classList.toggle('pinned', !!s.pinned);
  els.pin.classList.toggle('pinned', !!s.pinned);
  if (show) els.bubbleBody.textContent = s.bubble;
}

window.petUpdate = function (s) {
  if (s.art && s.art !== cur.name) showSvg(s.art);
  var svg = els.stage.querySelector('svg');
  if (svg) svg.style.transform = s.mirror ? 'scaleX(-1)' : '';
  document.body.classList.toggle('mini', !!s.mini);
  document.body.classList.toggle('dragging', !!s.dragging);
  applyEye(s.pupil || [0, 0]);
  setBubble(s);
  // 换帧后布局变了，要重量一次矩形（mini 贴边就靠这个定位）
  if (s.art !== cur.lay) { cur.lay = s.art; setTimeout(reportGeometry, 40); }
};

// ---- 等 pywebview 桥注入（页面 loaded 后才注入）----
function waitBridge() {
  if (getApi()) { getApi().on_ready(); return; }
  setTimeout(waitBridge, 50);
}
waitBridge();

// ---- 鼠标交互 ----
// 悬停手型改在 mousemove 里按本体框判断（#stage 是整窗，别用 mouseenter/mouseleave）

// 双击自己判（WebView2 里 preventDefault 后的 dblclick 不可靠）：400ms 内两次按下且几乎没挪动
var lastDown = 0, lastX = 0, lastY = 0;
function inBody(x, y) {
  return x >= bodyRect[0] && x <= bodyRect[0] + bodyRect[2] &&
         y >= bodyRect[1] && y <= bodyRect[1] + bodyRect[3];
}

els.stage.addEventListener('mousedown', function (e) {
  if (e.button !== 0) return;                 // 右键只出菜单，不算拖拽
  if (!inBody(e.clientX, e.clientY)) return;  // 点空白/外溢/透明不算命中本体
  var now = Date.now(), a = getApi();
  if (a && now - lastDown < 400 && Math.abs(e.screenX - lastX) + Math.abs(e.screenY - lastY) < 6) {
    a.on_double(e.screenX, e.screenY);
    lastDown = 0;
  } else {
    lastDown = now; lastX = e.screenX; lastY = e.screenY;
  }
  mouse.down = true; mouse.moved = false; mouse.sx = e.screenX; mouse.sy = e.screenY;
  document.body.classList.add('grabbing');
  if (a) a.on_press(e.screenX, e.screenY);
  e.preventDefault();
});

window.addEventListener('mousemove', function (e) {
  // 悬停阶段：只有在本体框内才是手型，空白/外溢保持箭头
  document.body.classList.toggle('grabbable', !mouse.down && inBody(e.clientX, e.clientY));
  if (!mouse.down) return;
  if (Math.abs(e.screenX - mouse.sx) + Math.abs(e.screenY - mouse.sy) > 3) mouse.moved = true;
  if (getApi()) getApi().on_drag(e.screenX, e.screenY, mouse.sx, mouse.sy);
});

window.addEventListener('mouseup', function (e) {
  if (!mouse.down) return;
  mouse.down = false;
  document.body.classList.remove('grabbing');
  document.body.classList.toggle('grabbable', inBody(e.clientX, e.clientY));
  if (getApi()) getApi().on_release(e.screenX, e.screenY, mouse.moved);
});

// 兜底：浏览器自己派发的 dblclick（重复触发无害）
els.stage.addEventListener('dblclick', function (e) {
  if (getApi()) getApi().on_double(e.screenX, e.screenY);
});
els.pin.addEventListener('click', function (e) {
  e.stopPropagation();
  if (getApi()) getApi().on_pin();
});
window.addEventListener('contextmenu', function (e) {
  e.preventDefault();
  if (getApi()) getApi().on_menu(e.screenX, e.screenY);
});
