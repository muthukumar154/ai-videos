#!/usr/bin/env python3
"""Version 2 sound, 23 bars at 93 BPM: mix-v2.wav, effects-only-v2.wav, cues-v2.csv (song-cut-v2.wav with --song).

  ../../showreel-2026/work/.venv/bin/python make_sound_v2.py [--out FOLDER] [--song]

Uses the tools and sounds of make_sound.py, which stays as it is.
The song is only cut, faded and filtered: its licence forbids remixing, so no drums are laid over it."""
import argparse, csv, pathlib, sys
sys.dont_write_bytecode = True
import numpy as np, soundfile as sf
import make_sound as m
from make_sound import SR, BAR, BEAT, A, db, power, lufs, true_peak, hold, ramp, filt, loudest
BARS = 23; N = round(BARS * BAR * SR)
# film bar, film beat, song bar, song beat, fade s. The song's 4-bar chord cycle is never broken.
CUTS = [(0, 0, 6, 0, 0),                                 # pad, runs on into the drop at film 2 = song 8
        (4, 3, 30, 3, .03), (5, 0, 11, 0, .012),         # one beat without drums, back at 5
        (9, 3.5, 31, 3.5, .03), (10, 0, 20, 0, .012),    # half a beat, back at 10
        (12, 2, 30, 2, .03), (13, 0, 23, 0, .012),       # two beats, back at 13
        (16, 3, 30, 3, .03), (17, 0, 27, 0, .012),       # one beat, back at 17
        (18, 0, 24, 0, .012), (20, 0, 30, 0, .012),      # the bass thins out in 19, calm from 20
        (22, 0, 36, 0, .012), (22, .9, 32, .9, .2)]      # last chord: one low hit of the song, then its pad
SCALE = [m.F(k) for k in (18, 20, 22, 25, 27, 30, 32, 34, 37, 39, 42)]   # F# G# A# C# D# ..., the notes of the song
Cs5, Gs5 = m.F(13), m.F(20)
def side(p): return np.array([min(1, 1 - p), min(1, 1 + p)])
def fly(name, v, beat, a, b, p0=0, p1=0, lp=4500):   # a whoosh that moves from one side to the other, loudest on the beat
    def make(rng):
        x, h = m.sound(name, dict(at="peak", speed=v, lp=lp, until=b, fout=.12), beat); k = h - int((beat - a) * BEAT * SR)
        if k > 0: x = x[k:].copy(); h -= k
        k = max(1, int(.6 * h)); x[:k] *= ramp(k)[:, None]; u = np.clip((np.arange(len(x)) - h) / (.35 * SR), -1, 1)[:, None] / 2 + .5; q = p0 + (p1 - p0) * u
        return x * np.hstack([np.minimum(1, 1 - q), np.minimum(1, 1 + q)]), h
    make.__name__ = "fly"; make.files = [name]; return make
def signal(p0=0, p1=0, long=.55, strong=1):   # THE SIGNAL: always the same soft C# with its fifth, and a breath of air
    def make(rng):
        n = int((long + .25) * SR); t = np.arange(n) / SR; e = np.minimum(1, t / .025) ** 1.5 * np.exp(-t / (long * .33)); e[-960:] *= ramp(960)[::-1]
        x = (np.sin(2 * np.pi * Cs5 * t) + .45 * np.sin(2 * np.pi * 2 * Cs5 * t + 1) + .4 * strong * np.sin(2 * np.pi * Gs5 * t + 2)) * e
        air = filt(filt(rng.standard_normal(n), 1800, "high"), 5500, "low"); air *= np.sin(np.pi * np.minimum(1, t / long)) ** 1.5; y = x / np.abs(x).max() + .3 * air / np.abs(air).max()
        q = np.linspace(p0, p1, n); y = np.column_stack([y * np.minimum(1, 1 - q), y * np.minimum(1, 1 + q)]); return m.hall(y, 1.1, .3, rng), int(.025 * SR)
    make.__name__ = "signal"; make.files = []; return make
