import { render, words, image, W, H, BAR } from './core.js'; import { build, BARS } from './scenes.js';
import me from '/Users/muthukumar/Workspace/portfolio/public/me.webp'; import movie from './img/moviecast.png'; import store from './img/store.png'; import ems from './img/ems.png';
window.CANVAS_SIZE = { w: W, h: H }; window.DURATION = BARS * BAR;
(async () => { await Promise.all(['900 40px "DM Sans Variable"', 'italic 400 40px "Instrument Serif"', '400 40px "Inter"', '700 40px "Inter"', '600 40px "Inter"'].map((f) => document.fonts.load(f, 'Aa₹')));
  const [a, b, c, d] = await Promise.all([me, movie, store, ems].map(image)), S = build({ me: a, movie: b, store: c, ems: d }); window.seek = (t) => { render(S, t, window.MOMENTS || 16); }; window.WORDS = (t) => words(S, t); window.seek(0); window.READY = true; })();
