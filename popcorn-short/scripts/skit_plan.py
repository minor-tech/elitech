"""Acting for the uncut skit: reads the voices, writes per-frame poses/mouths/camera -> src/skit/plan.json + timing.json (30 fps)."""
import json, math, pathlib, subprocess, sys
import numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; A = R / 'public/assets/audio/skit'; FPS = 30
L = json.loads((R / 'src/skit/script.json').read_text())['lines']
#      gap before each line (s): shouting overlaps, silence before the turn
GAP = dict(d1=.25, d2=.12, d3=.55, d4=.18, d5=.35, d6=.40, d7=.60, d7b=.18, d8=.55)
t = 0; T = {}; mouth = {'man': {}, 'mama': {}}
for l in L:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(A / f"{l['id']}.mp3"), '-ac', '1', '-ar', '15000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    t += GAP[l['id']]; T[l['id']] = (t, t + len(x) / 15000, l['who']); f0 = round(t * FPS); e = np.array([np.sqrt((x[i:i + 500] ** 2).mean()) for i in range(0, max(1, len(x) - 499), 500)]); e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1.1)
    for i, v in enumerate(e): mouth[l['who']][f0 + i] = float(max(0, v - .08) ** .75)
    t += len(x) / 15000
END = t + 1.1; N = int(END * FPS)
st = lambda k: T[k][0]; en = lambda k: T[k][1]
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0., min(1., x)))
def track(keys, t, dur=.22):
    """hold poses, with quick eased moves (and a small overshoot) between them: keys = [(time, value)]"""
    v = np.array(keys[0][1], float)
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t >= tb: k = (t - tb) / dur; e = ease(k) + (.10 * math.sin(math.pi * min(1, max(0, (k - .6) / 1.2))) if k < 1.8 else 0); v = np.array(a, float) * (1 - e) + np.array(b, float) * e
    return v
def pick(keys, t):
    v = keys[0][1]
    for k, x in keys: v = x if t >= k else v
    return v
