#!/usr/bin/env python3
"""Sound for the film "Behind the button": mix.wav, effects-only.wav, cues.csv (and song-cut.wav with --song).

  ../../showreel-2026/work/.venv/bin/python make_sound.py        (needs librosa, scipy, soundfile, numpy, ffmpeg)

37 bars at 93 BPM. Song bar i starts at i * 240/93 s, measured on the drum attacks.
A cue is (scene bar, beat, sound, level dB, options). Level = loudest 50 ms of the effect against the song around it,
both K-weighted. The attack ("on") or the loudest point ("peak") falls on the beat, not the file start.
A sound is a file, a list of layers (file, speed, gain) or a function that returns samples and the index for the beat."""
import argparse, csv, pathlib, subprocess, sys
sys.dont_write_bytecode = True
import numpy as np, librosa, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt, lfilter, resample_poly, fftconvolve
A = pathlib.Path(__file__).resolve().parent
SR = 48000; BAR = 240 / 93; BEAT = BAR / 4; N = round(37 * BAR * SR)
# film bar from, to, song bar, fade under the join in s
CUTS = [(0, 3, 5, 0), (3, 11, 8, 0), (11, 26, 11, .012), (26, 35, 22, .012), (35, 37, 36, .25)]
TARGET, MIX_PEAK, FX_LUFS, FX_PEAK, CAP = -14.0, -1.4, -20.0, -2.0, -10.0
F = lambda k: 440 * 2 ** ((k - 9) / 12)      # semitones above C4
B3, Ds4, Fs4, As4, Cs5 = F(-1), F(3), F(6), F(10), F(13)
SCALE = [F(k) for k in (30, 32, 34, 37, 39, 42, 44, 46)]    # F# G# A# C# D# F# G# A#, the notes of the song


def filt(x, f, kind): return sosfiltfilt(butter(2, f, kind, fs=SR, output="sos"), x, axis=0)
def kw(x): return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0), axis=0)
def db(p): return 10 * np.log10(np.maximum(p, 1e-12))
def power(x): return (kw(x) ** 2).sum(1)
def ramp(n): return np.sin(np.linspace(0, np.pi / 2, max(n, 1))) ** 2
def loudest(x, w=.05): n = int(w * SR); c = np.cumsum(np.concatenate([[0], power(x), np.zeros(n)])); return db((c[n:] - c[:-n]).max() / n)
def true_peak(x): return 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-12)
def lufs(x):
    p = power(x); n = int(.4 * SR); c = np.concatenate([[0], np.cumsum(p)]); i = np.arange(0, len(p) - n + 1, n // 4); b = (c[i + n] - c[i]) / n
    b = b[-.691 + db(b) > -70]; return -.691 + db(b[-.691 + db(b) > -.691 + db(b.mean()) - 10].mean())
def hold(x, top):   # turns the sound down for about 60 ms wherever its true peak would pass top
    w = int(.03 * SR); pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); g = np.minimum(1, 10 ** (top / 20) / np.maximum(maximum_filter1d(pk, 2 * w + 1), 1e-9))
    return x * uniform_filter1d(g, w)[:, None], -20 * np.log10(g.min()), (g < 1).mean() * len(x) / SR
def load(name):
    if name.endswith(".m4a"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(A / name), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    y, sr = librosa.load(A / name, sr=None, mono=False); y = np.atleast_2d(y); y = y[:2] if len(y) > 1 else np.vstack([y, y]); return (librosa.resample(y, orig_sr=sr, target_sr=SR) if sr != SR else y).T
def speed(x, v): t = np.arange(0, len(x) - 1, v); return np.column_stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)])


