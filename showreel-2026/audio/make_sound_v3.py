#!/usr/bin/env python3
"""Sound for version 3: audio/mix-v3.wav, audio/effects-only-v3.wav, audio/cues-v3.csv.

  work/.venv/bin/python audio/make_sound_v3.py      (run in the showreel-2026 folder)

Version 2 with four new moments: the glass, the exploding letters in the rain, the hotel that builds
itself and the name made of blocks. Imports make_sound.py and make_sound_v2.py and changes neither.
A "made" sound is a function that returns the finished samples and the index that belongs on the beat."""
import argparse, csv, pathlib, sys
sys.dont_write_bytecode = True
import numpy as np, soundfile as sf, librosa
from scipy.signal import fftconvolve
import make_sound as M, make_sound_v2 as V
from make_sound import SR, N, BAR, BEAT, A, db, power, loudest, lufs, ramp, true_peak, hold, flt
FALL = ["bfh1-rock-falling-01.ogg", "bfh1-rock-falling-04.ogg", "bfh1-wood-falling-01.ogg", "stones-02.ogg", "impactplank-medium-000.ogg", "dice-throw-1.wav", "bfh1-falling-01.ogg"]
GLASS = ["glass-01.ogg", "glass-02.ogg", "bfh1-glass-falling-01.ogg", "bfh1-glass-falling-03.ogg", "bfh1-glass-hit-01.ogg", "glass-clink.wav"]


def scatter(hits, beat, rng, o=None): x, i, _, _ = V.build(lambda r: hits, o or {}, beat, rng); return x, i
def airy(x, sec, wet, rng):
    """A soft hall made of fading noise, so close sounds seem to hang in the air."""
    n = int(sec * SR); h = rng.standard_normal((n, 2)) * np.exp(-5 * np.arange(n) / n)[:, None]; h = flt(flt(h, 5500, "low"), 400, "high"); h /= np.sqrt((h ** 2).sum(0))
    y = np.column_stack([fftconvolve(x[:, c], h[:, c]) for c in (0, 1)]); y[:len(x)] = y[:len(x)] * wet + x * (1 - wet); y[len(x):] *= wet; return y
def fade_end(x, i, beat, end, out):   # silent at beat "end", fading over "out" beats
    x = x[:i + int((end - beat) * BEAT * SR)].copy(); k = min(len(x), int(out * BEAT * SR)); x[-k:] *= ramp(k)[::-1, None]; return x, i

def shards(rng):   # slow motion: one stretched fall of glass, and single shards that come slower and softer
    u = np.linspace(0, 1, 17); t = 1.62 + 2.1 * u ** 1.35; hits = [(b, GLASS[k % 6], rng.uniform(.42, .72), -1 - 11 * v + rng.uniform(-2, 1), rng.uniform(-.8, .8)) for k, (b, v) in enumerate(zip(t, u))]
    x, i = scatter(hits, 1.6, rng, dict(lp=7500, hp=300)); g = M.load("bfh1-glass-falling-01.ogg"); g = np.column_stack([librosa.effects.time_stretch(g[:, c].astype(np.float32), rate=.4) for c in (0, 1)])[:int(1.1 * SR)]
    g *= ramp(len(g))[::-1, None] * .35 * np.abs(x).max() / np.abs(g).max(); y = np.zeros((max(len(x), i + len(g)), 2)); y[:len(x)] += x; y[i:i + len(g)] += g
    return fade_end(airy(y, .9, .5, rng), i, 1.6, 4.15, 1.6)
def rushing(rng):   # shards that pass the camera, faster and wider towards the cut
    return [(6.4 + 1.45 * u ** .7, GLASS[(5 * k) % 6], .8 + .5 * u, -9 + 7 * u, (-1) ** k * (.3 + .6 * u)) for k, u in enumerate(np.linspace(0, 1, 12))]
def rain(rng):
    x = M.load("loop-rain.ogg"); n = int(12.3 * BEAT * SR); x = flt(flt(x[:n], 6500, "low"), 250, "high"); a, b = int(.5 * BEAT * SR), int(2 * BEAT * SR); x[:a] *= ramp(a)[:, None]; x[-b:] *= ramp(b)[::-1, None]; return x, int(.4 * BEAT * SR)
def blast(k):   # impact, crunch and splinters; the fifth is the lowest and has a second, slower boom
    v = 1.05 - .07 * k; p = [("lowfrequency-explosion-001.ogg", v * 1.15, 0), ("explosioncrunch-000.ogg", v, -1), ("impactplank-medium-001.ogg", .75 * v, 0), ("impactmetal-heavy-001.ogg", .5 * v, -9), (["bfh1-rock-breaking-01.ogg", "bfh1-wood-breaking-01.ogg", "bfh1-rock-breaking-02.ogg"][k % 3], v, -8)]
    return p + [("lowfrequency-explosion-000.ogg", .9, 0)] if k == 4 else p
