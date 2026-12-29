"""Mixes the 15 second knock scene to audio/knock.wav. Times match the cuts in blender/knock.py at 24 fps."""
import subprocess, numpy as np, os
R = 48000; D = 15.0; N = int(R * D); H = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(H, '..', '..', '.claude', 'skills', 'sound-and-assets', 'library'); KNOCK = [(f - 1) / 24 for f in (68, 92, 116)]
def load(p, af=''):
    c = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(R), '-f', 'f32le', '-']; return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).astype(float)
sfx = lambda n, af='': load(os.path.join(H, 'sfx', n), af); lib = lambda n, af='': load(os.path.join(LIB, n + '.m4a'), af)
db = lambda x: 10 ** (x / 20); M = np.zeros((N, 2)); rng = np.random.default_rng(3)
def rms(x, to):
    """Sets the level by the loud part of the sound, not by its pauses."""
    b = x[:len(x) // 2400 * 2400].reshape(-1, 2400); e = np.sqrt((b ** 2).mean(1)); return x * db(to) / np.sqrt((e[e >= np.percentile(e, 60)] ** 2).mean())
def put(x, t, pan=0.0, fin=.005, fout=.02):
    x = x.copy(); a, b = int(fin * R), int(fout * R); a, b = min(a, len(x)), min(b, len(x)); x[:a] *= np.linspace(0, 1, a); x[len(x) - b:] *= np.linspace(1, 0, b); i = int(t * R); x = x[:max(0, N - i)]; th = (pan + 1) * np.pi / 4; M[i:i + len(x), 0] += x * np.cos(th) * 1.414; M[i:i + len(x), 1] += x * np.sin(th) * 1.414
def room(x, secs, wet, cut=5000):
    n = int(secs * R); ir = rng.normal(size=n) * np.exp(-6.9 * np.arange(n) / n); f = np.fft.rfft(ir); f *= 1 / (1 + (np.fft.rfftfreq(n, 1 / R) / cut) ** 2); ir = np.fft.irfft(f, n); ir /= np.sqrt((ir ** 2).sum()); L = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L); y[:len(x)] += x / wet; return y * wet
def loop(x, secs):
    k = int(secs * R); return np.tile(x, k // len(x) + 1)[:k]
first = KNOCK[0]
put(rms(loop(lib('wind', 'lowpass=f=900'), D), -41), 0, 0, .5, .05)
put(rms(sfx('r01-42-night-time-crickets.wav', 'highpass=f=1500')[R * 3:R * 3 + int(first * R)], -38), 0, .3, .4, .03)          # insects stop dead on the first knock
put(rms(room(sfx('anmldog-distant-dogs-barking-growling-whimpering-cs-usc.wav', 'highpass=f=250,lowpass=f=1800')[R * 8:R * 8 + int(2.3 * R)], 1.2, .8), -40)[:int(first * R)], 0, -.6, .3, .03)
ck = lib('click', 'highpass=f=1200'); ck = ck / np.abs(ck).max() * db(-26)
for t in (0, 1.0): put(ck[:int(.12 * R)], t, 0, .001, .05)
bang = sfx('r19-29-banging-open-and-close-large-metal-door.wav', 'asetrate=48000*0.86,aresample=48000'); w = np.abs(bang); on = int(np.argmax(w[:R] > .35 * w[:R].max())); hit = bang[max(0, on - 200):on + int(.75 * R)]
rattle = sfx('doorprisn-shaking-prison-cell-door-or-other-metal-cs-usc.wav', 'highpass=f=300')[int(1.15 * R):int(1.8 * R)]; deep = sfx('impact-deep-hard.wav', 'lowpass=f=180')
for i, t in enumerate(KNOCK):
    k = [0, .8, 1.6][i]; put(room(hit / np.abs(hit).max() * db(-9 + k), .9, .35), t, .02, .001, .3); put(rms(rattle, -29 + k), t + .05, -.05, .01, .45); put(deep / np.abs(deep).max() * db(-10 + k), t, 0, .001, .2)
drone = sfx('dsgndron-tense-metallic-tone-cinematic-eerie-wail-jf-haunted.wav', 'lowpass=f=420')[int(2.6 * R):int(6.2 * R)]; drone = np.concatenate([drone, drone[::-1]]); drone = rms(loop(drone, 9.2), -32); drone *= np.interp(np.linspace(0, 9.2, len(drone)), [0, 5, 9.2], [.35, .8, 3.2]); put(drone, 5.8, 0, 1.5, .02)
put(rms(lib('hum', 'lowpass=f=120'), -38)[:int(9 * R)], 6, 0, 2, .02)
put(rms(sfx('r18-13-heavy-clothing-movement-in-room.wav', 'highpass=f=200')[R * 17:R * 18], -40), 5.9, -.2, .1, .3)
wife = load(os.path.join(H, 'voice', '07-wife.mp3'), 'highpass=f=110,lowpass=f=7500,acompressor=threshold=0.03:ratio=2.5:attack=8:release=120'); put(room(rms(wife, -20), .7, .16, 3500), 6.5, .08, .01, .2)
g = db(-16.5 - 0); np.clip(M, -4, 4, out=M); raw = os.path.join(H, 'knock.f32'); M.astype(np.float32).tofile(raw)
src = ['-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', raw]
import re
def loud(af): e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *src, '-af', af + 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
lift = -16 - loud(''); lim = 'alimiter=limit=0.8:attack=2:release=80:level=false'; lift += -16 - loud(f'volume={lift}dB,{lim},')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, '-af', f'volume={lift}dB,{lim}', '-c:a', 'pcm_s24le', os.path.join(H, 'knock.wav')], check=True); os.remove(raw); print('lift', round(lift, 1), 'dB')
