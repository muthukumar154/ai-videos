#!/usr/bin/env python3
"""Builds the sound of the 60 s showreel: audio/mix.wav, audio/effects-only.wav and audio/cues.csv.

  work/.venv/bin/python audio/make_sound.py                 (run in the showreel-2026 folder)
  work/.venv/bin/python audio/make_sound.py --offset 0.069  cut the song where README.md put its bar lines

SONG_OFFSET: bar i of the song starts at SONG_OFFSET + i * 60/31 s. Measured on the drum attacks it is 0.000 s.
README.md says 0.069, which is where the low end of the kick swells, not where the drum is struck.
A cue is (scene bar, beat, file, level, options). Level = loudest 50 ms of the effect against the song
around it, both K-weighted. The attack or the loudest point of the sound falls on the beat, not the file start."""
import argparse, csv, pathlib, subprocess
import numpy as np, librosa, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt, lfilter, resample_poly
A = pathlib.Path(__file__).resolve().parent
SR = 48000; BAR = 60 / 31; BEAT = BAR / 4; N = 60 * SR
SONG_OFFSET = 0.0
CUTS = [(0, 2, 6), (2, 21, 8), (21, 24, 41), (24, 29, 119), (29, 31, 124)]  # reel bar from, to, song bar
XF = 0.015; GUARD = 0.002   # joins: 15 ms crossfade that ends 2 ms before the downbeat, so its attack stays whole
FADE = 1.5; TARGET = -14.0; MIX_PEAK = -1.4; FX_ONLY_LUFS = -19.0; FX_ONLY_PEAK = -2.0; SEED = 2026
CAP = (-7, -10)               # highest sample of a big hit and of any other effect, dBFS before the final gain