def clatter_after(k):
    def blocks(rng):
        n = 22 + 4 * k; t = k + .95 + .22 + 1.2 * rng.beta(2.2, 2.4, n)
        return [(b, FALL[rng.integers(len(FALL))], rng.uniform(.8, 1.4) * (1 - .04 * k), rng.uniform(-10, 0), rng.uniform(-.8, .8)) for b in np.sort(t)] + [(k + 1.75, "props-splash.wav", 1.25 - .08 * k, -7, rng.uniform(-.3, .3))]
    return blocks
def rooms(rng): return [(.7 + 2 * i / 15, ["wood-02.ogg", "wood-01.ogg", "click-latch-medium.wav", "wood-02.ogg", "77-lowwoodblock.wav"][i % 5], .8 + .025 * i, rng.uniform(-3, 0), [-.5, 0, .5][i % 3]) for i in range(15)]
def sign(rng):   # switch, two short flickers, then a soft hum on A
    h = M.load("54-hum.wav"); h = np.column_stack([np.interp(np.arange(0, len(h) - 1, .748), np.arange(len(h)), h[:, c]) for c in (0, 1)])[:int(.7 * SR)]; e = np.ones(len(h)); e[int(.05 * SR):int(.09 * SR)] = .1; e[int(.13 * SR):int(.16 * SR)] = .2
    e = np.convolve(e, np.ones(240) / 240, "same"); h = np.tanh(3 * h / np.abs(h).max()) * e[:, None] * .3; h = flt(h, 2500, "low"); k = int(.5 * SR); h[-k:] *= ramp(k)[::-1, None]; h[:240] *= ramp(240)[:, None]
    c, i = M.sound("light-switch-click.wav", {}, 0, rng); return V.lay([(-i, c / np.abs(c).max()), (0, h)], 0)
def gather(rng):   # an explosion played backwards: more, louder and closer together until the lock
    u = np.linspace(0, 1, 58); t = 2.3 + 1.53 * u ** .62; x, i = scatter([(b, (FALL + ["crisp-block-click.wav", "wood-02.ogg"])[rng.integers(9)], rng.uniform(1.0, 1.8), -15 + 14 * v + rng.uniform(-3, 1), rng.uniform(-.9, .9) * (1 - .8 * v)) for b, v in zip(t, u)], 3.85, rng, dict(lp=7500))
    r = M.load("bfh1-falling-01.ogg")[::-1][:int(1.05 * SR)]; r = r[-int(1.5 * BEAT * SR):] * .5 * np.abs(x).max() / np.abs(r).max(); r[:2400] *= ramp(2400)[:, None]; y, i = V.lay([(-i, x), (-len(r), r)], 0); return fade_end(y, i, 3.85, 3.9, .06)
MADE = {shards: "glass", rain: "loop-rain.ogg", sign: "light-switch-click.wav + 54-hum.wav", gather: "blocks"}
USES = {"shards": GLASS, "rain": ["loop-rain.ogg"], "sign": ["light-switch-click.wav", "54-hum.wav"], "gather": FALL + ["crisp-block-click.wav", "wood-02.ogg"], "rushing": GLASS, "blocks": FALL + ["props-splash.wav"], "rooms": ["wood-01.ogg", "wood-02.ogg", "click-latch-medium.wav", "77-lowwoodblock.wav"]}


def old(c):   # what version 3 replaces
    b = round(c[1], 3); return (c[0], b) in {(0, 2.1), (15, .4), (28, 3.4), (28, 3.8)} or c[0] == 2 and isinstance(c[2], list) and b < 6
SOFTER = {(0, 7.93, "abstract-movement-riser.wav"): -6, (0, .1, "notification-attention-soft.wav"): -4.5, (0, 3.4, "impact-medium-soft.wav"): -4, (2, 0, "deep-sub-drop.wav"): -5.5, (2, 0, "cinematic-slam-big.wav"): -3, (2, 10.2, "big-whoosh-swipe.wav"): -8, (2, 23.93, "reverse-whoosh-long-strong.wav"): -6}   # room for the explosions
CUES = [(b, t, w, SOFTER.get((b, t, w), l) if isinstance(w, str) else l, o) for b, t, w, l, o in V.CUES if not old((b, t, w))] + [
 (0, 1.5, [("bfh1-glass-breaking-02.ogg", .85, 0), ("bfh1-glass-breaking-01.ogg", .8, -2), ("impactglass-heavy-001.ogg", .7, -4)], -4.5, dict(top=-10.5, lp=10000)),
 (0, 1.6, shards, -10.5, dict(top=-13)), (0, 7.2, rushing, -9, dict(lp=7000, hp=300, top=-13)),
 (2, 0, rain, -18, {}),
 *[(2, k + .95, blast(k), (-9, -8.5, -8, -7, -5.5)[k], dict(hp=(95, 90, 85, 80, 60)[k], lp=7000, pan=(-.25, -.12, 0, .12, 0)[k], top=(-12, -11.5, -11, -10, -8)[k])) for k in range(5)],
 *[(2, k + 1.75, clatter_after(k), (-14, -13.5, -13, -12.5, -11)[k], dict(lp=6500, hp=120, top=-12)) for k in range(5)],
 *[(15, .35 + .3 * i, [("impactplank-medium-000.ogg", .62 + .07 * i, 0), ("impactmetal-heavy-001.ogg", .45 + .05 * i, -7), ("bookclose.ogg", .7 + .07 * i, -5)], -6.5 + .4 * i, dict(top=-9, lp=6000, hp=60, pan=.12 * (-1) ** i)) for i in range(6)],
 (15, 1.6, rooms, -7, dict(top=-11, lp=7000)), (15, 2.7, sign, -5, dict(top=-10)),
 (28, 3.85, gather, -4, dict(top=-10)), (28, 3.9, [("impactplank-medium-000.ogg", .6, 0), ("impactwood-heavy-000.ogg", .75, 0), ("boom-hit-soft.wav", .838, -1), ("mechanical-latch-light.wav", .7, -9)], -1, dict(top=-7)),
]
CUES.sort(key=lambda c: c[0] * 4 + c[1])


