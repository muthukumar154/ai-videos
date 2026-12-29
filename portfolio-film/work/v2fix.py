p='v2.js';s=open(p).read()
def r(a,b,n=1):
    global s
    c=s.count(a); assert c>=1,a[:80]
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r("k: 2.9, dome: 1.35, size: 1500, soft: .07, color: '#fff3dc', sky: '#e9f0ff'","k: 4.6, dome: 2, size: 1500, soft: .07, color: '#fffaf0', sky: '#f3f7ff'",0)
r("std('#e6e9de', { roughness: .85, envMapIntensity: .05 })","std('#eceee7', { roughness: .85, envMapIntensity: .05 })")
r("s.fog = new THREE.Fog('#0b0e09', 2500, 10500); return","const end = plane(9000, 6000, 0, basic({ color: '#0b0e09', fog: false })); end.position.z = -11600; w.add(end); s.fog = new THREE.Fog('#0b0e09', 2500, 10500); return")
r("pw = 960, ph = pw * A.me.height / A.me.width, px = 420","ph = 945, pw = ph * A.me.width / A.me.height, px = 440")
r("com.visible = b > 3.3 && z > EZ + 60; com.position.set(0, -120, z)","com.visible = b > 4.7 && z > EZ + 60; com.position.set(0, -120 * io(b, 6, 9), z)")
r("com.visible ? 5200 : 0; if (b < 3.3)","com.visible ? mix(900, 5200, io(b, 6.4, 8)) : 0; if (b < 3.3)"); r("? 2600 * Math.exp","? 1500 * Math.exp"); r("b < 3.3 ? 1500","b < 4.7 ? 1500"); r("if (b < 3.3) lp","if (b < 4.7) lp")
r("on * .42 + Math.exp(-2 * max(0, b - 12.2)) * on * .5","on * .2 + Math.exp(-2 * max(0, b - 12.2)) * on * .5"); r("lb.intensity = on * 3400","lb.intensity = on * 900"); r("bloom: (b) => b < 6.9 ? .12 : .5","bloom: (b) => b < 6.9 ? .06 : mix(.5, .1, io(b, 12.6, 13.4))")
# phone
r("plane(76, 76, 38, basic({ color: LIME })), 250, -596, 2.4)","plane(76, 76, 38, basic({ color: LIME })), 245.6, -566, 2.4)"); r("v3([250, -596, 47], [380, -140, 1120 - b * 26], p0), at = v3([250, -596, 0]","v3([245, -566, 47], [380, -140, 1120 - b * 26], p0), at = v3([245, -566, 0]"); r("mix(-.1, 0, sp)","mix(-.1, 0, sp) * out(b, .1, 1.7, 3)")
r("g.visible = b > 4.6; g.position.z = mix(-40, Z(i), sp);","const u = out(b, 4.7 + i * .22, 5.9 + i * .22, 3); g.visible = b > 4.7; g.position.y = -(1 - u) * 1900;")
r("1.1, 5, { left","1.1, 4.7, { left"); r("1.9, 5, {","1.9, 4.7, {"); r("2.5, 5, {","2.5, 4.7, {")
r("[4900 - a * 1500, 1500, 900 - a * 3000]","[3900 - a * 1500, 1050, 350 - a * 2600]"); r("[0, 40, -2900], side)","[0, 90, -2650], side)")
r("lp.intensity = com.visible ? 2200 : 0; },\n      cam(b) { const p0","lp.intensity = com.visible ? (b < 7.9 ? 1600 : 750) : 0; },\n      cam(b) { const p0"); r("bg: '#0b0e09', vig: .3, bloom: .35, frame","bg: '#0b0e09', vig: .3, bloom: .14, frame")
# number
r("pts.sort((a, b2)","{ const X = pts.map((q) => q[0]), Y = pts.map((q) => q[1]), cx = (max(...X) + min(...X)) / 2, cy = (max(...Y) + min(...Y)) / 2; pts = pts.map((q) => [q[0] - cx, q[1] - cy]); } pts.sort((a, b2)")
r("[sin(b * .3) * 160, -430, 4150 - (b - 7) * 30]","[sin(b * .3) * 260, -330, 4700 - (b - 7) * 60]"); r("[0, -430, 0], k)","[0, -330, 0], k)"); r("'#c9d0bd'","'#edf2df'")
# connectors
r("'#d9dccf', fl = ground('#d9dccf')","'#e4e7dc', fl = ground('#e4e7dc')"); r("k: 2.7, dome: 1.35, size: 1900, soft: .06, color: '#fff1d8', sky: '#e6eeff'","k: 3.1, dome: 1.7, size: 1900, soft: .06, color: '#fffaf0', sky: '#f3f7ff'")
r("mix(1430, 3900, k)","mix(1750, 3900, k)")
r("'Now you know what is behind it.', 0, 320, 122","'Now you know what is behind it.', 0, 310, 106"); r("'Muthu', -640, 318","'Muthu', -738, 318"); r("'Kumar', 88, 308","'Kumar', 24, 308")
open(p,'w').write(s)
