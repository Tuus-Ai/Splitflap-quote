// Splitflap-quote 桌宠（纯 Electron）：
//   - 双窗口：渲染窗（永久穿透，只显示）+ 输入窗 hitWin（setShape 覆盖本体包围盒，收 pointer）。
//   - 状态机/窗口/交互/坐标全部在本进程（screen API，DIP 统一）；Python 主程序只发行情事件和菜单设置。
//   - 拖拽：按下记锚点（光标相对 hitWin 偏移）→ 每帧 hitWin = 光标 − 锚点（绝对锁，1.5 DIP 死区）→
//     松手精确钳制到主屏 workArea（四边对称 x[0,wa.w−hit.w] y[0,wa.h−hit.h]）。
//   - mini：蟹步(0.12px/ms)→350ms 抛物线跳出屏(弧峰40)→300ms→mini-enter 3.2s→idle；
//           点击 = 350ms 抛物线跳回（避开吸附区 100px）；贴边吸附 = 本体贴边 ±30px 松手。
//   - 尺寸看门狗：OS 缩放手势会拉大窗口时用 setBounds 还原（拖拽中只改尺寸不改位置）。
const { app, BrowserWindow, ipcMain, screen } = require('electron');
const http = require('http');
const net = require('net');
const fs = require('fs');
const path = require('path');
const { CFG, PetState, SpinWatch, M } = require('./state');

function arg(name, def) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : def;
}
const IPC_PORT = parseInt(arg('--ipc-port', '0'), 10);
const PARENT_PID = parseInt(arg('--parent-pid', '0'), 10);
const TRACE = process.argv.includes('--trace') || process.argv.includes('--debug') || !!process.env.PET_TRACE;

// ---- 启动日志：%LOCALAPPDATA%\Splitflap-quote\pet.log（每次启动重写，排查用） ----
function logPath() {
  const base = process.env.LOCALAPPDATA || (app && app.getPath ? app.getPath('userData') : '.');
  return path.join(base, 'Splitflap-quote', 'pet.log');
}
let _logFresh = false;
function logLine(...parts) {
  const msg = parts.map((x) => (typeof x === 'string' ? x : JSON.stringify(x))).join(' ');
  try {
    const p = logPath();
    fs.mkdirSync(path.dirname(p), { recursive: true });
    if (!_logFresh) { _logFresh = true; fs.writeFileSync(p, ''); }
    fs.appendFileSync(p, new Date().toISOString() + ' ' + msg + '\n');
  } catch (e) {}
  if (TRACE) console.log(msg);
}
process.on('uncaughtException', (e) => { logLine('UNCAUGHT ' + (e && e.stack || e)); });
process.on('unhandledRejection', (e) => { logLine('UNHANDLED ' + (e && e.stack || e)); });
// 兼容档位（--ladder=N，由主程序在渲染进程反复崩溃后升级）：
//   0 默认（软渲染 + in-process-gpu）；1 默认 + --no-sandbox；2 正常 GPU + --no-sandbox；
//   3 同 2 + --disable-gpu-sandbox；4 --no-sandbox + --disable-gpu/--disable-gpu-compositing/--disable-software-rasterizer
const LADDER = parseInt(arg('--ladder', '0'), 10) || 0;
if (LADDER <= 1) {
  app.disableHardwareAcceleration();
  app.commandLine.appendSwitch('disable-gpu');
  app.commandLine.appendSwitch('in-process-gpu');
}
const SAFE_WINDOW = process.argv.includes('--safe-window') || process.env.PET_SAFE_WINDOW === '1';

// 主题：状态→素材映射、mini 槽、眼睛、命中框、气泡配色、accessories、优先级。
// 换主题 = 换 theme.json + 素材目录：设置 pet.theme_dir 指向外部主题目录（含 theme.json 与
// assets/<主题>/），或改内置 pet-electron/theme/ + pet-electron/assets/。重启桌宠生效。
const THEME_DIR = arg('--theme-dir', '');
let themeExternal = false;
function loadTheme() {
  if (THEME_DIR) {
    try {
      const t = require(path.join(THEME_DIR, 'theme.json'));
      themeExternal = true;
      return t;
    } catch (e) {
      logLine('theme_dir 加载失败 ' + THEME_DIR + ': ' + (e && e.message) + ' → 回退内置主题');
    }
  }
  return require('./theme/theme.json');
}
const THEME = loadTheme();
const ASSETS_DIR = themeExternal
  ? path.join(THEME_DIR, String(THEME.assets || 'assets/clawd').split('/').pop())
  : (app.isPackaged ? path.join(process.resourcesPath, String(THEME.assets || 'assets/clawd'))
                    : path.join(__dirname, String(THEME.assets || 'assets/clawd')));
const WIN_W = 336, WIN_H = 256;
const HIT_PAD = 0;
const EYE_LERP = 0.5;

let win = null, hitWin = null;
let sock = null, buf = '';

// ---- 状态机 / 行为 ----
const pet = new PetState(CFG);
const spinWatch = new SpinWatch(CFG, 1);
let mini = 0;
let miniPhase = null;
let miniAnim = null;
let preMini = null;
let peek = false;
let cursor = { x: 0, y: 0 };
let lastCursor = null;
let lastMoveT = -99;
let pupilF = [0, 0], pupil = [0, 0], lastPupilSent = [0, 0];
let artNow = '';
let lastSig = null;
let lastGeomAt = 0;
let prevTraceT = 0;
let hitRectClient = null;
let dragging = false, correctUntil = 0;
let lastNormalHit = null;               // 非 mini 态的命中框（win client 坐标），exitMini 换算用
let dragAnchor = null;                  // 按下时本体锚点（光标相对 hitWin 的偏移）
let dragCursor0 = null;                 // 按下时光标屏幕坐标（DIP）
let dragApplied = null;                 // 上次实际应用的 hitWin 位置
let dragMoved = false;
let testDragActive = false;   // 测试用合成拖拽：期间忽略真实 hit-win 事件
let shotN = 0;
let lastDnd = false;
let dblUntil = 0;
let clicks = [];
let inputOn = true;
let savedPos = null;
let restored = false;

function send(obj) {
  if (sock) { try { sock.write(JSON.stringify(obj) + '\n'); } catch (e) {} }
}
function cfgSet(k, v) { send({ t: 'cfg_set', key: k, value: v }); }
function dragNotify(on) { send({ t: 'drag', on: !!on }); }

