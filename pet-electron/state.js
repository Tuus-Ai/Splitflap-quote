// Splitflap-quote 桌宠状态机（Electron 侧，本项目独立实现，MIT）。
// 职责：行情事件 → 状态/造型/气泡；空闲随机 / 打盹睡眠序列 / 转圈眩晕 / 点击反应；
//       眼睛跟随；mini 状态槽；贴边吸附判定；位置记忆。
//
// 状态优先级（高 → 低）：error > approval > success > working > editing > thinking > idle > sleeping
// 最小显示时长（防快速闪切）：error 5s、approval/attention 4s、success 3s、working/editing/thinking 1s、
//   idle/sleeping 0.5s（可用 cfg.min_display 覆盖）。
// 事件映射：quote.threshold → approval/error/success；signal.flip → approval；quote.error → error；
//   quote.refresh.start → thinking；quote.refresh.ok → idle；market.state → editing/idle/sleeping；
//   user.edit → editing。
// 睡眠序列：idle 60s → yawn 3s → drowsy 20s → collapse 1.5s → sleeping；醒来播 wake 1.5s；
//   DND（免打扰）跳过打盹直接 sleeping，并屏蔽事件。
// mini 状态槽：mini-idle（常态，SVG 自带呼吸/眨眼/摆臂）、mini-enter / mini-enter-sleep（入场，DND 用
//
// 状态图（简）：
//   event(error) ───────────────→ error 5s ──(transient 到期回落)──→ base
//   event(approval/success) ───→ approval 4s / success 3s ──→ base
//   event(thinking) ──→ thinking ─→ working(10s 内 ≥2 次) ─→ editing
//   idle ──(60s)──→ yawn 3s ──→ drowsy 20s ──→ collapse 1.5s ──→ sleeping
//   sleeping ──(点击/拖拽/事件 → wake 1.5s)──→ idle
//   dnd 开 ──→ sleeping（跳过打盹；屏蔽事件）；dnd 关 ──→ wake 1.5s ──→ idle
//   enter-sleep）、mini-working（忙碌）、mini-alert / mini-happy / mini-sleep、mini-peek（悬停探头）。
'use strict';

const CFG = {
  enabled: true, visible: true, bubble: 'brief', dnd: false, meeting: false,
  mini_mode: false, bubble_show_sec: 4.0, bubble_alert_sec: 6.0, bubble_auto_alert: true,
  min_hold: 0.5, busy_window: 10.0, busy_count: 2, transient: 8.0,
  // 最小显示时长（秒）：状态至少显示这么久，低优先级事件才允许顶掉（防闪切）
  min_display: { error: 5.0, approval: 4.0, success: 3.0, working: 1.0, editing: 1.0,
                 thinking: 1.0, idle: 0.5, sleeping: 0.5 },
  idle_to_drowsy: 60.0, drowsy: 20.0, dizzy: 5.5, idle_gap: 10.0, move_hold_sec: 1.2,
  yawn_sec: 3.0, collapse_sec: 1.5, wake_sec: 1.5,
  edge_snap: 4, spin_window: 3.0, spin_angle: 1800.0, spin_pause: 0.3,
  spin_cooldown: 7.0, spin_min_span: 60, tick_ms: 80,
  map: {
    'quote.refresh.start': { state: 'thinking' },
    'quote.refresh.ok': { state: 'idle', bubble: { brief: '{name} {pct}', detail: '{name} {price} {chg} {pct} · {time}' } },
    'quote.error': { state: 'error', bubble: { brief: '行情获取失败', detail: '{symbol} 行情获取失败 · {time}' } },
    'quote.threshold': { state: { warn: 'approval', error: 'error', success: 'success' },
                         bubble: { brief: '{icon} {name} {pct}', detail: '{icon} {name} {price} {pct} · {time}' } },
    'signal.flip': { state: 'approval', bubble: { brief: '{side} 信号出现', detail: '{name} {side} 信号 · {period} · {time}' } },
    'market.state': { state: { LIVE: 'editing', BREAK: 'idle', PRE: 'idle', AH: 'idle', CLOSED: 'sleeping' },
                      bubble: { LIVE: '开盘，盯盘中', BREAK: '午间休市', CLOSED: '已收盘，睡觉' } },
    'user.edit': { state: 'editing' },
  },
  theme: {
    frames: { idle: 'clawd-idle-follow.svg', thinking: 'clawd-working-thinking.svg',
              working: 'clawd-working-typing.svg', editing: 'clawd-designing.svg',
              approval: 'clawd-notification.svg', error: 'clawd-error.svg',
              success: 'clawd-happy.svg', sleeping: 'clawd-sleeping.svg',
              drowsy: 'clawd-idle-doze.svg', dizzy: 'clawd-dizzy.svg',
              drag: 'clawd-react-drag.svg',
              yawn: 'clawd-idle-yawn.svg', collapse: 'clawd-collapse-sleep.svg',
              wake: 'clawd-wake.svg' },
    idle_animations: [{ file: 'clawd-idle-look.svg', sec: 6.5 },
                      { file: 'clawd-idle-bubble.svg', sec: 13.5, mirror_on_right: true },
                      { file: 'clawd-idle-reading.svg', sec: 14.0 }],
    reactions: { click_left: { files: ['clawd-react-left.svg'], sec: 2.5 },
                 click_right: { files: ['clawd-react-right.svg'], sec: 2.5 },
                 annoyed: { files: ['clawd-react-annoyed.svg'], sec: 3.5 },
                 double: { files: ['clawd-react-double.svg', 'clawd-react-double-jump.svg'], sec: 3.5 } },
    mini: { offset_ratio: 0.486,
            frames: { idle: 'clawd-mini-idle.svg', enter: 'clawd-mini-enter.svg',
                      enter_sleep: 'clawd-mini-enter-sleep.svg',
                      crabwalk: 'clawd-mini-crabwalk.svg', peek: 'clawd-mini-peek.svg',
                      working: 'clawd-mini-typing.svg', alert: 'clawd-mini-alert.svg',
                      happy: 'clawd-mini-happy.svg', sleeping: 'clawd-mini-sleep.svg' } },
    eye: { ratio_x: 0.489, ratio_y: 0.756, max_offset: 3.0, body_scale: 0.33, shadow_shift: 0.3,
           states: ['idle', 'drowsy', 'mini'] },
    hit_boxes: { default: [-1, 5, 17, 12], sleeping: [-2, 9, 19, 7], wide: [-3, 3, 21, 14] },
    hit_box_files: {},
    wide_hitbox_files: ['clawd-error.svg', 'clawd-notification.svg'],
    sleeping_hitbox_files: ['clawd-sleeping.svg', 'clawd-collapse-sleep.svg'],
  },
  pet_pos: null,
};

