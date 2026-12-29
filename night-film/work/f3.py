p='city.js';s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r("C.gm.uniforms.w.value = 420;","C.done(); C.gm.uniforms.w.value = 420;")
r("g.children[1].material.fog = false;","g.children[1].material.fog = false; g.children[1].material.depthTest = false;")
# words clear of the lit window
r("say(h, '2:07 am', 0, 0, 230, 1.5, 7), say(h, 'Everyone is asleep.', 0, 0, 130, 8, 12.8)","say(h, '2:07 am', -840, -270, 210, 1.5, 7, { left: 1 }), say(h, 'Everyone is asleep.', 0, -280, 120, 8, 12.8)")
r("'One message.', 420, 120, 130","'One message.', 400, 130, 120"); r("'My code answers.', 400, 120, 130","'My code answers.', 380, 130, 120")
r("+ 5200 * e;","+ 1500 * e;")
# 274 complete, calm behind the captions
r("font('sans', 900, 30)","font('sans', 900, 26)"); r("N / 2 + .5, 22.5","N / 2 + .5, 21.5"); r("r < RB - 2 && R() < .5 ?","r < RB - 2 && R() < (r > RB - 13 ? .07 : .5) ?")
r("[mix(-900, 500, seg(b, 5, 16)), 34 * PY - 300, 4300 - b * 40]","[mix(-900, 500, seg(b, 5, 16)), 34 * PY, 5300 - b * 40]"); r("[0, 34 * PY - 300 - x * 1500, -3100]","[0, 34 * PY - x * 1500, -3100]")
# screens: wide, whole, the words below
r("[0, 24, 1800, 1500], -1500, 1500","[0, 24, 1800, 1000], -1450, 1650"); r("[0, 0, 1720, 1433], 1500, 1650","[0, 0, 1720, 955], 1450, 1700"); r("[500, 0, 1690, 1408], -1500, 1750","[500, 0, 1690, 939], -1450, 1750")
r("setScalar(.02 + .85 * k)","setScalar(.02 + .62 * k)"); r("'Web apps, too.', 0, -300, 110","'Web apps, too.', 0, -320, 96")
r("mix(1700, -4900, io(b, -1, 7.4))","mix(mix(2100, -1900, seg(b, 0, 4.6)), -4700, io(b, 4.2, 7.6))"); r("[tx * .75, ty, z - 2700]","[tx * .8, ty - 230 * (1 - io(b, 4.8, 6.4)), z - 2900]")
# dawn: the name glows
r("city(33, .000034, haze)","city(33, .00002, haze)"); r("(TW + 90), -6000","(TW + 24), -6000"); r("C.gm.uniforms.uT.value = b; }, cam(b) { const k = out(b, 0, 9, 2.4)","C.gm.uniforms.uT.value = b; C.gm.uniforms.pow.value = 1.7; }, cam(b) { const k = out(b, 0, 9, 2.4)")
open(p,'w').write(s)
