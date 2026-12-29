#!/usr/bin/env python3
"""Sound for version 2, "One minute": audio/mix-v2.wav, audio/effects-only-v2.wav, audio/cues-v2.csv.

  work/.venv/bin/python audio/make_sound_v2.py      (run in the showreel-2026 folder)

Same song cut, levels and measuring as make_sound.py, which it imports and does not change.
A cue is (scene bar, beat, sound, level dB, options). A sound is a file name, a list of layers
(file, speed, gain dB) that make one heavy hit, or a texture: many tiny hits treated as one sound.
Extra options: since = beat where it may start, top = highest sample in dBFS."""
import argparse, csv, pathlib, sys
sys.dont_write_bytecode = True
import numpy as np, soundfile as sf
import make_sound as M
from make_sound import SR, N, BAR, BEAT, A, db, power, loudest, lufs, ramp, true_peak, hold
NOTE = dict(A5=880, C6=1046.5, D6=1174.7, E6=1318.5, G6=1568, A6=1760, C7=2093, D7=2349.3, E7=2637, G7=3136, A7=3520)
PITCH = {"crisp-block-click.wav": 1161, "76-highwoodblock.wav": 1541, "77-lowwoodblock.wav": 1563, "data-tick.wav": 2015, "mechanical-latch-light.wav": 1745,
         "mechanical-shutter-light.wav": 1653, "click-latch-medium.wav": 2222, "click-snap-medium.wav": 2187, "mechanical-switch-light.wav": 1719}   # measured, Hz
def tune(name, note): return NOTE[note] / PITCH[name]


def plugs(rng):   # 40 plugs, one every .15 beat, tuned to A C D E G, position and sound in mixed order
    names = [n for n in PITCH if n.startswith(("data", "mech", "click"))]; pan = rng.permutation(np.linspace(-.75, .75, 40))
    return [(14.6 + .15 * k, n, tune(n, rng.choice(["A6", "C7", "D7", "E7"])), rng.uniform(-5, 0), pan[k]) for k in range(40) for n in [names[rng.integers(len(names))]]]
def thuds(rng): return [(b, n, v, g, p) for b, n, v, g, p in zip(np.linspace(-.35, 1.35, 9) + rng.uniform(-.05, .05, 9), ["impactplank-medium-000.ogg", "stones-01.ogg", "impactplank-medium-001.ogg"] * 3, rng.uniform(.55, .85, 9), np.linspace(-8, 0, 9), rng.uniform(-.7, .7, 9))]
def clatter(rng):   # blocks fly up, then more and more of them find their place
    t = np.sort(9.5 + 2.1 * rng.beta(1.7, 1.2, 46)); names = ["stones-02.ogg", "sfx100v2-stones-01.ogg", "crisp-block-click.wav", "impactplank-medium-000.ogg", "wood-hit-01.ogg", "76-highwoodblock.wav"]
    return [(b, names[rng.integers(len(names))], rng.uniform(1.1, 1.9), rng.uniform(-9, -1), rng.uniform(-.7, .7)) for b in t]
def lights(rng): return [(4.2 + .2 * k, ["light-switch-click-off.wav", "mechanical-switch-light.wav", "light-switch-click.wav"][k % 3], .9 + .02 * k, [-1, 0, -2][k % 3], -.6 + 1.2 * (k % 5) / 4) for k in range(15)]
def pages(rng): return [(b, n, rng.uniform(.8, 1.3), rng.uniform(-8, 0), rng.uniform(-.7, .7)) for b, n in zip(np.linspace(.05, 3.6, 13) + rng.uniform(-.1, .1, 13), ["book-page-flip.wav", "paper-01.ogg", "paper-flutter.wav", "foley-paper-slide.wav"] * 4)]
def slam(v): return [("impactplank-medium-001.ogg", .62 * v, 0), ("impactmetal-heavy-001.ogg", .42 * v, -8), ("impactwood-heavy-000.ogg", .8 * v, -2), ("stones-01.ogg", .7 * v, -14)]

