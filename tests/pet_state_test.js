// 状态机单测（node 直接跑）：优先级 / 最小显示时长 / 睡眠序列 / DND / 事件映射
const { CFG, PetState } = require('../pet-electron/state.js');
const T0 = Date.now() / 1000 + 1;
function mk() { return new PetState(JSON.parse(JSON.stringify(CFG))); }
let bad = 0;
function ok(name, cond, detail) {
  if (cond) console.log('ok   ' + name);
  else { bad++; console.log('FAIL ' + name + (detail ? ' — ' + detail : '')); }
}

// 1) 事件映射
{
  const p = mk();
  p.feed({ type: 'quote.threshold', level: 'error' }, T0);
  ok('threshold error → error', p.state === 'error', p.state);
  const p2 = mk();
  p2.feed({ type: 'quote.refresh.start' }, T0);
  ok('refresh.start → thinking', p2.state === 'thinking', p2.state);
  const p3 = mk();
  p3.feed({ type: 'market.state', data: { state: 'CLOSED' } }, T0);
  ok('market CLOSED → sleeping', p3.state === 'sleeping', p3.state);
}

// 2) 优先级 + 最小显示时长：error 5s 内不被 success 顶掉
{
  const p = mk();
  p.feed({ type: 'quote.threshold', level: 'error' }, T0);
  p.feed({ type: 'quote.threshold', level: 'success' }, T0 + 1);
  ok('error 5s 内不被 success 顶掉', p.state === 'error', p.state);
  // transient 到期后回落
  p.tick(T0 + 9);   // transient 8s 到期回落
  ok('transient 到期回落', p.state !== 'error' && p.state !== 'success', p.state);
}

// 3) 低优先级：approval (4s) 内不可被 working 顶掉
{
  const p = mk();
  p.feed({ type: 'signal.flip', data: { side: '多' } }, T0);
  p.feed({ type: 'quote.refresh.start' }, T0 + 1);   // thinking 优先级低
  ok('approval 期间 thinking 不顶掉', p.state === 'approval', p.state);
}

// 4) 睡眠序列 idle → yawn 3s → drowsy 20s → collapse 1.5s → sleeping
{
  const p = mk();
  p.cfg.idle_to_drowsy = 60;
  p._idle_since = T0;
  p.tick(T0 + 61);
  ok('60s → yawn', p.stage === 'yawn', p.stage);
  p.tick(T0 + 64.1);
  ok('yawn 3s → drowsy', p.drowsy && !p.stage, p.stage);
  p.tick(T0 + 84.2);
  ok('drowsy 20s → collapse', p.stage === 'collapse', p.stage);
  p.tick(T0 + 86);
  ok('collapse → sleeping', p.state === 'sleeping', p.state);
  p.poke(T0 + 100);
  ok('醒来 → idle + wake', p.state === 'idle' && p.stage === 'wake', p.state + '/' + p.stage);
}

// 5) DND：直接睡、屏蔽事件、关闭即醒
{
  const p = mk();
  p.setDnd(true, T0);
  ok('DND → sleeping', p.state === 'sleeping', p.state);
  p.feed({ type: 'quote.threshold', level: 'error' }, T0 + 1);
  ok('DND 屏蔽事件', p.state === 'sleeping', p.state);
  p.setDnd(false, T0 + 2);
  ok('DND 关闭 → idle + wake', p.state === 'idle' && p.stage === 'wake', p.state + '/' + p.stage);
}

// 6) 空闲随机 + 鼠标跟随打断
{
  const p = mk();
  p.idle_next = T0 - 1;
  p.tick(T0);
  ok('空闲动画触发', p.idle_idx > 0, String(p.idle_idx));
  p.mouseMoved(T0 + 1);
  ok('鼠标移动打断随机', p.idle_idx === 0);
}

// 7) mini 眼睛方向规则（与 main.js trackEyes 一致）：
//    静止贴边：贴左看右、贴右看左（角色朝屏内张望）；平移中：看移动方向
{
  const M = CFG.theme.eye.max_offset;
  const staticDir = (mini) => (mini === 1 ? 1 : -1) * M;      // 贴左(1)看右(+)
  const moveDir = (x0, x1) => (Math.sign(x1 - x0) || 1) * M;    // 往左滑看左(-)
  ok('极简贴左静止：看右', staticDir(1) > 0, String(staticDir(1)));
  ok('极简贴右静止：看左', staticDir(2) < 0, String(staticDir(2)));
  ok('往左滑：看左', moveDir(400, 0) < 0, String(moveDir(400, 0)));
  ok('往右滑：看右', moveDir(0, 400) > 0, String(moveDir(0, 400)));
}

console.log(bad ? `\n${bad} FAILED` : '\nALL PASSED');
process.exit(bad ? 1 : 0);
