#!/usr/bin/env python3
"""Sound for the night film: song-cut.wav, mix.wav, effects-only.wav, cues.csv.

  "../../showreel-2026/work/.venv/bin/python" make_sound.py [--song] [--out FOLDER]     (--song: only song-cut.wav)

32 bars at exactly 132 BPM: bar = 240/132 = 1.818182 s, film = 58.181818 s.
The song is "Future Gladiator" by Kevin MacLeod, CC BY 4.0 (credit needed, editing allowed)."""
import argparse, csv, pathlib, subprocess, sys
sys.dont_write_bytecode = True
import numpy as np, librosa, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt, lfilter, resample_poly, fftconvolve
A = pathlib.Path(__file__).resolve().parent
SR = 48000; BPM = 132; BEAT = 60 / BPM; BAR = 4 * BEAT; BARS = 32; N = round(BARS * BAR * SR)
FIRST = .0254            # second of the first downbeat in the song file, measured on the drum attacks
TARGET, MIX_PEAK, FX_LUFS, FX_PEAK, CAP = -14.0, -1.4, -20.0, -2.0, -10.0
F = lambda k: 440 * 2 ** ((k - 9) / 12)      # semitones above C4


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


# song ----------------------------------------------------------------------
# film bar, song bar, gain dB, fade s before the join
CUTS = [(0, 71, 3, 0), (3, 107, 3, .05), (7, 35, 4, .02), (8, 36, 0, .004),   # drone, drop: song bar 36 is the song's own drop
        (15.75, 110.75, 3, .03), (16, 44, 0, .012), (19.5, 110.5, 3, .03), (20, 99, 0, .012),   # short holes make the hits at 16 and 20
        (27, 32, 0, .012), (27.6, 32.6, 5, .25)]                                # last break; the song runs on into its hit at film 31
