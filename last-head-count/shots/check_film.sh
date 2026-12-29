#!/bin/zsh
# check_film.sh film.mp4 sheet.png : size, sound level, black gaps, cuts and a picture every 3 seconds
cd "${0:A:h}/.."; V=$1; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames -of csv=p=0 $V || exit 1
(ffmpeg -hide_banner -nostats -i $V -vn -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):')&
(ffmpeg -hide_banner -nostats -i $V -an -vf "scale=480:-1,blackdetect=d=0.08:pix_th=0.06" -f null - 2>&1 | grep -oE 'black_start.*')&
.venv/bin/python - $V $2 <<'P' &
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]); p=None; D=[]; I=[]; k=0
while True:
    ok,i=c.read()
    if not ok: break
    s=cv2.resize(i,(320,180),interpolation=cv2.INTER_AREA).astype(np.float32)
    if p is not None: D.append(np.abs(s-p).mean())
    p=s
    if k%72==36: j=cv2.resize(i,(400,225)); cv2.putText(j,f'{k/24:.1f}s',(6,22),0,.6,(0,255,255),2); I.append(j)
    k+=1
print('frames',k,'cuts at s',[round((q+1)/24,2) for q,v in enumerate(D) if v>9]); I+=[I[0]*0]*(-len(I)%5); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[q:q+5]) for q in range(0,len(I),5)]))
P
wait
