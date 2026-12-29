"""Joins the trailer. join_trailer.py preview | final"""
import subprocess, json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v3')); import grade
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); MODE = sys.argv[1]; W, H, r = (1280, 720, 12) if MODE == 'preview' else (1920, 1080, 24)
order = ['s01', 's02', 's03', 's04', 's05', 'knock', 's08', 's09', 's10', 's11', 's12', 's13', 's14']; n = dict(s01=168, s02=96, s03=120, s04=96, s05=144, knock=360, s08=120, s09=72, s10=192, s11=120, s12=144, s13=168, s14=120); c = ['ffmpeg', '-v', 'error', '-y']; f = []
for i, s in enumerate(order):
    d = 'render/knock-v3' if s == 'knock' else f'render/{MODE}-v3/{s}'; rate = 24 if s == 'knock' else r; have = len([x for x in os.listdir(d) if x.endswith('.png')]); assert have == n[s] * rate // 24, f'{s}: {have} frames'
    c += ['-framerate', str(rate), '-pattern_type', 'glob', '-i', f'{d}/*.png']; sh, g = grade.LOOK[s]; fade = ',fade=in:10:34' if s == 's01' else ',fade=in:0:8' if s == 's12' else ',fade=out:st=4.55:d=0.1' if s == 's14' else ''
    f.append(f"[{i}]scale={W}:{H},fps=24,trim=end_frame={n[s]},setpts=PTS-STARTPTS,setsar=1{fade}[r{i}];" + grade.filters(f'r{i}', f'v{i}', sh, gain=g))
k = len(order); c += ['-f', 'lavfi', '-t', '3', '-i', f'color=black:s={W}x{H}:r=24', '-loop', '1', '-framerate', '24', '-t', '5', '-i', 'render/cards-v3/title.png']; f += [f'[{k}]setsar=1,format=yuv420p[v{k}]', f"[{k + 1}]scale={W}:{H},setsar=1,fade=in:st=0.3:d=1.2,fade=out:st=4.3:d=0.6,format=yuv420p[v{k + 1}]", ''.join(f'[v{i}]' for i in range(k + 2)) + f'concat=n={k + 2}:v=1:a=0[z0]']
subs = json.load(open('shots/subs.json'))
for j, (a, b, _) in enumerate(subs): c += ['-loop', '1', '-framerate', '24', '-t', '88', '-i', f'render/cards-v3/{j + 1:02}.png']; f.append(f"[{k + 2 + j}]scale={W}:{H},format=rgba,fade=in:st={a}:d=0.12:alpha=1,fade=out:st={b - .12}:d=0.12:alpha=1[t{j}];[z{j}][t{j}]overlay=enable='between(t,{a},{b})'[z{j + 1}]")
c += ['-i', 'audio/trailer.wav', '-filter_complex', ';'.join(f), '-map', f'[z{len(subs)}]', '-map', f'{k + 2 + len(subs)}:a', '-c:v', 'libx264', '-crf', '20' if MODE == 'preview' else '17', '-preset', 'veryfast' if MODE == 'preview' else 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', '88', '-movflags', '+faststart', 'shots/rough-cut.mp4' if MODE == 'preview' else 'render/THE-LAST-HEAD-COUNT-v3.part.mp4']; subprocess.run(c, check=True); print('joined')