def song():
    src = load("future-gladiator.mp3"); out = np.zeros((N + SR, 2)); g = int(.002 * SR); p = lambda b: round(b * BAR * SR); q = lambda b: round((FIRST + b * BAR) * SR)
    for i, (b, sb, gain, fade) in enumerate(CUTS):
        a, s = p(b), q(sb); e = p(CUTS[i + 1][0]) if i + 1 < len(CUTS) else p(31.25); k = int(fade * SR); lead = k + g if k else 0
        x = src[s - lead:s + e - a].copy() * 10 ** (gain / 20); w = np.linspace(0, np.pi / 2, k)[:, None]
        if k: x[:k] *= np.sin(w); old = out[a - lead:a - g] * np.cos(w); x[:k] += old
        out[a - lead:e] = x
    # the build, film 4 to 8: the song's own drums, first thin and far, then closer and fuller
    s, n = q(28), p(4); d = src[s:s + n]; u = np.linspace(0, 1, n)[:, None]; thin, mid = filt(d, 2500, "high"), filt(d, 350, "high"); d = thin * (1 - u) + mid * u; d *= 10 ** ((-20 + 19 * u) / 20); out[p(4):p(8)] += d
    # a moment of silence before the drop
    a, b = p(7 + 3.4 / 4), p(8) - g; k = int(.03 * SR); out[a:a + k] *= ramp(k)[::-1, None]; out[a + k:b] = 0; k = int(.004 * SR); x = src[q(36) - k:q(36)].copy() * ramp(k)[:, None]; out[p(8) - k:p(8)] = x
    # last hit at 31 (song bar 36) with a long tail in a large hall
    a = p(31); j = int(.006 * SR); out[a - g - j:a - g] *= ramp(j)[::-1, None]; k = int(.25 * SR); e = p(31.25); hit = src[q(36) - g:q(36) + e - a].copy(); hit[-k:] *= ramp(k)[::-1, None]; hit[:g] *= ramp(g)[:, None]; out[a - g:] = out[a - g:] * 0
    r = np.random.default_rng(31); wet = hall(np.concatenate([hit, np.zeros((SR // 10, 2))]), 2.2, .5, r); m = min(len(wet), len(out) - a + g); out[a - g:a - g + m] += wet[:m]
    out = out[:N]; n = int(.03 * SR); out[:n] *= ramp(n)[:, None]; n = p(.5); out[-n:] *= ramp(n)[::-1, None]; return out


# made sounds ---------------------------------------------------------------
E5SCALE = [F(k) for k in (4, 7, 9, 11, 14, 16, 19, 21, 23, 26, 28)]    # E G A B D, fits the drone and the drop
def tag(f, name, files): f.__name__ = name; f.files = files; return f
def env(L, up, down): w = np.ones(L); a, b = int(up * L), int(down * L); w[:a] = ramp(a); w[L - b:] = ramp(b)[::-1]; return w[:, None]
def bed(name, a, b, at, hp=80, lp=6000, up=.1, down=.1, spd=1):   # a background that lasts from beat a to beat b
    def make(rng):
        L = int((b - a) * BEAT * SR); x = load(name); x = speed(x, spd) if spd != 1 else x; k = int(.3 * SR); y = x
        while len(y) < L: w = np.linspace(0, 1, k)[:, None] ** .5; y = np.concatenate([y[:-k], y[-k:] * w[::-1] + x[:k] * w, x[k:]])
        return filt(filt(y[:L], hp, "high"), lp, "low") * env(L, up, down), int((at - a) * BEAT * SR)
    return tag(make, "bed", [name])
def fly(name, v, beat, a, b, p0=0, p1=0, lp=6000):   # a pass from one side to the other, loudest on the beat
    def make(rng):
        x, h = sound(name, dict(at="peak", speed=v, lp=lp, until=b, fout=.12), beat); k = h - int((beat - a) * BEAT * SR)
        if k > 0: x = x[k:].copy(); h -= k
        k = max(1, int(.6 * h)); x[:k] *= ramp(k)[:, None]; u = np.clip((np.arange(len(x)) - h) / (.35 * SR), -1, 1)[:, None] / 2 + .5; q = p0 + (p1 - p0) * u
        return x * np.hstack([np.minimum(1, 1 - q), np.minimum(1, 1 + q)]), h
    return tag(make, "pass", [name])
def car(p0, p1, deep=1):   # a car on a wet road: tyres in water and an engine that drops in pitch as it goes by
    def make(rng):
        n = int(2.0 * SR); t = (np.arange(n) - n // 2) / SR; near = 1 / (1 + (t / .16) ** 2); tyre = filt(filt(rng.standard_normal((n, 2)), 500, "high"), 5000, "low"); f = 92 * deep * (1 - .13 * np.tanh(t / .15)); ph = 2 * np.pi * np.cumsum(f) / SR
        eng = sum(np.sin(k * ph + k) / k for k in range(1, 7))[:, None]; q = np.tanh(t / .25) * (p1 - p0) / 2 + (p0 + p1) / 2; x = (tyre / np.abs(tyre).max() + .35 * eng / np.abs(eng).max()) * near[:, None] * env(n, .2, .2)
        return x * np.column_stack([np.minimum(1, 1 - q), np.minimum(1, 1 + q)]), n // 2
    return tag(make, "car", [])
def light_engine(rng):   # the light racing: a deep moving tone, 32 to 64, that swells with every turn
    L = int(30 * BEAT * SR); x = load("engineCircular_000.ogg"); x = np.concatenate([x, x[::-1]] * 3); b = np.arange(L) / SR / BEAT; r = .8 + .25 * np.sin(b * .9) ** 2 + .25 * np.clip((b - 24) / 6, 0, 1); p = np.cumsum(r); y = np.column_stack([np.interp(p % (len(x) - 1), np.arange(len(x)), x[:, c]) for c in (0, 1)])
    s = np.sin(b * .7); return filt(filt(y, 70, "high"), 2500, "low") * (.55 + .45 * np.sin(b * .9) ** 2)[:, None] * np.column_stack([1 - .4 * np.maximum(0, s), 1 - .4 * np.maximum(0, -s)]) * env(L, .02, .06), int(4 * BEAT * SR)
light_engine.files = ["engineCircular_000.ogg"]
def neon(p, low=1.0, sec=1.1):   # a tube: click, two stutters, then the buzz stays for a moment
    def make(rng):
        n = int(sec * SR); t = np.arange(n) / SR; b = load("Electric1Loop.ogg"); b = np.concatenate([b, b[::-1]])[:n]; hum = sum(np.sin(2 * np.pi * 100 * low * k * t + k) / k ** .7 for k in (1, 2, 3, 5, 7))[:, None]
        g = np.interp(t, [0, .015, .05, .06, .10, .11, .15, .16, .25, sec], [0, 1, 1, .08, .08, .9, .9, .1, .8, 0]); x = filt(b / np.abs(b).max() + .5 * hum / np.abs(hum).max(), 6000, "low") * g[:, None]; c, h = sound("mechanical-switch-light.wav", dict(speed=.6), 0); y, i = lay([(0, x), (-h, c / np.abs(c).max() * .9)]); return y * np.array([min(1, 1 - p), min(1, 1 + p)]), i
    return tag(make, "neon", ["Electric1Loop.ogg", "mechanical-switch-light.wav"])
def board(p, big=0):   # a billboard: heavy contactor, deep body, mains hum that settles
    def make(rng):
        w = [("metallatch.ogg", .6, 0), ("switch28.wav", .6, -2), ("impact-deep-soft.wav", 1, -1)] + ([("cinematic-slam-big.wav", 1, 0), ("boom-hit-strong.wav", 1, -2)] if big else []); c, h = layers(w, dict(lp=6500), 0); n = int((1.6 + big) * SR); t = np.arange(n) / SR
        hum = sum(np.sin(2 * np.pi * 50 * k * t + k) / k ** .6 for k in (2, 3, 4, 6, 8, 12))[:, None] * (np.minimum(1, t / .02) * np.exp(-t / (.5 + .5 * big)))[:, None]; y, i = lay([(-h, c / np.abs(c).max()), (0, np.hstack([hum, hum]) / np.abs(hum).max() * .22)]); return y * np.array([min(1, 1 - p), min(1, 1 + p)]), i
    return tag(make, "billboard", ["metallatch.ogg", "switch28.wav", "impact-deep-soft.wav"] + (["cinematic-slam-big.wav", "boom-hit-strong.wav"] if big else []))
def run(hits, beat, files, wet=0, lp=7000):
    def make(rng): x, h = many(hits(rng), beat, dict(lp=lp)); return (hall(x, .8, wet, rng) if wet else x), h
    return tag(make, "run", files)
def far(name, spd, lp, wet=.9):   # something heard from very far away over the roofs
    def make(rng): x, h = sound(name, dict(speed=spd, lp=lp, hp=250), 0); x = hall(x / np.abs(x).max(), 2.5, wet, rng); return filt(x, lp, "low"), h
    return tag(make, "far", [name])
def phone(rng):   # two buzzes on a wooden desk
    n = int(.8 * SR); t = np.arange(n) / SR; g = ((t < .28) | ((t > .4) & (t < .68))).astype(float); g = uniform_filter1d(g, int(.02 * SR)); m = sum(np.sin(2 * np.pi * 165 * k * t) / k for k in (1, 2, 3, 5)); wood = filt(rng.standard_normal((n, 1)), 900, "low") * (.5 + .5 * np.sin(2 * np.pi * 27 * t))[:, None]; x = (m[:, None] + 1.5 * wood / np.abs(wood).max()) * g[:, None]; return np.hstack([x, x]), int(.01 * SR)
phone.files = []
def orb(a, b, f0, f1, dirt=.3):   # the light itself: a warm tone that rises and opens
    def make(rng):
        L = int((b - a) * BEAT * SR); u = np.linspace(0, 1, L); f = f0 * (f1 / f0) ** u; x = np.zeros((L, 2))
        for d, side in ((-.004, 0), (0, 0), (0, 1), (.005, 1)): ph = 2 * np.pi * np.cumsum(f * (1 + d)) / SR + rng.uniform(0, 6); x[:, side] += np.sin(ph) + .5 * u * np.sin(2 * ph) + .35 * u ** 2 * np.sin(3 * ph)
        air = filt(filt(rng.standard_normal((L, 2)), 900, "high"), 6500, "low"); x = x / np.abs(x).max() + dirt * u[:, None] ** 2 * air / np.abs(air).max(); trem = 1 - .35 * u * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(2 + 14 * u ** 2) / SR)); x *= (u ** 1.6 * trem)[:, None]; k = int(.02 * SR); x[-k:] *= ramp(k)[::-1, None]; return x, L - k
    return tag(make, "light rising", [])
def relays(rng): return [(68.75 + 1.2 * (i / 46) ** .8, ("mechanical-switch-light.wav", "click-snap-medium.wav", "data-tick.wav")[i % 3], rng.uniform(.7, 1.3), -6 * i / 46 + rng.uniform(-3, 0), rng.uniform(-.8, .8)) for i in range(47)]
def citywake(rng):       # switches near, then further and wider, thicker in the middle
    b = 81.2 + 4.8 * np.sort(rng.beta(1.6, 1.8, 90)); return [(x, ("light-switch-click.wav", "toggle-switch.wav", "mechanical-latch-light.wav", "switch28.wav")[int(rng.integers(0, 4))], rng.uniform(.7, 1.2), rng.uniform(-9, 0), np.clip(rng.uniform(-.3, .3) + (x - 83.6) / 3.2, -.9, .9)) for x in b]
def letters(rng): return [(109.5 + .5 * i, "glass-001.wav", 2 * E5SCALE[i] / 1917.5, 0, -.45 + .1 * i) for i in range(10)] + [(109.5 + .5 * i, "light-switch-click.wav", 1, -7, -.45 + .1 * i) for i in range(10)]
def dots(rng): return [(22 + .5 * i, "soft-ui-tap.wav", (1, 1.12, 1.26)[i % 3], -2 * (i % 3 == 0), 0) for i in range(6)]
WORDHIT = [("impact-deep-soft.wav", .9, 0), ("boom-hit-soft.wav", .8, -3)]; WORDLOUD = WORDHIT + [("metallatch.ogg", .8, -5)]; SIGN = ["fast-cloth-whoosh.wav", "whoosh-medium-soft.wav"]
SW3 = ["mechanical-switch-light.wav", "click-snap-medium.wav", "data-tick.wav"]; SW4 = ["light-switch-click.wav", "toggle-switch.wav", "mechanical-latch-light.wav", "switch28.wav"]
# (beat from the start of the film, sound, level dB against the song around it, options). ref="after": against the bar that follows
CUES = [
 # 0 sleeping city, 4 the desk
 (6, bed("wind.m4a", 0, 17, 6, 100, 1600, .12, .25), -7, {}), (7, bed("city_16.ogg", 0, 17, 7, 60, 900, .12, .25), -8, {}), (3.6, far("dog-bark-2.wav", .9, 1100), -14, dict(pan=-.5)), (9.4, far("siren-2.wav", .55, 900), -13, {}),
 (1.5, WORDHIT, -2, {}), (8, WORDHIT, -5, {}), (15.9, "reverse-whoosh-long-strong.wav", 1, dict(at="peak", speed=.5, since=10.5, until=16.15, lp=4000)), (15.9, orb(10.5, 16, 82.4, 164.8), -5, {}),
 (17.5, phone, -2, {}), (17.6, "glockenspiel-chime.wav", -1, dict(speed=1.12, lp=7000, dur=1.1, fout=.5)), (22, run(dots, 22, ["soft-ui-tap.wav"]), -6, {}), (25, [("low-bubble-pop.wav", 1.2, 0), ("glockenspiel-chime.wav", 1.5, -6)], -2, dict(lp=7000)),
 (31.3, "riser-4s-strong.wav", 7, dict(at="peak", speed=1.05, since=26, until=31.4, fout=.03, lp=8000, top=-6)), (31.35, orb(28, 31.4, 82.4, 329.6, .5), 3, dict(top=-8)),
 # 8 the drop and the race
 (32, [("cinematic-slam-big.wav", 1, 0), ("boom-drop-strong.wav", 1, 0)], -1, dict(ref="after", top=-5.5, lp=7000)), (48, bed("loop-rain.ogg", 32, 65, 48, 400, 7000, .01, .08), -11, {}), (36, light_engine, -8, {}),
 *[(32 + b, car(p, -p, d), -5, {}) for b, p, d in ((1, -.8, 1), (8, .8, 1.15), (23, -.8, .9))],
 *[(32 + b, neon(p, l), -4, {}) for b, p, l in ((1.4, .5, 1), (4.6, -.5, 1.2), (9.4, .4, .9), (20.4, -.4, 1.1))],
 *[(32 + b, fly(SIGN[i % 2], (.75, .7, .85, .75)[i], 32 + b, 31 + b, 33 + b, (-.4, .4)[i % 2], (.4, -.4)[i % 2]), -5, {}) for i, b in enumerate((7, 10, 12.6, 26))],
 (48, "whoosh-fast-hard.wav", -6, dict(at="peak", speed=.7)), (50.5, bed("wind.m4a", 47.8, 53.2, 50.5, 200, 3000, .1, .15, 1.1), -5, {}), (53, "whoosh-fast-hard.wav", -7, dict(at="peak", speed=.8)), (63.4, "big-whoosh-swipe.wav", -2, dict(at="peak", speed=.6, since=59, until=64.1, lp=5000)),
 # 16 the tower
 (64, [("boom-hit-strong.wav", 1, 0), ("impact-deep-soft.wav", .8, 0)], -2, dict(top=-6.5)), (68.5, orb(64.2, 68.55, 164.8, 659.3, .4), -2, {}), (68.6, [("cinematic-slam-big.wav", 1.1, 0), ("boom-hit-strong.wav", .9, 0), ("metallatch.ogg", .6, -4)], 0, dict(top=-5.5)), (68.75, run(relays, 68.75, SW3, .1), -3, dict(top=-8)),
 (71, WORDLOUD, -2, dict(top=-7)), (73.6, WORDLOUD, -1, dict(top=-7)), (78.4, "big-whoosh-swipe.wav", -3, dict(at="peak", speed=.7, since=77, until=80, lp=5000)), (79.95, "reverse-whoosh-long-strong.wav", 2, dict(at="peak", since=78, until=80.05, lp=5000, top=-8)),
 # 20 the city wakes, 24 billboards
 (80, "cinematic-sub-drop.wav", -5, dict(lp=3000, dur=2.2, fout=1, top=-8)), (81.2, run(citywake, 81.2, SW4, .2), -3, dict(top=-8)), (82, WORDLOUD, -2, dict(top=-7)), (88, WORDLOUD, -2, dict(top=-7)), (92, "whoosh-medium-soft.wav", -3, dict(at="peak", speed=.5, since=90.6, until=93, lp=5000)), (95.5, "swipe-medium-soft.wav", -6, dict(at="peak", speed=.5, lp=5000)),
 (96.1, board(-.5), -2, dict(top=-6.5)), (97.8, board(.5), -2, dict(top=-6.5)), (99.5, board(-.2), -1, dict(top=-6.5)), (101.8, board(0, 1), 2, dict(top=-5)),
 # 27 dawn
 (107.9, "air-whoosh.wav", -4, dict(at="peak", speed=.4, lp=4000)), (116, bed("loop_water_01.ogg", 108, 127.5, 116, 200, 3500, .2, .15, .8), -7, {}), *[(b, far(n, v, 5500, .5), -9, dict(pan=p)) for b, n, v, p in ((111.7, "bird-chirp-1.wav", 1, .5), (114.3, "bird-chirp-3.wav", 1.05, -.6), (117.4, "bird-chirp-1.wav", 1.1, -.3), (120.2, "bird-chirp-3.wav", .95, .6), (122, "bird-chirp-1.wav", 1.05, .4))],
 (109.5, run(letters, 109.5, ["glass-001.wav", "light-switch-click.wav"], .35), -2, dict(top=-10)), (116.6, WORDHIT, -2, {}), (118.4, WORDHIT, -1, {}), (124, [("cinematic-slam-big.wav", .9, 0), ("boom-drop-strong.wav", 1, -1)], -2, dict(top=-6)),
]


def label(w):
    if isinstance(w, str): return w
    if isinstance(w, list): return " + ".join(q[0] for q in w)
    return w.__name__ + ": " + (" + ".join(w.files) or "made in code")
def make(w, o, beat, rng):
    x, h = w(rng) if callable(w) else layers(w, o, beat) if isinstance(w, list) else sound(w, o, beat)
    if callable(w) and "pan" in o: p = o["pan"]; x = x * np.array([min(1, 1 - p), min(1, 1 + p)])
    if "since" in o:
        k = h - int((beat - o["since"]) * BEAT * SR)
        if k > 0: x = x[k:].copy(); h -= k
        k = max(1, int(.6 * h)); x[:k] *= ramp(k)[:, None]
    return x, h
def place(n, ps):   # one effect at its level: samples, first sample in the film
    beat, w, level, o = CUES[n]; at = round(beat * BEAT * SR); x, h = make(w, o, beat, np.random.default_rng([132, n])); i, j = (at, at + round(BAR * SR)) if o.get("ref") == "after" else (max(0, at - SR // 2), min(N, at + SR // 2))
    x = x * 10 ** ((db((ps[j] - ps[i]) / (j - i)) + level - loudest(x)) / 20); x *= min(1, 10 ** ((o.get("top", CAP) - 20 * np.log10(np.abs(x).max())) / 20)); i = at - h
    if i < 0: x = x[-i:].copy(); i = 0; x[:144] *= ramp(144)[:, None]
    return x[:N - i], i, h


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--out", default=str(A)); ap.add_argument("--song", action="store_true"); a = ap.parse_args(); out = pathlib.Path(a.out)
    s = song(); s, cut, sec = hold(s * 10 ** ((TARGET - lufs(s)) / 20), MIX_PEAK); print(f"song {len(s)} samples {len(s) / SR:.6f} s {lufs(s):.2f} LUFS {true_peak(s):.2f} dBTP (held {cut:.1f} dB, {sec:.2f} s)")
    sf.write(out / "song-cut.wav", s, SR, subtype="PCM_24")
    if a.song: return
    ps = np.concatenate([[0], np.cumsum(power(s))]); fx = np.zeros((N, 2)); rows = []
    for n, (beat, w, level, o) in enumerate(CUES):
        x, i, _ = place(n, ps); fx[i:i + len(x)] += x; rows.append([int(beat // 4), round(beat % 4, 3), round(beat, 3), f"{beat * BEAT:.3f}", label(w), level, f"{20 * np.log10(np.abs(x).max()):.1f}"])
    k = int(.25 * SR); fx[-k:] *= ramp(k)[::-1, None]; mix = s + fx; g = 10 ** ((TARGET + .05 - lufs(mix)) / 20)
    for _ in range(3): y, cut, sec = hold(mix * g, MIX_PEAK); g *= 10 ** ((TARGET - lufs(y)) / 20)
    print(f"cues {len(CUES)}  mix {len(y) / SR:.6f} s {lufs(y):.2f} LUFS {true_peak(y):.2f} dBTP (held {cut:.1f} dB, {sec:.2f} s)")
    e, cut, sec = hold(fx * 10 ** ((FX_LUFS - lufs(fx)) / 20), FX_PEAK); print(f"effects {len(e) / SR:.6f} s {lufs(e):.2f} LUFS {true_peak(e):.2f} dBTP (held {cut:.1f} dB, {sec:.2f} s)")
    sf.write(out / "mix.wav", y, SR, subtype="PCM_24"); sf.write(out / "effects-only.wav", e, SR, subtype="PCM_24")
    with (out / "cues.csv").open("w", newline="") as f: c = csv.writer(f); c.writerow(["film_bar", "beat_in_bar", "film_beat", "second", "file", "level_db_vs_song", "peak_dbfs"]); c.writerows(sorted(rows, key=lambda r: r[2]))
    q = np.concatenate([[0], np.cumsum(power(fx))]); print("bars   song  effects  difference")
    for a, b in ((0, 4), (4, 7), (7, 8), (8, 12), (12, 16), (16, 20), (20, 24), (24, 27), (27, 31), (31, 32), (0, 32)):
        i, j = round(a * BAR * SR), min(N, round(b * BAR * SR)); u, v = (-.691 + db((z[j] - z[i]) / (j - i)) for z in (ps, q)); print(f"{a:2}-{b:<3} {u:6.1f} {v:6.1f} {u - v:6.1f}")


if __name__ == "__main__": main()
