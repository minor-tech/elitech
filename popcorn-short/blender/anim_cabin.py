"""Animated matatu cabin: renders the 'cabin' frames of the matatu timeline as JPEGs.

blender -b --python anim_cabin.py -- OUT_DIR [START STEP [FRAMES]]
"""
import math
import os
import random
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib  # noqa: E402
import timeline as tl  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]
START = int(args[1]) if len(args) > 1 else 0
STEP = int(args[2]) if len(args) > 2 else 1
ONLY = [int(x) for x in args[3].split(',')] if len(args) > 3 else None
os.makedirs(OUT, exist_ok=True)
B = tl.B
L = tl.L

sc = lib.reset()
sc.eevee.taa_render_samples = 6
sc.eevee.use_ssr = False
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92
lib.world((0.01, 0.01, 0.03))
random.seed(3)

wall = lib.mat('wall', (0.08, 0.04, 0.12), 0.5, bump=('noise', 12, 0.1))
seat = lib.mat('seat2', (0.4, 0.01, 0.03), 0.6, bump=('noise', 40, 0.15))
chrome = lib.mat('chrome', (0.8, 0.8, 0.85), 0.12, spec=1.0)
glass = lib.mat('night', (0.01, 0.02, 0.06), 0.1, emit=((0.02, 0.04, 0.12), 0.6))
floor = lib.mat('floor', (0.03, 0.03, 0.035), 0.8)

CAB = lib.empty((0, 0, 0), 'cabin')  # the van body: jolts on potholes
lib.box((0, 1.6, 4.0), (9, 0.2, 5), wall, bevel=0.05, parent=CAB)
lib.box((0, 1.45, 4.3), (8.5, 0.05, 1.2), glass, bevel=0.02, parent=CAB)
BOK = lib.empty((0, 0, 0), 'bokeh')
BOK.parent = CAB
bokeh = []
for i in range(46):
    c = random.choice([(1, 0.75, 0.3), (1, 0.3, 0.7), (0.3, 0.8, 1), (1, 1, 0.9)])
    r = random.uniform(0.06, 0.2)
    o = lib.sphere((0, 0, 0), (r, 0.02, r), lib.mat(f'bok{i}', c, 0.5, emit=(c, random.uniform(3, 9))), BOK, segs=12, rings=6, sub=0)
    bokeh.append((o, random.uniform(-9, 9), random.uniform(3.3, 5.3), random.uniform(0.7, 1.3)))
for x in (-5.5, -1.8, 1.8, 5.5):
    lib.box((x, 1.4, 4.3), (0.18, 0.15, 1.3), wall, bevel=0.05, parent=CAB)
lib.box((0, 1.3, 6.1), (9, 0.08, 0.08), lib.mat('neonpink', (1, 0.2, 0.7), 0.3, emit=((1, 0.15, 0.65), 25)), bevel=0, parent=CAB)
lib.box((0, 1.3, 5.85), (9, 0.06, 0.04), lib.mat('neoncyan', (0.2, 0.9, 1), 0.3, emit=((0.1, 0.85, 1), 18)), bevel=0, parent=CAB)
lib.box((0, -0.8, 6.8), (9, 3, 0.2), wall, bevel=0.05, parent=CAB)
lib.tube([(-8, -1.2, 6.1), (8, -1.2, 6.1)], 0.06, chrome, CAB)
lib.box((-3.4, 1.38, 5.45), (0.9, 0.02, 0.22), lib.mat('stk1', (1, 0.85, 0.1), 0.5), bevel=0.02, parent=CAB)
lib.box((3.4, 1.38, 5.45), (0.9, 0.02, 0.22), lib.mat('stk2', (0.1, 0.9, 1), 0.4, emit=((0.1, 0.8, 1), 2)), bevel=0.02, parent=CAB)
lib.box((0, 1.2, 2.3), (6.5, 0.35, 1.3), seat, bevel=0.3, parent=CAB)
lib.box((0, 0.2, 0.75), (6.5, 1.1, 0.35), seat, bevel=0.3, parent=CAB)
for x in range(-5, 6):
    for z in (1.8, 2.8):
        lib.sphere((x * 1.1, 0.83, z), (0.08, 0.05, 0.08), lib.mat('tuft', (0.18, 0.0, 0.02), 0.5), CAB, segs=12, rings=6, sub=0)
lib.box((0, -1.5, -0.3), (10, 4, 0.3), floor, bevel=0, parent=CAB)