def run(hits, beat, files, wet=0, lp=7000):   # many small hits (beat, file, speed, gain dB, side)
    def make(rng):
        x, h = m.many(hits(rng), beat, dict(lp=lp)); return (m.hall(x, .6, wet, rng) if wet else x), h
    make.__name__ = "run"; make.files = files; return make
def swell(freqs, sec, up, seed):
    def make(rng): return m.hall(m.tones(freqs, sec, up, seed), 1.6, .35, rng), int(up * .8 * SR)
    make.__name__ = "swell"; make.files = []; return make
def ticks(rng): return [(40 + i / 4, "data-tick.wav", SCALE[(0, 3, 5, 3)[i % 4]] / 2015 * 2, 0 if i % 4 == 0 else -5 if i % 2 == 0 else -8, .6 * np.sin(i * .8)) for i in range(20)]
def swarm(rng):       # 274 nodes, thicker and higher until they lock
    b = 44.3 + 2.5 * np.sort(rng.beta(2.2, 1.1, 274)); return [(x, *(lambda f, p: (f, 2 * SCALE[min(10, int((x - 44.3) / 2.5 * 6 + rng.integers(0, 5)))] / p))(*(("data-tick.wav", 2015), ("mechanical-switch-light.wav", 1719))[int(rng.random() < .25)]), rng.uniform(-10, 0) + 3 * (x - 46), rng.uniform(-.85, .85)) for x in b]
def lights(rng):      # eleven lights, one step up the scale each
    return [(48.3 + .13 * i, "glass-001.wav", 2 * SCALE[i] / 1917.5, -2 + .2 * i, -.6 + .12 * i) for i in range(11)]
