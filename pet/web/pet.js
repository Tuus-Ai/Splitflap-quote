// 桌宠 web 层逻辑（自己写，不抄原版 AGPL JS）
// 职责：按 Python 推来的状态切 SVG、做眼睛偏移/眨眼/轻晃/挤眼、气泡 DOM、
//       上报角色/眼睛包围盒（命中用）、把鼠标事件回传给 Python。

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

var cur = { name: null, mini: false };
var mouse = { down: false, moved: false, sx: 0, sy: 0 };

function showSvg(name) {
  var t = document.getElementById('sv-' + name) || document.getElementById('sv-idle');
  if (!t) return;
  els.stage.innerHTML = t.innerHTML;
  cur.name = name;
  markEyes();
  reportGeometry();
}

function markEyes() {
  var svg = els.stage.querySelector('svg');
  if (!svg) return;
  var eye = svg.querySelector('#eyes-js, #eyes-color-group, .eyes-rect, .eyes-focus, .eyes-code, .eyes-anim, .eyes-look, .eyes, .eyes-blink');
  svg._eye = eye;
  if (eye) eye.classList.add('eye-group');
}

// 实际画出来的内容包围盒（SVG 元素四周是透明留白，命中不能用元素矩形）
function inkRect(svg) {
  var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, any = false;
  var nodes = svg.querySelectorAll('path,rect,circle,ellipse,polygon,polyline,line,text,use');
  for (var i = 0; i < nodes.length; i++) {
    var n = nodes[i];
    if (n.closest('defs,clipPath,mask,symbol,pattern')) continue;
    var b = n.getBoundingClientRect();
    if (b.width <= 0 || b.height <= 0) continue;
    any = true;
    if (b.left < x0) x0 = b.left;
    if (b.top < y0) y0 = b.top;
    if (b.right > x1) x1 = b.right;
    if (b.bottom > y1) y1 = b.bottom;
  }
  return any ? [x0, y0, x1 - x0, y1 - y0] : null;
}

function reportGeometry() {
  var a = getApi();
  if (!a) return;
  var svg = els.stage.querySelector('svg');
  // 屏幕原点 + dpr 一起报：Python 侧对比「JS 屏幕坐标」和「GetWindowRect 反推」两套几何
  var info = [window.screenX, window.screenY, window.devicePixelRatio, innerWidth, innerHeight];
  if (!svg) { a.report_geometry([0, 0, 0, 0], [0, 0], info, null, null); return; }
  var r = svg.getBoundingClientRect();
  var char = [r.left, r.top, r.width, r.height];
  var eyes = [0, 0];
  var eye = svg._eye;
  if (eye) {
    var er = eye.getBoundingClientRect();
    eyes = [er.left + er.width / 2, er.top + er.height / 2];
  }
  var bub = null;
  if (els.bubble.classList.contains('show')) {
    var br = els.bubble.getBoundingClientRect();
    bub = [br.left, br.top, br.width, br.height];
  }
  a.report_geometry(char, eyes, info, inkRect(svg), bub);
}

function applyEye(pupil, blink, squint, lean) {
  var svg = els.stage.querySelector('svg');
  if (!svg) return;
  svg.style.transform = 'translate(' + (lean[0] || 0) + 'px,' + (lean[1] || 0) + 'px)';
  var eye = svg._eye;
  if (!eye) return;
  if (squint || blink) {
    eye.style.transform = 'scaleY(0.12)';       // 拖拽挤眼 / 眨眼
  } else {
    eye.style.transform = 'translate(' + (pupil[0] || 0) + 'px,' + (pupil[1] || 0) + 'px)';
  }
  eye.style.opacity = 1;
}

function setBubble(s) {
  var show = s.bubble_visible && s.bubble && !s.mini && !s.dragging;
  els.bubble.classList.toggle('show', !!show);
  els.bubble.classList.toggle('pinned', !!s.pinned);
  if (show) els.bubbleBody.textContent = s.bubble;
}

window.petUpdate = function (s) {
  var name = s.mini ? 'mini' : (s.art || s.state);
  var idx = s.idle_idx || 0;
  if (!s.mini && s.state === 'idle' && idx > 0) {
    name = ['idle', 'idle_look', 'idle_bubble', 'idle_reading'][idx % 4] || 'idle';
  }
  if (name !== cur.name || s.mini !== cur.mini) showSvg(name);
  document.body.classList.toggle('mini', !!s.mini);
  document.body.classList.toggle('left', s.side === 1);
  document.body.classList.toggle('right', s.side === 2);
  applyEye(s.pupil || [0, 0], s.blink, s.dragging, s.lean || [0, 0]);
  setBubble(s);
  document.body.classList.toggle('dragging', !!s.dragging);
  // 布局变了（切帧 / mini 贴边）要重量一次包围盒
  var lay = name + '|' + (s.mini ? 1 : 0) + '|' + (s.side || 0);
  if (lay !== cur.lay) { cur.lay = lay; setTimeout(reportGeometry, 40); }
};

// ---- 等 pywebview 桥注入（页面 loaded 后才注入）----
function waitBridge() {
  if (getApi()) { getApi().on_ready(); return; }
  setTimeout(waitBridge, 50);
}
waitBridge();

// ---- 鼠标交互 ----
els.stage.addEventListener('mouseenter', function () { document.body.classList.add('grabbable'); });
els.stage.addEventListener('mouseleave', function () { document.body.classList.remove('grabbable'); });

// 双击自己判（WebView2 里 preventDefault 后的 dblclick 不可靠）：400ms 内两次按下且几乎没挪动
var lastDown = 0, lastX = 0, lastY = 0;
els.stage.addEventListener('mousedown', function (e) {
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
  if (!mouse.down) return;
  if (Math.abs(e.screenX - mouse.sx) + Math.abs(e.screenY - mouse.sy) > 3) mouse.moved = true;
  if (getApi()) getApi().on_drag(e.screenX, e.screenY, mouse.sx, mouse.sy);
});

window.addEventListener('mouseup', function (e) {
  if (!mouse.down) return;
  mouse.down = false;
  document.body.classList.remove('grabbing');
  if (getApi()) getApi().on_release(e.screenX, e.screenY, mouse.moved);
});

// 兜底：浏览器自己派发的 dblclick（react 重复触发无害）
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