# ---------------------------------------------------------------- passengers
MAMA = lib.person_rig((-1.55, 0.3, 1.1), skin=(0.3, 0.16, 0.08), shirt=(0.85, 0.2, 0.55), pants=(0.35, 0.1, 0.4), wide=1.45, hat='wrap', poses=('cross', 'nose'), name='mama')
KEVO = lib.person_rig((0.75, 0.3, 1.1), skin=(0.26, 0.14, 0.07), shirt=(0.12, 0.35, 0.85), pants=(0.1, 0.12, 0.2), hat='hair', poses=('belly', 'beg', 'lap'), name='kevo')
COND = lib.person_rig((2.55, -1.3, 0.0), skin=(0.22, 0.12, 0.06), shirt=(0.95, 0.72, 0.1), pants=(0.12, 0.2, 0.4), seated=False, hat='cap', poses=('rail', 'point', 'slap'), name='conductor')
COND['rig'].rotation_euler = (0, 0, math.radians(-25))
for R in (MAMA, KEVO, COND):
    R['rig'].parent = CAB
# Kevo's sweat + blush
sweat = [lib.sphere(p, (0.07, 0.05, 0.11), lib.mat('sweat', (0.55, 0.8, 1.0), 0.05, coat=1.0), KEVO['head'], segs=12, rings=6) for p in ((-0.75, -0.3, 0.3), (0.78, -0.3, 0.42), (0.7, -0.4, -0.1))]
blush = [lib.sphere((x, -0.6, -0.15), (0.14, 0.03, 0.08), lib.mat('blush', (0.9, 0.2, 0.25), 0.5), KEVO['head'], segs=12, rings=6) for x in (-0.38, 0.38)]
# stink lines: wavy green ribbons rising from Kevo's seat
stink = []
for k in range(4):
    g = lib.empty((0, 0, 0), f'stink{k}')
    g.parent = CAB
    pts = [(0, 0, 0), (0.12, 0, 0.3), (-0.1, 0, 0.6), (0.12, 0, 0.9), (0, 0, 1.2)]
    lib.tube(pts, 0.045, lib.mat('stink', (0.4, 0.85, 0.3), 0.4, emit=((0.35, 0.8, 0.25), 1.5)), g)
    stink.append(g)

lib.area((-3, -6, 6), (0, 0, 3), 900, 5, (1.0, 0.85, 0.75))
lib.area((4, -4, 5), (1, 0, 3), 500, 3, (1.0, 0.4, 0.8))
lib.area((0, 0.5, 6.5), (0, 0, 2), 500, 6, (0.3, 0.8, 1.0))
cam = lib.camera((0.75, -10.6, 3.3), (0.75, 0, 3.1), lens=30, dof=(9.0, 9.0))
CAM0 = cam.location.copy()


def spoke(f, ids):
    return any(L(i)[0] - 4 <= f < L(i)[1] + 4 for i in ids)


