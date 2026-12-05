"""The Heart short ("In this body, every organ takes a day off. Except me."), rendered frame by frame as JPEGs.

blender -b --python anim_heart.py -- OUT_DIR [START STEP [FRAMES]]
Frames are rendered "on twos" (even frames + the first frame of every shot); Remotion holds the odd ones.
"""
import math
import os
import random
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import htl as tl  # noqa: E402
import lib  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]
START = int(args[1]) if len(args) > 1 else 0
STEP = int(args[2]) if len(args) > 2 else 1
ONLY = [int(x) for x in args[3].split(',')] if len(args) > 3 else None
os.makedirs(OUT, exist_ok=True)
F0, F1, word = tl.F0, tl.F1, tl.word
random.seed(4)

sc = lib.reset()
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35
sc.eevee.taa_render_samples = 8
sc.eevee.use_ssr = False
sc.eevee.use_bloom = True
sc.eevee.bloom_intensity = 0.03
sc.eevee.shadow_cascade_size = '2048'
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92
lib.world((0.18, 0.5, 1.0), 1.0)
WBG = bpy.context.scene.world.node_tree.nodes['Background']

bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
SUN = bpy.context.object
SUN.data.angle = math.radians(8)
SUN.rotation_euler = (math.radians(48), 0, math.radians(-30))
FILL = lib.area((0, -8, 4), (0, 0, 2), 180, 8, (1.0, 0.97, 0.95))

M = lib.mat
grass = M('grass', (0.12, 0.6, 0.08), 0.8)
plaza = M('plaza', (0.95, 0.85, 0.62), 0.6)
cloud = M('cloud', (1, 1, 1), 0.9, emit=((1, 1, 1), 0.35))
trunk = M('trunk', (0.45, 0.25, 0.1), 0.8)
leaf = M('leaf', (0.18, 0.7, 0.25), 0.6)
heart_m = M('heart', (0.9, 0.06, 0.12), 0.28, sss=0.15, coat=0.6)
artery = M('artery', (0.95, 0.15, 0.2), 0.3, coat=0.5)
vein = M('vein', (0.2, 0.45, 0.95), 0.3, coat=0.5)
glove = M('glove', (0.98, 0.98, 0.98), 0.4)
shoe = M('shoe', (0.1, 0.45, 1.0), 0.35)
sweat = M('sweat', (0.6, 0.85, 1.0), 0.05, emit=((0.6, 0.85, 1.0), 0.3))
metal = M('metal', (0.75, 0.78, 0.82), 0.25, spec=0.9)
belt = M('belt', (0.12, 0.12, 0.15), 0.7)
tread = M('tread', (0.2, 0.85, 0.9), 0.4)
stomach_m = M('stomach', (1.0, 0.42, 0.55), 0.35, coat=0.4)
brain_m = M('brain', (1.0, 0.48, 0.52), 0.4, coat=0.3)
groove = M('groove', (0.8, 0.28, 0.4), 0.5)
muscle_m = M('muscle', (0.85, 0.12, 0.15), 0.35, coat=0.4, bump=('wave', 6.0, 0.25))
tendon = M('tendon', (0.98, 0.95, 0.88), 0.4)
shades = M('shades', (0.02, 0.02, 0.03), 0.05, spec=1.0)
white = M('white', (1, 1, 1), 0.5)
zmat = M('zzz', (1, 1, 1), 0.4, emit=((0.85, 0.92, 1.0), 1.2))
winm = M('win', (0.75, 0.92, 1.0), 0.1, emit=((1.0, 0.85, 0.45), 0.4))

COLS = {}


def coll(name):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    COLS[name] = c
    return c


def into(c, objs_before):
    """Move every object created since objs_before into collection c."""
    for o in list(bpy.data.objects):
        if o.name not in objs_before:
            for uc in o.users_collection:
                uc.objects.unlink(o)
            c.objects.link(o)


def snap():
    return {o.name for o in bpy.data.objects}


def tube_set(o, pts):
    """Re-shape a lib.tube in place (Catmull-Rom handles so it stays smooth)."""
    bps = o.data.splines[0].bezier_points
    n = len(pts)
    for i, bp in enumerate(bps):
        p = Vector(pts[i])
        a = Vector(pts[max(0, i - 1)])
        b = Vector(pts[min(n - 1, i + 1)])
        d = (b - a) / 6
        bp.handle_left_type = bp.handle_right_type = 'FREE'
        bp.co = p
        bp.handle_left = p - d
        bp.handle_right = p + d


# ================================================================ TOWN (always on)
s0 = snap()
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0))
bpy.context.object.data.materials.append(grass)
lib.box((0, 0.5, 0.03), (5.5, 5.5, 0.05), plaza, bevel=0.04)
HOUSE = [(1.0, 0.45, 0.5), (0.4, 0.75, 1.0), (1.0, 0.85, 0.3), (0.55, 0.9, 0.55), (0.85, 0.55, 1.0), (1.0, 0.6, 0.3), (0.4, 0.75, 1.0), (1.0, 0.45, 0.5)]
WINDOWS = []
for i, x in enumerate((-10.5, -7.5, -4.6, -1.6, 1.6, 4.6, 7.5, 10.5)):
    y = 13 + (i % 2) * 1.5
    h = 2.2 + (i * 7 % 3) * 0.6
    lib.box((x, y, h / 2), (1.2, 1.2, h / 2), M(f'house{i}', HOUSE[i], 0.6), bevel=0.08)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.95, depth=1.4, location=(x, y, h + 0.7), rotation=(0, 0, math.pi / 4))
    bpy.context.object.data.materials.append(M('roof', (0.85, 0.2, 0.2), 0.6))
    for wx in (-0.5, 0.5):
        wm = M(f'win{i}{wx}', (0.75, 0.92, 1.0), 0.1, emit=((1.0, 0.85, 0.45), 0.4))
        lib.box((x + wx, y - 1.22, h * 0.6), (0.28, 0.03, 0.3), wm, bevel=0.03)
        WINDOWS.append(wm)
