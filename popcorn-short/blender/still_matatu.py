"""Still 2: the matatu cabin at night: neon, red tufted seats, Kevo sweating, Mama, the ANGRY conductor."""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402

out = sys.argv[sys.argv.index('--') + 1]
sc = lib.reset()
lib.world((0.01, 0.01, 0.03))
random.seed(3)

wall = lib.mat('wall', (0.08, 0.04, 0.12), 0.5, bump=('noise', 12, 0.1))
seat = lib.mat('seat2', (0.4, 0.01, 0.03), 0.6, bump=('noise', 40, 0.15))
chrome = lib.mat('chrome', (0.8, 0.8, 0.85), 0.12, spec=1.0)
glass = lib.mat('night', (0.01, 0.02, 0.06), 0.1, emit=((0.02, 0.04, 0.12), 0.6))
floor = lib.mat('floor', (0.03, 0.03, 0.035), 0.8)

# back wall + window band with the night city streaming by (glowing bokeh)
lib.box((0, 1.6, 4.0), (9, 0.2, 5), wall, bevel=0.05)
lib.box((0, 1.45, 4.3), (8.5, 0.05, 1.2), glass, bevel=0.02)
for i in range(40):
    c = random.choice([(1, 0.75, 0.3), (1, 0.3, 0.7), (0.3, 0.8, 1), (1, 1, 0.9)])
    r = random.uniform(0.06, 0.2)
    lib.sphere((random.uniform(-8, 8), 1.4, random.uniform(3.3, 5.3)), (r, 0.02, r), lib.mat(f'bok{i}', c, 0.5, emit=(c, random.uniform(3, 9))), segs=12, rings=6, sub=0)
for x in (-5.5, -1.8, 1.8, 5.5):
    lib.box((x, 1.4, 4.3), (0.18, 0.15, 1.3), wall, bevel=0.05)  # window pillars
# neon strips + ceiling + grab rail
lib.box((0, 1.3, 6.1), (9, 0.08, 0.08), lib.mat('neonpink', (1, 0.2, 0.7), 0.3, emit=((1, 0.15, 0.65), 25)), bevel=0)
lib.box((0, 1.3, 5.85), (9, 0.06, 0.04), lib.mat('neoncyan', (0.2, 0.9, 1), 0.3, emit=((0.1, 0.85, 1), 18)), bevel=0)
lib.box((0, -0.8, 6.8), (9, 3, 0.2), wall, bevel=0.05)
lib.tube([(-8, -1.2, 6.1), (8, -1.2, 6.1)], 0.06, chrome)
# stickers
lib.box((-3.4, 1.38, 5.45), (0.9, 0.02, 0.22), lib.mat('stk1', (1, 0.85, 0.1), 0.5), bevel=0.02)
lib.box((3.4, 1.38, 5.45), (0.9, 0.02, 0.22), lib.mat('stk2', (0.1, 0.9, 1), 0.4, emit=((0.1, 0.8, 1), 2)), bevel=0.02)
# bench seat: tufted red back + cushion
lib.box((0, 1.2, 2.3), (6.5, 0.35, 1.3), seat, bevel=0.3)
lib.box((0, 0.2, 0.75), (6.5, 1.1, 0.35), seat, bevel=0.3)
for x in range(-5, 6):
    for z in (1.8, 2.8):
        lib.sphere((x * 1.1, 0.83, z), (0.08, 0.05, 0.08), lib.mat('tuft', (0.18, 0.0, 0.02), 0.5), segs=12, rings=6, sub=0)
lib.box((0, -1.5, -0.3), (10, 4, 0.3), floor, bevel=0)

# passengers
lib.person((-1.55, 0.3, 1.1), skin=(0.3, 0.16, 0.08), shirt=(0.85, 0.2, 0.55), pants=(0.35, 0.1, 0.4), wide=1.45, hat='wrap', brows='angry', mouth='flat', look=(0.9, 0), arms='cross', name='mama', lids=0.35)
lib.person((0.75, 0.3, 1.1), skin=(0.26, 0.14, 0.07), shirt=(0.12, 0.35, 0.85), pants=(0.1, 0.12, 0.2), hat='hair', brows='worried', mouth='grit', look=(0, 0.4), arms='belly', name='kevo')
for k in range(3):  # sweat on Kevo
    lib.sphere((0.75 + (-0.75, 0.8, 0.7)[k], -0.45, 3.95 + (0.2, 0.35, -0.2)[k]), (0.07, 0.05, 0.11), lib.mat('sweat', (0.55, 0.8, 1.0), 0.05, coat=1.0), segs=12, rings=6)
c = lib.person((2.55, -1.3, 0.0), skin=(0.22, 0.12, 0.06), shirt=(0.95, 0.72, 0.1), pants=(0.12, 0.2, 0.4), seated=False, hat='cap', brows='angry', mouth='yell', look=(-1, 0), arms='rail', name='conductor')
c.rotation_euler = (0, 0, math.radians(-25))

# light: neon-tinted fill, warm key, rim
lib.area((-3, -6, 6), (0, 0, 3), 900, 5, (1.0, 0.85, 0.75))
lib.area((4, -4, 5), (1, 0, 3), 500, 3, (1.0, 0.4, 0.8))
lib.area((0, 0.5, 6.5), (0, 0, 2), 500, 6, (0.3, 0.8, 1.0))
lib.camera((0.55, -9.6, 3.3), (0.55, 0, 3.15), lens=30, dof=(9.0, 5.0))
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
