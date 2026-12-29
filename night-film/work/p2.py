p='film/city.js';s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
i=s.index("if (o.clouds) {"); j=s.index("const d = x.getImageData(0, 0, w, hh), n")
s=s[:i]+"""if (o.clouds) { const c3 = canvas(1024, 256), y = c3.getContext('2d'); for (let i = 0; i < 46; i++) { const cx = R() * 1024, cy = 256 * (.3 + R() * .66), L = 24 + R() * 66; for (let k = 0; k < 9; k++) { const ex = cx + (R() - .5) * L * 1.7, ey = cy + (R() - .5) * 5, rx = L * (.25 + R() * .5), ry = (3 + R() * 6) / rx; y.save(); y.translate(ex, ey); y.scale(1, ry); const g2 = y.createRadialGradient(0, 0, 0, 0, 0, rx); g2.addColorStop(0, `rgba(${o.clouds},${.07 + R() * .09})`); g2.addColorStop(1, `rgba(${o.clouds},0)`); y.fillStyle = g2; y.fillRect(-rx, -rx, rx * 2, rx * 2); y.restore(); } } x.imageSmoothingQuality = 'high'; x.drawImage(c3, 0, 0, w, hh); }
  """+s[j:]
open(p,'w').write(s)
p='film/core.js';s=open(p).read()
r("const cv = document.getElementById('c'); cv.width = W; cv.height = H;","const SS = +new URLSearchParams(location.search).get('ss') || 1, PW = W * SS, PH = H * SS; /* ?ss=2 draws four times the pixels */\nconst cv = document.getElementById('c'); cv.width = PW; cv.height = PH; cv.style.width = W + 'px'; cv.style.height = H + 'px';")
r("gl.setSize(W, H, false)","gl.setSize(PW, PH, false)"); r("new THREE.WebGLRenderTarget(W, H, { type,","new THREE.WebGLRenderTarget(PW, PH, { type,")
r("h1(floor(u*vec2(${W}.,${H}.))/900.+s)","h1(floor(u*vec2(${PW}.,${PH}.))/900.+s)")
r("const jx = fr(.5 + i * .8191725134) - .5, jy = fr(.5 + i * .6710436067) - .5,","const jx = (fr(.5 + i * .8191725134) - .5) / SS, jy = (fr(.5 + i * .6710436067) - .5) / SS,")
open(p,'w').write(s)
