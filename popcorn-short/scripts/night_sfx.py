"""Synthesizes every sound in the 'same night, twice' ads (no third-party audio). python scripts/night_sfx.py"""
import pathlib, subprocess, numpy as np
from scipy.signal import butter, sosfilt
R = 44100; rng = np.random.default_rng(3)
OUT = pathlib.Path(__file__).resolve().parent.parent / 'public/assets/audio/night/fx'; OUT.mkdir(parents=True, exist_ok=True)
T = lambda d: np.arange(int(R * d)) / R
filt = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'bandpass', fs=R, output='sos'), x)
low = lambda x, f: sosfilt(butter(2, f, 'low', fs=R, output='sos'), x)
noise = lambda d: rng.normal(0, 1, int(R * d))
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / R)
def verb(x, d=1.6, mix=.3):
    ir = noise(d) * np.exp(-T(d) * 4.5 / d); ir = low(ir, 5000); n = len(x) + len(ir)
    w = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n); w /= np.abs(w).max() + 1e-9
    return np.concatenate([x, np.zeros(len(ir))]) * (1 - mix) + w * mix * np.abs(x).max()
def save(name, x, peak=.9):
    x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9) * peak; k = min(400, len(x) // 4); x[-k:] *= np.linspace(1, 0, k)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-', '-codec:a', 'libmp3lame', '-q:a', '2', str(OUT / f'{name}.mp3')], input=(x * 32767).astype('<i2').tobytes(), check=True)

t = T(.42); buzz = np.sign(np.sin(2 * np.pi * 158 * t)) * .5 + np.sin(2 * np.pi * 79 * t)
save('buzz', np.concatenate([low(buzz, 900) * np.minimum(1, np.minimum(t, .42 - t) * 60), np.zeros(int(R * .22)), low(buzz, 900) * np.minimum(1, np.minimum(t, .42 - t) * 60)]), .7)
t = T(.9); save('ding', verb((np.sin(2 * np.pi * 1318 * t) + .6 * np.sin(2 * np.pi * 1976 * t) + .25 * np.sin(2 * np.pi * 3951 * t)) * np.exp(-t * 7), .9, .25), .6)
t = T(1.6); boom = sweep(38 + 95 * np.exp(-t * 16)) * np.exp(-t * 3.0) + .35 * low(noise(1.6), 1800) * np.exp(-t * 22); save('impact', verb(np.tanh(boom * 1.8), 1.8, .28), .95)
t = T(.5); save('whoosh', filt(noise(.5), 500, 5200) * np.sin(np.pi * t / .5) ** 2, .7)
t = T(1.5); save('riser', filt(noise(1.5), 700, 9000) * (t / 1.5) ** 2.4 * .8 + sweep(180 + 900 * (t / 1.5) ** 2) * (t / 1.5) ** 2 * .35, .75)
# tape rewind: chattering, pitch climbing, then a hard stop click
d = 1.5; t = T(d); ch = (np.sin(2 * np.pi * (17 + 16 * t) * t) > -.2) * .8 + .2
rw = sweep(500 + 1900 * t / d + 260 * np.sin(2 * np.pi * 11 * t)) * .45 * ch + filt(noise(d), 1200, 7000) * .5 * ch; rw[-900:] *= np.linspace(1, 0, 900)
ck = np.zeros(int(R * .12)); ck[:260] = noise(1)[:260] * np.exp(-np.arange(260) / 50); save('rewind', np.concatenate([low(rw, 7000) * np.minimum(1, t * 14), ck * 1.4]), .75)
t = T(1.1); save('cash', verb(sum(np.where(t > a, np.sin(2 * np.pi * f * (t - a)) * np.exp(-(t - a) * 9), 0) for a, f in ((0, 1047), (.09, 1319), (.18, 1568), (.27, 2093))), 1.0, .3), .65)
t = T(.07); save('tick', filt(noise(.07), 1800, 7000) * np.exp(-t * 90), .6)
t = T(.16); save('pop', sweep(300 + 700 * np.exp(-t * 30)) * np.exp(-t * 28), .7)
# night bed: drone, slow heartbeat, crickets
d = 24; t = T(d); dr = sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in ((41.2, 1, 0), (61.7, .55, 1), (65.4, .28, 2), (82.6, .3, .5), (123.9, .10, 3))) * (.8 + .2 * np.sin(2 * np.pi * .11 * t)) + low(noise(d), 260) * .9
hb = np.zeros(len(t))
for b in np.arange(0, d - .6, 60 / 66):
    for o, a in ((0, 1), (.2, .65)):
        q = T(.24); i = int((b + o) * R); hb[i:i + len(q)] += sweep(44 + 60 * np.exp(-q * 40)) * np.exp(-q * 17) * a
cr = filt(noise(d), 4100, 4700) * (np.sin(2 * np.pi * 27 * t) > .2) * (np.sin(2 * np.pi * .9 * t) > .1)
save('night', dr * .32 + hb * 1.0 + cr * .10, .8)
# the win: 104 bpm, warm and confident. Am9 - Fmaj7 - C - G feel, sub bass, soft keys, claps
bpm = 104; bt = 60 / bpm; bars = 10; d = bars * 4 * bt; t = T(d); mus = np.zeros(len(t) + R)
def put(x, at, g=1.0): i = int(at * R); mus[i:i + len(x)] += x[:len(mus) - i] * g
nt = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [((57, 60, 64, 67, 71), 33), ((53, 57, 60, 64, 67), 29), ((48, 55, 60, 64, 67), 36), ((55, 59, 62, 67, 71), 31)]
def key(m, L): q = T(L); return (np.sin(2 * np.pi * nt(m) * q + .9 * np.sin(2 * np.pi * nt(m) * 2 * q) * np.exp(-q * 6))) * np.exp(-q * 2.1) * np.minimum(1, q * 200)
q = T(.32); K = np.tanh(sweep(46 + 120 * np.exp(-q * 38)) * np.exp(-q * 9) * 1.6); q = T(.2); C = filt(noise(.2), 900, 5200) * np.exp(-q * 24); q = T(.05); Hh = filt(noise(.05), 7000, 14000) * np.exp(-q * 80)
for b in range(bars):
    c, root = CH[b % 4]; o = b * 4 * bt
    for s in (0, 1.5, 2.75):
        for i, m in enumerate(c): put(key(m, 1.5), o + s * bt + i * .008, .085)
    for s, L in ((0, 1.3), (1.5, .45), (2, .9), (3.25, .6)):
        q = T(L * bt); put(np.tanh(1.5 * np.sin(2 * np.pi * nt(root) * q)) * np.minimum(1, q * 90) * np.minimum(1, (L * bt - q) * 40), o + s * bt, .30)
    for s in (0, 1.75, 2.5): put(K, o + s * bt, .75)
    for s in (1, 3): put(C, o + s * bt, .42)
    for s in np.arange(0, 4, .5): put(Hh, o + (s + (.07 if s % 1 else 0)) * bt, .16 if s % 1 else .10)
    for i, m in enumerate((76, 79, 83, 79)): put(key(m, .7), o + (i + .5) * bt, .05)
save('win', verb(mus[:len(t)], 1.0, .13)[:len(t)], .85)
print('sfx ok', len(list(OUT.glob('*.mp3'))))