const PRIORITY = { sleeping: 0, idle: 1, thinking: 2, editing: 3, working: 4, success: 5, approval: 6, error: 7 };
const TRANSIENT = new Set(['approval', 'error', 'success']);
const ALERT_STATES = new Set(['approval', 'error']);
const ALERT_TYPES = new Set(['quote.threshold', 'signal.flip']);
const BUSY = new Set(['thinking', 'working', 'editing']);

// mini 相位机参数（蟹步 / 抛物线跳出 / 滑入 / 探头）
const M = {
  CRABWALK_SPEED: 0.12, JUMP_DURATION: 0.35, JUMP_PEAK: 40, SLIDE_S: 0.1,
  PRELOAD_S: 0.3, ENTER_S: 3.2, PEEK_DIST: 25, PEEK_DUR: 0.2,
  SNAP_TOL: 30, M_EDGE: 0.25,
};

class PetState {
  constructor(cfg) {
    this.cfg = cfg;
    const t = Date.now() / 1000;
    this.state = 'idle'; this.base = 'idle';
    this.bubble = ''; this.drowsy = false; this.stage = '';
    this._stage_until = 0; this._doze_since = 0; this.busy_level = 0;
    this.egg = ''; this.egg_until = 0;
    this._egg_ready = [t + 1800];
    this.react_until = 0; this.react_kind = ''; this.react_at = 0;
    this.dizzy_until = 0;
    this.mini = 0; this.dragging = false; this.idle_idx = 0;
    this._last_idle = -1; this.idle_next = t + 10;
    this.bubble_visible = false; this.bubble_until = 0; this.pinned = false;
    this._since = t; this._hold_until = t; this._transient_until = 0;
    this._idle_since = t; this._busy_at = [];
  }

  feed(ev, t) {
    if (this.cfg.dnd) return;              // DND（免打扰）：屏蔽事件
    const rule = this.cfg.map[ev.type];
    if (!rule) return;
    let st = rule.state;
    if (st && typeof st === 'object') st = st[ev.level] || st[(ev.data || {}).state];
    if (!st) return;
    if (TRANSIENT.has(st)) {
      if (TRANSIENT.has(this.state) && PRIORITY[st] < PRIORITY[this.state]) return;
      this._enter(st, t, this.cfg.transient);
      this._transient_until = t + this.cfg.transient;
      this.bubble = this._text(rule, ev, t);
      this._autoPop(t, ev, st);
      return;
    }
    this.egg = '';
    if (BUSY.has(st)) {
      this._busy_at = this._busy_at.filter((x) => t - x < this.cfg.busy_window);
      this._busy_at.push(t);
      this.busy_level = this._busy_at.length;
      if (st === 'thinking' && this.busy_level >= this.cfg.busy_count) st = 'working';
      this.base = st === 'thinking' ? 'idle' : st;
      this._show(st, t);
    } else {
      this.base = st;
      if (st === 'idle') this._idle_since = t;
      this.drowsy = false;
      this._show(st, t);
    }
    if (rule.bubble && !TRANSIENT.has(this.state)) this.bubble = this._text(rule, ev, t);
    this._autoPop(t, ev, st);
  }

