"""Heart-short timeline: read from the same voice layout Remotion uses (src/audio/heartDialogue.ts + heartTimings.json).

Shots/beats mirror src/heart/beats.ts so the Blender picture and the Remotion overlays/audio stay frame-locked at 30 fps.
"""
import json
import math
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(os.path.join(ROOT, 'src/audio/heartDialogue.ts')).read()
TOTAL = int(re.search(r'TOTAL_FRAMES = (\d+)', src).group(1))
LINES = [
    {'id': m.group(1), 'from': int(m.group(2)), 'to': int(m.group(3))}
    for m in re.finditer(r"id: '(\w+)'.*?fromFrame: (\d+), toFrame: (\d+)", src)
]
_L = {l['id']: l for l in LINES}
_tp = os.path.join(ROOT, 'src/audio/heartTimings.json')
T = json.load(open(_tp)) if os.path.exists(_tp) else {}


def F0(i):
    return _L[i]['from']


def F1(i):
    return _L[i]['to']


def word(i, w, default=0.5):
    """Absolute frame of the first word in line i that starts with w (case-insensitive)."""
    for x in T.get(i, {}).get('words', []):
        if re.sub(r'[^a-z]', '', x['text'].lower()).startswith(w.lower()):
            return F0(i) + x['frame']
    return int(F0(i) + default * (F1(i) - F0(i)))


def talk(f):
    for l in LINES:
        m = T.get(l['id'], {}).get('mouth')
        if m and l['from'] <= f < l['from'] + len(m):
            i = f - l['from']
            return (m[i] * 2 + (m[i - 1] if i > 0 else 0)) / 3
    return 0.0


# ---------------------------------------------------------------- shots (name, first frame)
SHOTS = [
    ('hero', 0),
    ('heroclose', F0('except') - 2),
    ('stomach', F0('stomach') - 6),
    ('muscles', F0('muscles') - 4),
    ('cinema', F0('brain') - 4),
    ('counter', F0('me') - 6),
    ('lights', F0('stop') - 2),
    ('close', F0('billion') - 8),
    ('wink', F0('how') - 2),
    ('fake', F0('coffee') - 6),
    ('fake2', F0('battery') - 4),
    ('nap', F0('nap') - 6),
    ('napside', F0('work') - 4),
    ('napwide', F0('napped') - 2),
    ('night', F0('night') - 10),
    ('nightclose', F0('faster') - 6),
    ('frantic', F0('onefifty') - 2),
    ('sky', F0('thing') - 6),
    ('king', F0('sleep') - 4),
    ('party', F0('awake') - 12),
    ('end', F0('exceptme') - 2),
]
CUTS = [s for _, s in SHOTS[1:]]


def shot(f):
    name, start = SHOTS[0]
    for n, s in SHOTS:
        if f >= s:
            name, start = n, s
    return name


def shot_range(name):
    for i, (n, s) in enumerate(SHOTS):
        if n == name:
            return s, (SHOTS[i + 1][1] if i + 1 < len(SHOTS) else TOTAL)


# ---------------------------------------------------------------- heartbeat
NIGHT = F0('night') - 10
FAST0, FAST1 = F0('faster') - 6, F0('onefifty') + 10
SLEEP = word('sleep', 'sleep', 0.6)


def bpm(f):
    if f < FAST0:
        return 75.0
    if f < FAST1:
        return 75.0 + 75.0 * min(1.0, (f - FAST0) / (FAST1 - FAST0))
    if f < SLEEP:
        return 150.0
    return 150.0 - 95.0 * min(1.0, (f - SLEEP) / 40.0)  # settles to 55


_phase = [0.0]
_cache = {}


def beat_phase(f):
    """Cumulative beats at frame f (integral of bpm)."""
    if f in _cache:
        return _cache[f]
    acc = 0.0
    for k in range(int(f)):
        acc += bpm(k) / 1800.0
    _cache[f] = acc
    return acc


def beat(f):
    """(lub, dub) pulse strengths 0..1 at frame f: lub at the start of each beat, dub ~6 frames later."""
    ph = beat_phase(f) % 1.0
    period = 1800.0 / bpm(f)
    t = ph * period  # frames into this beat
    lub = max(0.0, 1 - abs(t - 1.5) / 2.5)
    dub = max(0.0, 1 - abs(t - 6.5) / 2.5)
    return lub, dub, ph


# ---------------------------------------------------------------- easing
def clamp01(x):
    return max(0.0, min(1.0, x))


def ramp(f, a, b):
    return clamp01((f - a) / max(1, b - a))


def ease(t):
    return t * t * (3 - 2 * t)


def spring(f, at, damp=9.0, freq=2.0):
    if f < at:
        return 0.0
    t = (f - at) / 30.0
    return 1 - math.exp(-damp * t * 0.5) * math.cos(freq * math.tau * t)


def bump(f, at, dur):
    if f < at or f > at + dur:
        return 0.0
    return math.sin(math.pi * (f - at) / dur)


def blink(f, seed):
    period = 70 + (seed * 37) % 60
    return 1.0 if (f + seed * 13) % period < 3 else 0.0