D = {k: st(k) for k in T}
flip = st('d5') + (en('d5') - st('d5')) * .62   # "Wewe ukalala!"
nz = lambda t, s, a: a * (math.sin(t * 1.7 + s) * .5 + math.sin(t * 3.9 + s * 2.3) * .3 + math.sin(t * 7.3 + s * 4.1) * .2)
P = []
for f in range(N):
    t = f / FPS; mm, mg = mouth['man'].get(f, 0), mouth['mama'].get(f, 0)
    if f: mm = .65 * mm + .35 * P[-1]['man']['face']['mouth']; mg = .65 * mg + .35 * P[-1]['mama']['face']['mouth']
    yM = track([(0, [.15]), (D['d1'] + .9, [.95]), (D['d3'] - .25, [1.05]), (D['d7'], [.85]), (D['d7b'] - .1, [.30]), (D['d8'] - .35, [-.04])], t)[0]
    yG = track([(0, [-.55]), (D['d2'] - .1, [-1.0]), (D['d4'] - .1, [-.45]), (D['d5'] + .3, [-.85]), (flip + .5, [-.15]), (D['d6'] - .05, [-.95]), (D['d7'] + .6, [-.75]), (D['d8'], [-.55])], t)[0]
    lnM = track([(0, [.03]), (D['d1'], [.10]), (D['d2'] - .28, [-.06]), (D['d3'], [.13]), (D['d4'], [.06]), (D['d5'], [.12]), (flip, [.17]), (D['d6'], [-.05]), (D['d7'], [-.02]), (D['d7'] + .75, [.12]), (D['d8'], [.13])], t)[0]
    lnG = track([(0, [-.02]), (D['d2'], [.20]), (D['d3'] + .4, [-.10]), (D['d4'], [.08]), (flip + .1, [-.20]), (D['d6'], [.18]), (D['d7'] + .1, [.0])], t)[0]
    hM = track([(0, [.05, 0, 0]), (D['d1'], [-.08, .06, -.1]), (D['d2'] - .28, [.02, -.06, 0]), (D['d3'], [.10, .10, 0]), (D['d5'], [.04, -.05, 0]), (flip, [.13, .08, 0]), (D['d6'], [-.05, 0, 0]), (D['d7'], [-.02, .04, 0]), (D['d7'] + .75, [.10, .10, 0]), (D['d8'], [.02, .08, 0])], t)
    hG = track([(0, [0, 0, 0]), (D['d2'], [-.10, -.10, 0]), (D['d3'] + .4, [.05, .12, .2]), (D['d4'], [-.04, .10, 0]), (D['d5'], [0, -.05, 0]), (flip + .1, [-.05, .05, .25]), (D['d6'], [-.10, -.08, 0]), (D['d7'] + .6, [.10, .10, .1])], t)
    hM = hM + [-.10 * mm + nz(t, 1, .025), nz(t, 2, .03), nz(t, 3, .04)]; hG = hG + [-.12 * mg + nz(t, 5, .03), nz(t, 6, .035), nz(t, 7, .04)]
    # arms: targets in chest space (x to their left, -y forward, z up)
    mA = track([(0, [-.22, -.05, -.42]), (D['d3'], [-.12, -.20, -.10]), (D['d5'], [-.24, -.05, -.40]), (D['d7'], [-.10, -.24, -.06]), (D['d8'], [-.12, -.30, .06])], t)
    mB = track([(0, [.30, -.40, .20]), (D['d2'] + .2, [.20, -.18, -.28]), (D['d3'], [.10, -.46, -.02]), (D['d5'], [.16, -.40, .28]), (flip, [.12, -.50, .02]), (D['d6'], [.22, -.12, -.34]), (D['d7'], [.16, -.36, .02]), (D['d7b'], [.20, -.42, .14]), (D['d7b'] + 1.4, [.10, -.44, .02]), (D['d8'], [.22, -.40, -.16])], t)
    mB = mB + [0, -.05 * mm, .05 * mm * math.sin(t * 17)]
    gA = track([(0, [-.26, -.18, .10]), (D['d2'], [-.14, -.42, .30]), (D['d3'] + .4, [-.24, -.14, -.05]), (D['d4'], [-.20, -.30, .18]), (D['d5'], [-.24, -.16, -.02]), (flip + .2, [-.22, -.10, -.34]), (D['d6'], [-.16, -.38, .28]), (D['d7'] + .5, [-.22, -.14, -.26])], t)
    gB = track([(0, [.12, -.14, -.20]), (D['d2'], [.26, -.24, -.02]), (D['d3'] + .5, [.04, -.17, .0]), (D['d5'], [.13, -.12, -.20]), (flip + .1, [.09, -.20, .20]), (D['d6'], [.30, -.22, .04]), (D['d7'] + .5, [.10, -.16, -.12])], t)
    gA = gA + [0, 0, .05 * mg * math.sin(t * 21)]
    laugh = 0
    fm = dict(mouth=min(1, mm * (.95 if t < D['d3'] else .78)), grin=float(track([(0, [0]), (D['d6'], [.45]), (D['d8'], [.55])], t)[0]) * (1 - .6 * mm), look=[float(x) for x in track([(0, [.25, 0]), (D['d1'] + .9, [0, .02]), (D['d7b'] - .1, [.02, .02]), (D['d8'] - .35, [.02, .03])], t, .1)], lid=0, brow=float(track([(0, [-1]), (D['d2'] + .3, [.3]), (D['d3'], [-.7]), (flip, [-1]), (D['d6'], [.9]), (D['d7'], [-.2]), (D['d8'], [.7])], t)[0]), wide=float(track([(0, [.3]), (D['d3'], [0]), (flip, [.6]), (D['d6'], [0]), (D['d8'], [.35])], t)[0]))
    fg = dict(mouth=max(min(1, mg), float(track([(0, [0]), (D['d1'] + .35, [.32]), (D['d2'] - .05, [0]), (D['d3'] + .55, [.22]), (D['d4'] - .05, [0]), (flip + .12, [.62]), (D['d6'] - .1, [0]), (D['d7'] + .7, [.12])], t, .12)[0])), grin=0, look=[float(x) for x in track([(0, [0, 0]), (flip + .55, [.10, .03]), (D['d6'] - .1, [0, 0])], t, .1)], lid=0, sad=float(track([(0, [0]), (flip + .3, [.8]), (D['d6'], [0]), (D['d7'] + .7, [.6])], t)[0]), brow=float(track([(0, [.9]), (D['d2'], [-1]), (D['d3'] + .4, [.8]), (flip, [1]), (D['d6'], [-.8]), (D['d7'] + .6, [.7])], t)[0]), wide=float(track([(0, [.7]), (D['d2'], [.8]), (D['d3'] + .5, [.4]), (flip + .1, [1]), (D['d6'], [.6]), (D['d7'] + .6, [.1])], t)[0]))
    for q, ph, per in ((fm, .4, 3.1), (fg, 1.7, 2.6)):
        b = (t + ph) % per
        if b < .16 and q['wide'] < .95: q['lid'] = math.sin(math.pi * b / .16)
    xM = track([(0, [-.44, .04]), (D['d3'], [-.50, -.02]), (flip, [-.49, -.04]), (D['d6'], [-.46, .02]), (D['d8'] - .4, [-.27, -.32])], t, .4); xG = track([(0, [.40, .03]), (D['d2'], [.33, -.02]), (D['d3'], [.40, .03]), (flip + .1, [.47, .06]), (D['d6'], [.33, -.02]), (D['d8'], [.44, .06])], t, .3)
    # the phone: held by someone laughing behind it; it drifts, jumps to whoever shouts, pushes in on the shock
    cm = track([(0, [.05, -3.25, 1.50, .02, 0, 1.45, 24]), (D['d2'], [.12, -2.75, 1.50, .05, 0, 1.47, 24.5]), (D['d3'] - .1, [-.05, -2.45, 1.52, -.03, 0, 1.50, 25]), (D['d5'], [.08, -2.65, 1.52, .02, 0, 1.48, 25]), (flip + .2, [.22, -2.0, 1.56, .22, 0, 1.55, 25.5]), (D['d6'] + .1, [.12, -2.55, 1.52, .04, 0, 1.49, 25]), (D['d8'] - .4, [-.10, -2.25, 1.56, -.10, -.3, 1.52, 25])], t, .5)
    sh = 1.5 if (D['d2'] < t < D['d2'] + .8 or flip < t < flip + 1.2) else 1
    j = lambda s, a: nz(t * 1.15, s, a * sh) + a * .25 * math.sin(t * 23 + s) * sh
    P.append(dict(man=dict(pos=[float(x) for x in xM], yaw=float(yM), lean=float(lnM), side=nz(t, 9, .03), bob=-.012 * mm, head=[float(x) for x in hM], face=fm, arms=[dict(to=[float(x) for x in mA], hand=pick([(0, 'fist'), (D['d3'], 'open'), (D['d5'], 'fist'), (D['d7'], 'open')], t), fwd=pick([(0, None), (D['d3'], [.2, -1, .3]), (D['d5'], None), (D['d7'], [.2, -1, .4])], t)), dict(to=[float(x) for x in mB], hand=pick([(0, 'point'), (D['d2'] + .2, 'fist'), (D['d3'], 'point'), (D['d6'], 'fist'), (D['d7'], 'open'), (D['d8'], 'point')], t), fwd=pick([(0, [.25, -1, .15]), (D['d2'] + .2, None), (D['d3'], [0, -1, 0]), (D['d5'], [0, -.5, 1]), (flip, [0, -1, -.05]), (D['d6'], None), (D['d7'], [0, -1, .4]), (D['d8'], [.1, -.35, -1])], t))]),
        mama=dict(pos=[float(x) for x in xG], yaw=float(yG), lean=float(lnG), side=nz(t, 11, .035), bob=.018 * mg * abs(math.sin(t * 13)), head=[float(x) for x in hG], face=fg, arms=[dict(to=[float(x) for x in gA], hand='fist', fwd=[-.1, -.45, -1]), dict(to=[float(x) for x in gB], hand='open', fwd=pick([(0, None), (D['d2'], [.4, -.8, .4]), (D['d3'] + .5, [-.8, -.2, .5]), (D['d5'], None), (flip + .1, [-.5, .1, 1]), (D['d6'], [.5, -.7, .5]), (D['d7'] + .5, [-.6, -.4, .1])], t))]),
        cam=dict(loc=[float(cm[0]) + j(1, .028), float(cm[1]) + j(2, .03), float(cm[2]) + j(3, .024)], tgt=[float(cm[3]) + j(4, .035), float(cm[4]), float(cm[5]) + j(5, .03)], roll=.012 + j(6, .012), lens=float(cm[6]), focus=[float(cm[3]), -.18, 1.5])))
(R / 'src/skit/plan.json').write_text(json.dumps(P)); (R / 'src/skit/timing.json').write_text(json.dumps(dict(frames=N, lines={k: [round(v[0], 3), round(v[1], 3)] for k, v in T.items()}, flip=round(flip, 3)), indent=1)); print('frames', N, 'sec', round(N / FPS, 1), {k: [round(x, 2) for x in v[:2]] for k, v in T.items()}, 'flip', round(flip, 2))