function nearestWorkArea(cx, cy) {
  let best = null, bestD = Infinity;
  for (const d of screen.getAllDisplays()) {
    const wa = d.workArea;
    const dx = Math.max(wa.x - cx, 0, cx - (wa.x + wa.width));
    const dy = Math.max(wa.y - cy, 0, cy - (wa.y + wa.height));
    const dist = dx * dx + dy * dy;
    if (dist < bestD) { bestD = dist; best = wa; }
  }
  return best || { x: 0, y: 0, width: 1920, height: 1080 };
}
function nearestBounds(cx, cy) {
  let best = null, bestD = Infinity;
  for (const d of screen.getAllDisplays()) {
    const wa = d.workArea, b = d.bounds;
    const dx = Math.max(wa.x - cx, 0, cx - (wa.x + wa.width));
    const dy = Math.max(wa.y - cy, 0, cy - (wa.y + wa.height));
    const dist = dx * dx + dy * dy;
    if (dist < bestD) { bestD = dist; best = b; }
  }
  return best || { x: 0, y: 0, width: 1920, height: 1080 };
}
// 单屏锁定：全部边界判定用主屏（screen.getPrimaryDisplay()，坐标不假设原点）
function primaryWork() { return screen.getPrimaryDisplay().workArea; }
function primaryBounds() { return screen.getPrimaryDisplay().bounds; }
function curWork() { return primaryWork(); }
function restX() {
  const wa = curWork();
  const ratio = CFG.theme.mini.offsetRatio || 0.486;
  return mini === 1 ? wa.x - Math.round(WIN_W * ratio) : wa.x + wa.width - Math.round(WIN_W * (1 - ratio));
}
function walkTargetX() {
  const wa = curWork();
  const m = Math.round(WIN_W * M.M_EDGE);
  return mini === 1 ? wa.x - m : wa.x + wa.width - WIN_W + m;
}
function jumpTargetX() {
  const b = primaryBounds();
  return mini === 1 ? b.x - WIN_W + 1 : b.x + b.width - 1;
}
function easeOut(k) { return k * (2 - k); }
function parabolaArc(k) { return -4 * M.JUMP_PEAK * k * (k - 1); }
function animTo(phase, x, y) {
  miniAnim = { x0: win.getPosition()[0], y0: win.getPosition()[1], x1: Math.round(x), y1: Math.round(y), t0: Date.now() / 1000 };
  miniPhase = phase;
  lastSig = null;
}
function animDone() {
  miniAnim = null; miniPhase = null; lastSig = null; savePos();
}
// Math.round 得到 -0 时 Electron 的 int 转换会抛 conversion failure → 统一规整为 0
function r0(v) { const n = Math.round(v); return n === 0 ? 0 : n; }
function place(x, y) {
  win.setPosition(r0(x), r0(y));
  syncHit();
}

function miniArt(t) {
  const fr = CFG.theme.mini.states;
  // 睡着/打盹优先于「鼠标刚动」和悬停探头：不招手、不探头，只有点击/拖拽才醒
  if (pet.state === 'sleeping' || pet.drowsy) return fr.sleeping.file;
  if (peek) return fr.peek.file;
  if (t - lastMoveT < (CFG.move_hold_sec || 1.2)) return fr.idle.file;
  if (pet.state === 'approval' || pet.state === 'error') return fr.alert.file;
  if (pet.state === 'success') return fr.happy.file;
  if (pet.busy_level > 0 && ['thinking', 'working', 'editing'].includes(pet.state)) return fr.working.file;
  return fr.idle.file;
}
function art(t) {
  const th = CFG.theme;
  if (mini) {
    const ph = miniPhase;
    // 贴左时整体镜像：右手招向屏内（贴右时原生左手已朝屏内）
    const m = mini === 1;
    const ms = th.mini.states || {};
    if (ph === 'crabwalk') return [ms.crabwalk.file, m];
    if (ph === 'jump' || ph === 'pre' || ph === 'enter') {
      const fr = CFG.dnd ? (ms.enter_sleep || ms.enter).file : ms.enter.file;
      return [fr, m];
    }
    if (peek) return [miniArt(t), m];
    if (ph !== 'slide') return [miniArt(t), m];
  }
  const fr = th.states;
  const fileOf = (name) => (fr[name] || fr.idle).file;
  if (t < pet.dizzy_until) return [fileOf('dizzy'), false];
  if (pet.dragging && t - lastMoveT < (CFG.move_hold_sec || 1.2)) return [fileOf('drag'), false];
  if (pet.stage) return [fileOf(pet.stage), false];
  if (t < pet.react_until) {
    const r = (th.reactions || {})[pet.react_kind] || {};
    const files = r.files || [];
    if (files.length) {
      const span = Math.max(0.1, pet.react_until - pet.react_at);
      const i = Math.min(files.length - 1, Math.floor((t - pet.react_at) / span * files.length));
      return [files[i], false];
    }
  }
  if (pet.state === 'working') {
    for (const tier of th.workingTiers || []) if (pet.busy_level >= tier.min) return [tier.file, false];
  }
  let auto = null, mirror = false;
  if (pet.drowsy) auto = fileOf('drowsy');
  else if (pet.egg) auto = pet.egg;
  else if (pet.state === 'idle' && pet.idle_idx) {
    const a = (th.idleAnimations || [])[pet.idle_idx - 1];
    auto = a.file;
    const b = nearestBounds(win.getPosition()[0], win.getPosition()[1]);
    mirror = !!a.mirrorOnRight && win.getPosition()[0] > (b.x + b.width) / 2;
  }
  if (auto) {
    const moving = t - lastMoveT < (CFG.move_hold_sec || 1.2);
    return moving ? [fileOf('idle'), false] : [auto, mirror];
  }
  return [fileOf(pet.state), false];
}

let renderedArt = '';              // 渲染层实际显示的素材（用于排查主/渲染不一致）
function pushState(t) {
  if (!win) return;
  const [artFile, mirror] = art(t);
  artNow = artFile;
  const sig = [artFile, mirror, pet.bubble, pet.bubble_visible, pet.pinned, pet.dragging, mini].join('|');
  if (sig !== lastSig) {
    lastSig = sig;
    win.webContents.send('state', {
      art: artFile, mirror, mini: !!mini, dragging: pet.dragging,
      bubble_mode: CFG.bubble, pupil,
      bubble: pet.bubble || (t < pet.react_until ? '？' : ''),
      bubble_visible: pet.bubble_visible, pinned: pet.pinned,
    });
    setTimeout(reportGeom, 40);
  }
}

function trackEyes(t) {
  const eye = CFG.theme.eye;
  const key = mini ? 'mini' : (pet.drowsy ? 'drowsy' : pet.state);
  if (pet.dragging || t < pet.react_until || t < pet.dizzy_until || !eye.followStates.includes(key)) {
    pupilF = [0, 0]; pupil = [0, 0];
    if (lastPupilSent[0] !== 0 || lastPupilSent[1] !== 0) {
      lastPupilSent = [0, 0];
      win.webContents.send('eye', { pupil: [0, 0] });
    }
    return;
  }
  const [wx, wy] = win.getPosition();
  const ex = wx + WIN_W * eye.ratioX;
  const ey = wy + WIN_H * eye.ratioY;
  const c = screen.getCursorScreenPoint();
  const dx = c.x - ex, dy = c.y - ey;
  const d = Math.hypot(dx, dy);
  let tx = 0, ty = 0;
  if (d > 1e-6) {
    const k = Math.min(1, d / (WIN_W * 0.6)) * eye.maxOffset / d;
    tx = dx * k; ty = dy * k;
  }
  // 极简态的眼睛方向（视觉方向）：
  //   - 平移过程中：看移动方向（往左滑看左、往右滑看右）
  //   - 静止贴边：朝屏内（贴左看右、贴右看左）
  //   - 探头（角色探出来）或展开后：完全跟随鼠标
  // 贴左时整体镜像，SVG 内的 tx 会随之左右翻转 → 视觉方向 = mirror × tx，这里先算出视觉方向
  // 再换算回内部 tx（视觉 = mirror × 内部 → 内部 = 视觉 × mirror）。
  let fastEye = false;
  if (mini && !peek) {
    const mirror = mini === 1 ? -1 : 1;
    // 只有「窗口真的在平移」的相位才看移动方向；enter/pre 是停在原地的动画 → 朝屏内
    const moving = miniAnim && ['crabwalk', 'slide', 'jump'].includes(miniPhase)
      && miniAnim.x1 !== miniAnim.x0;
    const visual = moving
      ? (Math.sign(miniAnim.x1 - miniAnim.x0) || 1)
      : (mini === 1 ? 1 : -1);       // 贴左看右、贴右看左（朝屏内）
    tx = visual * mirror * eye.maxOffset;
    fastEye = moving;      // 平移中直接切向移动方向（缓动会看起来"没生效"）
  }
  const kx = fastEye ? 1 : EYE_LERP;
  pupilF = [pupilF[0] + (tx - pupilF[0]) * kx, pupilF[1] + (ty - pupilF[1]) * EYE_LERP];
  pupil = [Math.round(pupilF[0] * 10) / 10, Math.round(pupilF[1] * 10) / 10];
  // 瞳孔没变就不发 IPC：渲染层每次收到都会改 SVG transform（触发整帧重绘）
  if (pupil[0] !== lastPupilSent[0] || pupil[1] !== lastPupilSent[1]) {
    lastPupilSent = pupil;
    win.webContents.send('eye', { pupil });
  }
}