def make(what, o, beat, rng):
    if what in MADE if callable(what) else False: x, i = what(rng); return x, i, what.__name__, 1
    return V.build(what, o, beat, rng)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--out", default=str(A)); out = pathlib.Path(ap.parse_args().out)
    s = M.song(M.SONG_OFFSET); s *= 10 ** ((M.TARGET - lufs(s)) / 20); ps = np.concatenate([[0], np.cumsum(power(s))]); fx = np.zeros((N, 2)); rows = []
    for c, (bar, beat, what, level, o) in enumerate(CUES):
        rng = np.random.default_rng([M.SEED, 3, int(bar * 1000), int(beat * 1000)]); t = bar * BAR + beat * BEAT; at = round(t * SR); x, hit, name, n = make(what, o, beat, rng)
        a, b = (at, at + int(BAR * SR)) if (bar, beat) in ((2, 0), (24, 0)) else (max(0, at - SR // 2), min(N, at + SR // 2))
        x = x * 10 ** ((db((ps[b] - ps[a]) / (b - a)) + level - loudest(x)) / 20); top = o.get("top", M.CAP[0] if level >= 0 else M.CAP[1]); x *= min(1, 10 ** ((top - 20 * np.log10(np.abs(x).max())) / 20))
        i = at - hit
        if i < 0: x = x[-i:].copy(); i = 0; x[:144] *= ramp(144)[:, None]
        x = x[:N - i]; fx[i:i + len(x)] += x
        rows.append([bar, round(beat, 3), f"{t:.3f}", name, level, "swell" if "air" in o or callable(what) else o.get("at", "on"), n, f"{20 * np.log10(np.abs(x).max()):.1f}"])
    mix = s + fx; g = 10 ** ((M.TARGET - lufs(mix)) / 20); mix *= g; s *= g; fx *= g
    mix, cut, sec = hold(mix, M.MIX_PEAK); print(f"cues {len(CUES)}  mix {lufs(mix):.2f} LUFS {true_peak(mix):.2f} dBTP (peaks held by at most {-cut:.1f} dB for {sec:.2f} s)  song {lufs(s):.2f}  effects in mix {lufs(fx):.2f} LUFS")
    e, cut, sec = hold(fx * 10 ** ((M.FX_ONLY_LUFS - lufs(fx)) / 20), M.FX_ONLY_PEAK); print(f"effects-only {lufs(e):.2f} LUFS {true_peak(e):.2f} dBTP (peaks held by at most {-cut:.1f} dB for {sec:.2f} s)")
    sf.write(out / "mix-v3.wav", mix, SR, subtype="PCM_24"); sf.write(out / "effects-only-v3.wav", e, SR, subtype="PCM_24")
    with (out / "cues-v3.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["scene_bar", "beat", "second", "file", "level_db_vs_song", "aligned_by", "hits", "peak_dbfs"]); w.writerows(rows)
    starts = [0, 2, 5, 8, 12, 15, 21, 24, 28, 31]; q = np.concatenate([[0], np.cumsum(power(fx))]); ps = np.concatenate([[0], np.cumsum(power(s))]); print("bars   song LKFS  effects LKFS  difference")
    for a, b in list(zip(starts, starts[1:])) + [(2.2, 3.5), (15, 15.75), (28.5, 29.1)]:
        i, j = round(a * BAR * SR), min(N, round(b * BAR * SR)); u, v = -.691 + db((ps[j] - ps[i]) / (j - i)), -.691 + db((q[j] - q[i]) / (j - i)); print(f"{a}-{b}".ljust(10) + f"{u:7.1f}  {v:12.1f}  {u - v:6.1f} dB under")


if __name__ == "__main__": main()