# (scene bar, beat, file, level dB, options)  at: "on" attack, "peak" loudest point.
CUES = [
 # 0 hook
 (0, .10, "notification-attention-soft.wav", -3, dict(speed=.97)),
 (0, 1.6, "fs-447909-keyboard-typing.ogg", -9, dict(until=2.95, lp=5000)),
 (0, 3.0, "low-bubble-pop.wav", -3, {}),
 (0, 3.5, "impactsoft-medium-001.ogg", -6, dict(speed=1.5, pan=-.15)), (0, 3.85, "impactsoft-medium-001.ogg", -6, dict(speed=1.7, pan=.15)), (0, 4.2, "impact-medium-soft.wav", -4, dict(speed=.973)),
 (0, 7.93, "riser-1s-soft.wav", -3, dict(at="peak", until=8.05)),
 # 2 name, first drop
 (2, 0, "cinematic-slam-big.wav", 1, {}), (2, 0, "deep-sub-drop.wav", -4, dict(skip=.25, dur=.75, fin=.05)),
 (2, 1.3, "airy-sweep.wav", -7, dict(at="peak", lp=2000, until=2.6, fout=.15)),
 (2, 3.25, "mechanical-shutter-light.wav", -5, {}),
 (2, 3.5, "whoosh-medium-soft.wav", -7, dict(at="peak", lp=4000)),
 (2, 4.6, "impact-deep-soft.wav", -3, dict(speed=1.096)),
 (2, 7.75, "whoosh-for-whip-zoom.wav", -5, dict(at="peak", lp=3000, until=8.9, fout=.2)),
 (2, 8.35, "light-switch-click.wav", -4, {}), (2, 9.0, "impactsoft-medium-000.ogg", -2, {}),
 (2, 11.9, "reverse-whoosh-medium-soft.wav", -5, dict(at="peak", until=12.05)),
 # 5 connectors: eight plugs, eight different clicks
 (5, 1, "mechanical-switch-light.wav", -3, dict(top=-7, pan=-.4)), (5, 2, "click-latch-medium.wav", -4, dict(top=-7, pan=.4)),
 (5, 3, "light-switch-click.wav", -4, dict(top=-7, pan=-.3, speed=.9)), (5, 4, "mechanical-latch-light.wav", -4, dict(at="peak", top=-7, pan=.3, speed=1.008)),
 (5, 5, "toggle-switch.wav", -4, dict(top=-7, pan=-.2)), (5, 6, "click-snap-medium.wav", -4, dict(top=-7, pan=.35)),
 (5, 7, "lock-01.ogg", -5, dict(top=-7, pan=-.35, lp=7000)), (5, 8, "metallatch.ogg", -4, dict(top=-7, pan=.1, lp=7000, speed=.9)),
 (5, 11.85, "move-zoom-in.wav", -6, dict(at="peak", until=12.05)),
 # 8 automations
 (8, 2.7, "wind.m4a", -10, dict(air=(0, 5.4), lp=1800, hp=120)),
 (8, 5.9, "air-whoosh.wav", -7, dict(at="peak", lp=3500, speed=.7)),
 (8, 6.7, "confirmation-001.wav", -5, dict(speed=1.122)),
 (8, 10.9, "plastic-swipe-whoosh.wav", -6, dict(at="peak", pan=.2)),
 (8, 11.7, "soft-ui-tap.wav", -4, dict(speed=1.126)),
 (8, 15.92, "reverse-whoosh-long-soft.wav", -5, dict(at="peak", until=16.05)),
 # 12 web apps
 (12, .0, "foley-paper-slide.wav", -5, dict(at="peak", pan=-.3)), (12, .45, "impactsoft-heavy-000.ogg", -3, dict(pan=-.2)),
 (12, 3.9, "fast-cloth-whoosh.wav", -5, dict(at="peak", pan=.3)), (12, 4.45, "impactsoft-medium-001.ogg", -3, dict(pan=.2)),
 (12, 7.9, "foley-card-slide.wav", -5, dict(at="peak")), (12, 8.4, "card-place-2.wav", -5, {}),
 (12, 8.9, "pop-medium-bubble.wav", -5, dict(pan=-.3)), (12, 9.3, "pop-medium-bubble.wav", -5, dict(pan=.3, speed=1.12)),
 (12, 11.92, "reverse-whoosh.wav", -6, dict(at="peak", until=12.05, lp=3000)),
 # 15 hotel agent
 (15, .8, "whoosh-medium-soft.wav", -6, dict(at="peak", speed=.7, lp=3000)),
 (15, 1.2, "fs-323432-typing.ogg", -9, dict(until=2.3, hp=250, lp=6000)),
 (15, 2.4, "swish-soft.wav", -4, dict(at="peak", pan=.2)),
 (15, 4, "card-place-1.wav", -3, dict(at="peak", skip=.1, fin=.01, pan=-.1)), (15, 7.8, "low-bubble-pop.wav", -4, dict(speed=1.1)),
 (15, 9.6, "soft-ui-tap.wav", -2, dict(speed=1.502)), (15, 10.4, "swipe-fast-soft.wav", -5, dict(at="peak", pan=.2)),
 (15, 11.6, "confirm-ui-chime.wav", -3, dict(speed=.919)),
 (15, 12.05, "swipe-medium-soft.wav", -6, dict(at="peak", pan=-.3)), (15, 12.9, "foley-card-slide.wav", -6, dict(at="peak", speed=1.1)), (15, 13.75, "swipe-medium-soft.wav", -6, dict(at="peak", pan=.3, speed=.88)),
 (15, 16.8, "tick-001.wav", -6, dict(pan=-.4, speed=.9)), (15, 17.2, "click-latch-medium.wav", -6, dict(pan=-.2, speed=1.1)), (15, 17.6, "tick-001.wav", -6, dict()),
 (15, 18.0, "mechanical-switch-light.wav", -6, dict(pan=.2, speed=1.1)), (15, 18.4, "impactsoft-medium-000.ogg", -4, dict(pan=.4, speed=1.1)),
 (15, 20.15, "airy-sweep.wav", -6, dict(at="peak", speed=1.3, lp=2500, until=21.1, fout=.2)),
 (15, 21.6, "notification-attention-soft.wav", -4, dict(speed=1.455)), (15, 22.3, "short-pop.wav", -5, dict(speed=.941)),
 (15, 23.92, "reverse-whoosh-long-strong.wav", -6, dict(at="peak", until=24.05, lp=5000)),
 # 21 answers from files, quiet
 (21, 3.95, "wind.m4a", -9, dict(air=(2.2, 5.7), lp=1600, hp=150, skip=5)), (21, 4.0, "GRAINS data-tick.wav", -3, dict(span=(2.4, 5.6), n=36)),
 (21, 5.6, "shimmer-long-soft.wav", -6, dict(speed=1.123)),
 (21, 6.1, "soft-ui-tap.wav", -6, dict(speed=1.502, pan=-.2)), (21, 7.7, "soft-ui-tap.wav", -6, dict(speed=2.252)), (21, 9.3, "soft-ui-tap.wav", -6, dict(speed=3.004, pan=.2)),
 # 24 tools, second drop. Tiles already land around the cut
 (24, -.5, "click-snap-medium.wav", -6, dict(pan=-.3)),
 (24, 0, "cinematic-drum-big.wav", 0, {}), (24, 0, "bass-sub-drop-medium.wav", -3, dict(fout=.6, dur=1.4)),
 (24, .6, "kenney-interface-click-001.ogg", -6, dict(pan=.3, hp=150)),
 (24, 3.85, "air-whoosh.wav", -6, dict(at="peak", lp=5000)), (24, 4.65, "toggle-switch.wav", -6, dict(pan=.3, speed=1.1)), (24, 5.15, "kenney-interface-select-001.ogg", -7, dict(pan=-.3, speed=.9)),
 (24, 7.85, "fast-cloth-whoosh.wav", -6, dict(at="peak", speed=.9)), (24, 8.65, "mechanical-latch-light.wav", -6, dict(at="peak", pan=-.3)), (24, 9.15, "light-switch-click.wav", -6, dict(pan=.3, speed=1.1)),
 (24, 11.85, "plastic-swipe-whoosh.wav", -6, dict(at="peak", speed=.9)), (24, 12.65, "click-latch-medium.wav", -6, dict(pan=.25)), (24, 13.15, "impactsoft-medium-001.ogg", -4, dict(pan=-.25, speed=1.1)),
 (24, 15.6, "move-zoom-out.wav", -6, dict(at="peak", speed=.8)),
 # 28 end
 (28, 1.6, "fairy-dust-shimmer.wav", -9, dict(at="mid", skip=2.2, dur=1.5, fin=.5, fout=.5, lp=5000)),
 (28, 2.6, "boom-hit-soft.wav", -2, dict(speed=.838)), (28, 3.0, "impactsoft-heavy-000.ogg", -3, dict(speed=1.07)),
 (28, 3.5, "pop-medium-bubble.wav", -6, dict(speed=.94)), (28, 4.0, "short-pop.wav", -6, dict(speed=.941)), (28, 4.4, "glockenspiel-chime.wav", -7, dict(speed=.886, lp=6000)),
]