function enterMini(side, viaMenu) {
  if (mini) return;
  const wa = curWork();
  if (!side) side = win.getPosition()[0] + WIN_W / 2 <= wa.x + wa.width / 2 ? 1 : 2;
  preMini = [getHitPos()[0], getHitPos()[1]];
  mini = side;
  CFG.mini_mode = true;
  peek = false;
  lastSig = null;
  if (viaMenu) animTo('crabwalk', walkTargetX(), win.getPosition()[1]);
  else animTo('slide', restX(), win.getPosition()[1]);
}
function tickMini(t) {
  if (!miniPhase || !miniAnim) return;
  const a = miniAnim;
  const te = t - a.t0;   // t 与 a.t0 都是秒
  if (miniPhase === 'crabwalk') {
    const dist = a.x1 - a.x0;
    const dur = Math.abs(dist) / (M.CRABWALK_SPEED * 1000);
    if (TRACE && Math.floor(t) !== Math.floor(prevTraceT || 0)) {
      prevTraceT = t;
      console.log('CRAB', JSON.stringify({ t, t0: a.t0, te, dist, dur, x0: a.x0, x1: a.x1 }));
    }
    if (dur <= 0.02 || te >= dur) { place(a.x1, a.y1); animTo('jump', jumpTargetX(), a.y1); }
    else place(a.x0 + dist * easeOut(Math.min(1, te / dur)), a.y1);
  } else if (miniPhase === 'jump') {
    const k = Math.min(1, te / M.JUMP_DURATION);
    place(a.x0 + (a.x1 - a.x0) * easeOut(k), a.y1 - parabolaArc(k));
    if (k >= 1) animTo('pre', a.x1, a.y1);
  } else if (miniPhase === 'pre') {
    if (te >= M.PRELOAD_S) { place(restX(), a.y1); animTo('enter', restX(), a.y1); }
  } else if (miniPhase === 'enter') {
    if (te >= M.ENTER_S) animDone();
  } else if (miniPhase === 'slide') {
    const k = Math.min(1, te / M.SLIDE_S);
    place(a.x0 + (a.x1 - a.x0) * easeOut(k), a.y1);
    if (k >= 1) animTo('enter', a.x1, a.y1);
  } else if (miniPhase === 'peek-in' || miniPhase === 'peek-out') {
    const k = Math.min(1, te / M.PEEK_DUR);
    place(a.x0 + (a.x1 - a.x0) * easeOut(k), a.y1);
    if (k >= 1) animDone();
  } else if (miniPhase === 'exit-jump') {
    const k = Math.min(1, te / M.JUMP_DURATION);
    place(a.x0 + (a.x1 - a.x0) * easeOut(k),
          a.y0 + (a.y1 - a.y0) * easeOut(k) - parabolaArc(k));
    if (k >= 1) animDone();
  }
}
function tickPeek(t) {
  if (!mini || miniPhase || !hitRectClient) return;
  const [wx, wy] = win.getPosition();
  const hx = wx + hitRectClient[0], hy = wy + hitRectClient[1];
  const hw = hitRectClient[2], hh = hitRectClient[3];
  const asleep = pet.state === 'sleeping' || pet.drowsy;
  const over = !asleep && cursor.x >= hx && cursor.x <= hx + hw && cursor.y >= hy && cursor.y <= hy + hh;
  const off = M.PEEK_DIST * (mini === 1 ? 1 : -1);
  if (over && !peek) { peek = true; animTo('peek-in', win.getPosition()[0] + off, win.getPosition()[1]); }
  else if (!over && peek) { peek = false; animTo('peek-out', win.getPosition()[0] - off, win.getPosition()[1]); }
}
function hitSize() {
  return hitRectClient ? [hitRectClient[2], hitRectClient[3]] : [WIN_W, WIN_H];
}
function getHitPos() {
  return hitWin ? hitWin.getPosition() : win.getPosition();
}
// 把 hitWin（=本体包围盒）放到屏幕坐标 (x,y)；渲染窗 win 只同步 = hit 位置 − hitRect 偏移
function setHitPos(x, y) {
  if (!hitRectClient) return;
  win.setPosition(r0(x - hitRectClient[0]), r0(y - hitRectClient[1]));
  syncHit();
  if (TRACE) console.log('SET-HIT', JSON.stringify({ x, y, win: win.getPosition(), hit: hitWin ? hitWin.getPosition() : null, rect: hitRectClient }));
}
// 钳制 hitWin 到主屏 workArea（四边对称，本体贴边）
function clampHit(x, y) {
  const wa = primaryWork();
  const [w, h] = hitSize();
  return {
    x: Math.max(wa.x, Math.min(x, wa.x + wa.width - w)),
    y: Math.max(wa.y, Math.min(y, wa.y + wa.height - h)),
  };
}
function nearEdge() {
  const [hx, hy] = getHitPos();
  const [w, h] = hitSize();
  const wa = primaryWork();
  const tol = M.SNAP_TOL;
  if (hx + w >= wa.x + wa.width - tol) return 2;
  if (hx <= wa.x + tol) return 1;
  return 0;
}
function exitMini(unlock) {
  if (!mini) return;
  mini = 0;
  CFG.mini_mode = false;
  peek = false;
  miniPhase = null; miniAnim = null;
  pet.hideBubble();
  const wa = primaryWork();
  const tol = M.SNAP_TOL;
  const nh = lastNormalHit || hitRectClient || [0, 0, WIN_W, WIN_H];  // 非 mini 命中框（win client）
  const hw = nh[2], hh = nh[3];
  const bp = preMini || getHitPos();
  let bx = Math.max(wa.x, Math.min(bp[0], wa.x + wa.width - hw));
  let by = Math.max(wa.y, Math.min(bp[1], wa.y + wa.height - hh));
  if (bx >= wa.x + wa.width - hw - tol) bx = wa.x + wa.width - hw - tol - 100;
  if (bx <= wa.x + tol) bx = wa.x + tol + 100;
  preMini = null;
  // 动画在 win 坐标系里跑：目标 win = 目标 hit 位置 − hit 偏移
  animTo('exit-jump', bx - nh[0], by - nh[1]);
  if (unlock) cfgSet('mini_mode', false);
}