  poke(t) {
    const wasAsleep = this.state === 'sleeping';
    if (wasAsleep || this.drowsy || this.stage === 'yawn' || this.stage === 'collapse') {
      if (wasAsleep) this.bubble = '';
      this.base = 'idle';
      this._enter('idle', t);
      if (wasAsleep) { this.stage = 'wake'; this._stage_until = t + this.cfg.wake_sec; }
    }
    if (this.base === 'idle') { this._idle_since = t; this.drowsy = false; }
  }

  mouseMoved(t) {
    if (this.idle_idx || this.egg) {
      this.idle_idx = 0; this.egg = '';
      this.idle_next = t + (this.cfg.idle_gap || 10);
    }
    if (this.state === 'idle' && this.base === 'idle' && !this.drowsy && !this.stage) this._idle_since = t;
  }

  react(kind, t) {
    this.poke(t);
    const r = (this.cfg.theme.reactions || {})[kind] || {};
    this.react_kind = kind; this.egg = ''; this.react_at = t;
    this.react_until = t + (r.sec || 1.2);
  }

  showBubble(t, sec) {
    if (this.cfg.bubble === 'off') return;
    if (!this.bubble) {
      this.bubble = this._stateBubble();
      if (!this.bubble) return;
    }
    if (!this.bubble_visible) this.bubble_shown_at = t;
    this.bubble_visible = true;
    this.bubble_until = t + (sec == null ? this.cfg.bubble_show_sec : sec);
  }

  hideBubble() { this.bubble_visible = false; }

  toggleBubble(t) {
    if (this.pinned) return;
    if (this.bubble_visible) this.hideBubble(); else this.showBubble(t);
  }

  togglePin(t) {
    this.pinned = !this.pinned;
    if (this.pinned) this.bubble_visible = true; else this.showBubble(t);
  }

  _stateBubble() {
    if (this.state === 'sleeping') {
      const mp = (this.cfg.map['market.state'] || {}).bubble || {};
      return typeof mp === 'object' ? (mp.CLOSED || '') : '';
    }
    return '';
  }

  _autoPop(t, ev, st) {
    if (this.cfg.bubble === 'off') return;
    if (!this.cfg.bubble_auto_alert || this.cfg.dnd || this.cfg.meeting) return;
    if (!(ALERT_STATES.has(st) || ALERT_TYPES.has(ev.type))) return;
    if (this.pinned) { this.bubble_visible = true; return; }
    if (!this.bubble_visible) this.showBubble(t, this.cfg.bubble_alert_sec);
    else this.bubble_until = Math.max(this.bubble_until, t + this.cfg.bubble_alert_sec);
  }

  spin(t) { this.dizzy_until = t + this.cfg.dizzy; }

  // DND（休眠/免打扰）：跳过打盹直接睡，并屏蔽事件；关闭时播 wake 醒来
  setDnd(on, t) {
    this.cfg.dnd = !!on;
    if (on) {
      this.stage = ''; this.drowsy = false; this.idle_idx = 0; this.egg = '';
      this.base = 'sleeping';
      this._enter('sleeping', t);
      this.bubble = ''; this.bubble_visible = false;
    } else {
      this.base = 'idle';
      this._enter('idle', t);
      this.stage = 'wake';
      this._stage_until = t + (this.cfg.wake_sec || 1.5);
      this._idle_since = t;
    }
  }

  tick(t) {
    if (TRANSIENT.has(this.state)) {
      if (t >= this._transient_until) {
        this._enter(this.base, t);
        this.bubble = '';
        if (this.base === 'idle') this._idle_since = t;
      }
    } else if (this.state !== this.base && t >= this._hold_until) {
      this._enter(this.base, t);
    }
    if (this.bubble_visible && !this.pinned && t >= this.bubble_until) this.bubble_visible = false;
    if (this.state === 'idle' && this.base === 'idle' && !this.drowsy && t >= this.idle_next) this._advanceIdle(t);
    if (this.egg && t >= this.egg_until) this.egg = '';
    this._busy_at = this._busy_at.filter((x) => t - x < this.cfg.busy_window);
    this.busy_level = this._busy_at.length;
    if (this.state === 'idle' && this.base === 'idle') {
      for (let i = 0; i < 4; i++) {
        if (this.stage) {
          if (t < this._stage_until) break;
          this._endStage(t);
          continue;
        }
        if (!this.drowsy) {
          const yawnAt = this._idle_since + this.cfg.idle_to_drowsy;
          if (t < yawnAt) break;
          this._beginStage('yawn', yawnAt, this.cfg.yawn_sec);
          continue;
        }
        const dozeAt = this._doze_since + this.cfg.drowsy;
        if (t < dozeAt) break;
        this._beginStage('collapse', dozeAt, this.cfg.collapse_sec);
      }
    } else {
      this.drowsy = false;
    }
  }