CUES = [
 # 0 one guest, one minute
 (0, .1, "notification-attention-soft.wav", -3, dict(speed=.97)),
 (0, 2.1, "breath-whoosh.wav", -7, dict(at="peak", since=1.3, until=2.95, fout=.12, lp=3500)),
 (0, 3.4, "impact-medium-soft.wav", -3, dict(speed=.973)),
 (0, 4.4, [("impact-deep-soft.wav", 1.096, 0), ("impactplank-medium-001.ogg", .7, -8)], -3, dict(top=-8)),
 (0, 7.93, "abstract-movement-riser.wav", -3, dict(at="peak", since=6.1, until=8.05, lp=5000)),
 *[(0, t / BEAT, "time-clock.wav", -9, dict(dur=.12, speed=v, pan=.15)) for t, v in ((1, 1), (2, .93), (3, 1))],
 # 2 first drop: the message knocks five giant letters flat
 (2, 0, "cinematic-slam-big.wav", 0, {}), (2, 0, "deep-sub-drop.wav", -4, dict(skip=.25, dur=.75, fin=.05)),
 *[(2, 1.25 + i, slam(v), -1, dict(hp=85, lp=6000, pan=p, top=-7)) for i, (v, p) in enumerate(((1, -.3), (.93, -.15), (1.06, 0), (.89, .15), (.8, .3)))],
 (2, 10.2, "big-whoosh-swipe.wav", -6, dict(at="peak", since=9.3, until=11.4, fout=.25, lp=4000)),
 (2, 17.5, plugs, -5, dict(top=-9)),
 (2, 23.93, "reverse-whoosh-long-strong.wav", -5, dict(at="peak", since=22.1, until=24.05, lp=5000)),
 # 8 the city
 (8, .6, "bass-rumble-medium.wav", -3, dict(air=(-.5, 2.0), hp=35, lp=900)), (8, .5, thuds, -4, dict(lp=3000, top=-9)),
 (8, 3, "wind.m4a", -9, dict(air=(.9, 5.2), lp=1800, hp=120)),
 (8, 5.9, "whoosh-for-whip-zoom.wav", -4, dict(at="peak", speed=.55, since=4.5, until=7.15, fout=.3, lp=3500)),
 (8, 7.2, [("boom-hit-soft.wav", .838, 0), ("impactwood-heavy-001.ogg", .7, -6)], -3, dict(top=-8)),
 (8, 10.6, clatter, -5, dict(lp=7000, top=-9)), (8, 11.7, [("impactwood-heavy-000.ogg", .75, 0), ("bookclose.ogg", .8, -4)], -2, dict(top=-8)),
 (8, 15.92, "accelerating-cinematic-riser.wav", -4, dict(at="peak", since=14.1, until=16.05, lp=4000)),
 # 12 three pairs of doors: latch, swing, settle, then through
 *[c for b, v, thru in ((2.75, 1, (4.1, "fast-cloth-whoosh.wav", {})), (6.75, .93, (8.1, "air-whoosh.wav", dict(speed=.9, lp=4500))), (10.75, 1.07, (11.88, "reverse-whoosh-medium-soft.wav", dict(until=12.05)))) for c in (
   (12, b, "doorhdwr-short-door-latch-cs-usc.wav", -5, dict(speed=v, dur=.2)),
   (12, b + .22, "dooropen-1.ogg", -7, dict(at="peak", speed=.95 * v, lp=2500, since=b + .02, until=b + .6, fout=.08)),
   (12, b + .5, [("impactplank-medium-000.ogg", .8 * v, 0), ("door-close-1.wav", v, -14)], -5, {}),
   (12, thru[0], thru[1], -6, dict(at="peak", **thru[2])))],
 # 15 the hotel
 (15, .4, "whoosh-medium-soft.wav", -5, dict(at="peak", speed=.7, lp=3500)),
 (15, 3.7, "swipe-medium-soft.wav", -6, dict(at="peak", speed=.7)), (15, 4.2, "bell-ding.wav", -4, dict(speed=1.013)),
 (15, 5.6, lights, -5, dict(top=-10)),
 (15, 8.5, "plastic-swipe-whoosh.wav", -6, dict(at="peak", speed=.55, lp=3500)),
 (15, 9.4, "card-place-2.wav", -4, dict(pan=.1)), (15, 9.85, "bamboo-swing-transition.wav", -9, dict(at="peak", speed=.8, lp=3000, pan=-.1)),
 (15, 13.1, [("book-place.wav", .85, 0), ("impactwood-heavy-001.ogg", 1.1, -5)], -3, {}), (15, 13.2, "confirm-ui-chime.wav", -6, dict(speed=.919)),
 (15, 16.3, "move-zoom-out.wav", -5, dict(at="peak", speed=.7)),
 *[(15, 16.8 + .5 * i, n, -5, dict(speed=tune(n, k), pan=-.4 + .2 * i, top=-8)) for i, (n, k) in enumerate((("mechanical-switch-light.wav", "A6"), ("click-snap-medium.wav", "C7"), ("click-latch-medium.wav", "D7"), ("mechanical-switch-light.wav", "E7"), ("click-snap-medium.wav", "G7")))],
 (15, 20.2, "pop-medium-bubble.wav", -4, dict(pan=-.2)), (15, 21.5, "low-bubble-pop.wav", -2, dict(pan=.2)),
 (15, 23.92, "reverse-whoosh-long-soft.wav", -4, dict(at="peak", since=22.5, until=24.05)),
 # 21 quiet: a storm of pages
 (21, 1.9, "paper-flutter-2.wav", -8, dict(air=(-.1, 4.1), lp=5000, hp=150)), (21, 1.9, pages, -5, dict(lp=6000)),
 (21, 5.5, "reverse-whoosh.wav", -5, dict(at="peak", speed=.55, since=3.3, until=5.6, lp=3000)),
 (21, 5.6, "confirmation-001.wav", -4, dict(speed=1.122, lp=4000)),
 *[(21, b, [("book-place.wav", v, 0), ("impactwood-heavy-001.ogg", 1.3 * v, -6)], -4, dict(pan=p)) for b, v, p in ((6.5, .9, -.2), (7.75, 1.0, 0), (9.0, 1.13, .2))],
 (21, 11.5, "swish-soft.wav", -6, dict(at="peak", speed=.5, lp=3000)),
 # 24 second drop: 32 dominoes
 (24, 0, "cinematic-drum-big.wav", 0, {}), (24, 0, "bass-sub-drop-medium.wav", -4, dict(fout=.4, dur=.9)),
 (24, .35, [("wood-hit-01.ogg", .8, 0), ("impactplank-medium-000.ogg", .9, -3)], -2, dict(top=-8)),
 *[(24, b, n, -4 if min(b % 1, 1 - b % 1) < .15 else -7, dict(speed=tune(n, list(NOTE)[i * 6 // 32]), pan=.6 * np.sin(i * .42), top=-8 if min(b % 1, 1 - b % 1) < .15 else -10.5))
   for i in range(32) for b, n in [((i + 1.65) / 2.12, ("76-highwoodblock.wav", "crisp-block-click.wav", "77-lowwoodblock.wav")[i % 3])]],
 (24, 15.7, [("metal-button-press2.wav", .7, 0), ("impact-deep-soft.wav", 1.096, -2), ("click-latch-medium.wav", .6, -8)], 0, dict(top=-7)),
 # 28 end
 (28, .0, "shimmer-long-soft.wav", -6, dict(speed=1.123)), (28, .3, "low-bubble-pop.wav", -3, dict(speed=1.1)),
 (28, 3.4, [("boom-hit-soft.wav", .838, 0), ("impactplank-medium-001.ogg", .7, -4)], -3, dict(top=-8)), (28, 3.8, [("boom-hit-soft.wav", .75, 0), ("impactplank-medium-000.ogg", .62, -3)], -2, dict(top=-8)),
 (28, 4.2, "wood-hit-01.ogg", -7, dict(lp=4000)), (28, 4.7, "pop-medium-bubble.wav", -6, dict(pan=-.3)), (28, 4.9, "glockenspiel-chime.wav", -7, dict(speed=.886, lp=6000)), (28, 5.5, "pop-medium-bubble.wav", -6, dict(pan=.3, speed=1.12)),
]
CUES.sort(key=lambda c: c[0] * 4 + c[1])


def lay(parts, base):
    """Adds pieces (index of the attack, samples) into one sound; returns it with the index of base."""
    a = min(i for i, _ in parts); x = np.zeros((max(i + len(p) for i, p in parts) - a, 2))
    for i, p in parts: x[i - a:i - a + len(p)] += p
    return x, base - a


def build(what, o, beat, rng):
    if isinstance(what, str): x, hit = M.sound(what, o, beat, rng); name = what; n = 1
    elif isinstance(what, list):
        parts = []
        for f, v, g in what: p, h = M.sound(f, {**o, "speed": v}, beat, rng); parts.append((-h, p * 10 ** (g / 20) / np.abs(p).max()))
        x, hit = lay(parts, 0); name = " + ".join(w[0] for w in what); n = 1
    else:
        parts = []; hits = what(rng)
        for b, f, v, g, p in hits: q, h = M.sound(f, {**o, "speed": v, "pan": p}, b, rng); parts.append((round((b - beat) * BEAT * SR) - h, q * 10 ** ((g - loudest(q)) / 20)))
        x, hit = lay(parts, 0); name = f"{what.__name__}: " + " + ".join(sorted({h[1] for h in hits})); n = len(hits)
    if "since" in o:
        k = hit - int((beat - o["since"]) * BEAT * SR)
        if k > 0: x = x[k:].copy(); hit -= k
        k = max(1, int(.6 * hit)); x[:k] *= ramp(k)[:, None]
    return x, hit, name, n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--out", default=str(A)); out = pathlib.Path(ap.parse_args().out)
    rng = np.random.default_rng(M.SEED + 2); s = M.song(M.SONG_OFFSET); s *= 10 ** ((M.TARGET - lufs(s)) / 20); ps = np.concatenate([[0], np.cumsum(power(s))]); fx = np.zeros((N, 2)); rows = []
    for bar, beat, what, level, o in CUES:
        t = bar * BAR + beat * BEAT; at = round(t * SR); x, hit, name, n = build(what, o, beat, rng)
        a, b = (at, at + int(BAR * SR)) if (bar, beat) in ((2, 0), (24, 0)) else (max(0, at - SR // 2), min(N, at + SR // 2))
        x = x * 10 ** ((db((ps[b] - ps[a]) / (b - a)) + level - loudest(x)) / 20); top = o.get("top", M.CAP[0] if level >= 0 else M.CAP[1]); x *= min(1, 10 ** ((top - 20 * np.log10(np.abs(x).max())) / 20))
        i = at - hit
        if i < 0: x = x[-i:].copy(); i = 0; x[:144] *= ramp(144)[:, None]
        x = x[:N - i]; fx[i:i + len(x)] += x
        rows.append([bar, round(beat, 3), f"{t:.3f}", name, level, "swell" if "air" in o or callable(what) else o.get("at", "on"), n, f"{20 * np.log10(np.abs(x).max()):.1f}"])
    mix = s + fx; g = 10 ** ((M.TARGET - lufs(mix)) / 20); mix *= g; s *= g; fx *= g
    mix, cut, sec = hold(mix, M.MIX_PEAK); print(f"cues {len(CUES)}  mix {lufs(mix):.2f} LUFS {true_peak(mix):.2f} dBTP (peaks held by at most {-cut:.1f} dB for {sec:.2f} s)  song {lufs(s):.2f}  effects in mix {lufs(fx):.2f} LUFS")
    e, cut, sec = hold(fx * 10 ** ((M.FX_ONLY_LUFS - lufs(fx)) / 20), M.FX_ONLY_PEAK); print(f"effects-only {lufs(e):.2f} LUFS {true_peak(e):.2f} dBTP (peaks held by at most {-cut:.1f} dB for {sec:.2f} s)")
    sf.write(out / "mix-v2.wav", mix, SR, subtype="PCM_24"); sf.write(out / "effects-only-v2.wav", e, SR, subtype="PCM_24")
    with (out / "cues-v2.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(["scene_bar", "beat", "second", "file", "level_db_vs_song", "aligned_by", "hits", "peak_dbfs"]); w.writerows(rows)
    starts = [0, 2, 5, 8, 12, 15, 21, 24, 28, 31]; q = np.concatenate([[0], np.cumsum(power(fx))]); ps = np.concatenate([[0], np.cumsum(power(s))]); print("bars   song LKFS  effects LKFS  difference")
    for a, b in zip(starts, starts[1:]):
        i, j = round(a * BAR * SR), min(N, round(b * BAR * SR)); u, v = -.691 + db((ps[j] - ps[i]) / (j - i)), -.691 + db((q[j] - q[i]) / (j - i)); print(f"{a:2}-{b:<2} {u:9.1f}  {v:12.1f}  {u - v:6.1f} dB under")


if __name__ == "__main__": main()