def flt(x, f, kind): return sosfiltfilt(butter(2, f, kind, fs=SR, output="sos"), x, axis=0)
def kw(x):
    """BS.1770 K-weighting at 48 kHz."""
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], x, axis=0)
def db(p): return 10 * np.log10(np.maximum(p, 1e-12))
def power(x): return (kw(x) ** 2).sum(1)
def loudest(x, w=.05):
    n = int(w * SR); p = np.concatenate([[0], power(x), np.zeros(n)]); c = np.cumsum(p); return db((c[n:] - c[:-n]).max() / n)
def ramp(n): return np.sin(np.linspace(0, np.pi / 2, max(n, 1))) ** 2
def load(name):
    if name.endswith(".m4a"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(A / name), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    y, sr = librosa.load(A / name, sr=None, mono=False); y = np.atleast_2d(y)
    y = y[:2] if len(y) > 1 else np.vstack([y, y]); return librosa.resample(y, orig_sr=sr, target_sr=SR).T if sr != SR else y.T
def true_peak(x): return 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-12)
def lufs(x):
    p = power(x); n = int(.4 * SR); c = np.concatenate([[0], np.cumsum(p)]); i = np.arange(0, len(p) - n + 1, n // 4); b = (c[i + n] - c[i]) / n
    b = b[-.691 + db(b) > -70]; return -.691 + db(b[-.691 + db(b) > -.691 + db(b.mean()) - 10].mean())

def hold(x, top):
    """Turns the sound down for about 20 ms wherever its true peak would pass top. Returns the sound and the largest cut in dB."""
    w = int(.01 * SR); pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); gain = np.minimum(1, 10 ** (top / 20) / np.maximum(maximum_filter1d(pk, 2 * w + 1), 1e-9))
    return x * uniform_filter1d(gain, w)[:, None], 20 * np.log10(gain.min()), (gain < 1).mean() * 60


