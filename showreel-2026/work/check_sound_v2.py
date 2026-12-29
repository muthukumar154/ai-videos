"""Measures audio/mix.wav and audio/effects-only.wav: downbeats, joins, clicks, cue timing and how far each effect stands out."""
import csv, sys, pathlib, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt
sys.path.insert(0, "audio"); import make_sound as M
V="".join("-"+a for a in sys.argv[1:]); MIX,FXO,CSV=f"audio/mix{V}.wav",f"audio/effects-only{V}.wav",f"audio/cues{V}.csv"; sys.dont_write_bytecode=True; SR=48000; BAR=60/31
mix,_=sf.read(MIX); fxo,_=sf.read(FXO)
s=M.song(M.SONG_OFFSET); 
def hb(x,lo=2000,hi=12000,w=48): k=sosfilt(butter(3,[lo,hi],"band",fs=SR,output="sos"),x.mean(1)); return np.sqrt(np.convolve(k**2,np.ones(w)/w)[:len(k)])
eS,eM=hb(s),hb(mix)
def att(e,t):
    a=int((t-.04)*SR); 
    if a<0: return None
    w=e[a:a+int(.08*SR)]; b=np.median(w[:960]); th=b+.4*(w.max()-b); return (np.argmax(w>th)/SR-.04)*1000, w.max()/b
print("reel bar: drum attack minus bar line, ms, song part / full mix (x = how far it stands out)")
for i in range(1,30):
    a,b=att(eS,i*BAR),att(eM,i*BAR); print(f"{i:3} {i*BAR:7.3f}  {a[0]:+6.1f} x{a[1]:<5.0f} {b[0]:+6.1f} x{b[1]:<5.0f}",end="\n" if i%3==0 else " |")
print("\nbeats 2-4 around joins:",[(i,b+1,round(att(eS,(i+b/4)*BAR)[0],1)) for i in (1,2,20,21,23,24,28,29) for b in range(1,4)])
d=np.abs(np.diff(s,n=2,axis=0)).max(1); print("joins: largest sample bend in the 20 ms crossfade zone, against the 99.9 % value of the second around")
for r in (21,24): i=round(r*BAR*SR); z=d[i-900:i-90]; o=np.r_[d[i-SR//2:i-900],d[i+90:i+SR//2]]; print(r,f"{z.max():.4f} vs {np.quantile(o,.999):.4f}, max {o.max():.4f}")
print("samples: mix",len(mix),"effects",len(fxo),"first/last",abs(mix[0]).max(),abs(mix[-1]).max(),abs(fxo[0]).max(),abs(fxo[-1]).max(),"DC",mix.mean(0).round(6),"at full scale",(abs(mix)>=.999).sum())
tail=[round(r[0],2) for r in [(20*np.log10(np.sqrt((mix[int(t*SR):int((t+.25)*SR)]**2).mean())+1e-9),) for t in np.arange(57.5,60,.25)]]; print("last 2.5 s, dB per 0.25 s",tail)
k=np.nonzero(abs(fxo).max(1)>10**(-60/20))[0][-1]/SR; print("effects silent (under -60 dBFS) after %.2f s"%k)
g=10**((M.TARGET-M.lufs(s))/20); s*=g; mixfx=mix-s*(np.vdot(mix,s)/np.vdot(s,s))
fx=fxo*10**((M.lufs(mixfx)-M.lufs(fxo))/20)
B=[(60,150),(150,400),(400,1000),(1000,2500),(2500,6000),(6000,12000)]; F=[sosfiltfilt(butter(2,b,"band",fs=SR,output="sos"),fx.mean(1)) for b in B]; S=[sosfiltfilt(butter(2,b,"band",fs=SR,output="sos"),s.mean(1)) for b in B]
print("cue: best band effect minus song there, 30 ms")
for r in csv.DictReader(open(CSV)):
    i=int(float(r["second"])*SR); z=slice(max(0,i-720),i+1440) if r['aligned_by']!='swell' else slice(i-30000,i+30000); q=[10*np.log10((f[z]**2).mean()/((h[z]**2).mean()+1e-12)+1e-9) for f,h in zip(F,S)]; j=int(np.argmax(q)); print(f'{r["second"]:>7} {r["file"][:28]:28} {q[j]:+5.1f} dB at {B[j][0]}-{B[j][1]}')

e=np.sqrt(np.convolve((fxo**2).sum(1),np.ones(96)/96)[:len(fxo)]); R=list(csv.DictReader(open(CSV))); T=[float(r["second"]) for r in R]; off=[]
for r in R:
    t=float(r["second"])
    if r["aligned_by"]!="on" or any(0<abs(t-u)<.12 for u in T) or t<.05: continue
    w=e[int((t-.05)*SR):int((t+.06)*SR)]; off.append((round((np.argmax(w>.3*w.max())/SR-.05)*1000,1),r["file"]))
print("attack in effects-only minus planned time, ms:",len(off),"cues,",sum(abs(o[0])<=3 for o in off),"within 3 ms, median",np.median([o[0] for o in off]),"worst",sorted(off,key=lambda o:-abs(o[0]))[:6])
h=sosfilt(butter(4,9000,"high",fs=SR,output="sos"),fxo.mean(1)); print("effects: largest single-sample step",round(float(np.abs(np.diff(fxo,axis=0)).max()),3),"highest level over 9 kHz %.1f dBFS"%(20*np.log10(abs(h).max())))
