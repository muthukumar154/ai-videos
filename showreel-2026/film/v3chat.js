// The guest's phone: a WhatsApp chat drawn for this film, with a made-up hotel. draw(b) paints the state at beat b.
import { canvas, tex, cl, out, C } from './v3core.js';
const F = (w, s) => `${w} ${s}px "Inter"`;
function wrap(x, s, w) { if (s.includes('\n')) return s.split('\n').flatMap((q) => wrap(x, q, w)); const L = ['']; for (const q of s.split(' ')) { const n = (L.at(-1) + ' ' + q).trim(); if (x.measureText(n).width > w && L.at(-1)) L.push(q); else L[L.length - 1] = n; } return L; }
export function room(x, l, t, w, h) { // the Garden Room, drawn
  x.save(); x.beginPath(); x.rect(l, t, w, h); x.clip(); const q = (c, a, b, d, e) => { x.fillStyle = c; x.fillRect(l + a * w, t + b * h, d * w, e * h); };
  q('#d8b98a', 0, 0, 1, 1); q('#a9754a', 0, .78, 1, .22); q('#f6e7c4', .08, .1, .32, .5); q('#7fa66a', .1, .13, .13, .44); q('#5d8a58', .25, .13, .13, .44); q('#fff6df', .1, .13, .28, .1); q('#6d4a33', .52, .3, .44, .3); q('#fbf7ee', .5, .54, .5, .2); q('#c4552d', .5, .64, .5, .13); q('#fffdf7', .55, .46, .16, .1); q('#fffdf7', .76, .46, .16, .1); q('#3f2c1f', .44, .56, .05, .22); q('#f4c95d', .425, .42, .08, .1); q('#3f2c1f', .46, .52, .01, .05); x.restore();
}
export function chat(events, o = {}) {
  const w = 600, h = 1290, K = 2, c = canvas(w * K, h * K), x = c.getContext('2d'), t = tex(c); let last = '';
  const bubble = (e, b, y, dry) => { x.font = F(400, 32); const k = out(b, e.at, e.at + .45), mw = 440, L = e.t ? wrap(x, e.t, mw) : [], tw = e.card ? 430 : Math.max(...L.map((s) => x.measureText(s).width), 90), lh = 43, hh = e.typing ? 74 : (e.card ? 262 : 0) + L.length * lh + 58 + (e.btn ? 74 : 0), ww = e.typing ? 128 : tw + 44, me = e.me, l = me ? w - 22 - ww : 22; if (dry) return hh;
    x.save(); x.globalAlpha = k; x.translate(me ? w - 22 : 22, y + hh); x.scale(.86 + .14 * k, .86 + .14 * k); x.translate(-(me ? w - 22 : 22), -(y + hh)); x.fillStyle = me ? '#005c4b' : '#202c33'; x.beginPath(); x.roundRect(l, y, ww, hh, 22); x.fill(); let ty = y + 18;
    if (e.typing) for (let i = 0; i < 3; i++) { x.fillStyle = '#aebac1'; x.globalAlpha = k * (.4 + .6 * cl(Math.sin(b * 6 - i * .9))); x.beginPath(); x.arc(l + 40 + i * 24, y + 37, 8, 0, 7); x.fill(); }
    else { if (e.card) { x.save(); x.beginPath(); x.roundRect(l + 8, y + 8, ww - 16, 250, 16); x.clip(); room(x, l + 8, y + 8, ww - 16, 250); x.restore(); ty += 254; }
      x.fillStyle = '#e9edef'; x.textBaseline = 'middle'; L.forEach((s, i) => { x.font = F(e.bold && i === 0 ? 700 : 400, 32); x.fillText(s, l + 22, ty + 22 + i * lh); }); const fy = ty + L.length * lh + 14; x.font = F(400, 22); x.fillStyle = '#8fa3ad'; x.textAlign = 'right'; x.fillText(o.time || '2:07 am', l + ww - (me ? 58 : 20), fy + 4); x.textAlign = 'left';
      if (me) { x.strokeStyle = b > e.at + (e.read || 1) ? '#53bdeb' : '#8fa3ad'; x.lineWidth = 3; x.lineCap = 'round'; for (const d of [0, 9]) { x.beginPath(); x.moveTo(l + ww - 47 + d, fy + 4); x.lineTo(l + ww - 41 + d, fy + 10); x.lineTo(l + ww - 30 + d, fy - 3); x.stroke(); } }
      if (e.btn) { const p = e.tap && b > e.tap && b < e.tap + .6 ? 1 : 0; x.fillStyle = p ? '#2e4149' : '#26353d'; x.beginPath(); x.roundRect(l + 8, y + hh - 76, ww - 16, 68, 16); x.fill(); x.fillStyle = '#53bdeb'; x.font = F(600, 31); x.textAlign = 'center'; x.fillText(e.btn, l + ww / 2, y + hh - 41); x.textAlign = 'left'; } }
    x.restore(); return hh; };
  return { t, w, h, draw(b) {
    const on = events.filter((e) => b >= e.at && (!e.until || b < e.until)), key = b.toFixed(2); if (key === last) return; last = key; x.setTransform(K, 0, 0, K, 0, 0); x.fillStyle = '#0b141a'; x.fillRect(0, 0, w, h);
    let y = h - 150; const pl = []; for (const e of [...on].reverse()) { const hh = bubble(e, b, 0, true), k = out(b, e.at, e.at + .4); y -= (hh + 16) * k; pl.push([e, y]); } for (const [e, yy] of pl) if (yy > -700) bubble(e, b, yy);
    x.fillStyle = '#1f2c34'; x.fillRect(0, 0, w, 178); x.fillStyle = '#e9edef'; x.font = F(600, 28); x.textBaseline = 'middle'; x.fillText((o.time || '2:07 am').replace(' am', ''), 52, 42); x.fillRect(508, 32, 44, 21); x.fillStyle = '#c4552d'; x.beginPath(); x.arc(92, 122, 36, 0, 7); x.fill(); x.fillStyle = '#fff'; x.font = F(700, 32); x.textAlign = 'center'; x.fillText('P', 92, 124); x.textAlign = 'left'; x.fillStyle = '#e9edef'; x.font = F(600, 33); x.fillText('Palm Court Hotel', 146, 108); x.font = F(400, 24); x.fillStyle = '#8fa3ad'; x.fillText(on.some((e) => e.typing) ? 'typing...' : 'online', 146, 144);
    x.fillStyle = '#0b141a'; x.fillRect(0, h - 134, w, 134); x.fillStyle = '#202c33'; x.beginPath(); x.roundRect(20, h - 118, w - 124, 74, 37); x.fill(); x.fillStyle = '#8fa3ad'; x.font = F(400, 30); x.fillText('Message', 52, h - 80); x.fillStyle = '#00a884'; x.beginPath(); x.arc(w - 56, h - 81, 37, 0, 7); x.fill(); x.fillStyle = '#0b141a'; x.beginPath(); x.moveTo(w - 70, h - 97); x.lineTo(w - 36, h - 81); x.lineTo(w - 70, h - 65); x.closePath(); x.fill(); t.needsUpdate = true;
  } };
}
