p='city.js';s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("z + dd / 2 + 2]","z + dd / 2 + 12]"); r("z - dd / 2 - 2]","z - dd / 2 - 12]"); r("x - ww / 2 - 2,","x - ww / 2 - 12,"); r("x + ww / 2 + 2,","x + ww / 2 + 12,")
r("side: THREE.DoubleSide, uniforms","side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -40, uniforms")
r("uT.value = d + 500","uT.value = d + 2500"); r("com.userData.l.intensity = 900; l2","com.children[1].scale.setScalar(.6); com.userData.l.intensity = 700; l2")
r("[120, 180, -200], [40, 190, -160]","[60, 120, 20], [-20, 110, 90]")
r("-1450, 1750, -5500","-1600, 1750, -4900"); r("-4700, io(b, 4.2, 7.6)","-5150, io(b, 4.2, 7)"); r("setScalar(.03 + .92 * k)","setScalar(.006 + .92 * k)")
r("let li = 0;","let li = 0; { const m = box(N * (TW + 24) - 200, 5200, 300, 4, '#141d2c'); m.position.set(0, 2600, -6500); w.add(m); }")
r("w.add(g); return { g, r, z: 900","g.traverse((o) => { o.userData.noShadow = 1; }); w.add(g); return { g, r, z: 900")
r("  return finish(S);","  const F = finish(S); S.forEach((q) => q.scene.traverse((o) => { if (o.userData.noShadow) o.receiveShadow = false; })); return F;")
open(p,'w').write(s)