function savePos() {
  if (mini) return;                       // mini 贴边态不存（展开后重存）
  const [x, y] = getHitPos();
  if (savedPos && Math.abs(x - savedPos[0]) < 8 && Math.abs(y - savedPos[1]) < 8) return;
  savedPos = [x, y];
  cfgSet('pet_pos', [x, y]);
}

// ---- IPC ----
function handleMsg(m) {
  if (m.t === 'ev') {
    pet.feed(m, Date.now() / 1000);
  } else if (m.t === 'cfg') {
    Object.assign(CFG, m.cfg || {});
    ensureHook(CFG.hook_port);
    pushCfgToRenderer();
    if (CFG.meeting || !CFG.visible) { win.hide(); hideHitWin(); }
    else { win.show(); showHitWin(); }        // 恢复时连输入窗一起放回来
    if (CFG.mini_mode && !mini) enterMini(null, true);
    else if (!CFG.mini_mode && mini) exitMini(false);
    if (!restored && CFG.pet_pos) restorePos();    // 等 hitRectClient 就绪，restorePos 内再置 restored
    selfCheck('cfg');
  } else if (m.t === 'ctrl') {
    if (m.c === 'show') { win.show(); showHitWin(); }
    else if (m.c === 'hide') { win.hide(); hideHitWin(); }
    else if (m.c === 'input') inputOn = !!m.v;
    else if (m.c === 'topmost') { win.setAlwaysOnTop(!!m.v, 'screen-saver'); hitWin.setAlwaysOnTop(!!m.v, 'screen-saver'); }
    else if (m.c === 'drag-end') {
      // 物理按键看门狗兜底：pointerup 丢失时由 Python（GetAsyncKeyState）通知结束拖拽
      if (dragging) {
        dragging = false;
        dragNotify(false);
        correctUntil = Date.now() + 2000;
        syncHit();
        onRelease(Date.now() / 1000, cursor, true);
      }
    }
    else if (m.c === 'quit') app.quit();
  } else if (m.t === 'test') {
    if (m.c === 'drag') testDrag(1);
    else if (m.c === 'drag-left') testDrag(-1);
    else if (m.c === 'move') { setHitPos(m.x, m.y); }
    else if (m.c === 'click') testClick(false);
    else if (m.c === 'tap') testClick(false, m.x, m.y);
    else if (m.c === 'drag-on') { pet.dragging = true; lastMoveT = Date.now() / 1000; }
    else if (m.c === 'opaque') switchToOpaque('test');
    else if (m.c === 'fail-render') onRenderFailure('test');
    else if (m.c === 'drag-off') { pet.dragging = false; }
    else if (m.c === 'double') testClick(true);
    else if (m.c === 'spin') pet.spin(Date.now() / 1000);
    else if (m.c === 'shot') {                       // 文档截图（PET_SHOT_DIR 存在才生效）
      const dir = process.env.PET_SHOT_DIR;
      if (!dir) return;
      const p = path.join(dir, 'f' + String(shotN++).padStart(5, '0') + '.png');
      win.webContents.capturePage().then((img) => fs.writeFileSync(p, img.toPNG())).catch(() => {});
    }
    else if (m.c === 'shot2') {                      // 高清文档截图：CDP 按 m.x 倍矢量重渲染（透明背景）
      const dir = process.env.PET_SHOT_DIR;
      if (!dir) return;
      const p = path.join(dir, 'f' + String(shotN++).padStart(5, '0') + '.png');
      (async () => {
        const wc = win.webContents;
        let attached = false;
        try {
          if (!wc.debugger.isAttached()) { wc.debugger.attach('1.3'); attached = true; }
          await wc.debugger.sendCommand('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
          const b = win.getBounds();
          const r = await wc.debugger.sendCommand('Page.captureScreenshot', {
            format: 'png', clip: { x: 0, y: 0, width: b.width, height: b.height, scale: m.x || 3 },
          });
          fs.writeFileSync(p, Buffer.from(r.data, 'base64'));
        } catch (e) { console.log('shot2 err', e && e.message); }
        finally { if (attached) { try { wc.debugger.detach(); } catch (e) {} } }
      })();
    }
    else if (m.c === 'status') send({ t: 'status', pos: win.getPosition(),
                                       hit: hitWin ? hitWin.getPosition() : null,
                                       hitBounds: hitWin ? hitWin.getBounds() : null,
                                       winVisible: win ? win.isVisible() : false,
                                       hitVisible: hitWin ? hitWin.isVisible() : false,
                                       rect: hitRectClient,
                                       art: artNow, mini, phase: miniPhase,
                                       renderedArt, opaque: opaqueWindow,
                                       state: pet.state, bubble: pet.bubble,
                                       bubble_visible: pet.bubble_visible, pinned: pet.pinned,
                                       dragging: pet.dragging, pupil,
                                       dizzy: Date.now() / 1000 < pet.dizzy_until });
    else if (m.c === 'topology') {
      send({ t: 'topology',
             primaryBounds: screen.getPrimaryDisplay().bounds,
             primaryWork: screen.getPrimaryDisplay().workArea,
             winBounds: win.getBounds(), winPos: win.getPosition(),
             hitWinBounds: hitWin ? hitWin.getBounds() : null,
             cursor: screen.getCursorScreenPoint(),
             hitRect: hitRectClient, mini, phase: miniPhase });
    }
    else if (m.c === 'fixsize') {
      if (win) {
        const b = win.getBounds();
        win.setBounds({ x: b.x, y: b.y, width: WIN_W, height: WIN_H });
        send({ t: 'bounds', before: b, after: win.getBounds() });
      }
    }
    else if (m.c === 'displays') {
      send({ t: 'displays', displays: screen.getAllDisplays().map((d) => ({
        x: d.bounds.x, y: d.bounds.y, w: d.bounds.width, h: d.bounds.height,
        wx: d.workArea.x, wy: d.workArea.y, ww: d.workArea.width, wh: d.workArea.height,
        primary: d.bounds.x === 0 && d.bounds.y === 0 })) });
    }
  }
}

// ---- 启动自检：写 pet.log（位置/尺寸/可见/透明/屏幕/DPI/端口/连接）----
let lastSelfCheck = 0;
function selfCheck(stage) {
  try {
    const d = screen.getPrimaryDisplay();
    const wb = win && !win.isDestroyed() ? win.getBounds() : null;
    logLine('[selfcheck ' + stage + ']',
      'win=' + JSON.stringify(wb),
      'visible=' + (wb ? win.isVisible() : false),
      'opaque=' + opaqueWindow,
      'hit=' + JSON.stringify(hitWin && !hitWin.isDestroyed() ? hitWin.getBounds() : null),
      'screen=' + JSON.stringify(d.bounds),
      'work=' + JSON.stringify(d.workArea),
      'scale=' + d.scaleFactor,
      'displays=' + screen.getAllDisplays().length,
      'ipcPort=' + IPC_PORT,
      'connected=' + !!sock,
      'assets=' + ASSETS_DIR,
      'theme=' + (themeExternal ? 'external' : 'builtin'));
  } catch (e) { logLine('[selfcheck] err ' + (e && e.message)); }
}

function validPetPos(p) {
  if (!Array.isArray(p) || p.length !== 2) return false;
  const x = Number(p[0]), y = Number(p[1]);
  if (!Number.isFinite(x) || !Number.isFinite(y)) return false;
  const wa = primaryWork();
  const [w, h] = hitSize();
  const cx = x + w / 2, cy = y + h / 2;       // 中心点必须在主屏 workArea 内（分辨率 / 多屏变化 → 失效）
  return cx >= wa.x && cx <= wa.x + wa.width && cy >= wa.y && cy <= wa.y + wa.height;
}
function centerHitPos() {
  const wa = primaryWork();
  const [w, h] = hitSize();
  return { x: Math.round(wa.x + (wa.width - w) / 2), y: Math.round(wa.y + (wa.height - h) / 2) };
}
function restorePos() {
  if (!hitRectClient) return;            // 等命中框就绪
  if (validPetPos(CFG.pet_pos)) {
    const cp = clampHit(CFG.pet_pos[0], CFG.pet_pos[1]);
    setHitPos(cp.x, cp.y);
  } else {
    if (CFG.pet_pos) logLine('[pos] 记忆位置无效/越界，重置为居中: ' + JSON.stringify(CFG.pet_pos));
    const c = centerHitPos();
    setHitPos(c.x, c.y);
    savedPos = [c.x, c.y];
    cfgSet('pet_pos', [c.x, c.y]);
  }
  restored = true;
}

function connect() {
  if (!IPC_PORT) return;
  let fails = 0, logged = false;
  const retry = () => {
    const s = net.connect(IPC_PORT, '127.0.0.1', () => {
      sock = s;
      fails = 0;
      if (!logged) { logged = true; logLine('[ipc] connected port=' + IPC_PORT); }
      s.on('data', (d) => {
        buf += d.toString('utf8');
        let i;
        while ((i = buf.indexOf('\n')) >= 0) {
          const line = buf.slice(0, i);
          buf = buf.slice(i + 1);
          try { handleMsg(JSON.parse(line)); } catch (e) { logLine('MSGH ERR ' + (e && e.stack || e)); }
        }
      });
      s.on('close', () => { sock = null; setTimeout(retry, 1000); });
      send({ t: 'hello' });
    });
    s.on('error', () => {
      fails++;
      if (fails === 1 || fails % 30 === 0) logLine('[ipc] 连不上主程序端口 ' + IPC_PORT + '（第 ' + fails + ' 次），继续重试；窗口照常显示');
      setTimeout(retry, 1000);
    });
  };
  retry();
}

function parentAlive() {
  if (!PARENT_PID) return true;
  try { process.kill(PARENT_PID, 0); return true; } catch (e) { return false; }
}

// ---- 窗口 ----
// 内置占位角色：素材目录缺失时兜底，窗口不空白（棕色小方块 + 两只眼睛）
const FALLBACK_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-15 -25 45 45" width="500" height="500">
<g id="body-js"><rect x="2" y="6" width="11" height="7" fill="#DE886D"/>
<rect x="-1.5" y="9" width="3" height="2" fill="#DE886D"/><rect x="13.5" y="9" width="2" height="2" fill="#DE886D"/>
<g id="eyes-js" fill="#000"><rect x="4" y="8" width="1" height="2"/><rect x="10" y="8" width="1" height="2"/></g></g>
<g fill="#DE886D"><rect x="3" y="13" width="1" height="3"/><rect x="5" y="13" width="1" height="3"/><rect x="9" y="13" width="1" height="3"/><rect x="11" y="13" width="1" height="3"/></g>
<g id="shadow-js"><rect x="3" y="16" width="9" height="1" fill="#000" opacity="0.4"/></g></svg>`;

function themeTemplateIds() {
  const out = new Set();
  const add = (f) => { if (f) out.add(String(f).replace(/\.svg$/, '').replace(/\//g, '-')); };
  const th = THEME || {};
  for (const st of Object.values(th.states || {})) add(st && st.file);
  for (const st of Object.values((th.mini || {}).states || {})) add(st && st.file);
  for (const a of th.idleAnimations || []) add(a && a.file);
  for (const r of Object.values(th.reactions || {})) for (const f of (r && r.files) || []) add(f);
  for (const t of th.workingTiers || []) add(t && t.file);
  for (const a of th.accessories || []) add(a && a.file);
  return [...out];
}

let assetsWarned = false;
function buildHtml() {
  // 素材：主题根目录的 *.svg + mini/ 子目录（层级与主题配置里的路径一致）
  const tpl = [];
  const walk = (dir, prefix) => {
    let files = [];
    try { files = fs.readdirSync(dir); } catch (e) { return; }
    for (const f of files) {
      const full = path.join(dir, f);
      if (fs.statSync(full).isDirectory()) { walk(full, prefix + f + '/'); continue; }
      if (!f.endsWith('.svg')) continue;
      const svg = fs.readFileSync(full, 'utf8');
      // 模板 id 里的目录分隔符统一换成 '-'：渲染层按同样规则查（mini/xxx.svg → sv-mini-xxx）
      const id = (prefix + f.replace('.svg', '')).replace(/\//g, '-');
      tpl.push(`<template id="sv-${id}">${svg}</template>`);
    }
  };
  let assetsDir = ASSETS_DIR;
  if (!fs.existsSync(assetsDir)) {
    const alt = path.join(__dirname, 'assets', 'clawd');      // dev / 兜底
    logLine('[assets] 素材目录缺失: ' + assetsDir + (fs.existsSync(alt) ? ' → 尝试 ' + alt : ''));
    assetsDir = fs.existsSync(alt) ? alt : '';
  }
  if (assetsDir) walk(assetsDir, '');
  if (!tpl.length) {
    logLine('[assets] 没找到任何 SVG → 使用内置占位图形（窗口不空白）');
    if (!assetsWarned) {
      assetsWarned = true;
      notice('桌宠素材缺失：' + ASSETS_DIR + '\n已用占位图形显示。请把 pet-electron.zip 完整解压到 exe 同目录（或检查 resources/assets/clawd）。');
    }
    for (const id of themeTemplateIds()) tpl.push(`<template id="sv-${id}">${FALLBACK_SVG}</template>`);
  }
  const css = fs.readFileSync(path.join(__dirname, 'styles.css'), 'utf8');
  const js = fs.readFileSync(path.join(__dirname, 'renderer.js'), 'utf8');
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head>
<body><div id="stage"></div>
<div id="accessories"></div>
<div id="bubble"><div class="body" id="bubble-body"></div><div class="pin" id="bubble-pin">📌</div></div>
${tpl.join('\n')}
<script>${js}</script></body></html>`;
}