for x, y in ((-5.5, 8), (5.6, 8.5), (-9, 10), (9.5, 10.5), (-3.2, 9.5), (3.4, 10), (-12, 7), (12, 7.5)):
    lib.tube([(x, y, 0), (x, y, 1.4)], 0.16, trunk)
    for k in range(3):
        lib.sphere((x + random.uniform(-0.4, 0.4), y, 1.9 + k * 0.35), (0.85, 0.85, 0.75), leaf, segs=24, rings=12)
CLOUDS = []
for cx, cz, s in ((-4.5, 11, 1.0), (3.5, 12.5, 1.2), (0.5, 14.5, 0.8), (-1.5, 9.8, 0.7), (7, 10.5, 0.9)):
    g = lib.empty((cx, 22, cz), 'cloud')
    for k in range(5):
        lib.sphere(((k - 2) * 0.9 * s, 0, math.sin(k * 1.3) * 0.35 * s), (0.9 * s, 0.6 * s, 0.75 * s), cloud, g, segs=24, rings=12)
    CLOUDS.append((g, cx))
bpy.ops.object.text_add(location=(0, 10.5, 9.5), rotation=(math.pi / 2, 0, 0))
t = bpy.context.object
t.data.body = 'BODY TOWN'
t.data.align_x = 'CENTER'
t.data.size = 1.0
t.data.extrude = 0.12
t.data.bevel_depth = 0.03
t.data.materials.append(M('signtxt', (1.0, 0.95, 0.95), 0.4))
lib.box((0, 10.65, 9.85), (3.6, 0.1, 0.8), M('signbg', (0.9, 0.1, 0.2), 0.5), bevel=0.15)
for x in (-3, 3):
    lib.tube([(x, 10.7, 0), (x, 10.7, 9.1)], 0.12, metal)
moon_m = M('moon', (1, 0.97, 0.85), 0.5, emit=((1, 0.95, 0.8), 0.0))
MOON = lib.sphere((-5, 26, 13), (1.6, 1.6, 1.6), moon_m)
STARS = []
for k in range(40):
    sm = M('star', (1, 1, 1), 0.5, emit=((1, 1, 0.9), 0.0))
    STARS.append(lib.sphere((random.uniform(-16, 16), 30, random.uniform(6, 24)), (0.07,) * 3, sm, segs=8, rings=4, sub=0))
into(coll('town'), s0)

# ================================================================ TREADMILL
s0 = snap()
lib.box((0, 0.2, 0.25), (1.3, 1.6, 0.22), tread, bevel=0.12)
BELT = lib.box((0, 0.1, 0.49), (1.05, 1.35, 0.03), belt, bevel=0.02)
for x in (-1.18, 1.18):
    lib.tube([(x, -1.0, 0.4), (x, -1.05, 1.45)], 0.08, metal)
lib.tube([(-1.18, -1.05, 1.45), (0, -1.1, 1.47), (1.18, -1.05, 1.45)], 0.09, metal)
# side table for the head-fake props
lib.box((2.05, -1.0, 0.55), (0.45, 0.45, 0.04), M('table', (1.0, 0.85, 0.2), 0.5), bevel=0.04)
lib.tube([(2.05, -1.0, 0.0), (2.05, -1.0, 0.55)], 0.06, metal)
into(coll('treadmill'), s0)


