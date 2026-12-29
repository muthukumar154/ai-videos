// Picture engine: every frame is the mean of several moments (motion blur, lens blur, clean edges), then a light grade.
// One world unit is one pixel at z = 0. The middle of the frame is 0,0 and y points up.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
export { THREE, RoundedBoxGeometry };
import { W, H, FPS, BAR } from './config.js';
export { W, H, FPS, BAR }; export const BEAT = BAR / 4;
export const C = { ink: '#10120f', night: '#1a1f16', paper: '#eceee7', lime: '#b7f34a', white: '#fdfdfb', mute: '#99a092', leaf: '#2c3626' };
export const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, seg = (t, a, b) => cl((t - a) / (b - a));
export const io = (t, a, b) => { const x = seg(t, a, b); return x * x * x * (x * (x * 6 - 15) + 10); }, out = (t, a, b, p = 4) => 1 - (1 - seg(t, a, b)) ** p, inn = (t, a, b, p = 3) => seg(t, a, b) ** p;
export const snap = (t, a, d = .7) => { const x = seg(t, a, a + d); return x >= 1 ? 1 : 1 - Math.pow(2, -9 * x) * Math.cos(x * 7) * (1 - x); };
export function rnd(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const SS = +new URLSearchParams(location.search).get('ss') || 1, PW = W * SS, PH = H * SS; /* ?ss=2 draws four times the pixels */
const cv = document.getElementById('c'); cv.width = PW; cv.height = PH; cv.style.width = W + 'px'; cv.style.height = H + 'px';
export const gl = new THREE.WebGLRenderer({ canvas: cv, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
gl.setPixelRatio(1); gl.setSize(PW, PH, false); gl.autoClear = false; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFShadowMap; gl.toneMapping = THREE.NoToneMapping; gl.outputColorSpace = THREE.LinearSRGBColorSpace;
const pm = new THREE.PMREMGenerator(gl); export const ENV = pm.fromScene(new RoomEnvironment(), .04).texture;
const rt = (type, depth) => new THREE.WebGLRenderTarget(PW, PH, { type, depthBuffer: depth, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
const shot = rt(THREE.HalfFloatType, true), sum = rt(THREE.FloatType, false), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fs = new THREE.Scene(); quad.frustumCulled = false; fs.add(quad);
const pass = (f, u, x = {}) => new THREE.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 u;' + f, ...x });
const add = pass('uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(clamp(texture2D(a,u).rgb,0.,4.)*k,1.);}', { a: { value: shot.texture }, k: { value: 1 } }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
const last = pass(`uniform sampler2D a,g,st;uniform float s,vig,bl,sk;float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){vec3 c=texture2D(a,u).rgb+texture2D(g,u).rgb*bl+texture2D(st,u).rgb*vec3(.75,.9,1.15)*sk;vec2 q=(u-.5)*vec2(${W>H?"1.,.8":"0.8,1."});c*=1.-vig*pow(length(q)*1.45,3.);c=mix(c,.86+.14*(1.-exp(-(c-.86)/.14)),step(.86,c));c=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,step(.0031308,c));{float l=dot(c,vec3(.3,.6,.1));c=mix(c,c*c*(3.-2.*c),.22);c+=vec3(-.004,.003,.014)*(1.-l)*(1.-l);c*=mix(vec3(1.),vec3(1.03,1.,.965),smoothstep(.3,.9,l));}c+=(h1(floor(u*vec2(${PW}.,${PH}.))/900.+s)-.5)*.013;gl_FragColor=vec4(c,1.);}`, { a: { value: sum.texture }, g: { value: null }, bl: { value: 0 }, s: { value: 0 }, vig: { value: .2 }, st: { value: null }, sk: { value: 0 } });
const small = () => new THREE.WebGLRenderTarget(W / 4, H / 4, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }), b1 = small(), b2 = small(), b3 = small(), b4 = small();
const pick = pass(`uniform sampler2D a;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++)for(int j=0;j<4;j++)c+=texture2D(a,u+(vec2(i,j)-1.5)/vec2(${W}.,${H}.)).rgb;c/=16.;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.8,1.3,l),1.);}`, { a: { value: sum.texture } });
const blur = pass('uniform sampler2D a;uniform vec2 d;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-12;i<=12;i++){float k=exp(-float(i*i)/50.);c+=texture2D(a,u+d*float(i)).rgb*k;w+=k;}gl_FragColor=vec4(c/w,1.);}', { a: { value: b1.texture }, d: { value: new THREE.Vector2() } });
const run = (m, t) => { quad.material = m; gl.setRenderTarget(t); gl.render(fs, flat); };
export const FOV = 40, D = H / 2 / Math.tan(FOV * Math.PI / 360);
const cam = new THREE.PerspectiveCamera(FOV, W / H, 20, 90000), hudCam = new THREE.PerspectiveCamera(FOV, W / H, 5, 20000); hudCam.position.z = D;
const fr = (x) => x - Math.floor(x), right = new THREE.Vector3(), up = new THREE.Vector3(), bg = new THREE.Color();
const view = (c, j, k, lx, ly, F) => { const hh = 2 * F * Math.tan(FOV * Math.PI / 360); c.setViewOffset(W, H, j - lx / hh * H, k + ly / hh * H, W, H); c.updateProjectionMatrix(); c.updateMatrixWorld(); };
function aim(v) { cam.up.set(Math.sin(v.roll || 0), Math.cos(v.roll || 0), 0); cam.position.set(...v.pos); cam.lookAt(...v.at); cam.updateMatrixWorld(); }
export function sun(s, o) { const mk = (color) => { const l = new THREE.DirectionalLight(color, 1); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); s.add(l, l.target); return l; }; s.userData.sun = { dir: [.6, 1, .5], k: 2, dome: 2, soft: .12, size: 2500, ...o, key: mk(o.color || '#fff1dc'), sky: mk(o.sky || '#dfeaff') }; }
const sd = new THREE.Vector3();
function light(s, i, v, flip) { const o = s.userData.sun; if (!o) return; const f = flip ? -1 : 1, a = v.sunAt || v.at, R = v.sun || o.size, L = R * 3, u1 = fr(.5 + i * .7548776662), u2 = fr(.5 + i * .5698402909), w1 = fr(.3 + i * .8191725134) - .5, w2 = fr(.7 + i * .6710436067) - .5, w3 = fr(.1 + i * .5497004779) - .5;
  sd.set(...o.dir).normalize(); sd.x += w1 * o.soft * 2; sd.y += w2 * o.soft * 2; sd.z += w3 * o.soft * 2; sd.normalize(); const set = (l, k) => { l.intensity = k; l.target.position.set(a[0], a[1] * f, a[2]); l.position.set(a[0] + sd.x * L, (a[1] + sd.y * L) * f, a[2] + sd.z * L); const c = l.shadow.camera; c.left = c.bottom = -R; c.right = c.top = R; c.near = 1; c.far = L * 2; c.updateProjectionMatrix(); l.shadow.normalBias = R / 700; l.shadow.bias = -.0004; }; const m = typeof o.gain === 'function' ? o.gain() : 1; set(o.key, o.k * m);
  const y = .12 + .88 * u1, h = Math.sqrt(1 - y * y); sd.set(Math.cos(u2 * 6.283) * h, y, Math.sin(u2 * 6.283) * h); set(o.sky, o.dome * m); }
const reflect = (g, i, on, rough = .12) => { g.matrixAutoUpdate = false; const j = fr(.5 + i * .8191725134) - .5, k = fr(.5 + i * .5497004779) - .5; if (on) g.matrix.set(1, j * rough, 0, 0, 0, -1, 0, 0, 0, k * rough * 4, 1, 0, 0, 0, 0, 1); else g.matrix.identity(); g.matrixWorldNeedsUpdate = true; };
export function finish(S) { S.forEach(({ scene, floor }) => scene.traverse((m) => { if (m.isMesh && m.material.isMeshStandardMaterial) { m.receiveShadow = true; m.castShadow = m !== floor && !m.userData.noCast; } })); return S; }
export function render(scenes, t, N0) {
  const S = scenes.findLast((s) => t >= s.from * BAR - 1e-6) || scenes[0], b0 = t / BEAT - S.from * 4, end = S.cuts?.find((c) => c > b0 + 1e-6) ?? (S.to - S.from) * 4; /* S.cuts: camera cuts inside a scene, so the blur never mixes two shots */ N = Math.max(N0, N0 >= 16 && S.moments || 0); gl.setRenderTarget(sum); gl.setClearColor(0, 1); gl.clear();
  S.frame?.(b0);
  for (let i = 0; i < N; i++) {
    const b = Math.min(end - 1e-4, b0 + (i + .5) / N * (S.shutter ?? .72) / FPS / BEAT); S.update(b); const v = S.cam(b); aim(v); bg.set(typeof S.bg === 'function' ? S.bg(b) : S.bg);
    const jx = (fr(.5 + i * .8191725134) - .5) / SS, jy = (fr(.5 + i * .6710436067) - .5) / SS, r = Math.sqrt(fr(.5 + i * .7548776662)) * (v.lens || 0), th = fr(.5 + i * .5698402909) * 6.283185, F = v.focus || cam.position.distanceTo(new THREE.Vector3(...v.at)), lx = Math.cos(th) * r, ly = Math.sin(th) * r;
    right.setFromMatrixColumn(cam.matrixWorld, 0); up.setFromMatrixColumn(cam.matrixWorld, 1); cam.position.addScaledVector(right, lx).addScaledVector(up, ly); view(cam, jx, jy, lx, ly, F);
    gl.setRenderTarget(shot); gl.setClearColor(bg, 1); gl.clear(); if (S.world) { light(S.scene, i, v, true); reflect(S.world, i, true, S.rough); S.floor.visible = false; gl.render(S.scene, cam); gl.clearDepth(); reflect(S.world, i, false); S.floor.visible = true; } light(S.scene, i, v, false); gl.render(S.scene, cam); if (S.hud) { gl.clearDepth(); view(hudCam, jx, jy, 0, 0, D); gl.render(S.hud, hudCam); }
    add.uniforms.k.value = 1 / N; run(add, sum);
  }
  const bl = typeof S.bloom === 'function' ? S.bloom(b0) : S.bloom || 0; if (bl) { run(pick, b1); if (S.streak) { blur.uniforms.a.value = b1.texture; blur.uniforms.d.value.set(1.6 / (W / 4), 0); run(blur, b3); blur.uniforms.a.value = b3.texture; blur.uniforms.d.value.set(8 / (W / 4), 0); run(blur, b4); last.uniforms.st.value = b4.texture; } for (let i = 0; i < 2; i++) { const k = i ? 2.6 : 1; blur.uniforms.a.value = b1.texture; blur.uniforms.d.value.set(k / (W / 4), 0); run(blur, b2); blur.uniforms.a.value = b2.texture; blur.uniforms.d.value.set(0, k / (H / 4)); run(blur, b1); } } last.uniforms.g.value = b1.texture; last.uniforms.bl.value = bl; last.uniforms.sk.value = bl && S.streak || 0; last.uniforms.s.value = fr(t * 7.13); last.uniforms.vig.value = S.vig ?? .2; run(last, null); return S;
}
// Where every word stands on the frame, for the safe area check.
export function words(scenes, t) {
  const S = scenes.findLast((s) => t >= s.from * BAR - 1e-6) || scenes[0], b = t / BEAT - S.from * 4, L = []; S.frame?.(b); S.update(b); aim(S.cam(b)); cam.clearViewOffset(); hudCam.clearViewOffset(); cam.updateProjectionMatrix(); hudCam.updateProjectionMatrix(); hudCam.updateMatrixWorld();
  for (const [root, c] of [[S.scene, cam], [S.hud, hudCam]]) { if (!root) continue; root.updateMatrixWorld(true); root.traverse((m) => { if (!m.userData.text || m.material.opacity < .6) return; for (let p = m; p; p = p.parent) if (!p.visible) return; const q = m.userData.box, P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => new THREE.Vector3(q[0] + x * q[2] / 2, q[1] + y * q[3] / 2, 0).applyMatrix4(m.matrixWorld).project(c)); if (P.some((p) => p.z > 1 || p.z < -1)) return; const X = P.map((p) => (p.x + 1) / 2 * W), Y = P.map((p) => (1 - p.y) / 2 * H); L.push({ s: m.userData.text, hard: m.userData.hard, l: Math.min(...X), r: Math.max(...X), t: Math.min(...Y), b: Math.max(...Y) }); }); } return L;
}
// ---------- making things ----------
export const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
export function tex(c, data = false) { const t = new THREE.CanvasTexture(c); t.colorSpace = data ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 16; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; }
const F = { sans: 'DM Sans Variable', serif: 'Instrument Serif', mono: 'IBM Plex Mono' }, probe = canvas(8, 8).getContext('2d');
export const font = (f, w, s, it) => `${it ? 'italic ' : ''}${w} ${s}px "${F[f]}"`;
// One line of type on its own plane. The plane's middle is the middle of the line. hard: has to stay inside the safe area.
export function text(s, size, color = C.ink, o = {}) {
  const f = o.font || 'sans', w = o.weight || 800, K = o.k || 2, ls = (o.ls ?? (f === 'sans' ? -.035 : 0)) * size, set = (c, k) => { c.font = font(f, w, size * k, o.italic); c.letterSpacing = ls * k + 'px'; c.fontKerning = 'normal'; }; set(probe, 1);
  const m = probe.measureText(s), tw = m.width - ls, pad = size * .22, h = size * 1.3, c = canvas(Math.ceil((tw + pad * 2) * K), Math.ceil(h * K)), x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); set(x, K); x.fillStyle = '#fff'; x.textBaseline = 'alphabetic'; x.fillText(s, pad * K, h * .78 * K);
  const g = new THREE.PlaneGeometry(tw + pad * 2, h), e = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color, alphaMap: tex(c, true), transparent: true, depthWrite: false })), base = h / 2 - h * .78, cap = size * .7; if (o.align === 'left') g.translate(tw / 2, 0, 0); g.translate(0, -base - cap / 2, 0);
  Object.assign(e.userData, { text: s, hard: o.hard ?? true, w: tw, box: [o.align === 'left' ? tw / 2 : 0, 0, tw, cap] }); e.renderOrder = o.order ?? 10; return e;
}
export function lines(L, size, color, o = {}) { const g = new THREE.Group(), lh = (o.lh || 1.02) * size; L.forEach((s, i) => { const e = text(s, size, color, { align: 'left', ...o }); e.position.y = -i * lh; g.add(e); }); g.userData.h = (L.length - 1) * lh; return g; }
export const opacity = (o, v) => { o.visible = v > .003; o.traverse((m) => { if (m.material) { m.material.opacity = v * (m.userData.full ?? 1); if (v < 1) m.material.transparent = true; } }); };
export function rr(w, h, r) { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2); s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5); const g = new THREE.ShapeGeometry(s, 16), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / w + .5, p.getY(i) / h + .5); return g; }
export const plane = (w, h, r, m) => new THREE.Mesh(r ? rr(w, h, r) : new THREE.PlaneGeometry(w, h), m.isMaterial ? m : new THREE.MeshBasicMaterial(m));
const shade = (() => { const c = canvas(256, 256), x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 256, 256); x.filter = 'blur(18px)'; x.fillStyle = '#fff'; x.fillRect(56, 56, 144, 144); return tex(c, true); })();
export function shadow(w, h, a = .35, color = '#000000') { const e = new THREE.Mesh(new THREE.PlaneGeometry(w * 256 / 150, h * 256 / 150), new THREE.MeshBasicMaterial({ color, alphaMap: shade, transparent: true, opacity: a, depthWrite: false })); e.userData.full = a; e.renderOrder = -1; return e; }
const soft = (() => { const c = canvas(256, 256), x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 0, 128, 128, 128); for (let i = 0; i <= 10; i++) { const v = Math.round(255 * (1 - i / 10) ** 2.2); g.addColorStop(i / 10, `rgb(${v},${v},${v})`); } x.fillStyle = g; x.fillRect(0, 0, 256, 256); return tex(c, true); })();
export function glow(w, h, color, a = 1, addv = true) { const e = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color, alphaMap: soft, transparent: true, opacity: a, depthWrite: false, blending: addv ? THREE.AdditiveBlending : THREE.NormalBlending })); e.userData.full = a; e.renderOrder = -2; return e; }
export const box = (w, h, d, r, color, o = {}) => new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 5, r), new THREE.MeshStandardMaterial({ color, roughness: .45, metalness: .05, envMap: ENV, envMapIntensity: .6, ...o }));
export const lamp = (s, x, y, z, k = 2.4, color = '#ffffff') => { const l = new THREE.DirectionalLight(color, k); l.position.set(x, y, z); s.add(l); return l; };
export const group = (...a) => { const g = new THREE.Group(); a.forEach((e) => g.add(e)); return g; };
export const put = (e, x = 0, y = 0, z = 0, s) => { e.position.set(x, y, z); if (s !== undefined) e.scale.setScalar(Math.max(s, 1e-4)); return e; };
export async function image(src) { const i = new Image(); i.src = src; await i.decode(); return i; }
export function pic(i, crop) { const [x, y, w, h] = crop || [0, 0, i.width, i.height], k = Math.min(1, 2048 / Math.max(w, h)), c = canvas(w * k, h * k); c.getContext('2d').drawImage(i, x, y, w, h, 0, 0, c.width, c.height); return tex(c); }
export const front = (b = 0) => ({ pos: [0, 0, D - b], at: [0, 0, 0] });