// 给主程序/用户的一个轻量提示通道（Python 收到后弹提示框）
function notice(text) {
  logLine('[notice] ' + text);
  send({ t: 'notice', text });
}

const HIT_HTML = `<!doctype html><html><head><meta charset="utf-8">
<style>html,body{margin:0;padding:0;background:transparent;overflow:hidden;user-select:none;cursor:grab}
body.grabbing{cursor:grabbing}</style>
</head><body>
<script>
const { ipcRenderer } = require('electron');
let down = false, sx = 0, sy = 0, moved = false, lastDown = 0, lastX = 0, lastY = 0;
window.addEventListener('mousedown', (e) => {
  if (e.button !== 0) return;
  const now = Date.now();
  if (now - lastDown < 400 && Math.abs(e.clientX - lastX) + Math.abs(e.clientY - lastY) < 6) {
    ipcRenderer.send('hit-win', { type: 'double', x: e.clientX, y: e.clientY });
    lastDown = 0;
  } else {
    lastDown = now; lastX = e.clientX; lastY = e.clientY;
  }
  down = true; moved = false; sx = e.clientX; sy = e.clientY;
  document.body.classList.add('grabbing');
  ipcRenderer.send('hit-win', { type: 'down', x: e.clientX, y: e.clientY });
  e.preventDefault();
});
window.addEventListener('mousemove', (e) => {
  if (!down) return;
  if (Math.abs(e.clientX - sx) + Math.abs(e.clientY - sy) > 3) moved = true;
  ipcRenderer.send('hit-win', { type: 'move', x: e.clientX, y: e.clientY });
});
window.addEventListener('mouseup', (e) => {
  if (!down) return;
  down = false;
  document.body.classList.remove('grabbing');
  ipcRenderer.send('hit-win', { type: 'up', x: e.clientX, y: e.clientY, moved });
});
window.addEventListener('contextmenu', (e) => {
  e.preventDefault();
  ipcRenderer.send('hit-win', { type: 'menu', x: e.clientX, y: e.clientY });
});
</script></body></html>`;