# ================================================================ HEART RIG (local units; root scale = HS)
def heart_body():
    cu = bpy.data.curves.new('heartc', 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.extrude = 0.18
    cu.bevel_depth = 0.24
    cu.bevel_resolution = 8
    cu.offset = -0.24
    sp = cu.splines.new('POLY')
    N = 96
    sp.points.add(N - 1)
    P = []
    for i in range(N):
        t_ = math.tau * i / N
        P.append((16 * math.sin(t_) ** 3, 13 * math.cos(t_) - 5 * math.cos(2 * t_) - 2 * math.cos(3 * t_) - math.cos(4 * t_)))
    for _ in range(30):
        P = [((P[i - 1][0] + 2 * P[i][0] + P[(i + 1) % N][0]) / 4, (P[i - 1][1] + 2 * P[i][1] + P[(i + 1) % N][1]) / 4) for i in range(N)]
    for i, (x, y) in enumerate(P):
        sp.points[i].co = (x * 0.052, y * 0.052 + 0.85, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new('heart', cu)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.data.materials.append(heart_m)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    rm = o.modifiers.new('rm', 'REMESH')
    rm.mode = 'VOXEL'
    rm.voxel_size = 0.02
    rm.use_smooth_shade = True
    sm = o.modifiers.new('sm', 'SMOOTH')
    sm.iterations = 6
    sm.factor = 0.6
    bpy.ops.object.modifier_apply(modifier='rm')
    bpy.ops.object.modifier_apply(modifier='sm')
    return o


HS = 1.3
s0 = snap()
HR = lib.empty((0, 0, 0.95), 'heartroot')
HR.scale = (HS, HS, HS)
PUMP = lib.child_empty(HR, (0, 0, 0.8), 'pump')  # beats scale around the body's centre
body = heart_body()
body.parent = PUMP
body.location = (0, 0, -0.8)
lib.tube([(0.1, 0.1, 0.5), (0.15, 0.1, 0.82), (0.45, 0.1, 0.88), (0.6, 0.1, 0.7)], 0.11, artery, PUMP)
lib.tube([(-0.3, 0.12, 0.5), (-0.34, 0.12, 0.78)], 0.09, vein, PUMP)
FACE = lib.child_empty(PUMP, (0, 0, -0.8), 'face')
HF = lib.face_rig(FACE, (0, -0.5, 1.02), size=0.55, mouth_at=(0, -0.5, 0.55))
shorts = M('shorts', (0.1, 0.45, 1.0), 0.45)
SHORTS = [lib.sphere((0, 0, 0.2 - 0.8), (0.6, 0.54, 0.23), shorts, PUMP), lib.box((0, -0.385, 0.27 - 0.8), (0.48, 0.03, 0.04), white, bevel=0.02, parent=PUMP)]
ARMS = [lib.tube([(s * 0.78, -0.1, 0.75), (s * 0.95, -0.4, 0.5), (s * 1.0, -0.2, 0.25)], 0.1, heart_m, HR) for s in (-1, 1)]
HANDS = [lib.sphere((0, 0, 0), (0.15, 0.15, 0.15), glove, HR) for _ in (-1, 1)]
LEGS = [lib.tube([(s * 0.22, 0, 0.25), (s * 0.25, 0, 0.0), (s * 0.25, 0, -0.28)], 0.1, heart_m, HR) for s in (-1, 1)]
FEET = [lib.sphere((0, 0, 0), (0.17, 0.25, 0.1), shoe, HR) for _ in (-1, 1)]
SWEAT = [lib.sphere((x, -0.25, z), (0.06, 0.045, 0.1), sweat, HR, segs=16, rings=8) for x, z in ((-0.85, 1.25), (0.85, 1.05), (-0.95, 0.6))]
SWEAT0 = [Vector(s.location) for s in SWEAT]
into(coll('heart'), s0)


def make_zzz(name):
    s0 = snap()
    g = lib.empty((0, 0, 0), name)
    zs = []
    for k in range(3):
        bpy.ops.object.text_add(location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
        z = bpy.context.object
        z.data.body = 'Z'
        z.data.align_x = 'CENTER'
        z.data.size = 0.5
        z.data.extrude = 0.06
        z.data.materials.append(zmat)
        z.parent = g
        zs.append(z)
    return g, zs, s0


def zzz_update(g, zs, f, on, speed=1.0):
    for k, z in enumerate(zs):
        ph = ((f * 0.02 * speed) + k / 3.0) % 1.0
        s = on * math.sin(math.pi * ph) * (0.6 + 0.5 * ph)
        z.location = (0.35 * ph + 0.15 * math.sin(ph * 6), 0, 1.2 * ph)
        z.scale = (s, s, s)


# ================================================================ BED (scales: matchbox -> king)
s0 = snap()
BED = lib.empty((1.25, 0.1, 0.08), 'bed')
wood = M('wood', (0.75, 0.45, 0.2), 0.5)
lib.box((0, 0, 0.18), (0.75, 0.42, 0.14), wood, bevel=0.05, parent=BED)
lib.box((0.78, 0, 0.42), (0.06, 0.45, 0.42), wood, bevel=0.04, parent=BED)
lib.box((0, 0, 0.38), (0.72, 0.4, 0.08), M('mattress', (0.97, 0.97, 1.0), 0.6), bevel=0.06, parent=BED)
lib.box((0.5, 0, 0.5), (0.18, 0.32, 0.07), M('pillow', (1, 1, 1), 0.6), bevel=0.06, parent=BED)
lib.box((-0.2, -0.02, 0.47), (0.5, 0.42, 0.04), M('blanket', (0.35, 0.55, 1.0), 0.6), bevel=0.04, parent=BED)
TUCK = lib.box((0, -0.3, 0.1), (0.8, 0.2, 0.3), M('duvet', (1.0, 0.82, 0.3), 0.6, bump=('wave', 8, 0.15)), bevel=0.3, parent=HR)  # duvet tucked over the sleeping heart (moves with it)  # pulled up over the sleeping heart
BED.rotation_euler = (0, 0, math.pi / 2)  # long axis toward the town, pillow at the back
into(coll('bed'), s0)
ZH = make_zzz('zzz_heart')
into(COLS['heart'], ZH[2])

# ================================================================ HEAD-FAKE PROPS
s0 = snap()
CUP = lib.empty((2.05, -1.0, 0.6), 'cup')
lib.tube([(0, 0, 0), (0, 0, 0.32)], 0.14, white, CUP)
lib.sphere((0, 0, 0.32), (0.13, 0.13, 0.02), M('coffee', (0.25, 0.12, 0.05), 0.2), CUP, sub=0)
lib.torus((0.17, 0, 0.17), 0.08, 0.025, white, parent=CUP, rot=(math.pi / 2, 0, 0))
BAT = lib.empty((2.05, -1.0, 0.6), 'battery')
lib.tube([(0, 0, 0), (0, 0, 0.42)], 0.13, M('batt', (0.1, 0.1, 0.12), 0.4), BAT)
lib.tube([(0, 0, 0.3), (0, 0, 0.46)], 0.131, M('battcap', (1.0, 0.65, 0.05), 0.35), BAT)
lib.tube([(0, 0, 0.46), (0, 0, 0.52)], 0.05, metal, BAT)
CANS = []
for k, c in enumerate(((0.2, 0.9, 0.2), (1.0, 0.2, 0.6), (0.2, 0.6, 1.0))):
    g = lib.empty((0, 0, 30), f'can{k}')
    lib.tube([(0, 0, 0), (0, 0, 0.55)], 0.18, M(f'can{k}', c, 0.25, spec=0.9), g)
    lib.tube([(0, 0, 0.18), (0, 0, 0.37)], 0.183, M('canband', (0.05, 0.05, 0.05), 0.3), g)
    CANS.append(g)
into(coll('props'), s0)

# ================================================================ ORGANS
s0 = snap()


def deckchair(x, y, rot, cm):
    g = lib.empty((x, y, 0), 'chair')
    g.rotation_euler = (0, 0, rot)
    lib.box((0, 0, 0.42), (0.55, 0.55, 0.05), cm, bevel=0.03, parent=g)
    lib.box((0, 0.55, 0.85), (0.55, 0.06, 0.5), cm, bevel=0.03, parent=g, rot=(math.radians(-35), 0, 0))
    for px in (-0.5, 0.5):
        lib.tube([(px, -0.5, 0), (px, -0.45, 0.42)], 0.04, metal, g)
        lib.tube([(px, 0.5, 0), (px, 0.45, 0.42)], 0.04, metal, g)
    return g


def sunglasses(parent, z, y, w):
    g = lib.child_empty(parent, (0, 0, 0), 'shades')
    for sx in (-1, 1):
        lib.sphere((sx * w, y, z), (0.2, 0.05, 0.14), shades, g)
    lib.tube([(-w + 0.15, y, z + 0.05), (0, y - 0.02, z + 0.08), (w - 0.15, y, z + 0.05)], 0.03, shades, g)
    return g


CH1 = deckchair(-2.25, 4.2, math.radians(15), M('chairA', (0.1, 0.75, 0.75), 0.5))
ST = lib.empty((-2.25, 4.2, 0.95), 'stomach')
ST.rotation_euler = (math.radians(-25), 0, math.radians(15))
lib.sphere((0, 0, 0), (0.62, 0.45, 0.5), stomach_m, ST)
lib.sphere((0.45, 0, 0.35), (0.25, 0.25, 0.32), stomach_m, ST)
lib.tube([(0.5, 0, 0.55), (0.55, 0, 0.85)], 0.11, stomach_m, ST)
SF = lib.face_rig(ST, (0, -0.42, 0.12), size=0.38, mouth_at=(0, -0.42, -0.15))
ZS = make_zzz('zzz_stomach')
ZS[0].parent = ST
ZS[0].location = (-0.3, -0.5, 0.6)

CH2 = deckchair(2.25, 4.2, math.radians(-15), M('chairB', (1.0, 0.75, 0.1), 0.5))
BR = lib.empty((2.25, 4.2, 1.1), 'brain')
BR.rotation_euler = (math.radians(-20), 0, math.radians(-15))
lib.sphere((0, 0, 0), (0.62, 0.55, 0.48), brain_m, BR)
for k in range(7):
    th = -0.9 + k * 0.3
    pts = []
    for j in range(6):
        ph = -1.0 + j * 0.4 + 0.12 * math.sin(j * 2.1 + k)
        pts.append((0.63 * math.sin(ph) * math.cos(th), -abs(-0.56 * math.cos(ph) * math.cos(th) * 0.35 + 0.15 * math.sin(th)), 0.49 * math.sin(th + 0.9) * 0.9 + 0.05))
    lib.tube(pts, 0.025, groove, BR)
lib.box((0, 0.0, 0.47), (0.03, 0.5, 0.03), groove, bevel=0.01, parent=BR)
BF = lib.face_rig(BR, (0, -0.5, 0.05), size=0.36, mouth_at=(0, -0.48, -0.22))
BSH = sunglasses(BR, 0.09, -0.62, 0.16)
POP = lib.child_empty(BR, (-0.55, -0.6, 0.0), 'popcorn')  # popcorn bucket (cinema + party)
lib.tube([(0, 0, -0.2), (0, 0, 0.12)], 0.14, M('popbucket', (0.95, 0.1, 0.12), 0.4), POP)
for k in range(9):
    lib.sphere((random.uniform(-0.09, 0.09), random.uniform(-0.09, 0.09), 0.15 + random.uniform(0, 0.08)), (0.06,) * 3, M('popc', (1, 0.95, 0.7), 0.7), POP, segs=10, rings=6, sub=0)

# Muscle: a chunky red "bicep" with tendon caps, melted on a sofa
SOFA = lib.empty((6.5, 4.0, 0), 'sofa')
sofa_m = M('sofa', (1.0, 0.55, 0.15), 0.6)
lib.box((0, 0, 0.35), (1.3, 0.55, 0.25), sofa_m, bevel=0.15, parent=SOFA)
lib.box((0, 0.45, 0.8), (1.3, 0.15, 0.45), sofa_m, bevel=0.15, parent=SOFA)
for x in (-1.3, 1.3):
    lib.box((x, 0, 0.6), (0.18, 0.55, 0.35), sofa_m, bevel=0.12, parent=SOFA)
MU = lib.empty((6.5, 3.85, 0.95), 'muscle')
MU_BODY = lib.child_empty(MU, (0, 0, 0), 'mubody')
lib.sphere((0, 0, 0), (0.75, 0.45, 0.42), muscle_m, MU_BODY)
for x in (-0.78, 0.78):
    lib.sphere((x, 0, 0), (0.18, 0.18, 0.16), tendon, MU_BODY)
MF = lib.face_rig(MU_BODY, (0, -0.42, 0.1), size=0.36, mouth_at=(0, -0.42, -0.14))

# party extras (disco ball + coloured lights)
DISCO = lib.sphere((0.4, 4.5, 4.6), (0.3, 0.3, 0.3), M('disco', (0.9, 0.9, 1.0), 0.05, spec=1.0, bump=('noise', 30, 0.6)))
PARTY_LIGHTS = [lib.point((x, 3.0, 3.0), 0, c, 0.3) for x, c in ((-3, (1, 0.2, 0.6)), (0, (0.2, 0.8, 1.0)), (3, (0.9, 1.0, 0.2)))]
into(coll('organs'), s0)

# ================================================================ CINEMA (far away, own room)
s0 = snap()
CX = 60.0
room = M('cinemawall', (0.12, 0.03, 0.06), 0.7)
lib.box((CX, 6, 3), (8, 0.2, 4), room, bevel=0)
lib.box((CX, -6, 3), (8, 0.2, 4), room, bevel=0)
lib.box((CX - 8, 0, 3), (0.2, 6, 4), room, bevel=0)
lib.box((CX + 8, 0, 3), (0.2, 6, 4), room, bevel=0)
lib.box((CX, 0, 7), (8, 6, 0.2), room, bevel=0)
lib.box((CX, 0, 0.05), (8, 6, 0.05), M('carpet', (0.35, 0.02, 0.08), 0.9), bevel=0)
screen_m = M('screen', (1, 1, 1), 0.5, emit=((0.6, 0.8, 1.0), 6.0))
lib.box((CX, 5.7, 3.4), (4.2, 0.05, 2.0), screen_m, bevel=0)
SCREEN_LIGHT = lib.area((CX, 5.2, 3.4), (CX, -3, 1.5), 400, 6, (0.6, 0.8, 1.0))
for row in range(3):
    for k in range(-3, 4):
        if row == 1 and k == 0:
            continue
        x, y = CX + k * 1.25, -0.5 - row * 1.6
        lib.box((x, y, 0.45), (0.5, 0.45, 0.12), M('seat', (0.85, 0.05, 0.1), 0.6), bevel=0.08)
        lib.box((x, y - 0.45, 0.95), (0.5, 0.1, 0.5), M('seat', (0.85, 0.05, 0.1), 0.6), bevel=0.08)
lib.box((CX, -2.1 + 0.0, 0.45), (0.5, 0.45, 0.12), M('seat', (0.85, 0.05, 0.1), 0.6), bevel=0.08)
lib.box((CX, -2.1 - 0.45, 0.95), (0.5, 0.1, 0.5), M('seat', (0.85, 0.05, 0.1), 0.6), bevel=0.08)
into(coll('cinema'), s0)

CAM = lib.camera((0, -5.5, 1.25), (0, 0, 1.75), lens=30)
CAM.data.dof.use_dof = True
CAM.data.dof.aperture_fstop = 11.0

# ================================================================ SHOT TABLE: camera (loc0, loc1, target, lens) + sets
H_FEET_TREAD = 0.95  # root z standing on the belt
H_FEET_GROUND = 0.47
SH = {
    'hero': ((0, -5.9, 1.25), (0, -5.4, 1.3), (0, 0, 1.75), 30),
    'heroclose': ((0, -3.6, 1.9), (0, -3.3, 1.95), (0, 0, 2.05), 32),
    'stomach': ((-1.4, 1.3, 1.5), (-1.55, 1.6, 1.45), (-2.25, 4.2, 1.1), 34),
    'muscles': ((5.3, 0.7, 1.25), (5.45, 1.0, 1.25), (6.5, 3.85, 1.0), 32),
    'cinema': ((CX + 0.9, 2.4, 1.8), (CX + 0.7, 2.0, 1.75), (CX, -0.5, 1.3), 32),
    'counter': ((2.6, -4.6, 1.6), (2.3, -4.3, 1.65), (0, 0, 1.75), 32),
    'lights': ((0, -11.5, 3.0), (0, -10.5, 2.9), (0, 3, 2.4), 28),
    'close': ((0.3, -3.2, 2.15), (0.15, -2.8, 2.15), (0, 0, 2.05), 36),
    'wink': ((0, -2.7, 2.15), (0, -2.45, 2.15), (0, 0, 2.1), 38),
    'fake': ((1.6, -5.2, 1.6), (1.4, -4.9, 1.6), (0.9, 0, 1.4), 30),
    'fake2': ((1.9, -4.6, 1.5), (1.7, -4.3, 1.5), (1.0, 0, 1.3), 32),
    'nap': ((1.0, -5.6, 2.9), (0.95, -5.2, 2.8), (0.9, 0.2, 1.1), 30),
    'napside': ((-2.4, -4.4, 2.7), (-2.2, -4.1, 2.6), (0.8, 0.2, 1.0), 32),
    'napwide': ((0.4, -7.6, 2.6), (0.4, -7.2, 2.5), (0.4, 2.2, 1.3), 28),
    'night': ((0.6, -6.4, 2.6), (0.6, -6.0, 2.5), (0.8, 0.2, 1.3), 28),
    'nightclose': ((1.4, -4.8, 2.6), (1.3, -4.5, 2.5), (1.0, 0.1, 1.0), 30),
    'frantic': ((1.3, -4.2, 2.4), (1.3, -3.9, 2.3), (1.2, 0.1, 0.9), 32),
    'sky': ((0, -11.5, 1.0), (0, -11.0, 1.2), (0, 8, 4.5), 26),
    'king': ((1.4, -7.6, 4.0), (1.4, -7.0, 3.8), (1.4, 0.6, 1.3), 28),
    'party': ((1.0, -8.2, 3.5), (1.0, -7.7, 3.4), (0.8, 2.2, 1.4), 28),
    'end': ((1.5, -6.8, 3.8), (1.5, -6.3, 3.7), (1.4, 0.5, 1.4), 30),
}
TREAD_SHOTS = {'hero', 'heroclose', 'counter', 'lights', 'close', 'wink', 'fake', 'fake2'}
NIGHT_SHOTS = {'night', 'nightclose', 'frantic', 'sky', 'king', 'party', 'end'}


def set_world(day, dim=1.0):
    """day 1 = sunny, 0 = night. dim scales everything (lights-out gag)."""
    c_day, c_night = Vector((0.18, 0.5, 1.0)), Vector((0.04, 0.08, 0.3))
    c = c_night.lerp(c_day, day)
    WBG.inputs[0].default_value = (*c, 1)
    WBG.inputs[1].default_value = (0.6 + 0.4 * day) * dim
    SUN.data.energy = (0.9 + 2.1 * day) * dim
    SUN.data.color = Vector((0.55, 0.65, 1.0)).lerp(Vector((1.0, 0.96, 0.88)), day)
    FILL.data.energy = (160 + 20 * day) * dim
    for w in WINDOWS:
        w.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = (0.4 + 5.0 * (1 - day)) * dim
    moon_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.0 * (1 - day)
    for s in STARS:
        s.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6.0 * (1 - day)
    for g, _ in CLOUDS:
        g.scale = (1, 1, 1) if day > 0.5 else (0, 0, 0)


def arms_pose(pose, f):
    """Arm tubes + gloves, in heart-local space."""
    for i, s in enumerate((-1, 1)):
        sh = (s * 0.78, -0.1, 0.75)
        if pose == 'bar':
            el, ha = (s * 0.95, -0.4, 0.55), (s * 0.81, -0.83, 0.4)
        elif pose == 'push' and s == 1:
            el, ha = (s * 1.15, -0.3, 0.75), (s * 1.45, -0.55, 0.5)
        elif pose == 'flop':
            el, ha = (s * 1.05, -0.2, 0.55 + 0.2 * s), (s * 1.0, -0.1, 0.25 + 0.3 * s)
        elif pose == 'party':
            sw = math.sin(f * 0.35 + i)
            el, ha = (s * 1.05, -0.2, 1.0), (s * 0.95 + 0.15 * sw, -0.2, 1.45)
        else:  # idle, arms down
            el, ha = (s * 0.98, -0.25, 0.5), (s * 1.0, -0.2, 0.22)
        tube_set(ARMS[i], [sh, el, ha])
        HANDS[i].location = ha


def legs_pose(mode, f):
    for i, s in enumerate((-1, 1)):
        hip = (s * 0.22, 0, 0.25)
        if mode == 'run':
            ph = f * math.tau / 14 + (0 if s < 0 else math.pi)
            y = 0.32 * math.sin(ph)
            z = -0.28 + 0.18 * max(0.0, math.cos(ph))
            foot = (s * 0.25, y, z)
            knee = (s * 0.26, y * 0.4 - 0.08, (0.25 + z) / 2 + 0.06)
        elif mode == 'dangle':
            foot = (s * 0.3, -0.05, -0.2)
            knee = (s * 0.3, -0.05, 0.0)
        else:
            foot = (s * 0.25, 0, -0.28)
            knee = (s * 0.25, 0, 0.0)
        tube_set(LEGS[i], [hip, knee, foot])
        FEET[i].location = (foot[0], foot[1] - 0.05, foot[2] - 0.02)


# ---------------------------------------------------------------- beats (word-accurate)
B = {
    'lightsout': word('stop', 'lights', 0.75),
    'cupin': word('coffee', 'coffee', 0.6) - 8,
    'cupout': word('coffee', 'nope', 0.85),
    'batin': F0('battery') - 6,
    'batout': word('battery', 'nope', 0.7),
    'wink': word('how', 'tired', 0.7),
    'jaw': word('napped', 'more', 0.4),
    'can0': F0('night') + 6, 'can1': F0('night') + 18, 'can2': F0('night') + 30,
    'shrink0': F0('night') + 10, 'shrink1': F1('onefifty'),
    'offs': (F0('thing'), F1('thing')),
    'grow': word('sleep', 'sleep', 0.6),
}


def bed_scale(f):
    s_small = 1.6 - 1.32 * tl.ease(tl.ramp(f, B['shrink0'], B['shrink1']))  # 1 -> 0.18 (postage stamp)
    g = tl.spring(f, B['grow'], damp=7, freq=1.6)
    return s_small + (2.6 - s_small) * g


def update(f):
    shot = tl.shot(f)
    s0_, s1_ = tl.shot_range(shot)
    u = tl.ease(tl.ramp(f, s0_, s1_))
    loc0, loc1, tgt, lens = SH[shot]
    CAM.location = Vector(loc0).lerp(Vector(loc1), u)
    lib.look_at(CAM, tgt)
    CAM.data.lens = lens
    CAM.data.dof.focus_distance = (Vector(tgt) - CAM.location).length

    night = shot in NIGHT_SHOTS
    lub, dub, ph = tl.beat(f)
    t_ = tl.talk(f)

    # ---- world
    dim = 1.0
    if shot == 'lights':
        k = f - B['lightsout']
        if 0 <= k < 26:
            dim = 0.06 if (k < 16 or k in (18, 19, 22)) else 0.9
    set_world(0.0 if night else 1.0, dim)
    if shot == 'sky':  # windows switch off one by one ("he went to sleep")
        a, b = B['offs']
        for i, w in enumerate(WINDOWS):
            off = f > a + (b - a) * (i / len(WINDOWS))
            w.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.05 if off else 5.4
    if shot in ('party', 'end'):
        for w in WINDOWS:
            w.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5.4
    cine = shot == 'cinema'
    if cine:
        WBG.inputs[1].default_value = 0.2
        SUN.data.energy = 0.0
        FILL.data.energy = 0.0
        hue = (f * 0.03) % 1.0
        c = Vector((0.75 + 0.25 * math.cos(math.tau * hue), 0.75 + 0.25 * math.cos(math.tau * (hue + 0.33)), 0.8 + 0.2 * math.cos(math.tau * (hue + 0.66))))
        screen_m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*c, 1)
        SCREEN_LIGHT.data.color = c
    SCREEN_LIGHT.data.energy = 400 if cine else 0

    # ---- set visibility
    on_tread = shot in TREAD_SHOTS
    COLS['treadmill'].hide_render = not on_tread
    COLS['bed'].hide_render = shot not in ('nap', 'napside', 'napwide', 'night', 'nightclose', 'frantic', 'king', 'party', 'end')
    COLS['cinema'].hide_render = not cine
    COLS['heart'].hide_render = shot in ('stomach', 'muscles', 'cinema', 'sky')
    COLS['props'].hide_render = shot not in ('fake', 'fake2', 'night', 'nightclose', 'frantic')

    # ---- heart
    HR.rotation_euler = (0, 0, 0)
    HR.location = (0, 0, H_FEET_TREAD)
    for o in LEGS + FEET + SHORTS:
        o.hide_render = False
    TUCK.scale = (0, 0, 0)
    PUMP.scale = (1, 1, 1)
    sq = 1 + 0.06 * lub + 0.1 * dub
    face_kw = dict(brows='worried', mouth='o', look=(0.2, 0.1), talk=t_, blink=tl.blink(f, 3))
    run = on_tread
    sweat_on = 0.0
    zz = 0.0
    if run:
        HR.location = (0, 0, H_FEET_TREAD + 0.05 * abs(math.sin(f * math.tau / 14)))
        legs_pose('run', f)
        arms_pose('bar', f)
        sweat_on = 1.0
        if shot == 'hero' or shot == 'heroclose':
            face_kw.update(brows='worried', mouth='o', talk=0.5 + 0.6 * t_)
        if shot == 'lights' and dim < 0.5:
            face_kw.update(mouth='o', talk=1.0, wide=1.0, brows='worried')
        if shot in ('close', 'wink'):
            face_kw.update(brows='none', mouth='smile', talk=t_ * 0.6, look=(0, 0))
        if shot in ('fake', 'fake2'):
            face_kw.update(brows='none', mouth='flat', talk=t_ * 0.8, look=(0.8, 0))
            push = (B['cupout'] - 6 <= f < B['cupout'] + 6) or (B['batout'] - 6 <= f < B['batout'] + 6)
            if push:
                arms_pose('push', f)
                face_kw.update(brows='angry', mouth='grit', look=(1, 0))
    else:
        # nap cycle: work (upright, squeeze) -> flop onto the bed -> lie -> spring back up
        bs = bed_scale(f)
        zs = bs if bs < 1.6 else 1.6 + 0.25 * (bs - 1.6)  # king bed grows wide, not tall
        BED.scale = (bs, bs, zs)
        bx = 1.6 if shot not in ('king', 'party', 'end') else 1.4
        BED.location = (bx, 0.2, 0.08)
        period = 1800.0 / tl.bpm(f)
        tf = ph * period
        work = 0.32 * period  # a third of a beat working, the rest resting
        if shot in ('king', 'party', 'end') and f > B['grow'] + 10:
            lie = 1.0
        elif tf < work:
            lie = 0.0
        elif tf < work + 3:
            lie = (tf - work) / 3
        elif tf > period - 2:
            lie = (period - tf) / 2
        else:
            lie = 1.0
        lie = tl.ease(tl.clamp01(lie))
        stand = Vector((bx - 0.75 * bs - 0.9, -0.5, H_FEET_GROUND))
        top = 0.08 + zs * 0.47
        lie_at = Vector((bx, 0.1 - 0.62 * bs, top + 0.1))
        HR.location = stand.lerp(lie_at, lie)
        HR.rotation_euler = (math.radians(-62) * lie, 0, 0)
        TUCK.scale = (1, 1, 1) if lie > 0.6 else (0, 0, 0)
        for o in LEGS + FEET + SHORTS:
            o.hide_render = lie > 0.6
        legs_pose('dangle' if lie > 0.5 else 'stand', f)
        arms_pose('flop' if lie > 0.5 else 'idle', f)
        resting = lie > 0.5
        face_kw.update(brows='none', mouth='smile' if resting else 'o', talk=t_ * 0.7, blink=1.0 if resting else tl.blink(f, 3), look=(0, 0))
        if shot in ('night', 'nightclose', 'frantic'):
            sweat_on = tl.ramp(f, F0('night'), F0('faster'))
            face_kw.update(brows='worried', mouth='o' if not resting else 'flat', wide=0.6 * (not resting))
        if shot in ('king', 'party', 'end') and f > B['grow'] + 10:
            face_kw.update(brows='none', mouth='smile', talk=0, blink=1.0)
            zz = 1.0
            sq = 1 + 0.03 * lub + 0.05 * dub
    PUMP.scale = (sq, sq, sq)
    lib.set_face(HF, **face_kw)
    if shot == 'wink' and f >= B['wink']:
        HF['eyes'][1].scale = (1.1, 1, 0.1)
    for i, s in enumerate(SWEAT):
        k = ((f * 0.05) + i * 0.33) % 1.0
        s.location = SWEAT0[i] + Vector((0.08 * (1 if s.location.x > 0 else -1) * k, 0, -0.5 * k))
        sc_ = sweat_on * (1 - k) * 1.2
        s.scale = (0.06 * sc_ + 1e-4, 0.045 * sc_ + 1e-4, 0.1 * sc_ + 1e-4)
    ZH[0].location = HR.location + Vector((0.4, -0.3, 0.9))
    zzz_update(ZH[0], ZH[1], f, zz)

    # ---- head-fake props
    if shot in ('fake', 'fake2'):
        for g, tin, tout in ((CUP, B['cupin'], B['cupout']), (BAT, B['batin'], B['batout'])):
            if f < tin:
                g.location = (4.5, -1.0, 0.6)
                g.rotation_euler = (0, 0, 0)
            elif f < tout:
                k = tl.ease(tl.ramp(f, tin, tin + 8))
                g.location = (4.5 + (2.05 - 4.5) * k, -1.0, 0.6)
                g.rotation_euler = (0, 0, 0)
            else:
                k = (f - tout) / 30
                g.location = (2.05 + 9 * k, -1.0 - 2 * k, 0.6 + 4 * k - 6 * k * k)
                g.rotation_euler = (0, 6 * k, 3 * k)
    else:
        for g in (CUP, BAT):
            g.location = (40, 0, -20)
    # energy cans fall from the sky, bounce, settle
    for k, g in enumerate(CANS):
        at = B[f'can{k}']
        x, y = (-1.6 + 1.2 * k, -1.3 + 0.4 * k)
        if shot not in ('night', 'nightclose', 'frantic'):
            g.location = (40, 0, -20)
        elif f < at:
            g.location = (x, y, 30)
        else:
            tt = (f - at) / 30
            z = max(0.0, 12 - 0.5 * 60 * tt * tt)
            if z <= 0:
                t_land = math.sqrt(12 / 30)
                b = (tt - t_land)
                z = max(0.0, 2.2 * b - 9 * b * b) if b < 0.3 else 0.0
            g.location = (x, y, 0.08 + z)
            g.rotation_euler = (0, 0, k)

    # ---- organs
    # stomach: napping, snoring
    ST.location = (-2.25, 4.2, 0.95 + 0.03 * math.sin(f * 0.15))
    ST.scale = (1 + 0.03 * math.sin(f * 0.15),) * 3
    lib.set_face(SF, brows='none', mouth='o', blink=1.0, talk=0.3 + 0.3 * math.sin(f * 0.15))
    zzz_update(ZS[0], ZS[1], f, 1.0 if shot == 'stomach' else 0.0)
    BR.location = (2.25, 4.2, 1.1)
    BR.rotation_euler = (math.radians(-20), 0, math.radians(-15))
    BR.scale = (1, 1, 1)
    BSH.scale = (1, 1, 1)
    POP.scale = (0, 0, 0)
    lib.set_face(BF, brows='none', mouth='smile', sleepy=0.4)
    MU.location = (6.5, 3.85, 0.95)
    MU.rotation_euler = (0, 0, 0)
    wob = math.sin(f * 0.25)
    MU_BODY.scale = (1.25 + 0.05 * wob, 1.05, 0.72 - 0.04 * wob)  # melted jelly
    lib.set_face(MF, brows='none', mouth='flat', blink=1.0)
    if cine:
        BR.location = (CX, -0.5, 1.3)
        BR.rotation_euler = (0, 0, math.radians(180))
        BR.scale = (0.9, 0.9, 0.9)
        BSH.scale = (0, 0, 0)
        POP.scale = (1, 1, 1)
        c = SCREEN_LIGHT.data.color
        lib.set_face(BF, brows='worried' if (f // 40) % 2 else 'none', mouth='o' if (f // 40) % 2 else 'smile', look=(0, 0.5), wide=0.6)
    if shot == 'napwide' and f >= B['jaw']:
        for F_ in (SF, BF):
            lib.set_face(F_, brows='worried', mouth='o', talk=1.0, wide=1.0, look=(-0.6, -0.2))
        BSH.scale = (0, 0, 0)
        ST.rotation_euler = (math.radians(-5), 0, math.radians(15))
    else:
        ST.rotation_euler = (math.radians(-25), 0, math.radians(15))
    if shot in ('party', 'end'):  # everybody awake all night, dancing
        for i, (R, F_, x, y) in enumerate(((ST, SF, -1.9, 3.4), (BR, BF, -0.3, 4.4), (MU, MF, 3.3, 3.6))):
            bounce = abs(math.sin(f * 0.32 + i * 1.3))
            R.location = (x, y, 1.0 + 0.45 * bounce)
            R.rotation_euler = (0, 0.25 * math.sin(f * 0.16 + i), 0.4 * math.sin(f * 0.11 + i))
            lib.set_face(F_, brows='none', mouth='yell', talk=0.6 * bounce, wide=0.8)
        MU_BODY.scale = (1, 1, 1)
        BSH.scale = (1, 1, 1)
        ZS[0].scale = (0, 0, 0)
        DISCO.scale = (0, 0, 0)
        DISCO.rotation_euler = (0, 0, f * 0.05)
        for i, lt in enumerate(PARTY_LIGHTS):
            lt.data.energy = 900 * (0.5 + 0.5 * math.sin(f * 0.4 + i * 2.1))
            lt.location = (3.2 * math.sin(f * 0.08 + i * 2.1), 3.0, 3.0)
    else:
        DISCO.scale = (0, 0, 0)
        for lt in PARTY_LIGHTS:
            lt.data.energy = 0
        ZS[0].scale = (1, 1, 1)
        COLS['organs'].hide_render = False
    COLS['organs'].hide_render = shot in ('counter', 'close', 'wink', 'fake', 'fake2', 'nap', 'napside', 'nightclose', 'frantic', 'king', 'heroclose')

    # clouds drift
    for g, cx in CLOUDS:
        g.location.x = cx + f * 0.004


# ================================================================ render
frames = [f for f in range(tl.TOTAL) if f % 2 == 0 or tl.shot(f - 1) != tl.shot(f)]
todo = ONLY if ONLY else frames[START::STEP]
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
        print(f'[{n}/{len(todo)}] f{f} {time.time() - t0:.0f}s', flush=True)
print('HEART DONE', len(todo), f'{time.time() - t0:.0f}s')