def song():
    src = load("just-breath.mp3"); out = np.zeros((N + SR, 2)); g = int(.002 * SR)
    for a, b, s, fade in CUTS:
        r0, r1 = round(a * BAR * SR), min(N, round(b * BAR * SR)); s0 = round(s * BAR * SR); k = int(fade * SR)
        if .1 > fade > 0:       # loop on loop: a short crossfade that is over 2 ms before the downbeat
            w = np.linspace(0, np.pi / 2, k)[:, None]; old = out[r0 - k - g:r0].copy(); part = src[s0 - k - g:s0 + r1 - r0].copy(); part[:k] *= np.sin(w); old[:k] *= np.cos(w); old[k:] = 0; out[r0 - k - g:r0] = old; out[r0 - k - g:r1] += part
        else:                   # the old pad rings on under the new chord for the length of the fade
            part = src[s0:s0 + r1 - r0].copy()
            if a and fade: q = last[r0 - lastr:][:k] * np.cos(np.linspace(0, np.pi / 2, k))[:, None]; part[:k] += q; part[:48] *= 1
            out[r0:r1] = part
        last, lastr = src[s0:s0 + r1 - r0 + SR], r0
    out = out[:N]; n = int(.03 * SR); out[:n] *= ramp(n)[:, None]; n = round(1.2 * BAR * SR); out[-n:] *= ramp(n)[::-1, None]; return out