PLUG = [("click-latch-medium.wav", 2222), ("mechanical-switch-light.wav", 1719), ("click-snap-medium.wav", 2187), ("mechanical-latch-light.wav", 1745)]
def plugs(rng): return [(52.5 + .1 * i, PLUG[i % 4][0], 2 * SCALE[2 + i * 8 // 40] / PLUG[i % 4][1], (0 if i % 5 == 0 else -4) + rng.uniform(-1, 1), .75 * np.sin(2 * np.pi * i / 20)) for i in range(40)]
def keys(rng):
    q = []; last = None
    for i in range(32): last = "spacebar-keystroke.wav" if i in (6, 13, 21, 27) else rng.choice([k for k in m.KEYS if k != last]); q.append((68.1 + .13 * i, last, rng.uniform(.9, 1.1), rng.uniform(-3, 0), rng.uniform(-.4, .4)))
    return q
def wave(rng): return [(74.08 + .92 * i / 31, m.KEYS[i % 6], 1 + .25 * i / 31, -9 * i / 31, -.8 + 1.6 * i / 31) for i in range(32)]
KEYF = m.KEYS + ["spacebar-keystroke.wav"]; PF = [f for f, _ in PLUG]
KEY = [("mechanical-latch-light.wav", 1.15, 0), ("click-snap-medium.wav", .9, -3)]; RACK = [("impactplank-medium-000.ogg", .7, 0), ("click-latch-medium.wav", .7, -4)]
NAME = [("impactwood-heavy-000.ogg", .75, 0), ("boom-hit-soft.wav", 1, -1)]; POWER = [("impact-deep-soft.wav", .85, 0), ("boom-hit-soft.wav", .8, -2), ("bookclose.ogg", .7, -5)]
LAND = [("book-place.wav", .75, 0), ("impactplank-medium-000.ogg", .75, -3)]; WORD = [("short-pop.wav", 1.0, 0), ("data-tick.wav", 1.0, -8)]
THROUGH = ["fast-cloth-whoosh.wav", "air-whoosh.wav", "fast-cloth-whoosh.wav", "big-whoosh-swipe.wav"]
# (beat from the start of the film, sound, level dB against the song around it, options)
C = [
 # the button, the dive, the hall
 (1.8, "wind.m4a", -7, dict(air=(0, 3.8), lp=1500, hp=120)), (2.45, m.button, 5, dict(top=-9)), (2.95, signal(0, .1, .9), -1, {}), (4.2, m.motor(3.4, 5.1, 4.2, .6), -5, {}),
 (7.97, "reverse-whoosh-long-strong.wav", 1, dict(at="peak", speed=.6, since=4.2, until=8.08, lp=4000, top=-9)), (8, m.open_hall, -1, dict(top=-7, ref="after")),
 (9.3, fly("fast-cloth-whoosh.wav", .6, 9.3, 8.3, 10.4, -.6, .5), -8, {}), (9.0, signal(-.6, .3), -5, {}), (10.5, signal(.5, -.3), -5, {}), (11.6, signal(-.2, 0), -4, {}), (11.4, fly("air-whoosh.wav", .7, 11.4, 10.4, 12.2, .5, -.4), -8, {}),
 (12.2, POWER, -2, dict(top=-7.5)), (12.5, swell([m.F(-11), m.F(-4), m.F(1), m.F(8), m.F(13)], 2.6, .4, 5), -7, dict(top=-13)), (12.3, "pop-medium-bubble.wav", -7, dict(speed=.8)), (13, NAME, -4, {}), (13.3, NAME, -3, {}),
 (19.95, "whoosh-medium-soft.wav", -4, dict(at="peak", speed=.55, since=18.4, until=20.3, lp=4000)),
 # messages, walls, rooms
 (20.9, "low-bubble-pop.wav", -3, dict(speed=1.15, pan=-.25, top=-7)), (22.3, "short-pop.wav", -5, dict(speed=.85, pan=.25)), (23.7, [("low-bubble-pop.wav", 1.2, 0), ("glockenspiel-chime.wav", 1, -7)], -2, dict(pan=-.15, lp=7000)),
 (25.9, fly("breath-whoosh.wav", .7, 25.9, 24.7, 27.6, -.5, .5, 3000), -8, {}), *[(26.1 + .2 * i, [(f, v * (1 - .06 * i), g) for f, v, g in m.LOCK], -4 + i * .5, dict(pan=(-.5, .5, -.25, .25)[i])) for i in range(4)],
 (26.9, signal(-.5, .5, 1.0), -5, {}), *[(b, KEY, -5, dict(pan=p)) for b, p in ((28.7, -.3), (29.1, 0), (29.5, .3))],
 *[x for i, (b, a, e) in enumerate(((30.85, 30.3, 31.5), (33.45, 32.9, 34.1), (36.05, 35.5, 36.7), (39.0, 38.1, 40.1))) for x in ((b, fly(THROUGH[i], (.8, .7, .9, .6)[i], b, a, e, (-.5, .5)[i % 2], (.5, -.5)[i % 2]), -5, {}), (b - .35, signal(0, (.4, -.4)[i % 2]), -5, {}))],
 (31.4, run(lambda r: [(31.4 + .07 * i, "click-snap-medium.wav", SCALE[8 if i in (3, 6) else 3] * 2 / 2187 * .8, 3 if i in (3, 6) else 0, -.5 + i / 7) for i in range(8)], 31.4, ["click-snap-medium.wav"]), -4, {}),
 *[(34 + .16 * i, [(f, v * (1 + .05 * i), g) for f, v, g in RACK], -5, dict(pan=-.5 + .25 * i)) for i in range(5)],
 (36.9, "foley-paper-slide.wav", -10, dict(at="peak", speed=.7, lp=5000)), *[(36.8 + .2 * i, WORD, -6, {}) for i in range(3)], (37.4, [("short-pop.wav", 1.26, 0), ("glockenspiel-chime.wav", 1, -5)], -3, dict(lp=7000)),
 # the nodes and the number
 (40, run(ticks, 40, ["data-tick.wav"], .15), -5, {}), *[(40.5 + i, signal(-.5 + .25 * i, -.2 + .25 * i, .4), -6, {}) for i in range(4)],
 (46.9, run(swarm, 46.9, ["data-tick.wav", "mechanical-switch-light.wav"], .2), -4, dict(top=-9)), (46.9, m.LOCK + [("impact-deep-soft.wav", 1, -1)], 0, dict(top=-7)), (46.95, signal(0, 0, .9), -5, {}),
 (48.3, run(lights, 48.3, ["glass-001.wav"], .35, 6500), -5, {}), (51.9, "whoosh-medium-soft.wav", -4, dict(at="peak", speed=.6, since=50.7, until=52.2, lp=4000)), (51.0, signal(0, 0), -4, {}),
 # plugs and windows
 (52.5, run(plugs, 52.5, PF), -3, dict(top=-8)), (56.5, m.LOCK, 0, dict(top=-7)), (57.2, signal(-.4, .4), -6, {}), (59.9, "whoosh-medium-soft.wav", -7, dict(at="peak", speed=.7, since=59, until=60.3, lp=3500)),
 *[x for i, b in enumerate((59.7, 61.05, 62.4)) for x in ((b, [(f, v * (1, .93, .87)[i], g) for f, v, g in LAND], -2, dict(pan=(-.3, .3, 0)[i], top=-7.5)), (b + .7, "click-latch-medium.wav", -7, dict(speed=.8, pan=(-.3, .3, 0)[i])))],
 *[(b, fly("swipe-medium-soft.wav", .5, b, b - .6, b + .6, p, -p, 3500), -8, {}) for b, p in ((61.35, -.5), (62.85, .5))], (64.5, fly("breath-whoosh.wav", .8, 64.5, 63.6, 65.5), -8, {}), (65.0, signal(.4, 0), -5, {}),
 # keys
 (68.1, run(keys, 68.1, KEYF, 0, 6500), -2, dict(top=-7.5)), (74, m.run_key, 1, dict(top=-7)), (74.08, run(wave, 74.08, m.KEYS, 0, 6500), -6, {}), (75.0, signal(0, 0), -4, {}), (75.95, "whoosh-medium-soft.wav", -5, dict(at="peak", speed=.7, since=74.7, until=76.3, lp=4000)),
 # past the signs into the light, home
 *[(b, fly(("fast-cloth-whoosh.wav", "swipe-medium-soft.wav")[i % 2], (.9, .7)[i % 2] + .05 * i, b, b - .5, b + .4, (-.8, .8)[i % 2], (-.2, .2)[i % 2], 6000), -7 + .4 * i, {}) for i, b in enumerate((77.9, 78.4, 78.8, 79.1, 79.4, 79.7))],
 (76.8, signal(-.4, .3), -4, {}), (80, "accelerating-cinematic-riser.wav", 6, dict(at="peak", speed=.4, since=76, until=80.12, fout=.08, lp=7000, top=-5)),
 (80.55, m.motor(80.05, 81.05, 80.55, .68), -8, {}), (81, m.LOCK, -1, {}), (82.2, signal(0, 0, .9), -5, {}), (84.8, "swipe-medium-soft.wav", -4, dict(at="peak", speed=.45, since=84, until=85.6, lp=3000)),
 (88.2, m.button, 5, dict(top=-9)), (88.7, signal(0, 0, .9), -1, {})]
CUES = [(0, *c) for c in C]


def song():
    src = m.load("just-breath.mp3"); out = np.zeros((N, 2)); g = int(.002 * SR); pos = lambda b, t: round((b * BAR + t * BEAT) * SR)
    for i, (b, t, sb, st, fade) in enumerate(CUTS):
        a, s = pos(b, t), pos(sb, st); e = pos(*CUTS[i + 1][:2]) if i + 1 < len(CUTS) else N; k = int(fade * SR); lead = k + g if k else 0
        part = src[s - lead:s + e - a].copy(); w = np.linspace(0, np.pi / 2, k)[:, None]
        if k: part[:k] *= np.sin(w); out[a - lead:a - g] *= np.cos(w); out[a - g:a] = 0; part[:k] += out[a - lead:a - g]
        out[a - lead:e] = part
    i, j = pos(19, 0), pos(20, 0) - 700; u = np.linspace(0, 1, j - i)[:, None]; thin = filt(out, 350, "high")[i:j]; out[i:j] = out[i:j] * np.cos(u * np.pi / 2) ** 2 + thin * np.sin(u * np.pi / 2) ** 2
    n = int(.03 * SR); out[:n] *= ramp(n)[:, None]; n = pos(0, 3); out[-n:] *= ramp(n)[::-1, None]; return out

def label(w):
    if isinstance(w, str): return w
    if isinstance(w, list): return " + ".join(q[0] for q in w)
    f = getattr(w, "files", m.USES.get(w.__name__, [])); return w.__name__ + ": " + (" + ".join(f) or "made in code")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--out", default=str(A)); ap.add_argument("--song", action="store_true"); a = ap.parse_args(); out = pathlib.Path(a.out)
    s = song(); s *= 10 ** ((m.TARGET - lufs(s)) / 20); ps = np.concatenate([[0], np.cumsum(power(s))]); fx = np.zeros((N, 2)); rows = []
    for n, (bar, beat, w, level, o) in enumerate(CUES):
        at = round((bar * BAR + beat * BEAT) * SR); x, h = m.make(w, o, beat, np.random.default_rng([2027, n])); i, j = (at, at + SR) if o.get("ref") == "after" else (max(0, at - SR // 2), min(N, at + SR // 2))
        x = x * 10 ** ((db((ps[j] - ps[i]) / (j - i)) + level - loudest(x)) / 20); x *= min(1, 10 ** ((o.get("top", m.CAP) - 20 * np.log10(np.abs(x).max())) / 20)); i = at - h
        if i < 0: x = x[-i:].copy(); i = 0
        x = x[:N - i]; fx[i:i + len(x)] += x; rows.append([int(beat // 4), round(beat % 4, 3), round(beat, 3), f"{at / SR:.3f}", label(w), level, o.get("at", "on"), f"{20 * np.log10(np.abs(x).max()):.1f}"])
    k = int(.25 * SR); fx[-k:] *= ramp(k)[::-1, None]; mix = s + fx; g = 10 ** ((m.TARGET + .08 - lufs(mix)) / 20); mix *= g; s *= g; fx *= g; mix, cut, sec = hold(mix, m.MIX_PEAK)
    print(f"cues {len(CUES)}  length {N / SR:.6f} s  mix {lufs(mix):.2f} LUFS {true_peak(mix):.2f} dBTP (peaks held by at most {cut:.1f} dB for {sec:.2f} s)")
    e, _, _ = hold(fx * 10 ** ((m.FX_LUFS - lufs(fx)) / 20), m.FX_PEAK)
    for name, y in (("mix-v2.wav", mix), ("effects-only-v2.wav", e)) + ((("song-cut-v2.wav", hold(s, m.MIX_PEAK)[0]),) if a.song else ()): sf.write(out / name, y, SR, subtype="PCM_24")
    with (out / "cues-v2.csv").open("w", newline="") as f: c = csv.writer(f); c.writerow(["film_bar", "beat_in_bar", "film_beat", "second", "file", "level_db_vs_song", "aligned_by", "peak_dbfs"]); c.writerows(sorted(rows, key=lambda r: float(r[3])))

    q = np.concatenate([[0], np.cumsum(power(fx))]); ps = np.concatenate([[0], np.cumsum(power(s))]); print("beats   song  effects  difference")
    for a, b in ((0, 8), (8, 20), (20, 28), (28, 40), (40, 48), (48, 52), (52, 59), (59, 68), (68, 76), (76, 80), (80, 92), (0, 92)):
        i, j = round(a * BEAT * SR), min(N, round(b * BEAT * SR)); u, v = (-.691 + db((z[j] - z[i]) / (j - i)) for z in (ps, q)); print(f"{a:2}-{b:<3} {u:6.1f} {v:6.1f} {u - v:6.1f}")


if __name__ == "__main__": main()
