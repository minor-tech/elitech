"""Animated body stage (cross-section): renders the 'body' frames of the matatu timeline as JPEGs.

blender -b --python anim_body.py -- OUT_DIR [START STEP]   (START/STEP split the frame list for parallel/test runs)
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

sc = lib.reset()
sc.eevee.taa_render_samples = 6
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.eevee.use_ssr = False
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92
lib.world((0.03, 0.01, 0.015))

flesh_cut = lib.mat('fleshcut', (0.72, 0.3, 0.32), 0.45, sss=0.35, coat=0.3, bump=('noise', 6, 0.25))
flesh_in = lib.mat('fleshin', (0.55, 0.1, 0.15), 0.22, sss=0.4, coat=0.9, bump=('wave', 2.0, 0.7))
skin = lib.mat('skinout', (0.36, 0.2, 0.12), 0.5, sss=0.25)
seat = lib.mat('seat', (0.32, 0.015, 0.03), 0.7, bump=('noise', 40, 0.2))
ring_m = lib.mat('ring', (0.78, 0.3, 0.38), 0.25, sss=0.35, coat=0.7, bump=('noise', 10, 0.15))
dark = lib.mat('hole', (0.03, 0.0, 0.01), 0.6)

# ---------------------------------------------------------------- the set (static)
SET = lib.empty((0, 0, 0), 'set')  # everything shakes together on impacts
slab = lib.box((0, 0.6, 3.4), (7.5, 0.9, 6.4), flesh_cut, bevel=0.3)
cut1 = lib.sphere((0, 0.6, 4.3), (3.2, 3.0, 3.3), dark, segs=48, rings=24, sub=0)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.15, radius2=2.9, depth=2.8, location=(0, 0.6, 1.9))
cut2 = bpy.context.object
for c in (cut1, cut2):
    m = slab.modifiers.new('cav', 'BOOLEAN')
    m.operation = 'DIFFERENCE'
    m.object = c
bpy.context.view_layer.objects.active = slab
for m in list(slab.modifiers):
    bpy.ops.object.modifier_apply(modifier=m.name)  # bake the chamber once (not every frame)
for c in (cut1, cut2):
    bpy.data.objects.remove(c, do_unlink=True)
lib.box((0, -0.32, -0.35), (7.5, 0.06, 0.22), skin, bevel=0.04)
lib.sphere((0, 1.95, 4.3), (3.2, 0.8, 3.3), flesh_in, segs=48, rings=24)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.15, radius2=2.9, depth=2.8, location=(0, 1.5, 1.9))
fun = bpy.context.object
fun.data.materials.append(flesh_in)
lib.smooth(fun, 1)
seatbox = lib.box((0, -1.0, -1.15), (10, 4.5, 0.9), seat, bevel=0.6)
for x in range(-4, 5):
    lib.sphere((x * 1.9, -3.4, -0.25), (0.14, 0.14, 0.08), lib.mat('button', (0.2, 0.01, 0.02), 0.5), segs=16, rings=8)
for o in list(bpy.context.scene.objects):
    if o.parent is None and o is not SET and o.type in ('MESH', 'CURVE'):
        o.parent = SET

# ---------------------------------------------------------------- ANUS (rigged)
A = (0, -0.4, 0.45)
anus = lib.empty(A, 'anus')
anus.parent = SET
ring = lib.torus((0, 0, 0), 1.35, 0.55, ring_m, zs=0.62, parent=anus)
hole = lib.sphere((0, 0, 0.22), (0.34, 0.34, 0.07), dark, anus)
front = -1.35 - 0.55
AF = lib.face_rig(anus, (0, front + 0.16, 0.2), size=0.5, mouth_at=(0, front + 0.06, -0.06))
sweat = [lib.sphere((x, front + 0.35, 0.3), (0.09, 0.07, 0.13), lib.mat('sweat', (0.55, 0.8, 1.0), 0.05, coat=1.0), anus, segs=16, rings=8) for x in (-1.35, 1.4)]

# ---------------------------------------------------------------- THE MOB
MOB = [  # (base loc, size, rot, tint, talk weight)
    ((0.05, 0.0, 1.05), 0.88, 0.05, 0.0, 1.0),
    ((-1.55, 0.35, 1.75), 0.78, 0.5, 0.03, 0.7),
    ((1.6, 0.35, 1.8), 0.8, -0.5, -0.015, 0.6),
    ((-0.75, 0.6, 3.0), 0.74, 0.25, 0.05, 0.5),
    ((0.95, 0.65, 3.15), 0.76, -0.3, 0.0, 0.4),
    ((-1.9, 0.9, 4.2), 0.62, 0.6, 0.02, 0.5),
    ((0.2, 1.0, 4.7), 0.66, 0.0, 0.04, 0.4),
    ((1.95, 0.9, 4.4), 0.6, -0.6, 0.01, 0.5),
]
mob = []
for i, (loc, s, r, t, w) in enumerate(MOB):
    rig, F = lib.poop_rig(loc, s, r, t, name=f'poop{i}')
    rig.parent = SET
    mob.append((rig, F, loc, s, r, w))

# the sneaky tiny one with its "GAS" sign
tiny, TF = lib.poop_rig((3.3, -1.7, 0.75), 0.55, -0.35, 0.06, name='tiny', sign='GAS')
tiny.parent = SET
# scanner beam + SOLID stamp
beam = lib.box((0, 0, 0), (0.9, 0.02, 0.025), lib.mat('beam', (0.3, 1, 0.5), 0.3, emit=((0.3, 1, 0.5), 30)), bevel=0)
beam.parent = SET
bpy.ops.object.text_add(location=(0, 0, 0))
stamp = bpy.context.object
stamp.data.body = 'SOLID'
stamp.data.align_x = 'CENTER'
stamp.data.align_y = 'CENTER'
stamp.data.extrude = 0.05
stamp.data.size = 0.55
stamp.rotation_euler = (math.radians(90), math.radians(-12), 0)
stamp.data.materials.append(lib.mat('stamp', (0.9, 0.05, 0.05), 0.4, emit=((0.9, 0.05, 0.05), 1.5)))
stamp.parent = SET

# ---------------------------------------------------------------- lights + camera
lib.area((-4, -7, 7), (0, 0, 2.5), 1800, 6, (1.0, 0.92, 0.85))
lib.area((5, -5, 3), (0, 0, 2), 1000, 4, (1.0, 0.62, 0.7))
lib.area((0, 4, 8), (0, 0, 3), 1200, 5, (0.7, 0.8, 1.0))
cam = lib.camera((0, -13.0, 2.5), (0, 0, 2.55), lens=44, dof=(12.0, 9.0))
CAM0 = cam.location.copy()


# ---------------------------------------------------------------- per-frame animation
def update(f):
    calm = tl.ramp(f, B['calm'][0], B['calm'][0] + 24) if B['calm'][0] <= f < B['cabin4'] else 0.0
    burst = f >= B['burst']
    bt = (f - B['burst']) if burst else 0
    knock = max([tl.bump(f, k - 2, 10) for k in B['knocks']] + [tl.bump(f, B['body2'], 12) * 1.4, tl.bump(f, B['body5'], 12) * 1.4])
    press = 0.0 if burst else (1 - calm) * (0.35 + 0.35 * abs(math.sin(f * 0.22))) + knock
    final = f >= B['body5']  # "NOW OR NEVER": everyone shoves
    if final and not burst:
        press += 0.5 + 0.3 * abs(math.sin(f * 0.6))

    # whole set shakes on impacts
    amp = 0.06 * knock + (0.12 * max(0, 1 - bt / 10) if burst else 0) + (0.03 if final and not burst else 0)
    random.seed(f)
    SET.location = (random.uniform(-amp, amp), 0, random.uniform(-amp, amp))
    # camera: slow drift in, plus a punch-in on the final push
    push = 0.6 * tl.ramp(f, B['body5'], B['burst'])
    cam.location = (CAM0.x, CAM0.y + 0.4 * math.sin(f * 0.01) + push * 2.0, CAM0.z - push * 0.4)

    # the door strains: squashes down, bulges sideways; at the burst it rips open
    open_ = tl.spring(f, B['burst'], 7, 1.4) if burst else 0.0
    anus.scale = (1 + 0.08 * press + 0.45 * open_, 1 + 0.08 * press + 0.45 * open_, max(0.4, 1 - 0.18 * press))
    hole.scale = (0.34 * (1 + 3.2 * open_ + 0.2 * tl.talk(f, 'anus')), 0.34 * (1 + 3.2 * open_), 0.07)
    scan_look = B['scan'][0] - 10 <= f < B['stamp'] + 10
    lib.set_face(
        AF,
        brows='worried' if burst or calm < 0.5 else 'none',
        mouth='o' if burst else ('flat' if calm > 0.5 else 'grit'),
        look=(1.2, 0.2) if scan_look else (0, 1.2) if not burst else (0, 0),
        talk=tl.talk(f, 'anus'),
        blink=tl.blink(f, 3),
        sleepy=calm,
        wide=1.0 if burst else 0.0,
    )
    for s_ in sweat:
        s_.scale = (0.09, 0.07, 0.13) if calm < 0.5 else (0, 0, 0)

    # the mob
    chant = tl.talk(f, 'poop')
    for i, (rig, F, loc, s, r, w) in enumerate(mob):
        sway = math.sin(f * 0.18 + i * 1.3) * 0.08 * (1 - calm)
        if burst:
            t = tl.clamp01((bt - i * 2.5) / 12)
            # slide down into the opening and vanish through it
            x = loc[0] + (0 - loc[0]) * t
            z = loc[2] + (A[2] - 0.2 - loc[2]) * t - 1.4 * t * t
            sc_ = max(0.0, 1 - t * 1.1)
            rig.location = (x, loc[1] - 0.3 * t, z)
            rig.scale = (sc_ * (1 + 0.2 * t), sc_ * (1 + 0.2 * t), sc_ * (1 - 0.3 * t))
            rig.rotation_euler = (0, 0, r + t * 2.5)
        else:
            dz = -0.18 * press * (1.2 if i < 3 else 0.6) + 0.45 * calm * (1 if i >= 3 else 0.5)
            rig.location = (loc[0] + sway, loc[1], loc[2] + dz)
            sq = 0.12 * press if i < 3 else 0.06 * press
            rig.scale = (1 + sq, 1 + sq, 1 - sq)
            rig.rotation_euler = (0, 0, r + sway)
        talkv = chant * w if not calm else 0.0
        lib.set_face(
            F,
            brows='worried' if burst else ('none' if calm > 0.5 else 'angry'),
            mouth='o' if burst else ('flat' if calm > 0.5 else ('yell' if i % 3 != 2 else 'grit')),
            look=(-loc[0] * 0.4, -0.8),
            talk=talkv,
            blink=tl.blink(f, i + 5),
            sleepy=calm,
            wide=1.0 if burst else 0.0,
        )

    # the tiny one: sneaks in from the right, claims to be gas, gets scanned, stamped and shoved back
    if B['body3'] <= f < B['cabin3']:
        inn = tl.spring(f, B['body3'], 9, 1.2)
        rejected = f >= B['stamp']
        back = tl.ramp(f, B['stamp'] + 2, B['stamp'] + 14) if rejected else 0
        tiny.location = (3.3 - 1.75 * inn + 0.8 * back, -1.7, 0.75 + 1.6 * back)
        tiny.scale = (1, 1, 1)
        lib.set_face(TF, brows='worried' if rejected else 'none', mouth='o' if rejected else 'flat', look=(-1, 0.3), talk=tl.talk(f, 'tiny'),
                     blink=tl.blink(f, 9), sleepy=0 if rejected else 0.5, wide=1.0 if rejected else 0)
    else:
        tiny.scale = (0, 0, 0)
    if B['scan'][0] <= f < B['scan'][1]:
        t = tl.ramp(f, *B['scan'])
        beam.location = (1.55, -2.3, 2.0 - 1.5 * t)
        beam.scale = (1, 1, 1)
    else:
        beam.scale = (0, 0, 0)
    if B['stamp'] <= f < B['cabin3']:
        k = tl.spring(f, B['stamp'], 8, 1.8)
        stamp.location = (1.5, -2.6, 2.3)
        stamp.scale = (k, k, k)
    else:
        stamp.scale = (0, 0, 0)


# ---------------------------------------------------------------- render
todo = ONLY if ONLY else [f for f in tl.frames('body') if f % 2 == 0 or tl.shot(f - 1) != 'body'][START::STEP]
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
        print(f'BODY {n + 1}/{len(todo)} frame {f} {time.time() - t0:.0f}s', flush=True)
print('BODY DONE', len(todo), f'{time.time() - t0:.0f}s')
