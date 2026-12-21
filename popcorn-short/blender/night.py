"""'Same night, twice' sets for the business ads: bedroom + street, shared by all niches.

blender -b --python night.py -- SHOT OUT_DIR SIGN [START STEP | f1,f2,...]
SHOT: see SHOTS (name -> set, frames). Frames are rendered at 720x1280, every 2nd frame ("on twos").
"""
import math, os, random, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

a = sys.argv[sys.argv.index('--') + 1:]
SHOT, OUT, SIGN = a[0], a[1], a[2]
#            set       frames  time of day
SHOTS = {
    'ring':    ('bed', 96, 'miss'),     # phone lights up, nobody moves
    'asleep':  ('bed', 60, 'miss'),     # reveal: the owner sleeping
    'street':  ('street', 120, 'night'),  # she walks past your dark shop, into the one next door
    'answer':  ('bed', 66, 'win'),      # same phone, now glowing green; push in
    'asleep2': ('bed', 72, 'win'),      # still asleep, smiling
    'morning': ('street', 100, 'day'),  # your shop, open, customer walking in
}
SET, N, MODE = SHOTS[SHOT]
random.seed(7)
sc = lib.reset()
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 720, 1280, 100
sc.view_settings.view_transform = 'Filmic'
sc.view_settings.look = 'High Contrast'
E = sc.eevee
E.taa_render_samples = 16
E.use_ssr = SET == 'street'
E.use_gtao = True
E.gtao_distance = 0.6
E.use_bloom = True
E.bloom_threshold, E.bloom_intensity, E.bloom_radius = 0.9, 0.09, 6.0
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 93
M, box, sphere, tube = lib.mat, lib.box, lib.sphere, lib.tube
ease = lambda t: (lambda x: x * x * (3 - 2 * x))(max(0.0, min(1.0, t)))
mix = lambda p, q, t: tuple(x + (y - x) * t for x, y in zip(p, q))


def text(body, loc, size, m, extrude=0.03, rot=(math.pi / 2, 0, 0)):
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.extrude, c.bevel_depth, c.align_x, c.align_y = body, size, extrude, 0.004, 'CENTER', 'CENTER'
    f = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if os.path.exists(f): c.font = bpy.data.fonts.load(f)
    o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    c.materials.append(m)
    return o


def emit(name, col, s):
    return M(name, col, 0.5, emit=(col, s))


def strength(m, v):
    m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = v


cam = lib.camera((0, -5, 1.5), (0, 0, 1), 35)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 1.6 if SET == 'bed' else 4.0


def aim(loc, tgt, lens, focus=None):
    cam.location = loc
    lib.look_at(cam, tgt)
    cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length


skin = M('skin', (0.23, 0.105, 0.05), 0.45, sss=0.15)
hair = M('hair', (0.012, 0.008, 0.007), 0.5)