  _beginStage(name, start, sec) {
    this.stage = name;
    this._stage_until = start + sec;
    this.idle_idx = 0;
  }

  _endStage(t) {
    const st = this.stage;
    this.stage = '';
    if (st === 'yawn') { this.drowsy = true; this._doze_since = this._stage_until; }
    else if (st === 'collapse') { this.base = 'sleeping'; this._enter('sleeping', t); this.drowsy = false; }
  }

  _advanceIdle(t) {
    const anims = this.cfg.theme.idle_animations || [];
    if (this.idle_idx || !anims.length) {
      this.idle_idx = 0;
      this.idle_next = t + (this.cfg.idle_gap || 10);
      return;
    }
    const n = anims.length;
    let pick = Math.floor(Math.random() * n);
    if (n > 1 && pick === this._last_idle) pick = (pick + 1) % n;
    this._last_idle = pick;
    this.idle_idx = pick + 1;
    this.idle_next = t + (anims[pick].sec || 6);
  }

  _enter(st, t, hold) {
    this.stage = '';
    this.state = st;
    this._since = t;
    const md = (this.cfg.min_display || {})[st];
    this._hold_until = t + (hold == null ? (md == null ? this.cfg.min_hold : md) : hold);
  }

  _show(st, t) {
    if (TRANSIENT.has(this.state)) return;
    if (t < this._hold_until && PRIORITY[st] < PRIORITY[this.state]) return;
    this._enter(st, t);
  }

  _text(rule, ev, t) {
    let tpl = rule.bubble;
    if (tpl && typeof tpl === 'object') tpl = tpl[this.cfg.bubble] || tpl[(ev.data || {}).state];
    if (!tpl) return '';
    const d = Object.assign({}, ev.data || {});
    d.symbol = d.symbol || ev.symbol || '';
    d.time = d.time || new Date((ev.ts || t) * 1000).toTimeString().slice(0, 8);
    try {
      return tpl.replace(/\{(\w+)\}/g, (m, k) => (k in d ? d[k] : m));
    } catch (e) { return ev.message || ''; }
  }
}

// 转圈检测（原 Python SpinWatch 移植）
class SpinWatch {
  constructor(cfg, scale) {
    this.win = cfg.spin_window; this.need = cfg.spin_angle * Math.PI / 180;
    this.pause = cfg.spin_pause; this.cooldown = cfg.spin_cooldown;
    this.minSpan = cfg.spin_min_span * scale;
    this._trail = []; this._last = null; this._lastMoveT = 0; this._quietUntil = 0;
  }
  update(t, x, y) {
    if (this._last === null || (x - this._last[0]) ** 2 + (y - this._last[1]) ** 2 >= 9) {
      if (t - this._lastMoveT > this.pause) this._trail = [];
      this._trail.push([t, x, y]);
      this._lastMoveT = t;
    }
    this._last = [x, y];
    this._trail = this._trail.filter((p) => t - p[0] <= this.win);
    if (t < this._quietUntil || this._trail.length < 8) return false;
    const pts = this._trail;
    let total = 0, prev = null;
    for (let i = 0; i + 1 < pts.length; i++) {
      const [ , x0, y0] = pts[i], [ , x1, y1] = pts[i + 1];
      if ((x1 - x0) ** 2 + (y1 - y0) ** 2 < 4) continue;
      const a = Math.atan2(y1 - y0, x1 - x0);
      if (prev !== null) {
        let d = (a - prev + Math.PI) % (2 * Math.PI) - Math.PI;
        if (Math.abs(d) < 2.1) total += d;
      }
      prev = a;
    }
    const xs = pts.map((p) => p[1]), ys = pts.map((p) => p[2]);
    if (Math.abs(total) < this.need ||
        Math.hypot(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) < this.minSpan) return false;
    this._quietUntil = t + this.cooldown;
    this._trail = [];
    return true;
  }
}

module.exports = { CFG, PetState, SpinWatch, M, PRIORITY };