def song(offset):
    src = load("deep-urban.mp3"); out = np.zeros((N, 2)); xf = int(XF * SR); g = int(GUARD * SR); last = None
    for a, b, s in CUTS:
        joined = last is not None and s != last; last = s + b - a   # nothing to join when the song simply runs on
        r0, r1 = round(a * BAR * SR), min(N, round(b * BAR * SR)); s0 = round((offset + s * BAR) * SR)
        pre = xf + g if joined else 0
        if joined: out[r0 - g:r0] = 0; w = np.linspace(0, np.pi / 2, xf)[:, None]; out[r0 - pre:r0 - g] *= np.cos(w)
        part = src[s0 - pre:s0 + r1 - r0].copy()
        if joined: part[:xf] *= np.sin(w)
        out[r0 - pre:r0 - pre + len(part)] += part
    n = int(.008 * SR); out[:n] *= ramp(n)[:, None]; n = int(FADE * SR); out[-n:] *= ramp(n)[::-1, None]
    return out


def sound(name, o, start, rng):
    """One effect, ready to place: samples and the index that belongs on the beat."""
    if name.startswith("GRAINS"):   # a cloud of tiny ticks on the notes A C D E G
        g = load(name.split()[1]); a, b = o["span"]; L = int((b - a) * BEAT * SR); x = np.zeros((L + 4800, 2)); notes = [1760, 2093, 2349.3, 2637, 3136, 3520]
        for u in np.sort(rng.beta(1.6, 1.6, o["n"])):
            v = rng.choice(notes) / 2015; q = np.column_stack([np.interp(np.arange(0, len(g) - 1, v), np.arange(len(g)), g[:, c]) for c in (0, 1)])
            p = rng.uniform(-.7, .7); i = int(u * L); q *= rng.uniform(.35, 1) * np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]); x[i:i + len(q)] += q
        return x, int(L / 2)
    x = load(name)
    if v := o.get("skip"): x = x[int(v * SR):]
    if v := o.get("speed"): t = np.arange(0, len(x) - 1, v); x = np.column_stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)])
    if "air" in o:
        a, b = o["air"]; L = int((b - a) * BEAT * SR)
        while len(x) < L: x = np.concatenate([x, x[::-1]])
        x = x[:L] * (np.sin(np.linspace(0, np.pi, L)) ** 1.3)[:, None]
    if v := o.get("dur"): x = x[:int(v * SR)]
    k = int(o.get("fin", .001) * SR); x[:k] *= ramp(k)[:, None]; k = min(int(o.get("fout", .02) * SR), len(x) // 2); x[-k:] *= ramp(k)[::-1, None]
    x = np.concatenate([np.zeros((960, 2)), x, np.zeros((2400, 2))])
    x = flt(x, o.get("hp", 30), "high"); x = flt(x, o.get("lp", 9000), "low")
    m = np.abs(x).max(1); e = np.convolve((x ** 2).sum(1), np.ones(480) / 480, "same")
    hit = {"on": int(np.argmax(m > .25 * m.max())), "peak": int(e.argmax()), "mid": len(x) // 2}["mid" if "air" in o else o.get("at", "on")]
    if "until" in o: x = x[:hit + int((o["until"] - start) * BEAT * SR)]
    k = 96; x[:k] *= ramp(k)[:, None]; k = min(int(o.get("fout", .02) * SR), len(x) // 2); x[-k:] *= ramp(k)[::-1, None]
    p = o.get("pan", 0); return x * np.array([min(1, 1 - p), min(1, 1 + p)]), hit


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offset", type=float, default=SONG_OFFSET); ap.add_argument("--out", default=str(A)); o = ap.parse_args()
    out = pathlib.Path(o.out); rng = np.random.default_rng(SEED)
    s = song(o.offset); s *= 10 ** ((TARGET - lufs(s)) / 20); ps = np.concatenate([[0], np.cumsum(power(s))])
    fx = np.zeros((N, 2)); rows = []
    for bar, beat, name, level, opt in CUES:
        t = bar * BAR + beat * BEAT; x, hit = sound(name, opt, beat, rng); at = round(t * SR)
        a, b = max(0, at - SR // 2), min(N, at + SR // 2)
        if (bar, beat) in ((2, 0), (24, 0)): a, b = at, at + int(BAR * SR)   # the drops: against the bar that starts here
        near = db((ps[b] - ps[a]) / (b - a)); x = x * 10 ** ((near + level - loudest(x)) / 20); i = at - hit
        top = opt.get("top", CAP[0] if level >= 0 else CAP[1]); x *= min(1, 10 ** ((top - 20 * np.log10(np.abs(x).max())) / 20))
        if i < 0: x = x[-i:].copy(); i = 0; x[:144] *= ramp(144)[:, None]
        x = x[:N - i]; fx[i:i + len(x)] += x
        rows.append([bar, beat, f"{t:.3f}", name.split()[-1], level, "swell" if "air" in opt or "span" in opt else opt.get("at", "on"), f"{20 * np.log10(np.abs(x).max()):.1f}"])
    mix = s + fx; g = 10 ** ((TARGET - lufs(mix)) / 20); mix *= g; s *= g; fx *= g
    print(f"offset {o.offset}  cues {len(CUES)}  mix {lufs(mix):.2f} LUFS {true_peak(mix):.2f} dBTP  song {lufs(s):.2f} LUFS {true_peak(s):.2f} dBTP  effects in mix {lufs(fx):.2f} LUFS {true_peak(fx):.2f} dBTP")
    mix, cut, sec = hold(mix, MIX_PEAK); print(f"mix peaks held at {MIX_PEAK} dBTP by at most {-cut:.1f} dB for {sec:.2f} s: now {lufs(mix):.2f} LUFS {true_peak(mix):.2f} dBTP")
    sf.write(out / "mix.wav", mix, SR, subtype="PCM_24")
    # effects alone: the same balance, louder, with peak control on the few big hits only
    e, cut, sec = hold(fx * 10 ** ((FX_ONLY_LUFS - lufs(fx)) / 20), FX_ONLY_PEAK)
    print(f"effects-only {lufs(e):.2f} LUFS {true_peak(e):.2f} dBTP, peaks held by at most {-cut:.1f} dB for {sec:.2f} s"); sf.write(out / "effects-only.wav", e, SR, subtype="PCM_24")
    with (out / "cues.csv").open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["scene_bar", "beat", "second", "file", "level_db_vs_song", "aligned_by", "peak_dbfs"]); w.writerows(sorted(rows, key=lambda r: float(r[2])))
    print("\nscene  song LKFS  effects LKFS  difference"); starts = [0, 2, 5, 8, 12, 15, 21, 24, 28, 31]
    q = np.concatenate([[0], np.cumsum(power(fx))]); ps = np.concatenate([[0], np.cumsum(power(s))])
    for a, b in zip(starts, starts[1:]):
        i, j = round(a * BAR * SR), min(N, round(b * BAR * SR)); u, v = -.691 + db((ps[j] - ps[i]) / (j - i)), -.691 + db((q[j] - q[i]) / (j - i)); print(f"{a:5}  {u:9.1f}  {v:12.1f}  {u - v:6.1f} dB under")


if __name__ == "__main__": main()
