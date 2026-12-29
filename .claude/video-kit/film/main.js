import { render, words, W, H, BAR } from './core.js'; import { BARS } from './config.js'; import { build } from './scenes.js';
window.CANVAS_SIZE = { w: W, h: H }; window.DURATION = BARS * BAR;
(async () => { await Promise.all(['900 40px "DM Sans Variable"', 'italic 400 40px "Instrument Serif"', '400 40px "Inter"'].map((f) => document.fonts.load(f, 'Aa'))); const S = build({}); window.seek = (t) => { render(S, t, window.MOMENTS || 16); }; window.WORDS = (t) => words(S, t); window.seek(0); window.READY = true; })();
