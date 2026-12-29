import sys,librosa,numpy as np
f=sys.argv[1]; y,sr=librosa.load(f,sr=22050); d=len(y)/sr; w=sr*4
S=np.abs(librosa.stft(y,n_fft=2048)); fr=librosa.fft_frequencies(sr=sr); hop=512/sr; lo=S[fr<120].sum(0); hi=S[fr>4000].sum(0)
t,b=librosa.beat.beat_track(y=y,sr=sr); b=librosa.frames_to_time(b,sr=sr); g=np.polyfit(np.arange(len(b)),b,1)
print(f.split('/')[-1],'%.1fs'%d,'bpm %.2f'%(60/g[0]),'first %.3f'%b[0])
n=int(4/hop); 
for k,v in(('lvl',[20*np.log10(np.sqrt(np.mean(y[i:i+w]**2))+1e-6) for i in range(0,len(y)-w,w)]),('low',[lo[i:i+n].mean() for i in range(0,len(lo)-n,n)]),('high',[hi[i:i+n].mean() for i in range(0,len(hi)-n,n)])): print(k,' '.join('%d'%x for x in v))
