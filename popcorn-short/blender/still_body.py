"""Still 1: the cross-section stage: a pouch of glossy flesh funnelling down to the Anus door,
the poop mob crushed onto it, the whole body sitting on a red matatu seat."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402

out = sys.argv[sys.argv.index('--') + 1]
sc = lib.reset()
lib.world((0.03, 0.01, 0.015))

flesh_cut = lib.mat('fleshcut', (0.72, 0.3, 0.32), 0.45, sss=0.35, coat=0.3, bump=('noise', 6, 0.25))
flesh_in = lib.mat('fleshin', (0.55, 0.1, 0.15), 0.22, sss=0.4, coat=0.9, bump=('wave', 2.0, 0.7))
skin = lib.mat('skinout', (0.36, 0.2, 0.12), 0.5, sss=0.25)
seat = lib.mat('seat', (0.32, 0.015, 0.03), 0.7, bump=('noise', 40, 0.2))
ring_m = lib.mat('ring', (0.78, 0.3, 0.38), 0.25, sss=0.35, coat=0.7, bump=('noise', 10, 0.15))
dark = lib.mat('hole', (0.03, 0.0, 0.01), 0.6)

# ---- slab of flesh (the cut face), with a pouch-shaped chamber: a round belly funnelling down to the exit
slab = lib.box((0, 0.6, 3.4), (7.5, 0.9, 6.4), flesh_cut, bevel=0.3)
cut1 = lib.sphere((0, 0.6, 4.3), (3.2, 3.0, 3.3), dark, segs=48, rings=24, sub=0)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.15, radius2=2.9, depth=2.8, location=(0, 0.6, 1.9))
cut2 = bpy.context.object
for c in (cut1, cut2):
    m = slab.modifiers.new('cav', 'BOOLEAN')
    m.operation = 'DIFFERENCE'
    m.object = c
    c.hide_render = True
    c.hide_viewport = True
# outer skin edge along the bottom (where the body meets the seat)
lib.box((0, -0.32, -0.35), (7.5, 0.06, 0.22), skin, bevel=0.04)

# ---- the chamber's glossy back wall, shaped the same (belly + funnel)
lib.sphere((0, 1.95, 4.3), (3.2, 0.8, 3.3), flesh_in, segs=48, rings=24)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.15, radius2=2.9, depth=2.8, location=(0, 1.5, 1.9))
fun = bpy.context.object
fun.data.materials.append(flesh_in)
lib.smooth(fun, 1)

# ---- the matatu seat under it all
lib.box((0, -1.0, -1.15), (10, 4.5, 0.9), seat, bevel=0.6)
for x in range(-4, 5):
    lib.sphere((x * 1.9, -3.4, -0.25), (0.14, 0.14, 0.08), lib.mat('button', (0.2, 0.01, 0.02), 0.5), segs=16, rings=8)

# ---- ANUS: the puckered door at the bottom of the funnel, with a face on its front rim
A = (0, -0.4, 0.45)
anus = lib.empty(A, 'anus')
lib.torus(A, 1.35, 0.55, ring_m, zs=0.62, parent=anus)
lib.sphere((A[0], A[1], A[2] + 0.22), (0.34, 0.34, 0.07), dark, anus)
for k in range(10):
    a = k / 10 * math.tau
    lib.tube([(math.cos(a) * 0.34, A[1] + math.sin(a) * 0.34, A[2] + 0.26), (math.cos(a) * 0.9, A[1] + math.sin(a) * 0.9, A[2] + 0.34)], 0.045, lib.mat('pucker', (0.55, 0.16, 0.22), 0.4), anus)
front = A[1] - 1.35 - 0.55
lib.face(anus, (0, front + 0.16, A[2] + 0.2), size=0.5, look=(0, 1.2), brows='worried', mouth='grit', mouth_at=(0, front + 0.06, A[2] - 0.06))
for x in (-1.35, 1.4):
    lib.sphere((x, front + 0.35, A[2] + 0.3), (0.09, 0.07, 0.13), lib.mat('sweat', (0.55, 0.8, 1.0), 0.05, coat=1.0), segs=16, rings=8)

# ---- THE POOP MOB: crushed into the funnel, piled on each other, all leaning on the door
lib.poop((0.05, 0.0, 1.05), 0.88, 0.05, 'angry', 'yell', look=(0, -0.8), name='leader')
lib.poop((-1.55, 0.35, 1.75), 0.78, 0.5, 'angry', 'yell', look=(0.9, -0.5), tint=0.03)
lib.poop((1.6, 0.35, 1.8), 0.8, -0.5, 'angry', 'grit', look=(-0.9, -0.5), tint=-0.015)
lib.poop((-0.75, 0.6, 3.0), 0.74, 0.25, 'angry', 'yell', look=(0.4, -0.9), tint=0.05)
lib.poop((0.95, 0.65, 3.15), 0.76, -0.3, 'worried', 'o', look=(-0.4, -0.9), tint=0.0)
lib.poop((-1.9, 0.9, 4.2), 0.62, 0.6, 'angry', 'yell', look=(0.8, -1), tint=0.02)
lib.poop((0.2, 1.0, 4.7), 0.66, 0.0, 'angry', 'grit', look=(0, -1), tint=0.04)
lib.poop((1.95, 0.9, 4.4), 0.6, -0.6, 'angry', 'yell', look=(-0.8, -1), tint=0.01)

# ---- light: warm key, pink fill from inside, cool rim
lib.area((-4, -7, 7), (0, 0, 2.5), 1800, 6, (1.0, 0.92, 0.85))
lib.area((5, -5, 3), (0, 0, 2), 800, 4, (1.0, 0.75, 0.8))
lib.point((0, 0.8, 4.5), 300, (1.0, 0.45, 0.5), 1.0)
lib.area((0, 4, 8), (0, 0, 3), 1200, 5, (0.7, 0.8, 1.0))

lib.camera((0, -13.0, 2.5), (0, 0, 2.55), lens=44, dof=(12.0, 4.0))
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