function pushCfgToRenderer() {
  if (!win) return;
  win.webContents.send('cfg', {
    theme: CFG.theme,
    bubble: CFG.theme.bubble,
    accessories: CFG.theme.accessories || [],
  });
}
let renderFailures = 0;
let opaqueWindow = SAFE_WINDOW;     // 不透明兜底（--safe-window / 渲染异常时自动降级）
let noSandboxTried = false;         // 渲染进程崩溃（杀软注入沙箱）→ 关闭沙箱重试

function createRender(x, y) {
  win = new BrowserWindow({
    width: WIN_W, height: WIN_H, x, y,
    transparent: !opaqueWindow, backgroundColor: opaqueWindow ? '#1b1f27' : '#00000000',
    frame: false, alwaysOnTop: true, skipTaskbar: true,
    focusable: false, resizable: false, movable: false, hasShadow: false,
    fullscreenable: false, enableLargerThanScreen: true,
    webPreferences: { nodeIntegration: true, contextIsolation: false, backgroundThrottling: false },
  });
  win.setAlwaysOnTop(true, 'screen-saver');
  win.setIgnoreMouseEvents(true);
  win.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(buildHtml()));
  win.webContents.on('did-finish-load', pushCfgToRenderer);
  if (TRACE) win.webContents.on('console-message', (e, level, msg) => logLine('RENDER ' + msg));
  win.webContents.on('render-process-gone', (e, details) => {
    logLine('[render-process-gone] reason=' + (details && details.reason) + ' exitCode=' + (details && details.exitCode));
    onRenderFailure('renderer gone: ' + (details && details.reason));
  });
  win.webContents.on('did-fail-load', (e, code, desc) => {
    logLine('[did-fail-load] ' + code + ' ' + desc);
    onRenderFailure('did-fail-load ' + code);
  });
  win.on('unresponsive', () => logLine('[unresponsive] renderer unresponsive'));
  win.on('closed', () => {
    if (recreatingWin) { recreatingWin = false; return; }   // 我们自己在重建窗口（兜底切换）→ 不退出
    win = null; app.quit();
  });
  logLine('[render] created ' + JSON.stringify(win.getBounds()) + ' opaque=' + opaqueWindow + ' visible=' + win.isVisible());
}

let recreatingWin = false;
function recreateRenderWindow() {
  const b = win && !win.isDestroyed() ? win.getBounds() : { x: 200, y: 200 };
  recreatingWin = true;
  try { if (win) win.destroy(); } catch (e) {}
  win = null;
  createRender(b.x, b.y);
  win.show();
  if (!(CFG.meeting || !CFG.visible)) showHitWin();
}

function switchToOpaque(reason) {
  if (opaqueWindow) { logLine('[fallback] 已经是不透明窗口，跳过'); return; }
  logLine('[fallback] 渲染异常，降级为不透明窗口: ' + reason);
  opaqueWindow = true;
  recreateRenderWindow();
  notice('桌宠渲染异常（' + reason + '），已切换为不透明窗口继续显示。\n如果频繁出现，可在右键 → 桌宠菜单里点诊断，或删除 %LOCALAPPDATA%\\Splitflap-quote\\settings.json 的 pet.pet_pos 后重试。');
}

function writeLadder(n) {
  try { fs.writeFileSync(path.join(path.dirname(logPath()), 'pet.ladder'), String(n)); } catch (e) {}
}
function onRenderFailure(reason) {
  renderFailures++;
  logLine('[render-fail #' + renderFailures + '] ' + reason + ' (ladder=' + LADDER + ')');
  // 第一次 reload；第二次关渲染沙箱重建；第三次降级不透明窗口；
  // 第四次还不行 → 升级兼容档位并退出，让主程序带新参数重启 Electron
  if (renderFailures === 1) {
    setTimeout(() => {
      if (!win || win.isDestroyed()) return;
      try { win.webContents.reload(); } catch (e) {}
    }, 500);
    return;
  }
  if (!noSandboxTried) {
    noSandboxTried = true;
    try { app.commandLine.appendSwitch('no-sandbox'); } catch (e) {}
    logLine('[render-fail] 关闭渲染沙箱（--no-sandbox）后重建窗口');
    setTimeout(() => { try { recreateRenderWindow(); } catch (e) { logLine('重建失败 ' + e); } }, 300);
    return;
  }
  if (!opaqueWindow) { setTimeout(() => switchToOpaque(reason), 300); return; }
  if (renderFailures >= 4) {
    if (LADDER < 4) {
      writeLadder(LADDER + 1);
      logLine('[render-fail] 档位 ' + LADDER + ' 无效 → 退出，主程序将以档位 ' + (LADDER + 1) + ' 重启');
      setTimeout(() => app.exit(0), 200);
    } else {
      logLine('[render-fail] 所有兼容档位都失败，放弃');
    }
    return;
  }
  setTimeout(() => {
    if (!win || win.isDestroyed()) return;
    try { win.webContents.reload(); } catch (e) {}
  }, 800);
}

function createWindows() {
  // 初始位置：主屏 workArea 居中（位置记忆由 restorePos 覆盖）
  const wa = primaryWork();
  const x0 = Math.round(wa.x + (wa.width - WIN_W) / 2);
  const y0 = Math.round(wa.y + (wa.height - WIN_H) / 2);
  createRender(x0, y0);
  hitWin = new BrowserWindow({
    width: 100, height: 80, x: 260, y: 260,
    transparent: true, frame: false, alwaysOnTop: true, skipTaskbar: true,
    focusable: true, resizable: false, movable: false, hasShadow: false,
    fullscreenable: false, enableLargerThanScreen: true,
    webPreferences: { nodeIntegration: true, contextIsolation: false, backgroundThrottling: false },
  });
  hitWin.setAlwaysOnTop(true, 'screen-saver');
  hitWin.setShape([{ x: 0, y: 0, width: 100, height: 80 }]);
  hitWin.setIgnoreMouseEvents(false);
  hitWin.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(HIT_HTML));
  hitWin.on('closed', () => { hitWin = null; });
}

