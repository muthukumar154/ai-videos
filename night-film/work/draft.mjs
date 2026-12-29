// quick moving draft: node work/draft.mjs part parts
import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs';
const [k, n] = process.argv.slice(2).map(Number), { chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright'), b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage({ viewport: { width: 1920, height: 804 } });
p.on('pageerror', (e) => console.log('page error', e.message)); await p.goto('file://' + encodeURI(path.resolve('film/film.html')) + '?render=1'); await p.waitForFunction('window.READY===true', null, { timeout: 90000 }); await p.evaluate(() => { window.MOMENTS = 3; });
fs.mkdirSync('work/draft', { recursive: true }); const N = Math.round(await p.evaluate('DURATION') * 12), t0 = Date.now(); let i = Math.floor(N * k / n); const z = Math.floor(N * (k + 1) / n);
for (; i < z; i++) { const u = await p.evaluate((t) => { seek(t); const c = document.createElement('canvas'); c.width = 640; c.height = 268; c.getContext('2d').drawImage(document.querySelector('canvas'), 0, 0, 640, 268); return c.toDataURL('image/jpeg', .85); }, i / 12); fs.writeFileSync(`work/draft/${String(i).padStart(4, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64')); }
console.log(k, 'done', N, ((Date.now() - t0) / 1000).toFixed(0) + 's'); await b.close();
