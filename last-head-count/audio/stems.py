"""Makes separate voice, effects and atmosphere tracks for DaVinci Resolve, from the same recipes as mix_knock.py and mix_trailer.py. Never touches knock.wav or trailer.wav."""
import re, subprocess, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', 'resolve', 'media'); R = 48000; db = lambda x: 10 ** (x / 20)
ATM = r"put\((?=rms\(wind|rms\(loop\(l|rms\(cr\[|rms\(S\(cr|drone|rms\(sfx\('r01|rms\(room\(sfx\('anml|rms\(lib\('hum)"
def run(name, knock=None):
    src = open(os.path.join(H, name)).read().split('\n'); out = []
    for l in src:
        if 'np.clip(M' in l: break
        if l.startswith('k = subprocess') and 'knock.wav' in l: continue
        if l.startswith('def put('): out.append(l); continue
        if l.startswith('def say(') or '-crowd' in l or "'08-crowd'" in l or l.startswith('wife') or l.lstrip().startswith("x = load(os.path.join(H, 'voice'"): l = l.replace('put(', 'putV(')
        else: l = re.sub(ATM, 'putA(', l)
        out.append(l)
    g = {'__file__': os.path.join(H, name)}; code = '\n'.join(out); i = code.index('def room(')
    code = code[:i] + "V = np.zeros((N, 2)); A = np.zeros((N, 2))\ndef putV(*a):\n    global M\n    k = M; M = V; put(*a); M = k\ndef putA(*a):\n    global M\n    k = M; M = A; put(*a); M = k\n" + code[i:]
    exec(compile(code, name, 'exec'), g); s = [g['V'], g['M'], g['A']]
    if knock: 
        for a, b in zip(s, knock): a[26 * R:26 * R + len(b)] += b * db(-2.5)
    return s
def limit(mix, top=.8):
    n = len(mix) // 48; p = np.abs(mix[:n * 48]).max(1).reshape(n, 48).max(1); need = np.minimum(1, top / np.maximum(p, 1e-9)); m = need.copy()
    for k in (1, 2): m[k:] = np.minimum(m[k:], need[:-k]); m[:-k] = np.minimum(m[:-k], need[k:])
    rel = np.exp(-1 / 80); q = 1.0; g = np.empty(n)
    for i, v in enumerate(m): q = min(v, 1 - (1 - q) * rel); g[i] = q
    return np.interp(np.arange(len(mix)), np.arange(n) * 48 + 24, g)[:, None]
def loud(x):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
def level(s):
    mix = sum(s); lift = -16 - loud(mix)
    lift += -16 - loud(mix * db(lift) * limit(mix * db(lift))); g = db(lift) * limit(mix * db(lift)); return [x * g for x in s]
def read(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
s = level(run('mix_trailer.py', level(run('mix_knock.py')))); old = read(os.path.join(H, 'trailer.wav')); mix = sum(s); n = min(len(old), len(mix))
print('loudness', loud(mix), 'old', loud(old), 'peak', round(np.abs(mix).max(), 3))
a = mix[:n].sum(1); b = old[:n].sum(1); print('match with film sound', round(max(np.corrcoef(a[500:n - 500], np.roll(b, -k)[500:n - 500])[0, 1] for k in range(0, 200, 8)), 4))
tail = read(os.path.join(H, '..', 'render', 'credits', 'tail.wav')); L = 103 * R; pad = lambda x: np.vstack([x, np.zeros((max(0, L - len(x)), 2))])[:L]
s = [pad(x) for x in s]; t = tail[:L - 88 * R]; s[2][88 * R:88 * R + len(t)] += t
for name, x in zip(('A1-voices', 'A2-effects', 'A3-atmosphere-music'), s):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', os.path.join(OUT, name + '.wav')], input=x.astype(np.float32).tobytes(), check=True); print(name, loud(x), len(x) / R)
