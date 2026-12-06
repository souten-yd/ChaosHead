'use strict';
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');
const status = document.querySelector('#status');
const buttons = [...document.querySelectorAll('[data-mode]')];
const renderer = new ArcIndexRenderer(window.ArcIndexParts || {});
const durations = {idle: Infinity, dash: 900, pulse: 1250, scatter: 1050};
let mode = 'idle';
let started = performance.now();

function select(next, now = performance.now()) {
    mode = next;
    started = now;
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.mode === mode));
}

function frame(now) {
    let elapsed = now - started;
    if (elapsed >= durations[mode]) {
        select('idle', now);
        elapsed = 0;
    }
    const t = elapsed / 1000;
    const bob = Math.sin(now / 420) * 4;
    const dash = mode === 'dash' ? Math.sin(Math.PI * elapsed / durations.dash) : 0;
    const charge = mode === 'pulse' ? Math.min(1, t / 0.62) : 0;
    const pulse = mode === 'pulse' && t >= 0.62 ? Math.min(1, (t - 0.62) / 0.35) : 0;
    const scatter = mode === 'scatter' ? Math.sin(Math.PI * elapsed / durations.scatter) : 0;
    const x = 204 + dash * 107;
    const y = 126 + bob - 10 * dash;
    ctx.clearRect(0, 0, 480, 270);
    ctx.fillStyle = '#172733';
    ctx.fillRect(0, 200, 480, 70);
    ctx.strokeStyle = '#314856';
    ctx.beginPath();
    ctx.moveTo(0, 200);
    ctx.lineTo(480, 200);
    ctx.stroke();
    if (dash) {
        ctx.strokeStyle = '#b4a8f9';
        for (let i = 0; i < 3; i++) {
            ctx.beginPath();
            ctx.moveTo(x - 46 - 88 * dash, y + i * 11 - 12);
            ctx.lineTo(x - 52, y + i * 11 - 12);
            ctx.stroke();
        }
    }
    const pull = charge * (1 - pulse);
    renderer.draw(ctx, {x, y, time: now, dash, charge: pull, scatter});
    if (mode === 'pulse' && t >= 0.62 && pulse < 1) {
        ctx.strokeStyle = '#d9c6ff';
        ctx.globalAlpha = 1 - pulse;
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.ellipse(x + 46 + pulse * 160, y, 8 + pulse * 12, 10 + pulse * 30, 0, 0, 2 * Math.PI);
        ctx.stroke();
        ctx.globalAlpha = 1;
        ctx.lineWidth = 1;
    }
    requestAnimationFrame(frame);
}

(async () => {
    if (!window.ArcIndexParts) throw Error('パーツデータがありません。');
    await renderer.loaded;
    if (!renderer.ready) throw Error('パーツ画像を読み込めません。');
    for (const button of buttons) button.addEventListener('click', () => select(button.dataset.mode));
    status.textContent = '独立した4パーツの可動試作。戦闘処理への接続は作業中です。';
    requestAnimationFrame(frame);
})().catch(error => { status.textContent = '表示エラー：' + error.message; });