def sound(name, o, start):
    x = load(name)
    if v := o.get("skip"): x = x[int(v * SR):]
    if v := o.get("speed"): x = speed(x, v)
    if "air" in o:
        L = int((o["air"][1] - o["air"][0]) * BEAT * SR)
        while len(x) < L: x = np.concatenate([x, x[::-1]])
        x = x[:L] * (np.sin(np.linspace(0, np.pi, L)) ** 1.3)[:, None]
    if v := o.get("dur"): x = x[:int(v * SR)]
    k = int(o.get("fin", .001) * SR); x = x.copy(); x[:k] *= ramp(k)[:, None]; k = min(int(o.get("fout", .02) * SR), len(x) // 2); x[-k:] *= ramp(k)[::-1, None]
    x = np.concatenate([np.zeros((960, 2)), x, np.zeros((2400, 2))]); x = filt(filt(x, o.get("hp", 30), "high"), o.get("lp", 8000), "low")
    m = np.abs(x).max(1); e = np.convolve((x ** 2).sum(1), np.ones(480) / 480, "same"); hit = {"on": int(np.argmax(m > .25 * m.max())), "peak": int(e.argmax()), "mid": len(x) // 2}["mid" if "air" in o else o.get("at", "on")]
    if "until" in o: x = x[:hit + int((o["until"] - start) * BEAT * SR)]; k = min(int(o.get("fout", .02) * SR), len(x) // 2); x[-k:] *= ramp(k)[::-1, None]
    p = o.get("pan", 0); return x * np.array([min(1, 1 - p), min(1, 1 + p)]), hit
def lay(parts):   # pieces (index of the start against the beat, samples)
    a = min(i for i, _ in parts); x = np.zeros((max(i + len(p) for i, p in parts) - a, 2))
    for i, p in parts: x[i - a:i - a + len(p)] += p
    return x, -a
def layers(w, o, beat):
    q = []
    for f, v, g in w: p, h = sound(f, {**o, "speed": v}, beat); q.append((-h, p * 10 ** (g / 20) / np.abs(p).max()))
    return lay(q)
def many(hits, beat, o=None):   # (beat, file, speed, gain dB of its loudest 50 ms, pan)
    q = []
    for b, f, v, g, p in hits: x, h = sound(f, {**(o or {}), "speed": v, "pan": p}, b); q.append((round((b - beat) * BEAT * SR) - h, x * 10 ** ((g - loudest(x)) / 20)))
    return lay(q)
def hall(x, sec, wet, rng):   # a large soft room made of fading noise
    n = int(sec * SR); h = rng.standard_normal((n, 2)) * np.exp(-6 * np.arange(n) / n)[:, None]; h = filt(filt(h, 3500, "low"), 120, "high"); h /= np.sqrt((h ** 2).sum(0)); y = np.column_stack([fftconvolve(x[:, c], h[:, c]) for c in (0, 1)]) * wet; y[:len(x)] += x; return y


# made sounds ---------------------------------------------------------------
def press(v, rng=None):
    """The signature click: the finger lands, the switch snaps, a deep body answers, and it comes back up softly."""
    down, h = layers([("metal-button-press2.wav", .72 * v, 0), ("button-push-1.wav", .8 * v, -4), ("impact-deep-soft.wav", 1.1 * v, -1), ("click-latch-medium.wav", .55 * v, -9)], dict(lp=6500), 0)
    up, u = layers([("button-push-1.wav", 1.25 * v, 0), ("click-latch-medium.wav", .8 * v, -8)], dict(lp=5000), 0); return lay([(-h, down / np.abs(down).max()), (int(.17 * SR) - u, up / np.abs(up).max() * .18)])
def button(rng): return press(1)
def run_key(rng): return press(.84)
def motor(a, b, beat, v):   # quiet electric motor: runs up, holds, runs down
    def make(rng):
        L = int((b - a) * BEAT * SR); t = np.linspace(0, 1, L); x = load("loop-machine-01.ogg"); x = np.concatenate([x, x[::-1], x]); rate = v * (.7 + .3 * np.minimum(1, np.minimum(t / .25, (1 - t) / .2))); pos = np.cumsum(rate); x = np.column_stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in (0, 1)])
        air = load("wind.m4a")[:L]; x = filt(filt(x, 1500, "low"), 90, "high"); x = x / np.abs(x).max() + .6 * filt(air, 1800, "low") / np.abs(air).max(); e = ramp(int(.2 * L)); w = np.ones(L); w[:len(e)] = e; w[-len(e):] = e[::-1]; return x * w[:, None], int((beat - a) * BEAT * SR)
    make.__name__ = "motor"; return make
def open_hall(rng):
    x, h = layers([("cinematic-slam-massive.wav", 1, 0), ("impact-deep-soft.wav", 1.0, -2), ("impactplank-medium-001.ogg", .5, -8)], dict(lp=4000), 12); return hall(x, 3.2, .45, rng), h
def plugs(rng):   # 40 plugs in a circle: left and right, near and far
    names = [("click-latch-medium.wav", 2222), ("mechanical-switch-light.wav", 1719), ("click-snap-medium.wav", 2187), ("mechanical-latch-light.wav", 1745)]
    return many([(1 + 9.2 * i / 39, *(lambda n, p: (n, SCALE[min(7, i * 6 // 40)] / p))(*names[i % 4]), 2.5 * np.cos(2 * np.pi * i / 20) + rng.uniform(-1, 1), .75 * np.sin(2 * np.pi * i / 20)) for i in range(40)], 5.6, dict(lp=7000))
def nodes(rng):   # 274 switches in one texture, densest in the middle
    t = -.7 + 9.4 * np.sort(rng.beta(2.4, 2.4, 274)); tick = load("data-tick.wav"); snap = load("mechanical-switch-light.wav"); q = []
    for b in t: f, p = ((tick, 2015), (snap, 1719))[int(rng.random() < .25)]; x = speed(f, rng.choice(SCALE[:6]) / p); a = rng.uniform(-.85, .85); q.append((round((b - 4) * BEAT * SR), x / np.abs(x).max() * rng.uniform(.25, 1) * np.array([min(1, 1 - a), min(1, 1 + a)])))
    x, i = lay(q); return hall(x, .6, .25, rng), i
def tones(freqs, sec, up, seed, bright=.25):   # soft round tones with a slow start
    rng = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; x = np.zeros((n, 2))
    for j, f in enumerate(freqs):
        for d in (-.8, .9): ph = rng.uniform(0, 6.28, 2)[None, :]; w = 2 * np.pi * (f + d) * t[:, None] + ph; x += (np.sin(w) + bright * np.sin(2 * w) + bright * .3 * np.sin(3 * w)) / (1 + .25 * j)
    e = np.minimum(1, t / up) ** 1.5 * np.exp(-np.maximum(0, t - up) / (.35 * (sec - up))); k = int(.2 * SR); e[-k:] *= ramp(k)[::-1]; return x * e[:, None] / len(freqs)
def chord(rng): x = tones([B3 / 2, Fs4 / 2, B3, Ds4, Fs4, As4], 2.6, .55, 5); return hall(x, 1.6, .35, rng), int(.45 * SR)
def sheets(rng): return many([(.1 + 2.5 * i / 8, ["foley-paper-slide.wav", "paper-01.ogg"][i % 2], .85 + .05 * ((i * 4) % 9), rng.uniform(-3, 0), -.6 + 1.2 * i / 8) for i in range(9)], 1.35, dict(at="peak", lp=6000))
def scan(rng):   # a soft electric sweep that rises with the line
    n = int(3.2 * BEAT * SR); u = np.linspace(0, 1, n); f = Fs4 * 2 ** (1.0 * u); ph = 2 * np.pi * np.cumsum(f) / SR; x = (np.sin(ph) + .4 * np.sin(2 * ph + .5) + .25 * np.sin(3.01 * ph)) * (.75 + .25 * np.sin(2 * np.pi * 11 * u * 3.2 * BEAT)) * np.sin(np.pi * u) ** .8
    a = np.sin(np.pi * (.1 + .8 * u)); s, h = sound("digital-scan-subtle.wav", dict(at="peak", speed=.55, lp=4500), 5); y = np.column_stack([x * np.cos(np.pi / 2 * u) ** .5, x * np.sin(np.pi / 2 * u) ** .5]); return lay([(-n // 2, y * .5), (-h, s / np.abs(s).max() * .7)])
def apart(rng):   # five layers of glass and metal slide away from each other
    return many([(8.75 + .5 * i, ["foley-glass-slide.wav", "metal-skimmer-whoosh.wav"][i % 2], [.62, .55, .7, .6, .8][i], [0, -4, -1, -4, -1][i], [-.4, .3, -.2, .4, 0][i]) for i in range(5)], 10, dict(at="peak", lp=5500, hp=200))
def four_locks(rng): return many([(11.4 + .09 * i, "click-snap-medium.wav", (Fs4 * 4, As4 * 4, Cs5 * 4, Fs4 * 8)[i] / 2187, 0, (-.45, .45, -.2, .2)[i]) for i in range(4)] + [(11.4, "impactplank-medium-000.ogg", .8, -3, 0)], 11.4, dict(lp=6500))
def light(k):   # one pass of light: a round tone with a little glass, up on the way there and down on the way back
    def make(rng): f = [B3, Ds4, Fs4, As4, As4, Fs4, Ds4, B3][k]; x = tones([f, 2 * f], .9, .09, k, .12); g, h = sound("glass-001.wav", dict(speed=4 * f / 1917.5, lp=6000), 0); p = [-.5, -.2, .2, .5, .5, .2, -.2, -.5][k]; y, i = lay([(-int(.07 * SR), x / np.abs(x).max()), (-h, g / np.abs(g).max() * .22)]); return hall(y * np.array([min(1, 1 - p), min(1, 1 + p)]), 1.0, .3, rng), i
    make.__name__ = "light"; return make
KEYS = ["mechanical-keyboard-click.wav", "keyboard-key-1.wav", "keyboard-letter-firm.wav", "mechanical-keyboard-keystroke.wav", "keyboard-key-2.wav", "keyboard-letter-medium.wav"]
def keys(rng):
    q = []; last = None
    for i in range(32): n = "spacebar-keystroke.wav" if i in (6, 13, 21, 27) else rng.choice([k for k in KEYS if k != last]); last = n; q.append((.15 + 5.15 * i / 31, n, rng.uniform(.9, 1.1), rng.uniform(-4, 0), rng.uniform(-.35, .35)))
    return many(q, 2.7, dict(lp=6500))
USES = {"button": ["metal-button-press2.wav", "button-push-1.wav", "impact-deep-soft.wav", "click-latch-medium.wav"], "motor": ["loop-machine-01.ogg", "wind.m4a"], "open_hall": ["cinematic-slam-massive.wav", "impact-deep-soft.wav", "impactplank-medium-001.ogg"], "plugs": ["click-latch-medium.wav", "mechanical-switch-light.wav", "click-snap-medium.wav", "mechanical-latch-light.wav"],
        "nodes": ["data-tick.wav", "mechanical-switch-light.wav"], "chord": [], "sheets": ["foley-paper-slide.wav", "paper-01.ogg"], "scan": ["digital-scan-subtle.wav"], "apart": ["foley-glass-slide.wav", "metal-skimmer-whoosh.wav"], "four_locks": ["click-snap-medium.wav", "impactplank-medium-000.ogg"], "light": ["glass-001.wav"], "keys": KEYS + ["spacebar-keystroke.wav"]}; USES["run_key"] = USES["button"]

LOCK = [("mechanical-latch-light.wav", .7, -5), ("impactplank-medium-000.ogg", .7, 0), ("bookclose.ogg", .8, -2)]
WINDOW = [("book-place.wav", .75, 0), ("impactplank-medium-000.ogg", .75, -3)]
CUES = [
 # 0 the button
 (0, 6.0, button, 5, dict(top=-9)), (0, 7.75, motor(6.9, 8.6, 7.75, .6), -6, {}),
 (0, 11.95, "reverse-whoosh-long-strong.wav", 3, dict(at="peak", speed=.4, since=7.2, until=12.05, lp=3500)),
 (0, 12, open_hall, 0, dict(top=-7)), (0, 15, "wind.m4a", -11, dict(air=(12, 18), lp=1500, hp=120)),
 (0, 19.2, "whoosh-medium-soft.wav", -8, dict(at="peak", speed=.65, lp=3500)), (0, 20, "card-soft", -7, {}),
 (0, 20.2, [("impactwood-heavy-000.ogg", .8, 0), ("boom-hit-soft.wav", 1.06, -2)], -5, {}), (0, 20.6, [("impactwood-heavy-000.ogg", .7, 0), ("boom-hit-soft.wav", .94, 0)], -4, {}),
 # 7 connectors
 (7, 5.6, plugs, -1, dict(top=-7.5)), (7, 10.6, LOCK, -2, dict(top=-8)), (7, 15.9, "reverse-whoosh-long-soft.wav", -7, dict(at="peak", speed=.9, since=14.5, until=16.1, lp=3500)),
 # 11 automations
 (11, 4, nodes, -8, dict(top=-13)), (11, 8.7, "air-whoosh.wav", -9, dict(at="peak", speed=.3, since=6.6, until=10.5, fout=.3, lp=2500)), (11, 11.4, chord, -4, dict(top=-9)),
 (11, 19.9, "reverse-whoosh-medium-soft.wav", -7, dict(at="peak", since=18.8, until=20.1, lp=3500)),
 # 16 answers from files, calm
 (16, .3, "low-bubble-pop.wav", -3, {}), (16, 1.35, sheets, -7, dict(top=-13)), (16, 5, scan, -9, {}), (16, 6.6, "glockenspiel-chime.wav", -3, dict(speed=1.0, lp=7000, dur=1.2, fout=.5)),
 (16, 8.8, "short-pop.wav", -6, dict(speed=.99)), (16, 9.7, "breath-whoosh.wav", -6, dict(at="peak", since=8.9, until=10.6, fout=.25, lp=2500)),
 # 20 hotel agent
 (20, 1.0, "pop-medium-bubble.wav", -6, dict(pan=-.25)), (20, 3.2, "short-pop.wav", -6, dict(speed=.79, pan=.25)), (20, 5.0, "pop-medium-bubble.wav", -6, dict(speed=1.12, pan=-.25)), (20, 6.4, "short-pop.wav", -6, dict(speed=.99, pan=.25)),
 (20, 10, apart, -7, {}), (20, 11.4, four_locks, -5, {}), *[(20, 12.5 + k, light(k), -6 + (k > 5) * 1.5, {}) for k in range(8)],
 (20, 21.9, "foley-glass-slide.wav", -8, dict(at="peak", speed=.6, lp=5000)), (20, 22.8, LOCK, -4, {}),
 # 26 windows
 *[(26, b, [(f, v * s, g) for f, s, g in WINDOW], -2, dict(pan=p, top=-7.5)) for b, v, p in ((.65, 1, -.3), (2.15, .93, .3), (3.65, .87, 0))],
 # 29 keys
 (29, 2.7, keys, -2, dict(top=-7.5)), (29, 8.0, run_key, 0, dict(top=-7.5)),
 # 32 back to the button
 (32, 3.35, "reverse-whoosh-long-strong.wav", 1, dict(at="peak", speed=.5, since=0, until=3.5, lp=3500)), (32, 4.15, motor(3.6, 4.7, 4.15, .68), -5, {}), (32, 4.7, LOCK, 1, {}),
 (32, 15.0, button, 5, dict(top=-9)), (32, 18.9, "swipe-medium-soft.wav", 3, dict(at="peak", speed=.5, lp=3000)),
]
CUES = [(b, t, [("book-place.wav", 1.1, 0), ("card-place-2.wav", .9, -6)] if w == "card-soft" else w, l, o) for b, t, w, l, o in CUES]


def make(w, o, beat, rng):
    x, h = w(rng) if callable(w) else layers(w, o, beat) if isinstance(w, list) else sound(w, o, beat)
    if "since" in o:
        k = h - int((beat - o["since"]) * BEAT * SR)
        if k > 0: x = x[k:].copy(); h -= k
        k = max(1, int(.6 * h)); x[:k] *= ramp(k)[:, None]
    return x, h


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--out", default=str(A)); ap.add_argument("--song", action="store_true"); a = ap.parse_args(); out = pathlib.Path(a.out)
    s = song(); s *= 10 ** ((TARGET - lufs(s)) / 20); ps = np.concatenate([[0], np.cumsum(power(s))]); fx = np.zeros((N, 2)); rows = []
    if a.song: sf.write(out / "song-cut.wav", s, SR, subtype="PCM_24")
    for n, (bar, beat, w, level, o) in enumerate(CUES):
        rng = np.random.default_rng([2026, n]); at = round((bar * BAR + beat * BEAT) * SR); x, h = make(w, o, beat, rng); i, j = (at, at + round(BAR * SR)) if w is open_hall else (max(0, at - SR // 2), min(N, at + SR // 2))
        x = x * 10 ** ((db((ps[j] - ps[i]) / (j - i)) + level - loudest(x)) / 20); x *= min(1, 10 ** ((o.get("top", CAP) - 20 * np.log10(np.abs(x).max())) / 20)); i = at - h
        if i < 0: x = x[-i:].copy(); i = 0; x[:144] *= ramp(144)[:, None]
        x = x[:N - i]; fx[i:i + len(x)] += x; name = w.__name__ + (": " + " + ".join(USES[w.__name__]) if USES[w.__name__] else ": made in code") if callable(w) else w if isinstance(w, str) else " + ".join(q[0] for q in w)
        rows.append([bar, round(beat, 3), f"{at / SR:.3f}", name, level, "on" if w in (button, run_key, open_hall, four_locks) else "swell" if callable(w) or "air" in o else o.get("at", "on"), f"{20 * np.log10(np.abs(x).max()):.1f}"])
    k = int(.25 * SR); fx[-k:] *= ramp(k)[::-1, None]; mix = s + fx; g = 10 ** ((TARGET - lufs(mix)) / 20); mix *= g; s *= g; fx *= g
    mix, cut, sec = hold(mix, MIX_PEAK); print(f"cues {len(CUES)}  length {N / SR:.6f} s  mix {lufs(mix):.2f} LUFS {true_peak(mix):.2f} dBTP (peaks held by at most {cut:.1f} dB for {sec:.2f} s)  song {lufs(s):.2f} LUFS {true_peak(s):.2f} dBTP  effects in mix {lufs(fx):.2f} LUFS")
    e, cut, sec = hold(fx * 10 ** ((FX_LUFS - lufs(fx)) / 20), FX_PEAK); print(f"effects-only {lufs(e):.2f} LUFS {true_peak(e):.2f} dBTP (peaks held by at most {cut:.1f} dB for {sec:.2f} s)")
    sf.write(out / "mix.wav", mix, SR, subtype="PCM_24"); sf.write(out / "effects-only.wav", e, SR, subtype="PCM_24")
    with (out / "cues.csv").open("w", newline="") as f: c = csv.writer(f); c.writerow(["scene_bar", "beat", "second", "file", "level_db_vs_song", "aligned_by", "peak_dbfs"]); c.writerows(sorted(rows, key=lambda r: float(r[2])))
    q = np.concatenate([[0], np.cumsum(power(fx))]); ps = np.concatenate([[0], np.cumsum(power(s))]); print("bars   song LKFS  effects LKFS  difference")
    for a, b in ((0, 3), (3, 7), (7, 11), (11, 16), (16, 20), (20, 26), (26, 29), (29, 32), (32, 33), (33, 37), (0, 37)):
        i, j = round(a * BAR * SR), min(N, round(b * BAR * SR)); u, v = -.691 + db((ps[j] - ps[i]) / (j - i)), -.691 + db((q[j] - q[i]) / (j - i)); print(f"{a:2}-{b:<3} {u:8.1f}  {v:12.1f}  {u - v:6.1f} dB under")


if __name__ == "__main__": main()
