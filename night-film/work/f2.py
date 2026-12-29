import re
p='scenes.js';s=open(p).read()
def r(a,b):
    global s
    assert a in s,a[:90]; s=s.replace(a,b,1)
r("glow(760, 900, '#ffab55', .5)","glow(1500, 1500, '#ff9a45', .16)"); r("? 1 : 0 }); C.done(); const g = glow","? 1 : 0 }); C.done(); { const wl = plane(74, 108, 0, basic({ map: rooms, color: new THREE.Color('#ffc27a').multiplyScalar(1.6) })); wl.material.map = null; wl.position.set(900 + .5 * 118, 17 * 158, -2640); w.add(wl); } const g = glow")
r("pos: [-500, 2500, 900], at: [250, 2620, -3300]","pos: [-900, 2300, 700], at: [150, 2800, -3300]")
r("['274 NODES', 985, 1250, -300, -PI / 2, 420]","['274 NODES', 985, 1130, -1450, -PI / 2, 420]"); r("red ? '#ff3a28' : '#ffeccc', .5)","red ? '#ff3a28' : '#ffeccc', .22)")
i=s.index("const N = 10") if "const N = 10" in s else s.index("const N = 12"); j=s.index("for (let i = 0; i < 60; i++)",i)
s=s[:i]+"""const name = 'MUTHU KUMAR', N = name.length, n = 13, TW = n * 118 + 70, base = 13, L = [...name].map((q) => word(q, n, 19, 23)); for (let i = 0; i < N; i++) C.tower((i - (N - 1) / 2) * (TW + 90), -6000 - (i % 2) * 260, TW, 1200, (base + 23 + floor(R() * 8)) * 158, { pat: (rot, c, r) => rot !== 0 ? (R() < .1 ? 1 : 0) : L[i](c, 18 - (r - base)) ? 2 : (r < base - 1 && R() < .17) ? 1 : 0 }); """+s[j:]
r("pos: [-1500, 1500, 11600], at: [0, 2950, -6000]","pos: [-1900, 1300, 11300], at: [0, 2900, -6000]")
open(p,'w').write(s)
