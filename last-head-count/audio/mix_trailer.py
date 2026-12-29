"""Mixes the whole 88 second trailer to audio/trailer.wav. The knock scene (26 to 41 s) comes ready from knock.wav."""
import subprocess, numpy as np, os
R = 48000; D = 88.0; N = int(R * D); H = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(H, '..', '..', '.claude', 'skills', 'sound-and-assets', 'library'); KNOCK = [(f - 1) / 24 for f in (68, 92, 116)]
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

import glob
def fx(n, af=''): return load(glob.glob(os.path.join(H, 'sfx', n + '*'))[0], af)
def say(n, t, to=-20, wet=.05, secs=.4, af='highpass=f=80', pan=0): put(room(rms(load(os.path.join(H, 'voice', n + '.mp3'), af), to), secs, max(wet, .001), 4000), t, pan, .005, .1)
peak = lambda x, d: x / np.abs(x).max() * db(d); S = lambda x, a, b: x[int(a * R):int(b * R)]
wind = loop(lib('wind', 'lowpass=f=900'), 30); low = lib('hum', 'lowpass=f=120'); drum = fx('cinematic-drum', 'lowpass=f=2500'); cr = fx('r01-42', 'highpass=f=1500'); kn = fx('r09-25'); bang = fx('r19-29', 'asetrate=48000*0.86,aresample=48000'); slam = fx('r09-01'); dr = fx('dsgndron', 'lowpass=f=420'); dr = S(dr, 2.6, 6.2); dr = np.concatenate([dr, dr[::-1]])
drone = lambda secs, a, b, lvl=-32: (lambda x: x * np.linspace(a, b, len(x)))(rms(loop(dr, secs), lvl))
def hum(t, secs, lvl): put(rms(loop(low, secs), lvl), t, 0, .8, .4)
# 1 the question
put(rms(cr[:int(6.8 * R)], -44), 0, .3, 1.5, .1); hum(0, 7, -40); say('01-father', 1.6)
for t in (3.95, 4.35): put(peak(room(S(fx('r11-24', 'lowpass=f=900'), .0, .16), .5, .5), -27), t, .1, .002, .1)
# 2-3 the town and the graves
put(rms(wind[:int(9.2 * R)], -31), 7, -.1, .3, .4); put(peak(drum, -14), 11, 0, .002, .3); say('03-father', 11.7)
dirt = fx('dirtmvmt')
for t, a in ((11.95, .6), (13.15, 2.3), (14.1, 5.8), (14.9, 9.0)): put(rms(S(dirt, a, a + 1.0), -28), t, R and rng.uniform(-.4, .4), .02, .5)
put(drone(5, .3, 1.2), 11, 0, 1, .2)
# 4 the school
put(rms(cr[:int(4.2 * R)], -40), 16, .3, .3, .2); hum(16, 4.1, -36); say('04-father', 16.45, -19)
# 5 the count
hum(20, 6, -38); put(rms(S(cr, 5, 11), -46), 20, -.3, .3, .3); say('05-father', 22.9)
# 6-7 the knock, already mixed
k = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(H, 'knock.wav'), '-f', 'f32le', '-ar', str(R), '-'], capture_output=True).stdout; k = np.frombuffer(k, np.float32).reshape(-1, 2) * db(-2.5); M[26 * R:26 * R + len(k)] += k
# 8 all of them
put(rms(wind[:int(5 * R)], -38), 41, 0, .05, .2); put(peak(drum, -9), 41, 0, .002, .4)
for n, t, sp, pan, lv in (('08-crowd', 41.3, 1, -.5, -25), ('08-crowd', 41.75, .84, .6, -26), ('08-crowd', 42.3, 1.12, .1, -27), ('08-crowd', 42.0, .92, -.8, -28), ('08-crowd', 42.9, 1.2, .8, -29), ('07-wife', 42.1, .95, .3, -27)):
    x = load(os.path.join(H, 'voice', n + '.mp3'), f'asetrate=48000*{sp},aresample=48000,highpass=f=150,lowpass=f=5000'); x = x if n[0:2] == '08' else S(x, 3.0 / .95, 4.4); put(room(rms(x, lv), 1.6, .4, 3500)[:int((46 - t) * R)], t, pan, .02, .15)