def update(f):
    random.seed(f)
    ending = f >= B['cabin5']
    stopped = f >= L('sasa')[0] + 10
    # road rumble; pothole 1 = jolt; pothole 2 = airborne, then a slam
    rumble = 0 if stopped else 0.015 * math.sin(f * 1.7) + 0.01 * math.sin(f * 0.63)
    jolt = tl.bump(f, B['pothole1'], 18) * 0.5
    air = tl.bump(f, B['jump'], B['land'] - B['jump']) * 1.1
    slam = max(0.0, 1 - (f - B['land']) / 8) if B['land'] <= f < B['land'] + 8 else 0.0
    CAB.location = (0, 0, rumble + jolt + air * 0.35)
    shake = 0.12 * slam + 0.08 * tl.bump(f, B['pothole1'] + 8, 8)
    cam.location = (CAM0.x + random.uniform(-shake, shake), CAM0.y, CAM0.z + random.uniform(-shake, shake))
    # people lift off the seat more than the van (cartoon physics)
    for R, base, lag in ((MAMA, 1.1, 0.8), (KEVO, 1.1, 1.2), (COND, 0.0, 0.5)):
        R['rig'].location.z = base + jolt * lag * 0.8 + air * lag
    # the night streams past the window (stops when the van stops)
    speed = 0.0 if stopped else 0.12 * (1 - 0.7 * tl.ramp(f, L('sasa')[0] - 10, L('sasa')[0] + 10))
    for o, x0, z, sp_ in bokeh:
        x = ((x0 - f * speed * sp_ + 9) % 18) - 9
        o.location = (x, 1.4, z)

    # ---- Kevo
    kshake = 0 if ending else (0.06 if B['cabin2'] <= f < B['body3'] else 0.02)
    KEVO['rig'].location.x = 0.75 + random.uniform(-kshake, kshake)
    kt = tl.talk(f, 'kevo')
    if ending:
        lib.set_pose(KEVO, 'lap')
        lib.set_face(KEVO['F'], brows='worried', mouth='flat' if kt < 0.05 else 'o', look=(0, -0.6) if f < L('stopnow')[0] else (1, 0.2), talk=kt, sleepy=0.5)
    elif spoke(f, ('please', 'oneminute')):
        lib.set_pose(KEVO, 'beg')
        lib.set_face(KEVO['F'], brows='worried', mouth='yell', look=(1, 0.4), talk=kt, blink=tl.blink(f, 2))
    elif spoke(f, ('nothing',)):
        lib.set_pose(KEVO, 'belly')
        lib.set_face(KEVO['F'], brows='worried', mouth='flat', look=(1.2, 0), talk=kt, sleepy=0.4)
    elif air > 0.05:
        lib.set_pose(KEVO, 'belly')
        lib.set_face(KEVO['F'], brows='worried', mouth='o', look=(0, 0.8), wide=1)
    else:
        lib.set_pose(KEVO, 'belly')
        lib.set_face(KEVO['F'], brows='worried', mouth='grit', look=(0, 0.3), blink=tl.blink(f, 2))
    for s_ in sweat:
        s_.scale = (0.07, 0.05, 0.11) if not ending else (0, 0, 0)
    for b_ in blush:
        k = tl.ramp(f, B['turn'], B['turn'] + 20) if ending else 0
        b_.scale = (0.14 * k, 0.03 * k, 0.08 * k)
    KEVO['head'].rotation_euler = (0, 0, -0.35 if spoke(f, ('nothing',)) else 0)

    # ---- Mama: suspicious lean, then the stare + nose pinch
    mt = tl.talk(f, 'mama')
    lean = tl.ramp(f, L('shaking')[0] - 8, L('shaking')[0] + 4) * (1 - tl.ramp(f, L('nothing')[1] + 4, L('nothing')[1] + 16)) if f < B['cabin5'] else 0
    turn = tl.ease(tl.ramp(f, B['turn'], B['turn'] + 12)) if ending else 0
    MAMA['torso'].rotation_euler = (0, -0.25 * lean - 0.1 * turn, 0)
    MAMA['head'].rotation_euler = (0, 0, 0.45 * max(lean, turn))
    lib.set_pose(MAMA, 'nose' if ending and f >= B['turn'] + 10 else 'cross')
    MAMA['arms']['nose'].rotation_euler = (0, 0.18 * math.sin(f * 0.7), 0)  # fanning the smell away
    if ending:
        lib.set_face(MAMA['F'], brows='worried', mouth='o', look=(1.2, 0), wide=1)
    elif lean > 0.3:
        lib.set_face(MAMA['F'], brows='angry', mouth='flat', look=(1.2, 0), talk=mt, sleepy=0.45)
    else:
        lib.set_face(MAMA['F'], brows='none', mouth='flat', look=(0.4, 0), blink=tl.blink(f, 7), sleepy=0.35)

    # ---- the conductor: angry, slaps the roof, points
    ct = tl.talk(f, 'conductor')
    slap = B['slaps'][0] - 4 <= f < B['slaps'][1] + 10 or (L('sasa')[0] - 4 <= f)
    pose = 'slap' if slap else ('point' if spoke(f, ('walk',)) else 'rail')
    lib.set_pose(COND, pose)
    if slap:
        COND['arms']['slap'].location.z = 0.25 * abs(math.sin((f - B['slaps'][0]) * 0.5))
    if ending and f < L('sasa')[0] - 4:
        lib.set_face(COND['F'], brows='worried', mouth='o', look=(-1.2, -0.2), wide=1)
        COND['head'].rotation_euler = (0, 0, -0.35 * turn)
    else:
        lib.set_face(COND['F'], brows='angry', mouth='yell', look=(-1.1, -0.1), talk=ct, blink=tl.blink(f, 4))
        COND['head'].rotation_euler = (0, 0, 0)
    COND['torso'].rotation_euler = (0, 0.08 * ct, 0)

    # ---- stink lines (shown, not seen)
    for k, g in enumerate(stink):
        if ending and f >= B['turn'] - 4:
            t = ((f - B['cabin5'] + k * 9) % 36) / 36
            g.location = ((-0.15, 1.65, -0.05, 1.5)[k], -0.2, 1.5 + t * 2.0)
            a = math.sin(t * math.pi)
            g.scale = (a, a, a)
        else:
            g.scale = (0, 0, 0)


todo = ONLY if ONLY else [f for f in tl.frames('cabin') if f % 2 == 0 or tl.shot(f - 1) != 'cabin'][START::STEP]
t0 = time.time()
for n, f in enumerate(todo):
    path = os.path.join(OUT, f'f{f:04d}.jpg')
    if os.path.exists(path) and not ONLY:
        continue
    update(f)
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    if n % 20 == 0:
        print(f'CABIN {n + 1}/{len(todo)} frame {f} {time.time() - t0:.0f}s', flush=True)
print('CABIN DONE', len(todo), f'{time.time() - t0:.0f}s')
