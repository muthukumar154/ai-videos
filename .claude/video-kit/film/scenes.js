// Example scene: replace it. Times in from and to are bars, b is the beat inside the scene.
import { THREE, box, text, sun, finish, out } from './core.js';
export function build() {
  const S = [], s = new THREE.Scene(), h = new THREE.Scene(), floor = new THREE.Mesh(new THREE.PlaneGeometry(60000, 60000), new THREE.MeshStandardMaterial({ color: '#e9ebe3', roughness: .9 })); floor.rotation.x = -Math.PI / 2; s.add(floor); sun(s, { dir: [-.6, 1, .6], k: 1.6, dome: 2, size: 1500 }); s.add(new THREE.AmbientLight('#ffffff', .4));
  const cube = box(300, 300, 300, 40, '#b7f34a'); s.add(cube); const t = text('Your film', 130, '#10120f'); t.position.set(0, 330, 0); h.add(t);
  S.push({ from: 0, to: 2, scene: s, hud: h, bg: '#e9ebe3', vig: .1, bloom: 0, update(b) { cube.position.y = 150 + (1 - out(b, 0, 2)) * 900; cube.rotation.y = b * .3; }, cam: (b) => ({ pos: [900, 700, 1500], at: [0, 200, 0], lens: 8 }) });
  return finish(S);
}
