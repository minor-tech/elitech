"""Style still for the Heart short: bright, clean, colourful "Body Town".

blender -b --python still_heart.py -- OUT.png
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402

OUT = sys.argv[sys.argv.index('--') + 1]
random.seed(4)
sc = lib.reset()
sc.view_settings.view_transform = 'Standard'  # saturated toy colours (Filmic washes them out)
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35
sc.eevee.taa_render_samples = 48
sc.eevee.use_ssr = False
sc.eevee.shadow_cascade_size = '2048'
lib.world((0.18, 0.5, 1.0), 1.0)

bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
sun = bpy.context.object
sun.data.energy = 3.0
sun.data.angle = math.radians(8)
sun.data.color = (1.0, 0.96, 0.88)
sun.rotation_euler = (math.radians(48), 0, math.radians(-30))
lib.area((0, -8, 4), (0, 0, 2), 180, 8, (1.0, 0.97, 0.95))  # soft front fill (toy look, no harsh shadows)

M = lib.mat
grass = M('grass', (0.12, 0.6, 0.08), 0.8)
plaza = M('plaza', (0.95, 0.85, 0.62), 0.6)
white = M('cloud', (1, 1, 1), 0.9, emit=((1, 1, 1), 0.35))
trunk = M('trunk', (0.45, 0.25, 0.1), 0.8)
leaf = M('leaf', (0.18, 0.7, 0.25), 0.6)
heart_m = M('heart', (0.9, 0.06, 0.12), 0.28, sss=0.15, coat=0.6)
artery = M('artery', (0.95, 0.15, 0.2), 0.3, coat=0.5)
vein = M('vein', (0.2, 0.45, 0.95), 0.3, coat=0.5)
glove = M('glove', (0.98, 0.98, 0.98), 0.4)
shoe = M('shoe', (0.1, 0.45, 1.0), 0.35)
band = M('band', (1.0, 0.85, 0.1), 0.5)
sweat = M('sweat', (0.6, 0.85, 1.0), 0.05, emit=((0.6, 0.85, 1.0), 0.3))
metal = M('metal', (0.75, 0.78, 0.82), 0.25, spec=0.9)
belt = M('belt', (0.12, 0.12, 0.15), 0.7)
tread = M('tread', (0.2, 0.85, 0.9), 0.4)
stomach_m = M('stomach', (1.0, 0.42, 0.55), 0.35, coat=0.4)
brain_m = M('brain', (1.0, 0.48, 0.52), 0.4, coat=0.3)
groove = M('groove', (0.8, 0.28, 0.4), 0.5)
shades = M('shades', (0.02, 0.02, 0.03), 0.05, spec=1.0)
chair_a = M('chairA', (0.1, 0.75, 0.75), 0.5)
chair_b = M('chairB', (1.0, 0.75, 0.1), 0.5)
umb = M('umb', (1.0, 0.3, 0.45), 0.5)
juice = M('juice', (1.0, 0.55, 0.05), 0.15)
straw = M('straw', (0.2, 0.8, 0.3), 0.4)

# ---------------------------------------------------------------- town
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
bpy.context.object.data.materials.append(grass)
lib.box((0, -0.5, 0.03), (4.2, 4.7, 0.05), plaza, bevel=0.04)
HOUSE = [(1.0, 0.45, 0.5), (0.4, 0.75, 1.0), (1.0, 0.85, 0.3), (0.55, 0.9, 0.55), (0.85, 0.55, 1.0), (1.0, 0.6, 0.3)]
for i, x in enumerate((-7.5, -4.6, -1.6, 1.6, 4.6, 7.5)):
    y = 13 + (i % 2) * 1.5
    h = 2.2 + (i * 7 % 3) * 0.6
    body = M(f'house{i}', HOUSE[i], 0.6)
    lib.box((x, y, h / 2), (1.2, 1.2, h / 2), body, bevel=0.08)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.95, depth=1.4, location=(x, y, h + 0.7), rotation=(0, 0, math.pi / 4))
    bpy.context.object.data.materials.append(M('roof', (0.85, 0.2, 0.2), 0.6))
    for wx in (-0.5, 0.5):
        lib.box((x + wx, y - 1.22, h * 0.6), (0.28, 0.03, 0.3), M('win', (0.75, 0.92, 1.0), 0.1, emit=((0.8, 0.95, 1.0), 0.4)), bevel=0.03)
for x, y in ((-5.5, 8), (5.6, 8.5), (-9, 10), (9.5, 10.5), (-3.2, 9.5), (3.4, 10)):
    lib.tube([(x, y, 0), (x, y, 1.4)], 0.16, trunk)
    for k in range(3):
        lib.sphere((x + random.uniform(-0.4, 0.4), y, 1.9 + k * 0.35), (0.85, 0.85, 0.75), leaf, segs=24, rings=12)
for cx, cz, s in ((-4.5, 11, 1.0), (3.5, 12.5, 1.2), (0.5, 14.5, 0.8), (-1.5, 9.8, 0.7)):
    for k in range(5):
        lib.sphere((cx + (k - 2) * 0.9 * s, 22, cz + math.sin(k * 1.3) * 0.35 * s), (0.9 * s, 0.6 * s, 0.75 * s), white, segs=24, rings=12)
# "BODY TOWN" sign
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

# ---------------------------------------------------------------- the treadmill
lib.box((0, 0.2, 0.25), (1.3, 1.6, 0.22), tread, bevel=0.12)
lib.box((0, 0.1, 0.49), (1.05, 1.35, 0.03), belt, bevel=0.02)
for x in (-1.18, 1.18):
    lib.tube([(x, -1.0, 0.4), (x, -1.05, 1.45)], 0.08, metal)
lib.tube([(-1.18, -1.05, 1.45), (0, -1.1, 1.47), (1.18, -1.05, 1.45)], 0.09, metal)

# ---------------------------------------------------------------- the heart: a puffy toy heart icon with stubby limbs
HZ, HS = 0.95, 1.3


def H(x, y, z):
    return (x * HS, y * HS, HZ + z * HS)


cu = bpy.data.curves.new('heartc', 'CURVE')
cu.dimensions = '2D'
cu.fill_mode = 'BOTH'
cu.extrude = 0.18
cu.bevel_depth = 0.24
cu.bevel_resolution = 8
cu.offset = -0.24  # inset the bevel so the silhouette stays the heart outline
sp = cu.splines.new('POLY')
N = 96
sp.points.add(N - 1)
P = []
for i in range(N):
    t = math.tau * i / N
    P.append((16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
for _ in range(30):  # round off the cusp + tip so the bevel can't spike
    P = [((P[i - 1][0] + 2 * P[i][0] + P[(i + 1) % N][0]) / 4, (P[i - 1][1] + 2 * P[i][1] + P[(i + 1) % N][1]) / 4) for i in range(N)]
for i, (x, y) in enumerate(P):
    sp.points[i].co = (x * 0.052, y * 0.052 + 0.85, 0, 1)
sp.use_cyclic_u = True
heart = bpy.data.objects.new('heart', cu)
bpy.context.collection.objects.link(heart)
heart.rotation_euler = (math.pi / 2, 0, 0)
heart.location = (0, 0, HZ)
heart.scale = (HS, HS, HS)
heart.data.materials.append(heart_m)
bpy.context.view_layer.objects.active = heart
heart.select_set(True)
bpy.ops.object.convert(target='MESH')
rm = heart.modifiers.new('rm', 'REMESH')  # voxel remesh welds the bevel's self-overlap at the tip into one clean skin
rm.mode = 'VOXEL'
rm.voxel_size = 0.02
rm.use_smooth_shade = True
sm = heart.modifiers.new('sm', 'SMOOTH')
sm.iterations = 6
sm.factor = 0.6
# aorta arch + vena cava: a little "hairdo"
lib.tube([H(0.1, 0.1, 1.3), H(0.15, 0.1, 1.62), H(0.45, 0.1, 1.68), H(0.6, 0.1, 1.5)], 0.11 * HS, artery)
lib.tube([H(-0.3, 0.12, 1.3), H(-0.34, 0.12, 1.58)], 0.09 * HS, vein)
hroot = lib.empty(H(0, 0, 0), 'heartface')
hroot.scale = (HS, HS, HS)
F = lib.face_rig(hroot, (0, -0.5, 1.02), size=0.55, mouth_at=(0, -0.5, 0.55))
lib.set_face(F, brows='worried', mouth='o', look=(0.3, 0.2), talk=0.7, wide=0.3)
# arms gripping the bar, short legs mid-stride
for sx in (-1, 1):
    lib.tube([H(sx * 0.78, -0.1, 0.75), H(sx * 0.95, -0.55, 0.55), (sx * 1.05, -1.02, 1.47)], 0.1 * HS, heart_m)
    lib.sphere((sx * 1.05, -1.08, 1.47), (0.2, 0.2, 0.2), glove)
lib.tube([H(-0.25, 0, 0.3), (-0.4, -0.35, 0.95), (-0.35, -0.25, 0.64)], 0.13, heart_m)
lib.tube([H(0.25, 0, 0.3), (0.45, 0.3, 1.05), (0.4, 0.6, 0.85)], 0.13, heart_m)
lib.sphere((-0.35, -0.38, 0.62), (0.22, 0.32, 0.14), shoe)
lib.sphere((0.4, 0.65, 0.84), (0.22, 0.32, 0.14), shoe)
# sporty running shorts (cute, and they tidy up where the legs meet the tip)
shorts = M('shorts', (0.1, 0.45, 1.0), 0.45)
lib.sphere(H(0, 0.0, 0.2), (0.78, 0.7, 0.3), shorts)
lib.box(H(0, -0.5, 0.3), (0.62, 0.04, 0.05), M('stripe', (1, 1, 1), 0.5), bevel=0.03)
for (x, z) in ((-0.85, 1.25), (0.85, 1.05), (-0.95, 0.6)):
    lib.sphere(H(x, -0.25, z), (0.08, 0.06, 0.13), sweat, segs=16, rings=8)


# ---------------------------------------------------------------- deckchairs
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
    for sx in (-1, 1):
        lib.sphere((sx * w, y, z), (0.2, 0.05, 0.14), shades, parent)
    lib.tube([(-w + 0.15, y, z + 0.05), (0, y - 0.02, z + 0.08), (w - 0.15, y, z + 0.05)], 0.03, shades, parent)


# Stomach: napping in a deckchair (left)
deckchair(-2.25, 4.2, math.radians(15), chair_a)
st = lib.empty((-2.25, 4.2, 0.95), 'stomach')
st.rotation_euler = (math.radians(-25), 0, math.radians(18))
lib.sphere((0, 0, 0), (0.62, 0.45, 0.5), stomach_m, st)
lib.sphere((0.45, 0, 0.35), (0.25, 0.25, 0.32), stomach_m, st)
Fs = lib.face_rig(st, (0, -0.42, 0.12), size=0.38, mouth_at=(0, -0.42, -0.15))
lib.set_face(Fs, brows='none', mouth='o', blink=1.0)
for k in range(3):  # snore "z" bubbles
    lib.sphere((-0.3 - k * 0.25, -0.5, 0.65 + k * 0.38), (0.07 + k * 0.03,) * 3, M('bubble', (0.85, 0.95, 1.0), 0.05, emit=((0.85, 0.95, 1.0), 0.6)), st, segs=16, rings=8)

# Brain: shades on, juice in hand (right)
deckchair(2.25, 4.2, math.radians(-15), chair_b)
br = lib.empty((2.25, 4.2, 1.1), 'brain')
br.rotation_euler = (math.radians(-20), 0, math.radians(-18))
lib.sphere((0, 0, 0), (0.62, 0.55, 0.48), brain_m, br)
for k in range(7):
    th = -0.9 + k * 0.3
    pts = []
    for j in range(6):
        ph = -1.0 + j * 0.4 + 0.12 * math.sin(j * 2.1 + k)
        pts.append((0.63 * math.sin(ph) * math.cos(th), -0.56 * math.cos(ph) * math.cos(th) * 0.35 + 0.15 * math.sin(th), 0.49 * math.sin(th + 0.9) * 0.9 + 0.05))
    lib.tube([(x, -abs(y) if y < 0 else y, z) for x, y, z in pts], 0.025, groove, br)
lib.box((0, 0.0, 0.47), (0.03, 0.5, 0.03), groove, bevel=0.01, parent=br)
Fb = lib.face_rig(br, (0, -0.5, 0.05), size=0.36, mouth_at=(0, -0.48, -0.22))
lib.set_face(Fb, brows='none', mouth='smile', sleepy=0.4)
sunglasses(br, 0.09, -0.62, 0.16)
lib.tube([(-0.55, -0.1, -0.1), (-0.8, -0.45, 0.05), (-0.55, -0.62, 0.2)], 0.07, brain_m, br)
cup = lib.sphere((-0.52, -0.68, 0.32), (0.13, 0.13, 0.2), juice, br)
lib.tube([(-0.52, -0.68, 0.45), (-0.48, -0.7, 0.68)], 0.025, straw, br)

lib.camera((0, -5.5, 1.25), (0, 0, 1.75), lens=30, dof=(5.5, 11.0))
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('STILL DONE', OUT)
