import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'; import path from 'node:path';
const { chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright'), b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage({ viewport: { width: 1920, height: 804 } }), t0 = Date.now();
p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 600))); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && console.log(m.text().slice(0, 500)));
await p.goto('file://' + encodeURI(path.resolve('film/film.html')) + '?render=1'); await p.waitForFunction('window.READY===true', null, { timeout: 45000 }).then(() => console.log('ready', (Date.now() - t0) / 1000), (e) => console.log('not ready')); await b.close();
