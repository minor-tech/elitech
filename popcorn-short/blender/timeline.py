"""The matatu timeline, read from the same voice layout Remotion uses (src/audio/matatuDialogue.ts + matatuTimings.json).

Beats mirror src/matatu/Scene.tsx so picture (Blender) and overlays/audio (Remotion) stay frame-locked at 30 fps.
"""
import json
import math
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(os.path.join(ROOT, 'src/audio/matatuDialogue.ts')).read()
TOTAL = int(re.search(r'TOTAL_FRAMES = (\d+)', src).group(1))
LINES = [
    {'id': m.group(1), 'who': m.group(2), 'from': int(m.group(3)), 'to': int(m.group(4))}
    for m in re.finditer(r"id: '(\w+)', character: '(\w+)'.*?fromFrame: (\d+), toFrame: (\d+)", src)
]
_L = {l['id']: l for l in LINES}
T = json.load(open(os.path.join(ROOT, 'src/audio/matatuTimings.json')))


def L(i):
    return _L[i]['from'], _L[i]['to']


def talk(f, who):
    for l in LINES:
        if l['who'] != who:
            continue
        m = T.get(l['id'], {}).get('mouth')
        if m and l['from'] <= f < l['from'] + len(m):
            i = f - l['from']
            return (m[i] * 2 + (m[i - 1] if i > 0 else 0)) / 3
    return 0.0


f0 = lambda i: L(i)[0]  # noqa: E731
f1 = lambda i: L(i)[1]  # noqa: E731
B = dict(
    slaps=(f0('nostop') - 6, f0('nostop') + 2),
    body1=f0('letout') - 8,
    knocks=(f0('letout') - 4, f0('letout') + 8, f0('openup'), f0('openup') + 10, f0('openup') + 20),
    pothole1=f0('oof') - 26,
    body2=f0('oof') - 8,
    cabin2=f0('shaking') - 10,
    body3=f0('gas') - 10,
    scan=(f0('solid') - 8, f0('solid') + 6),
    stamp=f0('solid') + 8,
    cabin3=f0('oneminute') - 10,
    body4=f0('wait') - 10,
    calm=(f0('wait'), f1('wave')),
    cabin4=f0('holdon') - 8,
    jump=f1('holdon') + 2,
    body5=f0('never') - 6,
    burst=f1('cant') + 2,
    cabin5=f0('stopnow') - 52,
    end=f1('sasa') + 8,
)
B['hit1'] = B['pothole1'] + 6
B['land'] = B['jump'] + 22
B['turn'] = B['cabin5'] + 6
SHOTS = [(0, 'cabin'), (B['body1'], 'body'), (B['pothole1'], 'cabin'), (B['body2'], 'body'), (B['cabin2'], 'cabin'), (B['body3'], 'body'),
         (B['cabin3'], 'cabin'), (B['body4'], 'body'), (B['cabin4'], 'cabin'), (B['body5'], 'body'), (B['cabin5'], 'cabin')]


def shot(f):
    s = 'cabin'
    for at, k in SHOTS:
        if f >= at:
            s = k
    return s


def frames(kind):
    return [f for f in range(TOTAL) if shot(f) == kind]


# ---------------------------------------------------------------- easing helpers
def clamp01(x):
    return max(0.0, min(1.0, x))


def ramp(f, a, b):
    return clamp01((f - a) / max(1, b - a))


def ease(t):
    return t * t * (3 - 2 * t)


def spring(f, at, damp=10.0, freq=2.2):
    """Overshooting 0→1 spring starting at frame `at` (30 fps)."""
    if f < at:
        return 0.0
    t = (f - at) / 30.0
    return 1 - math.exp(-damp * t * 0.5) * math.cos(freq * math.tau * t)


def bump(f, at, dur):
    """0→1→0 pulse."""
    if f < at or f > at + dur:
        return 0.0
    return math.sin(math.pi * (f - at) / dur)


def blink(f, seed):
    period = 70 + (seed * 37) % 60
    return 1.0 if (f + seed * 13) % period < 3 else 0.0
