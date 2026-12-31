// electron-builder afterPack：删掉桌宠用不到的 Electron 运行时文件（省 ~30MB）
// 只删「桌宠完全用不到」的：媒体解码（DLL）、D3D12 着色器编译器、崩溃上报、Chrome 浏览器 UI 资源。
// 保留：resources.pak / icudtl.dat / d3dcompiler_47.dll（ANGLE D3D11 要用）、
//        vulkan-1.dll + vk_swiftshader.dll（软件渲染回退，显卡异常时仍能显示）。
const fs = require('fs');
const path = require('path');

const REMOVE = [
  'ffmpeg.dll',          // 媒体解码：桌宠只有 SVG，不播音视频
  'dxcompiler.dll',      // D3D12 着色器编译（仅 WebGPU/Dawn 用），桌宠走 ANGLE D3D11
  'electron_wer.dll',    // 崩溃上报
  'chrome_100_percent.pak',  // Chrome 浏览器 UI 资源（Electron 不用）
  'chrome_200_percent.pak',
];
// 保留：vulkan-1.dll / vk_swiftshader.dll（软件渲染回退，显卡异常时仍能显示）、
//        d3dcompiler_47.dll（ANGLE D3D11 需要）、resources.pak / icudtl.dat。

module.exports = async function (ctx) {
  const dir = ctx.appOutDir;
  for (const f of REMOVE) {
    const p = path.join(dir, f);
    try {
      if (fs.existsSync(p)) {
        fs.unlinkSync(p);
        console.log('[after-pack] removed', f);
      }
    } catch (e) {
      console.warn('[after-pack] cannot remove', f, e.message);
    }
  }
};