if SET == 'bed':
    win = MODE == 'win'
    lib.world((0.012, 0.02, 0.06), 1.0)
    wall = M('wall', (0.10, 0.13, 0.26), 0.85)
    box((0, 1.9, 2.5), (5, 0.1, 3), wall, 0.02)
    box((0, 0, -0.05), (5, 4, 0.05), M('floor', (0.09, 0.05, 0.035), 0.5), 0.01)
    # window: night sky, moon, mullions, curtains
    box((-0.55, 1.79, 2.75), (0.72, 0.03, 0.85), emit('sky', (0.03, 0.07, 0.22), 1.0), 0.01)
    sphere((-0.75, 1.7, 3.08), (0.17, 0.02, 0.17), emit('moon', (1, 0.95, 0.8), 5.0))
    fr = M('frame', (0.35, 0.3, 0.32), 0.5)
    for x in (-1.3, -0.55, 0.2): box((x, 1.72, 2.75), (0.035, 0.05, 0.9), fr, 0.01)
    for z in (1.88, 2.75, 3.62): box((-0.55, 1.72, z), (0.8, 0.05, 0.035), fr, 0.01)
    cur = M('curtain', (0.16, 0.10, 0.28), 0.9)
    for s in (-1, 1):
        for i in range(5): tube([(-0.55 + s * (0.86 + i * 0.11), 1.6 + 0.05 * (i % 2), 3.85), (-0.55 + s * (0.88 + i * 0.11), 1.58, 2.7), (-0.55 + s * (0.92 + i * 0.12), 1.6, 1.3)], 0.085, cur)
    # bed + sleeper, lying on the side, facing us
    box((-0.6, 0.55, 0.42), (2.4, 0.85, 0.2), M('sheet', (0.32, 0.34, 0.5), 0.9), 0.12)
    box((1.55, 0.55, 0.85), (0.09, 0.95, 0.75), M('wood', (0.16, 0.07, 0.035), 0.45), 0.06)
    box((0.92, 0.5, 0.74), (0.5, 0.55, 0.13), M('pillow', (0.62, 0.62, 0.78), 0.95), 0.13, rot=(0.12, -0.12, 0))
    duvet = M('duvet', (0.55, 0.13, 0.16) if not win else (0.10, 0.36, 0.28), 0.95)
    H = lib.empty((0.62, 0.2, 1.02), 'head')
    H.rotation_euler = (0, math.radians(68), 0)
    sphere((0, 0, 0), (0.33, 0.32, 0.36), skin, H)
    sphere((0.0, 0.09, 0.2), (0.39, 0.36, 0.31), M('bonnet', (0.75, 0.32, 0.05), 0.25, coat=0.4), H)      # satin bonnet
    lib.torus((0.0, 0.03, 0.17), 0.335, 0.03, M('bonnet2', (0.95, 0.55, 0.12), 0.3), 1.0, H, rot=(-0.3, 0, 0))
    sphere((0, -0.325, -0.06), (0.048, 0.04, 0.038), skin, H)
    for s in (-1, 1):   # closed eyes, lashes down
        tube([(s * 0.2, -0.265, 0.0), (s * 0.135, -0.31, -0.035), (s * 0.07, -0.325, 0.0)], 0.0125, hair, H)
        tube([(s * 0.21, -0.27, 0.085), (s * 0.135, -0.315, 0.105), (s * 0.06, -0.325, 0.09)], 0.014, hair, H)
    lip = M('lip', (0.35, 0.08, 0.07), 0.35)
    if win: tube([(-0.085, -0.31, -0.15), (0, -0.325, -0.19), (0.085, -0.31, -0.15)], 0.017, lip, H)
    else: sphere((0, -0.315, -0.18), (0.035, 0.02, 0.028), M('mouth', (0.05, 0.01, 0.01), 0.5), H)
    BODY = lib.empty((-0.55, 0.45, 0.75), 'body')
    sphere((0.35, 0, 0.12), (0.75, 0.62, 0.42), duvet, BODY, 48, 24)
    sphere((-0.55, 0, 0.05), (1.0, 0.66, 0.36), duvet, BODY, 48, 24)
    box((-0.4, -0.35, -0.18), (1.75, 0.12, 0.3), duvet, 0.12, BODY)
    # nightstand, phone on its stand, glass of water, alarm clock glow
    box((0.12, -1.45, 0.24), (0.85, 0.42, 0.24), M('stand', (0.2, 0.09, 0.045), 0.35, coat=0.3), 0.04)
    P = lib.empty((0.12, -1.5, 0.93), 'phone')
    P.rotation_euler = (math.radians(-13), 0, math.radians(6))
    box((0, 0, 0), (0.235, 0.022, 0.48), M('bezel', (0.012, 0.012, 0.015), 0.2, spec=0.9), 0.035, P)
    bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.pi / 2, 0, 0))
    scr = bpy.context.object
    scr.parent, scr.location, scr.scale = P, (0, -0.0235, 0), (0.425, 0.92, 1)
    sm = bpy.data.materials.new('screen'); sm.use_nodes = True
    nt = sm.node_tree; nt.nodes.clear()
    tex, em, outn = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial')
    d = os.path.dirname(os.path.abspath(__file__))
    tex.image = bpy.data.images.load(os.path.join(d, 'screens', f"{SIGN.lower()}_{'win' if win else 'miss'}.png"))
    nt.links.new(tex.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], outn.inputs[0])
    scr.data.materials.append(sm)
    box((0.12, -1.4, 0.5), (0.2, 0.13, 0.025), M('dock', (0.5, 0.5, 0.55), 0.3, spec=0.9), 0.02)
    sphere((0.7, -1.45, 0.56), (0.09, 0.09, 0.08), M('cup', (0.7, 0.25, 0.12), 0.35), None)
    glow = (0.72, 1.0, 0.82) if win else (0.75, 0.86, 1.0)
    L1 = lib.point((0.25, -1.05, 1.15), 0, glow, 0.25)   # phone light on the face
    L2 = lib.point((0.12, -1.95, 0.95), 0, glow, 0.15)   # spill on the nightstand
    lib.area((-1.9, -1.2, 3.4), (0.5, 0.1, 1.0), 95, 1.2, (0.42, 0.58, 1.0))  # moonlight
    lib.area((2.6, -2.2, 2.6), (0.4, 0, 0.9), 55 if win else 26, 2.0, (1.0, 0.6, 0.35) if win else (0.55, 0.4, 0.95))  # purple rim

    def update(f):
        t = f / N
        br = math.sin(f / 30 * 2 * math.pi * 0.28)
        BODY.scale = (1, 1, 1 + 0.035 * br)
        H.location.z = 1.02 + 0.008 * br
        on = 1.0
        if SHOT == 'ring':
            on = 0.0 if f < 3 else (1.0 if f < 5 else 1.0)
            bz = 1.0 if (6 <= f < 18 or 26 <= f < 38) else 0.0       # vibrates twice
            P.rotation_euler = (math.radians(-13), 0, math.radians(6 + bz * 2.2 * math.sin(f * 2.6)))
            P.location.x = 0.12 + bz * 0.007 * math.sin(f * 3.1)
            k = ease(t * 0.9)
            aim(mix((0.42, -3.35, 1.12), (0.36, -3.05, 1.06), k), (0.12, -1.5, 0.96), 42)
        elif SHOT == 'asleep':
            on = 1.0 if f < 26 else max(0.0, 1 - (f - 26) / 5)          # the screen gives up
            k = ease(f / 26)
            aim(mix((0.36, -3.3, 1.2), (1.0, -2.55, 1.5), k), mix((0.12, -1.0, 1.05), (0.42, 0.2, 1.02), k), 34, mix((0.12, -1.5, 0.95), (0.6, 0.0, 1.05), k))
        elif SHOT == 'answer':
            k = ease(t) ** 1.5
            aim(mix((0.40, -3.25, 1.1), (0.17, -2.25, 0.98), k), (0.12, -1.5, 0.95), 42)
        else:
            k = ease(t)
            aim(mix((1.05, -2.9, 1.55), (0.95, -2.35, 1.42), k), (0.42, 0.2, 1.02), 35, (0.6, 0.0, 1.05))
        em.inputs['Strength'].default_value = 1.5 * on
        L1.data.energy, L2.data.energy = 26 * on, 5 * on

