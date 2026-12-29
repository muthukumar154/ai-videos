p='scenes.js';s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:90]
    s=s.replace(a,b,n) if n else s.replace(a,b)
r("h - 0","h - 0") if "h - 0" in s else None
# wall and button light
r("k: 1.9, dome: 1.9, size: 1500, soft: .14","k: 2.35, dome: 2.5, size: 1500, soft: .14",0)
r("std(LIME, { roughness: .34, envMapIntensity: .35, emissive: LIME, emissiveIntensity: .12 })","std('#98d238', { roughness: .4, envMapIntensity: .3 })")
r("    // requests: lime pulses","    const end = plane(9000, 6000, 0, basic({ color: DARK, fog: false })); end.position.z = -15200; w.add(end);\n    // requests: lime pulses")
# photo appears with the name
r("card.rotation.y = -.12 + sin(b * .5) * .05;","{ const k = snap(b, 18.7, 1.5); card.visible = b > 18.7; card.scale.setScalar(max(.001, k) * .8); card.rotation.y = -.12 + sin(b * .5) * .05 - (1 - out(b, 18.7, 20.6, 3)) * 2.2; }")
r("card.position.set(560, -10, bz)","card.position.set(480, -30, bz)"); r("put(glow(2600, 2600, LIME, .16), 560, 0, bz - 200)","")
r("w.add(card, );","w.add(card);")
r("'You see a button.', -440","'You see a button.', -478")
# connectors
r("r = mix(1500, 2850, e)","r = mix(1500, 3250, e)"); r("mix(sin(a) * r - 520 * e, 0, x)","mix(sin(a) * r - 760 * e, 0, x)"); r("at: [mix(-620 * e, 0, x)","at: [mix(-860 * e, 0, x)"); r("mix(900, 1900, e)","mix(900, 2300, e)")
# graph
r("* 205 + (R() - .5) * 40","* 152 + (R() - .5) * 20"); r("* 128 + (R() - .5) * 26","* 146 + (R() - .5) * 22"); r("RoundedBoxGeometry(118, 74, 36, 3, 14)","RoundedBoxGeometry(104, 74, 36, 3, 14)")
r("const at = (n) => .2 + (n.x + 3500) / 7000 * 10","const at = (n) => -.7 + (n.x + 2560) / 5120 * 9.4"); s=s.replace("m.x + 59, m.y","m.x + 52, m.y").replace("n.x - 59, n.y","n.x - 52, n.y").replace("m.x + 130, m.y","m.x + 92, m.y").replace("n.x - 130, n.y","n.x - 92, n.y")
r("'#333a2d'));","'#566049'));"); r("std(n.ai || m.ai ? '#8fbf3a' : '#5a6350', { roughness: .6, emissive: n.ai || m.ai ? LIME : '#5a6350', emissiveIntensity: .35 })","std(n.ai || m.ai ? '#8fbf3a' : '#75806a', { roughness: .6, emissive: n.ai || m.ai ? LIME : '#75806a', emissiveIntensity: .45 })")
r("fx = -3500 + (min(b, 10) - .2) / 10 * 7000 - 60","fx = -2560 + (min(b, 10) - .2) / 9.4 * 5120 - 200"); r("mix(840, 5650, k), 400, x)","mix(1150, 4250, k), 400, x)"); r("mix(mix(-40, -900, k), 0, x)","mix(mix(-60, -800, k), 0, x)"); r("mix(mix(0, -520, k), 0, x), 0], roll","mix(mix(0, -430, k), 0, x), 0], roll"); r("hud: h, bg, vig: .3, bloom: .45, update(b) { T.forEach((t) => t(b)); nd","hud: h, bg, vig: .3, bloom: .4, shutter: .4, update(b) { T.forEach((t) => t(b)); nd")
# pages
r("cut({ from: 16, to: 20, scene: s, world: w, floor: fl, hud: h,","cut({ from: 16, to: 20, scene: s, hud: h,"); r("ask.position.set(mix(200, 380, a), 330 + a * 10, 300)","ask.position.set(mix(330, 400, a), 392 - a * 90, mix(120, 300, a))"); r("mix(300, -60, e) + z * 260","mix(300, -60, e) + z * 60"); r("mix(300, 0, e) + z * 330","mix(300, 0, e) + z * 40"); r("z * 60, 60, x), 0]","z * -40, 60, x), 0]"); r("1700 - z * 420, 420, x)","1700 - z * 260, 420, x)"); r("1500 - z * 380","1500 - z * 200")
# phone layers
r("-40 - (i + 1) * 640 * k","-40 - (i + 1) * 700 * k"); r("mix(0, .98, k)","mix(0, .76, k)"); r("sin(a) * 3300 + 120, 1750, cos(a) * 3300 - 900]","sin(a) * 3700 + 260, 1650, cos(a) * 3700 - 1000]"); r("[120, 760, -1180]","[330, 830, -1250]"); r("* 2600 + 0;","* 2840;"); r("py + 730, -2600 - z)","py - 560, -2840 - z)")
# windows
r("mix(1750, 4300, k)","mix(2350, 4500, k)"); r("mix(560, 1010, k)","mix(560, 1180, k)"); r("bg, vig: .1, bloom: 0, rough: .08,","bg, vig: .1, bloom: 0, rough: .08, shutter: .4,")
# keyboard
r("mix(560, 1980, k)","mix(560, 1760, k)"); r("mix(980, 1850, k)","mix(980, 1700, k)")
# end card, centred over and under the button
r("say(h, ['Now you know', 'who is behind it.'], -830, 330, 130, 5.4, 11, { weight: 800 })","say(h, 'Now you know who is behind it.', -772, 296, 112, 5, 11, { weight: 700 })")
r("'Muthu', -830, 330, 190","'Muthu', -585, 312, 190"); r("'Kumar', -278, 324, 222","'Kumar', 22, 306, 222"); r("roles.', -826, -260","roles.', -588, -250"); r("065623428', -826, -350","065623428', -418, -344")
open(p,'w').write(s)