ipcMain.on('hit-rect', (e, rect) => {
  if (dragging) return;                   // 拖拽中冻结命中框，不抖动
  if (TRACE) console.log('HIT-RECT', JSON.stringify({ rect, old: hitRectClient }));
  hitRectClient = rect && rect.length === 4 ? rect : null;
  if (hitRectClient && !mini) lastNormalHit = hitRectClient;
  syncHit();
  if (!restored && CFG.pet_pos && hitRectClient) setTimeout(restorePos, 0);   // 别在 renderer 发来的 IPC 回调里同步改窗口（会卡死主进程）
});
ipcMain.on('to-main', (e, obj) => {
  if (obj && obj.t === 'geom' && win) {
    obj.pos = win.getPosition(); obj.mini = !!mini;
    if (obj.art) renderedArt = obj.art;      // 渲染层实际显示的素材（排查主/渲染不一致）
  }
  send(obj);
});
// 恢复输入窗：会议/DND 退出后必须把 hitWin 放回来，否则 pet 看得见但点不动。
// setIgnoreMouseEvents(false) 保证可交互；syncHit() 按当前本体命中框重新对齐位置与形状。
function showHitWin() {
  if (!hitWin) return;
  hitWin.setIgnoreMouseEvents(false);
  hitWin.show();
  syncHit();
}
function hideHitWin() {
  if (hitWin) hitWin.hide();
}

function syncHit() {
  if (!win || !hitWin || !hitRectClient) return;
  const [wx, wy] = win.getPosition();
  const x = r0(wx + hitRectClient[0] - HIT_PAD);
  const y = r0(wy + hitRectClient[1] - HIT_PAD);
  const w = Math.max(20, Math.round(hitRectClient[2] + HIT_PAD * 2));
  const h = Math.max(20, Math.round(hitRectClient[3] + HIT_PAD * 2));
  const b = hitWin.getBounds();
  if (b.x !== x || b.y !== y || b.width !== w || b.height !== h) {
    hitWin.setBounds({ x, y, width: w, height: h });
    if (b.width !== w || b.height !== h) hitWin.setShape([{ x: 0, y: 0, width: w, height: h }]);
  }
}
function reportGeom() {
  if (!win) return;
  lastGeomAt = Date.now();
  win.webContents.send('ask-geom');
}


function inPinZone(cur) {
  // 图钉在气泡右上角（气泡区 = hit 框下部；右侧 26 DIP 带）
  if (!pet.bubble_visible || !hitRectClient) return false;
  const [hx, hy] = getHitPos();
  const [w, h] = hitSize();
  return cur.y > hy + h - 60 && cur.x > hx + w - 26;
}

ipcMain.on('hit-win', (e, m) => {
  if (!win || !hitWin) return;
  if (testDragActive) return;               // 合成测试拖拽中，忽略干扰事件
  const hb = hitWin.getPosition();           // hitWin = 本体包围盒（屏幕 DIP）
  const cur = { x: hb[0] + m.x, y: hb[1] + m.y };
  const t = Date.now() / 1000;
  if (m.type === 'down') {
    if (!inputOn) return;
    dragging = true;
    dragAnchor = { x: m.x, y: m.y };            // = cursor0 − hitWinPos0（本体锚点）
    dragCursor0 = { x: cur.x, y: cur.y };
    dragApplied = { x: hb[0], y: hb[1] };
    dragMoved = false;
    dragNotify(true);
    clicks = clicks.filter((c) => t - c < 1.5);
    clicks.push(t);
    if (pet.state !== 'sleeping') pet.poke(t);
    if (!mini && pet.state !== 'sleeping') pet.dragging = true;
  } else if (m.type === 'double') {
    if (!inputOn) return;
    pet.react('double', t);
    dblUntil = t + 0.4;
  } else if (m.type === 'move') {
    if (!dragging) return;
    if (mini) return;                            // 吸附态不可拖
    // 光标屏幕坐标（DIP）：hitWin 位置 + 事件 client 坐标（hitWin 每帧随光标移动 → 自洽）
    const c = { x: hb[0] + m.x, y: hb[1] + m.y };
    if (Math.abs(c.x - dragCursor0.x) + Math.abs(c.y - dragCursor0.y) > 3) dragMoved = true;
    // 绝对锚点：hitWin 位置 = 光标 − 按下时本体锚点（不用 screenX/增量累计）
    const target = { x: c.x - dragAnchor.x, y: c.y - dragAnchor.y };
    // 死区 1.5 DIP + 残差累计（按住不动/鼠标微漂不移动窗口）
    if (Math.abs(target.x - dragApplied.x) + Math.abs(target.y - dragApplied.y) >= 1.5) {
      if (TRACE) console.log('DRAG', JSON.stringify({ c, anchor: dragAnchor, target, hit: hb, win: win.getPosition() }));
      setHitPos(target.x, target.y);
      dragApplied = target;
    }
    // 拖拽中不做 clamp / 尺寸纠偏 / lean / eye / transition（松手后统一处理）
  } else if (m.type === 'up') {
    if (!dragging) return;
    dragging = false;
    dragNotify(false);
    correctUntil = Date.now() + 2000;
    if (!mini) {
      const c = { x: hb[0] + m.x, y: hb[1] + m.y };
      onRelease(t, c, dragMoved);
    } else {
      onRelease(t, cur, dragMoved);
    }
  } else if (m.type === 'menu') {
    // 本体右键不弹菜单（功能在主卡片「桌宠」级联）
  }
});

function onRelease(t, cur, moved) {
  if (!inputOn) return;
  pet.dragging = false;
  if (mini) {                                   // 吸附态：点击=展开，不做钳制/位置记忆
    if (!moved) exitMini(true);
    return;
  }
  // 松手：精确钳制 hitWin（=本体）到主屏 workArea
  const hp = getHitPos();
  const cp = clampHit(hp[0], hp[1]);
  if (TRACE) console.log('REL', JSON.stringify({ hp, cp, size: hitSize(), wa: primaryWork(), rect: hitRectClient }));
  setHitPos(cp.x, cp.y);
  if (TRACE) console.log('REL-after', JSON.stringify({ hit: getHitPos(), win: win.getPosition() }));
  reportGeom();                                  // 刷新命中框（拖拽中冻结过）
  // 200ms 后位置纠偏：Win11 缩放手势残余写入盖过钳制时再收一次
  setTimeout(() => {
    if (win && !dragging && !mini) {
      const p2 = clampHit(getHitPos()[0], getHitPos()[1]);
      setHitPos(p2.x, p2.y);
    }
  }, 200);
  savePos();
  if (moved) {
    pet.poke(t);
    const side = nearEdge();
    if (side) {
      enterMini(side, false);
      cfgSet('mini_mode', true);
    }
    return;
  }
  if (inPinZone(cur)) { pet.togglePin(t); return; }
  if (pet.state === 'sleeping') {
    const txt = pet.bubble || pet._stateBubble();
    pet.poke(t);
    if (txt) { pet.bubble = txt; pet.showBubble(t); }
    return;
  }
  if (clicks.length >= 3 && t > dblUntil) {
    clicks = [];
    pet.react('annoyed', t);
  } else if (t > dblUntil) {
    const [hw] = hitSize();
    const mid = getHitPos()[0] + hw / 2;
    pet.react(cur.x < mid ? 'click_left' : 'click_right', t);
    pet.toggleBubble(t);
  }
}

