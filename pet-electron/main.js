// Splitflap-quote 桌宠渲染进程（Electron）。
// 职责：透明分层窗口 + 渲染 SVG/CSS + 拖拽窗口 + 与 Python 主程序 IPC（一行一 JSON）。
// 状态机在 Python 侧；这里只收 state/ctrl，回 hello/geom/交互事件。
const { app, BrowserWindow, ipcMain } = require('electron');
const net = require('net');
const fs = require('fs');
const path = require('path');

function arg(name, def) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : def;
}
const IPC_PORT = parseInt(arg('--ipc-port', '0'), 10);
const PARENT_PID = parseInt(arg('--parent-pid', '0'), 10);
const ASSETS_DIR = arg('--assets-dir', path.join(__dirname, '..', 'pet', 'assets', 'clawd'));

let win = null;
let sock = null;
let buf = '';
let art = 'clawd-idle-follow.svg';

function send(obj) {
  if (sock) { try { sock.write(JSON.stringify(obj) + '\n'); } catch (e) {} }
}

function handleMsg(m) {
  if (!win) return;
  if (m.t === 'state') {
    win.webContents.send('state', m);
  } else if (m.t === 'ctrl') {
    if (m.c === 'hide') win.hide();
    else if (m.c === 'show') win.show();
    else if (m.c === 'quit') app.quit();
  }
}

function connect() {
  if (!IPC_PORT) return;
  const retry = () => {
    const s = net.connect(IPC_PORT, '127.0.0.1', () => {
      sock = s;
      s.on('data', (d) => {
        buf += d.toString('utf8');
        let i;
        while ((i = buf.indexOf('\n')) >= 0) {
          const line = buf.slice(0, i);
          buf = buf.slice(i + 1);
          try { handleMsg(JSON.parse(line)); } catch (e) {}
        }
      });
      s.on('close', () => { sock = null; setTimeout(retry, 1000); });
      send({ t: 'hello' });
    });
    s.on('error', () => setTimeout(retry, 1000));
  };
  retry();
}

function parentAlive() {
  if (!PARENT_PID) return true;
  try { process.kill(PARENT_PID, 0); return true; } catch (e) { return false; }
}

// 渲染器把 SVG 模板都写在 HTML 里（main 在启动时读 assets 内联进去）
function buildHtml() {
  const tpl = [];
  for (const f of fs.readdirSync(ASSETS_DIR)) {
    if (!f.endsWith('.svg')) continue;
    const svg = fs.readFileSync(path.join(ASSETS_DIR, f), 'utf8');
    tpl.push(`<template id="sv-${f.replace('.svg', '')}">${svg}</template>`);
  }
  const css = fs.readFileSync(path.join(__dirname, 'styles.css'), 'utf8');
  const js = fs.readFileSync(path.join(__dirname, 'renderer.js'), 'utf8');
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head>
<body><div id="stage"></div><div id="bubble"><div id="bubble-body"></div><div id="bubble-pin">📌</div></div>
${tpl.join('\n')}
<script>${js}</script></body></html>`;
}

function createWindow() {
  win = new BrowserWindow({
    width: 336, height: 222,
    x: 200, y: 200,
    transparent: true,      // 分层窗口：逐像素透明+命中（Electron 原生，不靠色键）
    frame: false,
    alwaysOnTop: true,
    skipTaskbar: true,      // 不进任务栏/ALT-TAB
    focusable: true,        // 先测焦点是否影响鼠标命中（NOACTIVATE 稍后用 Win32 补）
    resizable: false,
    hasShadow: false,
    webPreferences: { nodeIntegration: true, contextIsolation: false },
  });
  win.setAlwaysOnTop(true, 'screen-saver');
  win.setIgnoreMouseEvents(true, { forward: true });   // 默认穿透；本体悬停时渲染器来开
  win.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(buildHtml()));
  win.on('closed', () => { win = null; app.quit(); });
}

// ---- 渲染器交互（IPC 回传）----
ipcMain.on('drag-window', (e, dx, dy) => {
  if (!win) return;
  const [x, y] = win.getPosition();
  win.setPosition(x + Math.round(dx), y + Math.round(dy));
});
ipcMain.on('set-hit', (e, on) => {
  // 本体悬停 → 收鼠标；离开 → 全穿透（forward 让渲染器还能收到 mousemove 以便再开）
  if (!win) return;
  win.setIgnoreMouseEvents(!on, { forward: true });
});
ipcMain.on('to-main', (e, obj) => send(obj));

app.whenReady().then(() => {
  createWindow();
  connect();
  setInterval(() => { if (!parentAlive()) app.quit(); }, 1000);
});
app.on('window-all-closed', () => app.quit());
