p='film/city.js';s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r("room.position.set(WX, WY, WZ + 4)","room.position.set(WX, WY, WZ + 16)")
r("'My code answers.', 380","'My code answers.', 335")
r("[mix(-900, 500, seg(b, 5, 16))","[mix(-3000, 1900, seg(b, 4, 16))")
r("wet(.8)","wet(.93)"); r("k) + b * 30, mix(3600, 1500, k), mix(6200, 12300, k) - b * 45]","k) + b * 110, mix(3600, 1500, k) + b * 26, mix(6200, 12300, k) - b * 95]")
r("BoxGeometry(26, 26, 2600)","BoxGeometry(48, 48, 3400)")
r("com.children[1].scale.setScalar(.6);","com.children[1].scale.setScalar(.6); com.children[1].rotation.x = b > 16 && b < 21 ? -PI / 2 : 0;")
open(p,'w').write(s)