else:
    day = MODE == 'day'
    lib.world((0.62, 0.62, 0.80) if day else (0.010, 0.014, 0.05), 0.9 if day else 1.0)
    box((0, -4.5, -0.1), (12, 4.0, 0.1), M('road', (0.035, 0.035, 0.045), 0.75 if day else 0.16, spec=0.8), 0.01)
    box((0, -0.55, 0.03), (12, 0.75, 0.09), M('pave', (0.32, 0.29, 0.28), 0.8), 0.03)
    for i in range(-4, 5): box((i * 1.7, -4.2, 0.005), (0.45, 0.05, 0.005), M('line', (0.7, 0.62, 0.3), 0.7), 0.004)
    PAL = {'mine': ((0.05, 0.36, 0.30), (0.95, 0.62, 0.12)), 'next': ((0.42, 0.07, 0.20), (0.98, 0.35, 0.55))}
    NEON, INNER = {}, {}
    for key, cx, name in (('mine', -1.55, SIGN), ('next', 1.55, 'NEXT DOOR')):
        body, acc = PAL[key]
        lit = (key == 'next' and not day) or (key == 'mine' and day)
        box((cx, 1.2, 2.3), (1.48, 1.2, 2.3), M('b' + key, body, 0.7), 0.05)
        box((cx, -0.03, 4.55), (1.55, 0.14, 0.09), M('cornice', (0.5, 0.42, 0.36), 0.7), 0.03)
        for x in (-0.75, 0.75):      # upstairs windows
            box((cx + x, -0.02, 3.72), (0.36, 0.04, 0.45), emit(f'up{key}{x}', (1.0, 0.62, 0.25) if (x > 0) == (key == 'next') else (0.03, 0.05, 0.1), 0.0 if day else 1.1), 0.02)
        inner = emit('in' + key, (1.0, 0.60, 0.24) if lit else (0.015, 0.02, 0.035), 1.7 if lit else 0.2)
        INNER[key] = inner
        box((cx + 0.42, -0.02, 1.22), (0.82, 0.05, 0.78), inner, 0.02)       # shop window
        box((cx - 0.88, -0.03, 1.02), (0.36, 0.05, 0.98), inner, 0.02)       # door
        fm = M('fr' + key, (0.03, 0.03, 0.035), 0.4)
        for x in (cx - 0.42, cx + 0.42, cx + 1.26): box((x, -0.09, 1.22), (0.03, 0.03, 0.8), fm, 0.008)
        for z in (0.42, 2.02): box((cx + 0.42, -0.09, z), (0.87, 0.03, 0.035), fm, 0.008)
        for x in (cx - 1.25, cx - 0.51): box((x, -0.09, 1.02), (0.03, 0.03, 1.0), fm, 0.008)
        box((cx - 0.88, -0.09, 2.0), (0.4, 0.03, 0.035), fm, 0.008)
        for i in range(8):           # striped awning
            box((cx - 1.26 + i * 0.36, -0.42, 2.28), (0.178, 0.46, 0.03), M('aw%s%d' % (key, i % 2), acc if i % 2 else (0.9, 0.87, 0.82), 0.7), 0.01, rot=(0.42, 0, 0))
        box((cx, -0.06, 2.86), (1.32, 0.07, 0.28), M('board', (0.02, 0.02, 0.028), 0.35), 0.04)
        NEON[key] = emit('neon' + key, acc if lit else (0.25, 0.25, 0.28), 9.0 if lit and not day else (2.2 if lit else 0.12))
        text(name, (cx, -0.15, 2.86), min(0.40, 2.7 / max(len(name), 5)), NEON[key])
        st = emit('st' + key, (0.2, 1.0, 0.45) if lit else (1.0, 0.10, 0.08), 6.0 if lit else 0.9)
        box((cx - 0.88, -0.10, 1.42), (0.30, 0.015, 0.13), M('plate', (0.012, 0.012, 0.016), 0.4), 0.02)
        text('OPEN' if lit else 'CLOSED', (cx - 0.88, -0.13, 1.42), 0.17, st, 0.01)
        if lit:
            for x in (-0.2, 0.42, 1.0): sphere((cx + x, -0.1, 1.72), (0.05, 0.03, 0.05), emit('bulb', (1, 0.85, 0.6), 14))
            for x, c in ((0.05, (0.12, 0.05, 0.03)), (0.75, (0.05, 0.05, 0.12))):     # silhouettes inside: it's busy
                cm = emit(f'sil{x}{key}', c, 0.35)
                sphere((cx + x, -0.075, 1.28), (0.14, 0.02, 0.16), cm); box((cx + x, -0.075, 0.82), (0.2, 0.012, 0.32), cm, 0.012)
            lib.area((cx, -0.5, 1.9), (cx, -3.0, 0), 95 if not day else 15, 1.6, (1.0, 0.6, 0.5) if key == 'next' else (1.0, 0.85, 0.6))
    for o in bpy.data.lights:
        if o.type == 'AREA': o.specular_factor = 0.0
    # street lamp + skyline
    pole = M('pole', (0.03, 0.03, 0.035), 0.4)
    tube([(-3.25, -1.0, 0), (-3.25, -1.0, 3.6), (-2.75, -1.0, 3.95)], 0.05, pole)
    sphere((-2.65, -1.0, 3.88), (0.16, 0.16, 0.1), emit('lamp', (1, 0.75, 0.4), 0 if day else 9))
    if day:
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(52), 0, math.radians(-38))); s = bpy.context.object.data
        s.energy, s.color, s.angle = 6.5, (1.0, 0.78, 0.48), 0.03
        lib.area((0, -8, 5), (0, 0, 1.5), 260, 6, (1.0, 0.92, 0.82))
    else:
        lib.point((-2.6, -1.3, 3.6), 60, (1, 0.7, 0.35), 0.2)
        lib.area((0, -9, 6), (0, 0, 1.5), 110, 7, (0.35, 0.45, 1.0))
    for i in range(16):
        h = 5.4 + random.random() * 4.5; x = -8 + i * 1.07
        box((x, 7, h / 2), (0.5, 0.4, h / 2), M('sky%d' % (i % 3), ((0.30, 0.42, 0.62) if day else (0.012, 0.017, 0.045)), 0.9), 0.01)
        if not day:
            for _ in range(5): box((x + random.uniform(-.35, .35), 6.58, h - random.uniform(.3, 3.6)), (0.045, 0.02, 0.06), emit('far', (1, 0.7, 0.35), 2.2), 0.003)
    # the customer
    W = lib.empty((0, 0, 0.12), 'walker')
    dress = M('dress', (0.95, 0.60, 0.06), 0.7)
    sphere((0, 0, 1.44), (0.19, 0.18, 0.21), skin, W)
    sphere((0, 0.04, 1.52), (0.215, 0.2, 0.19), hair, W)
    for s in (-1, 1): sphere((s * 0.15, 0.05, 1.70), (0.125, 0.125, 0.12), hair, W)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.33, radius2=0.12, depth=0.82, location=(0, 0, 0.86)); dr = bpy.context.object
    lib.smooth(dr, 0); dr.data.materials.append(dress); dr.parent = W
    sphere((0, 0, 1.2), (0.17, 0.13, 0.14), dress, W)
    for s in (-1, 1):
        sphere((s * 0.07, -0.172, 1.455), (0.021, 0.012, 0.028), M('eye', (0.01, 0.01, 0.01), 0.1), W)
    tube([(-0.05, -0.17, 1.375), (0, -0.182, 1.358), (0.05, -0.17, 1.375)], 0.008, M('lp', (0.35, 0.05, 0.06), 0.4), W)
    LEG, ARM = [], []
    for s in (-1, 1):
        g = lib.child_empty(W, (s * 0.09, 0, 0.5), 'leg'); tube([(0, 0, 0), (0, 0, -0.44)], 0.05, skin, g); sphere((0, -0.05, -0.47), (0.065, 0.11, 0.05), M('shoe', (0.8, 0.12, 0.15), 0.3), g); LEG.append(g)
        g = lib.child_empty(W, (s * 0.18, 0, 1.24), 'arm'); ARM.append(g)
        if s < 0: tube([(0, 0, 0), (-0.04, 0, -0.42)], 0.04, skin, g); sphere((-0.04, 0, -0.45), (0.05, 0.05, 0.055), skin, g)
        else:
            tube([(0, 0, 0), (0.05, -0.05, -0.22), (0.0, -0.28, -0.12)], 0.04, skin, g)
            box((0.0, -0.32, -0.04), (0.05, 0.01, 0.09), emit('ph', (0.7, 0.9, 1.0), 0.8 if day else 7), 0.008, g)
    pl = lib.point((0, -0.6, 1.35), 0 if day else 26, (0.8, 0.9, 1.0), 0.1); pl.parent = W

    def update(f):
        t = f / N
        if not day:   # left (your dark shop) -> a look -> right, into the neighbour's light
            x = -1.95 + 0.55 * ease(f / 26) if f < 44 else -1.4 + 2.05 * ease((f - 44) / 58)
            mv = f < 26 or 44 <= f < 100
            face = 90.0 if f < 24 else (180.0 if f < 42 else 90.0)     # walk right, turn to the closed door, walk on
            y = -0.95
            aim(mix((-0.75, -9.2, 1.75), (0.45, -7.7, 1.65), ease(t)), mix((-0.75, 0, 2.15), (0.5, 0, 2.05), ease(t)), 28, (x, y, 1.2))
        else:
            x = 1.5 - 3.6 * ease(f / 84); face, mv, y = -90.0, f < 84, -0.95
            aim(mix((-0.4, -9.4, 1.8), (-1.35, -7.2, 1.6), ease(t)), mix((-0.4, 0, 2.2), (-1.5, 0, 1.95), ease(t)), 28, (x, y, 1.2))
        W.location = (x, y, 0.12 + (abs(math.sin(f * 0.42)) * 0.035 if mv else 0))
        W.rotation_euler = (0, 0, math.radians(face))
        sw = math.sin(f * 0.42) * 0.55 if mv else 0
        LEG[0].rotation_euler, LEG[1].rotation_euler = (sw, 0, 0), (-sw, 0, 0)
        ARM[0].rotation_euler = (-sw * 0.8, 0, 0)

os.makedirs(OUT, exist_ok=True)
rest = a[3:]
frames = [int(x) for x in rest[0].split(',')] if len(rest) == 1 else list(range(0, N, 2))[int(rest[0])::int(rest[1])] if rest else list(range(0, N, 2))
for f in frames:
    p = os.path.join(OUT, f'{f:04d}.jpg')
    if os.path.exists(p) and len(rest) != 1: continue
    update(f)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
print('SHOT DONE', SHOT)
