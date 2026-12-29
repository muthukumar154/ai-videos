import librosa,numpy as np
y,sr=librosa.load('audio/deep-urban.mp3',sr=22050)
from scipy.signal import butter,sosfiltfilt
k=sosfiltfilt(butter(4,130,'low',fs=sr,output='sos'),y); h=64; e=np.sqrt(np.convolve(k**2,np.ones(256)/256,'same'))[::h]; o=np.maximum(np.diff(e),0); T=np.arange(len(o))*h/sr
m=(T>20)&(T<66); best=max(((sum(np.interp(np.arange(20+p,66,60/b),T,o))),b,p) for b in np.arange(122,126,.01) for p in np.arange(0,.5,.01)); print('bpm %.2f phase %.3f'%best[1:])
B=60/round(best[1]); 
bp=max((np.interp(np.arange(20+p,66,B),T,o).sum(),p) for p in np.arange(0,B,.002))[1]; t0=(20+bp)%B; print('beat',B,'t0 %.3f'%t0)
for a,b in((14,70),(116,240)): 
  p=max((np.interp(np.arange(a+q,b,B),T,o).sum(),q) for q in np.arange(0,B,.002))[1]; print('phase check',a,b,'%.3f'%((a+p)%B))
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512));f=librosa.fft_frequencies(sr=sr);t=np.arange(S.shape[1])*512/sr
print('bar(4 beats) low mid high')
for i in range(0,int(285/(4*B))):
  s=(t>=t0+i*4*B)&(t<t0+(i+1)*4*B); print(i,'%.2f'%(t0+i*4*B),*['%d'%S[(f>=a)&(f<b)][:,s].sum(0).mean() for a,b in((0,120),(120,4000),(4000,11000))],end=' | '+('\n' if i%4==3 else ''))
