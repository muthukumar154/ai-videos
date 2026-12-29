p='scenes.js';s=open(p).read()
def r(a,b,n=1):
    global s
    assert a in s,a[:90]; s=s.replace(a,b,n) if n else s.replace(a,b)
r("m.position.set(0, 14000, z)","m.position.set(0, 20900, z)")
r("roughness: .08, metalness: .4, envMapIntensity: .22","roughness: .15, metalness: .2, envMapIntensity: .035")
r("envMapIntensity: .2 }), win.length)","envMapIntensity: .05 }), win.length)"); r("roughness: .62, envMapIntensity: .1","roughness: .7, envMapIntensity: .03")
# puddles
r("const wet = () => { const m","const puddle = (() => { const c = canvas(1024, 1024), x = c.getContext('2d'), R = rnd(77); x.fillStyle = '#c8c8c8'; x.fillRect(0, 0, 1024, 1024); x.filter = 'blur(16px)'; for (let i = 0; i < 120; i++) { const g = R() < .6 ? 90 : 245; x.fillStyle = `rgba(${g},${g},${g},.6)`; x.beginPath(); x.ellipse(R() * 1024, R() * 1024, 20 + R() * 90, 10 + R() * 40, R() * 3, 0, 7); x.fill(); } x.filter = 'none'; for (let i = 0; i < 26000; i++) { const g = 120 + R() * 130; x.fillStyle = `rgba(${g},${g},${g},.25)`; x.fillRect(R() * 1024, R() * 1024, 2, 2); } const t = tex(c, true); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(36, 36); return t; })();\nconst wet = () => { const m"); r("transparent: true, opacity: .62 }));","transparent: true, opacity: .86, alphaMap: puddle }));")
# shops on the ground floor, beacons on the roofs
r("const done = () => {","""const shops = (x, z, dd, sd) => { const k = floor(dd / 360); for (let i = 0; i < k; i++) { const on = R() < .7, m = plane(300, 190, 0, basic({ map: rooms, color: new THREE.Color(on ? ['#ffc88a', '#ffe6c4', '#9fd0ff', '#ff9a5a'][floor(R() * 4)] : '#1a2230').multiplyScalar(on ? .9 : .5) })); m.position.set(x, 125, z + (i - (k - 1) / 2) * 360); m.rotation.y = sd; w.add(m); const aw = box(90, 14, 320, 4, '#1a2230'); aw.position.set(x + (sd > 0 ? 45 : -45), 240, m.position.z); w.add(aw); } };
  const done = () => {"""); r("return { s, w, tower, done, R };","return { s, w, tower, done, shops, R };")
r("C.tower(sd * (1000 + ww / 2), -i * 1750 - 300, ww, 1500, h, { lit: typeof lit === 'function' ? lit(i, sd) : lit });","C.tower(sd * (1000 + ww / 2), -i * 1750 - 300, ww, 1500, h, { lit: typeof lit === 'function' ? lit(i, sd) : lit }); if (i < 8) C.shops(sd * 994, -i * 1750 - 300, 1400, sd < 0 ? PI / 2 : -PI / 2);")
# picture 1
r("glow(2200, 2200, '#ffab55', .55)","glow(760, 900, '#ffab55', .5)"); r("glow(42000, 5200, '#4b6f9c', .1)","glow(46000, 7600, '#6f9ad0', .2)"); r("say(h, '2:07 am', 150, -640, 0); say(h, 'The city sleeps.', 54, -712, -120, '#a9b8cc', { weight: 500 });","say(h, '2:07 am', 150, -640, -170);")
r("pos: [-900, 2350, 3300], at: [-150, 2550, -3300], roll: 0, lens: 8, focus: 6600","pos: [-500, 2500, 900], at: [250, 2620, -3300], roll: 0, lens: 8, focus: 3700"); r("moon(s, 2.6)","moon(s, 4.2, [.75, .5, -.45])")
r("fog: .00006 })","fog: .00009 })")
# picture 2
r("ph.rotation.z = .32; ph.position.set(-200, 34, 100)","ph.rotation.z = -.3; ph.position.set(-420, 34, -60)"); r("26 + R() * 30","70 + R() * 70"); r("pos: [-520, 640, 1500], at: [140, 230, -200], roll: -.03, lens: 34, focus: 1560","pos: [-560, 560, 1230], at: [60, 190, -200], roll: -.02, lens: 20, focus: 940"); r("'One message arrives.', 84, 420, 250","'One message arrives.', 92, 400, 60")
r("['#ffb060', '#ff8b3a', '#7fa8ff', '#ffe0b0', '#ff5a4a'][floor(R() * 5)]).multiplyScalar(.5 + R() * 1.1)","['#ffb060', '#ff8b3a', '#7fa8ff', '#ffe0b0', '#ff5a4a'][floor(R() * 5)]).multiplyScalar(.25 + R() * .6)"); r("mug.position.set(760, 125, -420)","mug.position.set(700, 125, -760)"); r("kb.position.set(700, 24, 420)","kb.position.set(980, 24, 60)")
# picture 3
r("path, 200, 13, 10)","path, 200, 8, 10)"); r("multiplyScalar(2.6), fog","multiplyScalar(1.7), fog"); r("glow(2600, 2600, LIME, 1)","glow(1500, 1500, LIME, .8)"); r("new THREE.PointLight(LIME, 3400, 4200, 1); p.position.set(0, 260, z)","new THREE.PointLight(LIME, 620, 2600, 1); p.position.set(0, 120, z)"); r("x - Math.sign(-x) * -26","x + Math.sign(x) * 26"); r("bloom: .85","bloom: .42"); r("power: 1.5 }","power: .95 }"); r("glow(900, 900, '#ff9d45', .4)","glow(520, 520, '#ff9d45', .35)")
r("rain(s, 2600, R","for (let i = 0; i < 16; i++) { const red = i % 2, z = 300 - i * 620, x = red ? 420 + R() * 120 : -470 - R() * 120; for (const q of [-62, 62]) { const m = plane(34, 16, 7, basic({ color: new THREE.Color(red ? '#ff2a1c' : '#fff1d6').multiplyScalar(2) })); m.position.set(x + q, 70, z); w.add(m); const g = glow(260, 200, red ? '#ff3a28' : '#ffeccc', .5); g.position.set(x + q, 70, z + 4); w.add(g); } const car = box(190, 100, 380, 36, '#0a0d13', { roughness: .25, envMapIntensity: .12 }); car.position.set(x, 62, z - 200); w.add(car); } rain(s, 2600, R")
r("at: [60, 760, -3200], roll: -.05","at: [40, 900, -3200], roll: -.05")
# picture 4
r("N = 10, TW = 1500","N = 12, TW = 1500"); r("cols, 21, 21), base = 13","cols, 21, 19.5), base = 13"); r("pos: [-1700, 2300, 11200], at: [0, 3150, -6000]","pos: [-1500, 1500, 11600], at: [0, 2950, -6000]"); r("multiplyScalar(q.a === 2 ? 2.2","multiplyScalar(q.a === 2 ? 2.6")
r("glow(52000, 5200, i % 2 ? '#ffb27a' : '#6f8fc4', .13)","glow(60000, 9000, i % 2 ? '#ff9f63' : '#ffb98a', .26)")
open(p,'w').write(s)
