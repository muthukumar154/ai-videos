"""End credits for the DaVinci Resolve version: three cards, a quiet wind, then render/credits-resolve/credits.mp4. Run with .venv/bin/python"""
import os, re, subprocess, tempfile, wave
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); O = 'render/credits-resolve'; C = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CSS = "html,body{margin:0;background:#000;color:#d9d2c4;font-family:'Avenir Next Condensed','Helvetica Neue',sans-serif}section{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}.k{font-weight:400;font-size:34px;letter-spacing:.34em;text-indent:.34em;color:#968f82}.n{font-weight:400;font-size:104px;letter-spacing:.2em;text-indent:.2em;margin-top:26px}.row{display:flex;justify-content:center;gap:0;margin-top:64px}.t{width:216px}.t svg{width:96px;height:96px;fill:#e6dfd0;display:block;margin:0 auto 26px}.t b{display:block;font-weight:500;font-size:32px;letter-spacing:.04em}.t i{display:block;font-style:normal;font-size:25px;color:#a59d8f;margin-top:7px;letter-spacing:.02em}p{margin:0;font-size:29px;line-height:1.5;color:#c9c2b4;letter-spacing:.02em}p b{color:#e6dfd0;font-weight:500}.h{margin:0 0 14px}.g{margin-top:34px}"
T = [('blender', 'Blender', '3D film'), ('sketchfab', 'Sketchfab', '3D models'), ('elevenlabs', 'ElevenLabs', 'Voices'), ('claude', 'Claude Code', 'AI assistant'), ('python', 'Python', 'Scripts'), ('opencv', 'OpenCV', 'Picture checks'), ('ffmpeg', 'FFmpeg', 'Video and sound'), ('davinciresolve', 'DaVinci Resolve', 'Edit and colour')]
svg = lambda n: re.search(r'<path.*?/>', open(f'assets/logos/{n}.svg').read(), re.S).group(0)
P = {'1': '<div class="k">STORY &amp; DIRECTION</div><div class="n">MUTHU KUMAR</div>',
     '2': '<div class="k">MADE WITH</div><div class="row">' + ''.join(f'<div class="t"><svg viewBox="0 0 24 24">{svg(a)}</svg><b>{b}</b><i>{c}</i></div>' for a, b, c in T) + '</div>',
     '3': '<div class="k h">3D MODELS AND SOUND</div><p class="g"><b>Characters</b>&ensp;Nodeaxis Interactive &middot; Microsoft Rocketbox</p><p><b>Places and props</b>&ensp;krishna100 &middot; bhagathartworks &middot; nayan pachori &middot; rSquare<br>VladNeko &middot; Chris Torres &middot; evolveduk &middot; Poly Haven</p><p><b>Sound effects</b>&ensp;USC Optical Sound Effects Library &middot; Sonniss &middot; Free SFX Library</p><p class="g">Sketchfab models used under CC Attribution 4.0 or the Free Standard licence, some recoloured and resized</p>' + '<p>SOUNDLINE</p>'}
P['3'] = P['3'].replace('<p>SOUNDLINE</p>', '<p>Voices made with elevenlabs.io</p>')
with tempfile.TemporaryDirectory() as t:
    for k, b in P.items():
        open(f'{t}/{k}.html', 'w').write(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><section>{b}</section>')
        subprocess.run([C, '--headless', '--disable-gpu', f'--user-data-dir={t}/c', '--hide-scrollbars', '--window-size=1920,1080', f'--screenshot={O}/{k}.png', f'file://{t}/{k}.html'], capture_output=True, timeout=60)
D = [4, 5.5, 5.5]; L = sum(D); R = 48000; N = int(L * R); g = np.random.default_rng(3); f = np.fft.rfftfreq(N, 1 / R)
def wind(): s = np.fft.rfft(g.normal(size=N)) / np.maximum(f, 40) ** .9 / (1 + (f / 700) ** 4) ** .5; x = np.fft.irfft(s, N); return x / x.std()
x = np.arange(N) / R; sw = .7 + .3 * np.sin(2 * np.pi * x / 6.5); a = np.stack([wind() * sw, wind() * sw], 1) + (np.sin(2 * np.pi * 55 * x) * .5)[:, None]; a *= .02 / a.std(); a *= (np.minimum(1, x / 1.2) * np.minimum(1, (L - x) / 2))[:, None]
w = wave.open(f'{O}/tail.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
c = ['ffmpeg', '-v', 'error', '-y']; v = ''
for i, d in enumerate(D): c += ['-loop', '1', '-framerate', '24', '-t', str(d), '-i', f'{O}/{i + 1}.png']; v += f'[{i}]setsar=1,format=yuv420p,fade=in:st=0.15:d=0.6,fade=out:st={d - .6}:d=0.5[v{i}];'
subprocess.run(c + ['-filter_complex', v + '[v0][v1][v2]concat=n=3:v=1:a=0[z]', '-map', '[z]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', f'{O}/credits.mp4'], check=True); print('credits', L, 's')