put(rms(S(fx('g28-10', 'highpass=f=150,lowpass=f=1500'), 3, 8), -36), 41, 0, 1, .2); put(drone(8, .5, 2.0), 41, 0, .4, .02)
# 9 the bolt
put(peak(room(fx('metallatch', 'asetrate=48000*0.7,aresample=48000'), .5, .3), -9), 47.45, .2, .001, .1); put(peak(room(S(bang, .35, .8), .7, .4), -13), 48.45, .1, .002, .2)
# 10 the stairs
put(peak(drum, -5), 49, 0, .001, .4); put(rms(S(fx('r11-24'), 0, 8), -23), 49, .0, .05, .2); put(rms(S(fx('r11-24', 'asetrate=48000*0.8,aresample=48000'), 3, 11), -27), 49, -.5, .05, .2); put(rms(S(fx('g28-10', 'highpass=f=250'), 10, 18), -31), 49, .2, .2, .2)
for i in range(11): put(peak(np.array(drum[:int(.6 * R)]), -15 + i * .7), 49.7 + i * .66, 0, .001, .3)
put(drone(8.4, .6, 2.6), 49, 0, .3, .02)
# 11 the terrace door
put(peak(room(S(slam, .98, 2.2), 1.1, .3), -3), 57.5, 0, .001, .3)
for i in range(10): put(peak(room(S(bang, .38, .62), .6, .3), -13 + rng.uniform(-3, 2)), 58.25 + i * .375 + rng.uniform(-.05, .05), rng.uniform(-.3, .3), .001, .1)
say('11-crowd', 57.95, -21, .3, .8, 'highpass=f=250,lowpass=f=3200'); x = load(os.path.join(H, 'voice', '11-crowd.mp3'), 'asetrate=48000*1.15,aresample=48000,highpass=f=300,lowpass=f=2800'); put(room(rms(x, -26), .9, .4), 58.35, -.4, .02, .1)
# 12 the terrace
put(rms(wind[:int(13.4 * R)], -39), 61.9, 0, .8, .8); say('12-meena', 63.6, -21, .04)
# 13 the tank room
hum(68, 7, -36)
for t in (70.04, 70.71, 71.37): put(peak(room(S(kn, .28, .42), .7, .45, 2500), -15), t, .15, .001, .08); put(peak(S(bang, .38, .7), -27), t, .15, .001, .2)
say('13-meena', 72.25, -24, .35, .5, 'highpass=f=280,lowpass=f=2600')
# 14 the key. Everything stops when it turns.
hb = fx('r15-45', 'lowpass=f=220'); put(peak(S(hb, 1.75, 5.35), -13), 75, 0, .1, .02); put(drone(3.6, .5, 2.4), 75, 0, .5, .005)
for t in (75.6, 76.2, 76.55, 77.1, 77.6): put(peak(fx('small-padlock', 'highpass=f=2500'), -30 + rng.uniform(-2, 2)), t, .2, .001, .02)
put(peak(fx('small-padlock'), -7), 78.6, .1, .001, .02); put(peak(fx('metallatch'), -11), 78.63, .1, .001, .05)
# 15-16 the last voice, and one low knock
say('15-father', 79.95, -19, .001); put(peak(drum, -6), 83.25, 0, .001, .4); put(peak(room(S(kn, .28, .5), 1.6, .5, 1200), -9), 85.9, 0, .001, .2); put(peak(fx('impact-deep', 'lowpass=f=150'), -9), 85.9, 0, .001, .3)
np.clip(M, -4, 4, out=M); raw = os.path.join(H, 'trailer.f32'); M.astype(np.float32).tofile(raw)
src = ['-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', raw]
import re
def loud(af): e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *src, '-af', af + 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
lift = -16 - loud(''); lim = 'alimiter=limit=0.8:attack=2:release=80:level=false'; lift += -16 - loud(f'volume={lift}dB,{lim},')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, '-af', f'volume={lift}dB,{lim}', '-c:a', 'pcm_s24le', os.path.join(H, 'trailer.wav')], check=True); os.remove(raw); print('lift', round(lift, 1), 'dB')
