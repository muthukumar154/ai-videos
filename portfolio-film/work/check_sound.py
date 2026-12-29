"""Measures ../audio: drum attacks against film bars, joins, cue attacks, and how far each effect stands out. Run in portfolio-film."""
import csv,sys; sys.dont_write_bytecode=True; sys.path.insert(0,"audio"); import make_sound as M, numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt
SR,BAR,BEAT=M.SR,M.BAR,M.BEAT; s=M.song(); mix,_=sf.read("audio/mix.wav"); fxo,_=sf.read("audio/effects-only.wav")
k=sosfilt(butter(3,[2000,12000],"band",fs=SR,output="sos"),s.mean(1)); e=np.sqrt(np.convolve(k**2,np.ones(48)/48)[:len(k)])
def att(t): a=int((t-.04)*SR); w=e[a:a+int(.08*SR)]; b=np.median(w[:960]); th=b+.4*(w.max()-b); return round(float((np.argmax(w>th)/SR-.04)*1000),1), round(float(w.max()/max(b,1e-9)))
print("film bar: attack on beat 1 / 2 / 4, ms off the grid (x = stands out)"); 
for n in list(range(3,16))+list(range(20,32))+[35]: print(n,[f"{a:+.1f} x{x}" for a,x in (att((n+b/4)*BAR) for b in (0,1,3))],end="  " if n%3 else "\n")
d=np.abs(np.diff(s,n=2,axis=0)).max(1); print()
for j in (11,26,35): i=round(j*BAR*SR); z=slice(i-700,i-60) if j<35 else slice(i-300,i+12500); w=[20*np.log10(np.sqrt((s[int(i+t*SR):int(i+(t+.02)*SR)]**2).mean())+1e-9) for t in (-.06,-.04,-.02,0,.02,.04)]; print("join",j,"largest bend %.4f, second around %.4f"%(d[z].max(),d[i-SR//2:i+SR//2].max()),"level per 20 ms",np.round(w,1))
print("first drum hits per bar 0-3 none; samples",len(mix),len(fxo),"ends",abs(mix[0]).max(),abs(mix[-1]).max(),abs(fxo[-1]).max(),"full scale",(abs(mix)>=.999).sum()); print("last 2 bars dB per beat",[round(float(20*np.log10(np.sqrt((mix[int((35*4+b)*BEAT*SR):int((35*4+b+1)*BEAT*SR)]**2).mean())+1e-9))) for b in range(8)])
bad=[];n=0
for q,(bar,beat,w,l,o) in enumerate(M.CUES):
    single=w in (M.button,M.run_key,M.open_hall,M.four_locks) if callable(w) else "air" not in o and o.get("at","on")=="on"
    if not single: continue
    x,h=M.make(w,o,beat,np.random.default_rng([2026,q])); v=np.sqrt(np.convolve((x**2).sum(1),np.ones(96)/96)[:len(x)]); t=(np.argmax(v[max(0,h-2400):h+4800]>.3*v.max())+max(0,h-2400)-h)/48; n+=1; bad+=[(bar,beat,round(float(t),1))] if abs(t)>3 else []
print(n,"single hits checked alone, more than 3 ms off:",bad)
g=np.vdot(mix,s)/np.vdot(s,s); fx=mix-g*s; fx=fxo*10**((M.lufs(fx)-M.lufs(fxo))/20) ; S=s*g
B=[(60,150),(150,400),(400,1000),(1000,2500),(2500,6000),(6000,12000)]; F=[sosfiltfilt(butter(2,b,"band",fs=SR,output="sos"),fx.mean(1)) for b in B]; H=[sosfiltfilt(butter(2,b,"band",fs=SR,output="sos"),S.mean(1)) for b in B]
for r in csv.DictReader(open("audio/cues.csv")):
    i=int(float(r["second"])*SR); a,c=(24000,24000) if r["aligned_by"]=="swell" else (720,1440); z=slice(max(0,i-a),i+c); v=[10*np.log10(((f[z]**2).mean()+1e-13)/((h[z]**2).mean()+1e-12)) for f,h in zip(F,H)]; j=int(np.argmax(v[1:]))+1; print(f'{r["second"]:>7} {r["file"][:26]:26} {v[j]:+5.1f} dB at {B[j][0]}-{B[j][1]}')
