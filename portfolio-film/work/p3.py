p='scenes.js';s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:90]
    s=s.replace(a,b,1)
r("    cut({ from: 0, to: 7,","    const calm = glow(2300, 1500, DARK, 1, false); calm.position.set(-640, -20, -60); h.add(calm);\n    cut({ from: 0, to: 7,")
r("T.forEach((t) => t(b)); f.run(b); f.lights(b); gain = 1 - io(b, 10.6","T.forEach((t) => t(b)); opacity(calm, .92 * io(b, 12.4, 14) * (1 - io(b, 27, 27.8))); f.run(b); f.lights(b); gain = 1 - io(b, 10.6")
r("at: [mix(-860 * e, 0, x)","at: [mix(-960 * e, 0, x)"); r("mix(sin(a) * r - 760 * e","mix(sin(a) * r - 860 * e")
r("g.position.set(px, py, -40 - (i + 1) * 700 * k)","g.position.set(px + (i + 1) * 230 * k, py, -40 - (i + 1) * 660 * k)")
r("sin(a) * 3700 + 260, 1650, cos(a) * 3700 - 1000]","sin(a) * 3500 + 520, 1500, cos(a) * 3500 - 900]"); r("[330, 830, -1250]","[560, 850, -1150]"); r("ping.position.set(0, py - 560, -2840 - z)","{ const zz = -2840 - z; ping.position.set(-zz / 660 * 230, py - 560, zz); }")
r("392 - a * 90","352 - a * 60"); r("1700 - z * 260","1700 - z * 170")
open(p,'w').write(s)
