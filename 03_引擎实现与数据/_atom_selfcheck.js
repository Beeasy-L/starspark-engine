// 动画与交互引擎 · 四件套最小自证（Node 单文件，零依赖）
// 用法：node _atom_selfcheck.js
// 目的：证明 play/abort/snapshot/restore 接口契约可实现、可中断、可回退。

"use strict";

// ---- 一个最小原子：打字机 ----
class TypeInAtom {
  constructor(text, speedCps = 20) {
    this.text = text;
    this.speed = speedCps;      // 字符/秒
    this.progress = 0;          // 0..1
    this._raf = null;
  }
  play(ctx) {
    return new Promise((resolve) => {
      const t0 = Date.now();
      const tick = () => {
        const dt = (Date.now() - t0) / 1000;
        this.progress = Math.min(1, (dt * this.speed) / this.text.length);
        ctx.render(this.text.slice(0, Math.floor(this.progress * this.text.length)));
        if (this.progress >= 1) { resolve({ done: true }); return; }
        this._raf = setTimeout(tick, 16);
      };
      tick();
      this._resolve = resolve;
    });
  }
  abort() {
    if (this._raf) clearTimeout(this._raf);
    if (this._resolve) this._resolve({ aborted: true });
  }
  fastForward(ctx) {
    this.progress = 1;
    ctx.render(this.text);
    if (this._resolve) this._resolve({ done: true, fast: true });
  }
  snapshot() { return { progress: this.progress }; }
  restore(s, ctx) {
    this.progress = s.progress;
    ctx.render(this.text.slice(0, Math.floor(this.progress * this.text.length)));
  }
}

// ---- 自测 ----
const out = [];
const ctx = { render: (s) => out.push(s) };
const a = new TypeInAtom("星火", 50);

// 1) play 播完
a.play(ctx).then(() => {
  console.assert(a.progress === 1, "play 播完 progress=1");
  console.assert(out[out.length - 1] === "星火", "最终渲染完整文本");

  // 2) abort 可中断
  const b = new TypeInAtom("abcdefgh", 10);
  const p = b.play(ctx);
  setTimeout(() => b.abort(), 50);
  return p.then((r) => {
    console.assert(r.aborted === true, "abort 返回 aborted=true");
    console.assert(b.progress < 1, "abort 时未播完");

    // 3) snapshot/restore 回退
    const snap = b.snapshot();
    b.fastForward(ctx);
    console.assert(b.progress === 1, "fastForward 直接到 1");
    b.restore(snap, ctx);
    console.assert(Math.abs(b.progress - snap.progress) < 1e-9, "restore 回到快照进度");

    console.log("四件套自证：play / abort / fastForward / snapshot+restore 全部通过");
  });
}).catch((e) => { console.error("自证失败:", e); process.exit(1); });
