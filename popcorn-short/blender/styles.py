"""Hairstyle portraits for the salon ad. blender -b --python styles.py -- OUTDIR"""
import math, os, sys, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
OUT = sys.argv[sys.argv.index('--') + 1]; os.makedirs(OUT, exist_ok=True)
for n, (bg, top) in enumerate([((0.95, 0.42, 0.10), (0.05, 0.35, 0.32)), ((0.05, 0.42, 0.40), (0.85, 0.2, 0.3)), ((0.55, 0.12, 0.42), (0.95, 0.7, 0.2))]):
    lib._mats.clear(); sc = lib.reset(); sc.render.resolution_x = sc.render.resolution_y = 640; sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'High Contrast'; sc.view_settings.exposure = 0.35; sc.render.image_settings.file_format = 'JPEG'
    lib.world(bg, 0.7); M, S, Tb = lib.mat, lib.sphere, lib.tube
    sk, hr = M('skin', (0.25, 0.115, 0.055), 0.42, sss=0.15), M('hair', (0.014, 0.009, 0.008), 0.42)
    S((0, 0, 1.0), (0.5, 0.48, 0.56), sk); Tb([(0, 0.05, 0.7), (0, 0.05, 0.1)], 0.17, sk); S((0, 0.05, -0.12), (0.72, 0.42, 0.42), M('top', top, 0.7))
    S((0, -0.475, 0.93), (0.055, 0.05, 0.045), sk)
    for s in (-1, 1):
        S((s * 0.18, -0.425, 1.03), (0.075, 0.05, 0.085), M('w', (0.95, 0.95, 0.93), 0.15)); S((s * 0.175, -0.468, 1.03), (0.042, 0.02, 0.05), M('p', (0.02, 0.01, 0.01), 0.1)); S((s * 0.16, -0.488, 1.05), (0.012, 0.006, 0.012), M('g', (1, 1, 1), 0.2, emit=((1, 1, 1), 3)))
        Tb([(s * 0.27, -0.39, 1.16), (s * 0.18, -0.45, 1.19), (s * 0.09, -0.465, 1.165)], 0.016, hr); S((s * 0.5, 0, 0.98), (0.06, 0.08, 0.1), sk); lib.torus((s * 0.53, -0.03, 0.82), 0.075, 0.014, M('gold', (1, 0.65, 0.15), 0.2, spec=0.9), rot=(math.pi / 2, 0, 0.3))
    Tb([(-0.14, -0.43, 0.80), (0, -0.48, 0.745), (0.14, -0.43, 0.80)], 0.024, M('lip', (0.6, 0.07, 0.10), 0.3))
    S((0, 0.09, 1.16), (0.545, 0.5, 0.48), hr)
    if n == 0:   # knotless braids
        for i in range(17):
            a = math.radians(-20 + i * 220 / 16); x, y = math.cos(a) * 0.52, math.sin(a) * 0.44 + 0.08; k = 1 + 0.25 * abs(math.cos(a))
            for j in range(15): S((x * (0.9 + j * 0.018) * k, y - 0.03 * abs(x), 1.2 - j * 0.105), (0.056, 0.056, 0.074), hr, segs=12, rings=8, sub=0)
    elif n == 1:  # two puffs
        for s in (-1, 1):
            S((s * 0.46, 0.12, 1.62), (0.33, 0.31, 0.31), hr); lib.torus((s * 0.33, 0.1, 1.45), 0.13, 0.035, M('band', (1, 0.75, 0.1), 0.4), rot=(0, s * 0.7, 0))
    else:         # sleek bob
        for i in range(25):
            a = math.radians(-32 + i * 244 / 24); Tb([(math.cos(a) * 0.12, math.sin(a) * 0.12 + 0.08, 1.57), (math.cos(a) * 0.44, math.sin(a) * 0.42 + 0.08, 1.42), (math.cos(a) * 0.6, math.sin(a) * 0.52 + 0.06, 1.1), (math.cos(a) * 0.55, math.sin(a) * 0.48 + 0.02, 0.52)], 0.075, hr)
    lib.area((-2.5, -3, 3.4), (0, 0, 1), 230, 2, (1, 0.93, 0.85)); lib.area((3, -1, 1.6), (0, 0, 1), 110, 1.5, (1, 0.6, 0.5)); lib.area((0.5, 3, 3), (0, 0, 1.2), 260, 1.5, (0.7, 0.85, 1))
    lib.camera((0.35, -4.3, 1.15), (0, 0, 0.95), 62); sc.render.filepath = f'{OUT}/style{n}.jpg'; bpy.ops.render.render(write_still=True)