// ---- 主循环 ----
function tick() {
  try { tickInner(); } catch (e) { console.log('TICK ERR', e && e.stack || e); }
}
function tickInner() {
  const t = Date.now() / 1000;
  if (!!CFG.dnd !== lastDnd) { lastDnd = !!CFG.dnd; pet.setDnd(lastDnd, t); }
  const c = screen.getCursorScreenPoint();
  if (lastCursor && (c.x !== lastCursor.x || c.y !== lastCursor.y)) {
    lastMoveT = t;
    pet.mouseMoved(t);
  }
  lastCursor = { x: c.x, y: c.y };
  cursor = c;
  pet.tick(t);
  tickMini(t);
  tickPeek(t);
  trackEyes(t);
  pushState(t);
  if (Date.now() - lastGeomAt >= 2000) reportGeom();
}
// 眩晕采样（20ms）：转圈轨迹的相邻采样角差必须 <120°，80ms 采样会全部被滤掉
setInterval(() => {
  try {
    const c = screen.getCursorScreenPoint();
    if (spinWatch.update(Date.now() / 1000, c.x, c.y)) pet.spin(Date.now() / 1000);
  } catch (e) {}
}, 20);

// ---- 测试自检 ----
function testClick(doubleClick, tx, ty) {
  if (!hitWin) return;
  const b = hitWin.getBounds();
  const cx = tx != null ? Math.round(tx) : Math.round(b.width / 2);
  const cy = ty != null ? Math.round(ty) : Math.round(b.height / 2);
  const down = () => hitWin.webContents.sendInputEvent({ type: 'mouseDown', x: cx, y: cy, button: 'left', clickCount: 1 });
  const up = () => hitWin.webContents.sendInputEvent({ type: 'mouseUp', x: cx, y: cy, button: 'left', clickCount: 1 });
  down();
  setTimeout(() => { up(); if (doubleClick) setTimeout(() => { down(); setTimeout(up, 60); }, 150); }, 60);
}
function testDrag(dir) {
  if (!hitWin) return;
  const hz = hitWin.getBounds();
  const cx = Math.round(hz.width / 2), cy = Math.round(hz.height / 2);
  const p0 = hitWin.getPosition();
  const t = Date.now() / 1000;
  dragging = true;
  testDragActive = true;
  dragAnchor = { x: cx, y: cy };
  dragCursor0 = { x: p0[0] + cx, y: p0[1] + cy };
  dragApplied = { x: p0[0], y: p0[1] };
  dragMoved = false;
  dragNotify(true);
  let i = 1;
  const step = () => {
    if (i > 10) {
      dragging = false;
      testDragActive = false;
      dragNotify(false);
      correctUntil = Date.now() + 2000;
      const cur = { x: dragApplied.x + dragAnchor.x, y: dragApplied.y + dragAnchor.y };
      onRelease(t, cur, dragMoved);
      setTimeout(() => send({ t: 'drag-result', from: p0, to: hitWin.getPosition() }), 400);
      return;
    }
    const target = { x: p0[0] + 15 * dir * i, y: p0[1] + 10 * i };
    setHitPos(target.x, target.y);   // 拖拽中不做 clamp
    dragApplied = target;
    dragMoved = true;
    i++;
    setTimeout(step, 30);
  };
  setTimeout(step, 20);
}

// 可选本地 HTTP 事件入口：POST http://127.0.0.1:<hook_port>/state，body = 一行事件 JSON
// （与 IPC 的 ev 相同的字段：type / message / symbol / level / data）。hook_port 默认 0 = 关闭。
let hookSrv = null;
function ensureHook(port) {
  if (hookSrv || !port) return;
  try {
    hookSrv = http.createServer((req, res) => {
      if (req.method !== 'POST' || (req.url || '').split('?')[0] !== '/state') {
        res.writeHead(404); res.end(); return;
      }
      let body = '';
      req.on('data', (chunk) => {
        body += chunk;
        if (body.length > 65536) { req.destroy(); }
      });
      req.on('end', () => {
        try {
          const ev = JSON.parse(body || '{}');
          pet.feed(ev, Date.now() / 1000);
          res.writeHead(200, { 'content-type': 'application/json' });
          res.end('{"ok":true}');
        } catch (e) {
          res.writeHead(400, { 'content-type': 'application/json' });
          res.end('{"ok":false}');
        }
      });
    });
    hookSrv.on('error', () => { hookSrv = null; });
    hookSrv.listen(port, '127.0.0.1');
  } catch (e) { hookSrv = null; }
}

app.whenReady().then(() => {
  createWindows();
  win.show();                       // 建好先显示（IPC 还没连上/连不上也要看得到桌宠）
  selfCheck('ready');
  connect();
  ensureHook(CFG.hook_port);
  // 可见性看门狗：应该显示却看不到 → 重新 show；两次还不行 → 降级不透明窗口
  let visTries = 0;
  setTimeout(() => selfCheck('ready+2s'), 2000);
  const visWatch = setInterval(() => {
    if (!win || win.isDestroyed()) return;
    if (CFG.meeting || !CFG.visible) return;
    if (win.isVisible()) { if (visTries > 0) logLine('[vis-watch] 窗口已可见'); visTries = 0; return; }
    visTries++;
    logLine('[vis-watch] 窗口不可见（第 ' + visTries + ' 次）→ show()');
    try { win.show(); } catch (e) {}
    if (visTries >= 3) {
      clearInterval(visWatch);
      logLine('[vis-watch] 多次 show 仍不可见 → 降级不透明窗口');
      switchToOpaque('window not visible after show');
    }
  }, 3000);
  setTimeout(() => selfCheck('ready+6s'), 6000);
  setInterval(tick, CFG.tick_ms);
  setInterval(() => {
    const alive = parentAlive();
      if (!alive) {
      if (TRACE) console.log('PARENT-DEAD -> quit');
      app.quit();
    }
  }, 1000);
  setInterval(() => {
    if (!win) return;
    // 尺寸看门狗（拖拽中也跑，只改尺寸不改位置）：Windows 边缘缩放手势会把窗口拉宽，
    // 宽了 svg 居中偏移变 → 命中框偏移漂移。位置仍由锚点绝对锁控制。
    if (!dragging && Date.now() >= correctUntil) return;
    const b = win.getBounds();
    if (Math.abs(b.width - WIN_W) > 2 || Math.abs(b.height - WIN_H) > 2) {
      if (TRACE) console.log('WATCH-SET', JSON.stringify({ b }));
      win.setBounds({ x: b.x, y: b.y, width: WIN_W, height: WIN_H });   // setSize 在窗口被拉大后不生效，setBounds 可以
    }
  }, 16);
});
app.on('child-process-gone', (e, d) => {
  logLine('[child-process-gone] ' + JSON.stringify(d));
  if (d && (d.type === 'GPU' || d.type === 'Utility')) {
    // GPU 已禁用；若是渲染进程崩溃由 render-process-gone 兜底
  }
});
app.on('before-quit', () => { if (TRACE) console.log('BEFORE-QUIT'); });
app.on('will-quit', () => { if (TRACE) console.log('WILL-QUIT'); });
app.on('quit', () => { if (TRACE) console.log('QUIT'); });
app.on('window-all-closed', () => { if (hookSrv) try { hookSrv.close(); } catch (e) {} app.quit(); });
app.on('before-quit', () => { if (hookSrv) try { hookSrv.close(); } catch (e) {} });
