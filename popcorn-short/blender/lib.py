"""Shared Blender helpers for the glossy-3D cartoon shorts (run inside Blender's Python).

Characters are built from primitives with subdivision + soft glossy materials; faces get
Pixar-style eyes (white, iris, pupil, highlight), curved brows and a sculpted mouth.
"""
import math

import bpy
from mathutils import Vector


# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_gtao = True
    sc.eevee.gtao_distance = 0.6
    sc.eevee.use_soft_shadows = True
    sc.eevee.use_ssr = True
    sc.eevee.use_bloom = True
    sc.eevee.bloom_intensity = 0.02
    sc.view_settings.view_transform = 'Filmic'
    sc.view_settings.look = 'Medium High Contrast'
    sc.view_settings.exposure = -0.8
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.fps = 24
    return sc


def world(color=(0.05, 0.02, 0.03), strength=1.0):
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


def area(loc, target, energy, size, color=(1, 1, 1)):
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object
    o.data.energy = energy
    o.data.size = size
    o.data.color = color
    look_at(o, target)
    return o


def point(loc, energy, color=(1, 1, 1), radius=0.5):
    bpy.ops.object.light_add(type='POINT', location=loc)
    o = bpy.context.object
    o.data.energy = energy
    o.data.color = color
    o.data.shadow_soft_size = radius
    return o


def look_at(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def camera(loc, target, lens=50, dof=None):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    look_at(c, target)
    c.data.lens = lens
    if dof:
        c.data.dof.use_dof = True
        c.data.dof.focus_distance = dof[0]
        c.data.dof.aperture_fstop = dof[1]
    bpy.context.scene.camera = c
    return c


# ------------------------------------------------------------------ materials
_mats = {}


def mat(name, color, rough=0.35, sss=0.0, coat=0.0, bump=None, spec=0.5, emit=None):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = sss
    if sss:
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.08
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*emit[0], 1)
        b.inputs['Emission Strength'].default_value = emit[1]
    if bump:  # (kind, scale, strength)
        kind, scale, strength = bump
        tex = nt.nodes.new('ShaderNodeTexNoise' if kind == 'noise' else 'ShaderNodeTexWave')
        tex.inputs['Scale'].default_value = scale
        if kind == 'wave':
            tex.wave_type = 'RINGS'
            tex.inputs['Distortion'].default_value = 3.0
        bn = nt.nodes.new('ShaderNodeBump')
        bn.inputs['Strength'].default_value = strength
        nt.links.new(tex.outputs['Fac'], bn.inputs['Height'])
        nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    _mats[name] = m
    return m


def smooth(o, levels=2):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth()
    if levels:
        md = o.modifiers.new('sub', 'SUBSURF')
        md.levels = levels
        md.render_levels = levels
    return o


# ------------------------------------------------------------------ primitives
def sphere(loc, scale, m, parent=None, segs=32, rings=16, sub=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(m)
    smooth(o, sub)
    if parent:
        o.parent = parent
    return o


def torus(loc, R, r, m, zs=1.0, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=24)
    o = bpy.context.object
    o.scale = (1, 1, zs)
    o.data.materials.append(m)
    smooth(o, 1)
    if parent:
        o.parent = parent
    return o


def box(loc, scale, m, bevel=0.1, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(m)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL')
        bv.width = bevel
        bv.segments = 5
    smooth(o, 0)
    if parent:
        o.parent = parent
    return o


def tube(points, radius, m, parent=None, caps=True):
    """A rounded tube along a poly-bezier through points (brows, arms, mouths, limbs)."""
    cu = bpy.data.curves.new('tube', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = caps
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('tube', cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def empty(loc, name='rig'):
    bpy.ops.object.empty_add(location=loc)
    o = bpy.context.object
    o.name = name
    return o


# ------------------------------------------------------------------ faces
EYE_W = None


def face(parent, center, normal_y=-1.0, size=1.0, look=(0, 0), brows='angry', mouth='yell', lids=0.0, skin=None, iris=(0.22, 0.12, 0.05), mouth_at=None):
    """Pixar-ish face built on a surface facing -Y. center = point on the surface between the eyes."""
    white = mat('eyewhite', (0.95, 0.95, 0.93), 0.12)
    irism = mat(f'iris{iris}', iris, 0.15)
    pupil = mat('pupil', (0.01, 0.01, 0.01), 0.08)
    hi = mat('hilite', (1, 1, 1), 0.2, emit=((1, 1, 1), 3.0))
    dark = mat('browdark', (0.05, 0.03, 0.02), 0.5)
    mouthm = mat('mouthin', (0.18, 0.02, 0.03), 0.4)
    tongue = mat('tongue', (0.85, 0.3, 0.35), 0.35, sss=0.2)
    teeth = mat('teeth', (0.97, 0.96, 0.92), 0.2)
    cx, cy, cz = center
    s = size
    for side in (-1, 1):
        ex = cx + side * 0.34 * s
        e = sphere((ex, cy, cz), (0.3 * s, 0.22 * s, 0.36 * s), white, parent)
        lx, lz = look
        sphere((ex + lx * 0.08 * s, cy - 0.17 * s, cz - 0.03 * s + lz * 0.08 * s), (0.16 * s, 0.08 * s, 0.18 * s), irism, parent)
        sphere((ex + lx * 0.08 * s, cy - 0.23 * s, cz - 0.03 * s + lz * 0.08 * s), (0.085 * s, 0.04 * s, 0.1 * s), pupil, parent)
        sphere((ex + lx * 0.08 * s - 0.05 * s, cy - 0.27 * s, cz + 0.06 * s + lz * 0.08 * s), (0.035 * s, 0.02 * s, 0.035 * s), hi, parent, sub=0)
        if lids > 0 and skin is not None:
            # upper eyelid: a cap of skin over the top of the eye
            lid = sphere((ex, cy - 0.01 * s, cz + 0.36 * s * (1 - lids) * 0.9), (0.32 * s, 0.24 * s, 0.2 * s), skin, parent)
        # brows
        by = cz + 0.48 * s
        if brows == 'angry':
            pts = [(ex - side * -0.2 * s, cy - 0.2 * s, by + 0.08 * s), (ex, cy - 0.24 * s, by - 0.02 * s), (ex + side * -0.2 * s, cy - 0.2 * s, by - 0.12 * s)]
            pts = [(ex + side * 0.2 * s, cy - 0.2 * s, by + 0.1 * s), (ex, cy - 0.24 * s, by), (ex - side * 0.22 * s, cy - 0.2 * s, by - 0.12 * s)]
        elif brows == 'worried':
            pts = [(ex + side * 0.2 * s, cy - 0.2 * s, by - 0.06 * s), (ex, cy - 0.24 * s, by + 0.02 * s), (ex - side * 0.2 * s, cy - 0.2 * s, by + 0.12 * s)]
        else:
            pts = [(ex + side * 0.2 * s, cy - 0.2 * s, by - 0.02 * s), (ex, cy - 0.24 * s, by + 0.06 * s), (ex - side * 0.2 * s, cy - 0.2 * s, by - 0.02 * s)]
        tube(pts, 0.05 * s, dark, parent)
    if mouth_at is not None:
        cx, cy, mz = mouth_at
    else:
        mz = cz - 0.5 * s
    if mouth == 'yell':
        sphere((cx, cy - 0.02 * s, mz - 0.05 * s), (0.42 * s, 0.14 * s, 0.32 * s), mouthm, parent)
        sphere((cx, cy - 0.08 * s, mz - 0.24 * s), (0.26 * s, 0.12 * s, 0.1 * s), tongue, parent)
        box((cx, cy - 0.12 * s, mz + 0.2 * s), (0.3 * s, 0.04 * s, 0.05 * s), teeth, bevel=0.02 * s, parent=parent)
    elif mouth == 'o':
        sphere((cx, cy - 0.02 * s, mz), (0.14 * s, 0.1 * s, 0.17 * s), mouthm, parent)
    elif mouth == 'grit':
        sphere((cx, cy - 0.02 * s, mz), (0.4 * s, 0.12 * s, 0.14 * s), mouthm, parent)
        box((cx, cy - 0.12 * s, mz), (0.36 * s, 0.04 * s, 0.09 * s), teeth, bevel=0.025 * s, parent=parent)
    elif mouth == 'smirk':
        tube([(cx - 0.22 * s, cy - 0.12 * s, mz + 0.02 * s), (cx, cy - 0.14 * s, mz - 0.06 * s), (cx + 0.24 * s, cy - 0.12 * s, mz + 0.08 * s)], 0.035 * s, dark, parent)
    else:  # flat
        tube([(cx - 0.2 * s, cy - 0.12 * s, mz), (cx, cy - 0.14 * s, mz - 0.02 * s), (cx + 0.2 * s, cy - 0.12 * s, mz)], 0.035 * s, dark, parent)


# ------------------------------------------------------------------ characters
def poop(loc, size=1.0, rot_z=0.0, brows='angry', mouth='yell', look=(0, 0), lids=0.0, tint=0.0, name='poop'):
    rig = empty(loc, name)
    rig.rotation_euler = (0, 0, rot_z)
    c = (0.13 + tint, 0.055 + tint * 0.4, 0.018)
    body = mat(f'poopbody{tint}', c, 0.22, sss=0.12, coat=0.6, bump=('noise', 18, 0.15))
    s = size
    torus((0, 0, 0.42 * s), 1.0 * s, 0.48 * s, body, parent=rig)
    sphere((0, 0, 0.5 * s), (1.0 * s, 1.0 * s, 0.5 * s), body, rig)
    torus((0.05 * s, 0, 1.12 * s), 0.74 * s, 0.4 * s, body, parent=rig)
    sphere((0, 0, 1.15 * s), (0.78 * s, 0.78 * s, 0.45 * s), body, rig)
    torus((-0.04 * s, 0, 1.7 * s), 0.46 * s, 0.31 * s, body, parent=rig)
    sphere((0.0, 0, 1.75 * s), (0.5 * s, 0.5 * s, 0.32 * s), body, rig)
    tip = tube([(0, 0, 1.9 * s), (0.08 * s, 0, 2.18 * s), (0.28 * s, 0, 2.3 * s)], 0.17 * s, body, rig)
    face(rig, (0, -1.02 * s, 1.12 * s), size=0.9 * s, look=look, brows=brows, mouth=mouth, lids=lids, skin=body, mouth_at=(0, -1.42 * s, 0.5 * s))
    return rig


# ------------------------------------------------------------------ toy-style people
def person(loc, skin=(0.36, 0.2, 0.11), shirt=(0.15, 0.4, 0.9), pants=(0.12, 0.14, 0.22), seated=True, wide=1.0,
           brows='none', mouth='flat', look=(0, 0), hat=None, arms='lap', name='person', lids=0.0, height=1.0):
    """Chunky toy proportions: big round head, rounded torso, tube limbs, ball hands."""
    rig = empty(loc, name)
    sk = mat(f'skin{skin}', skin, 0.45, sss=0.3)
    sh = mat(f'shirt{shirt}', shirt, 0.6, bump=('noise', 30, 0.08))
    pa = mat(f'pants{pants}', pants, 0.7)
    shoe = mat('shoe', (0.05, 0.05, 0.06), 0.35)
    hip = 0.0
    tz = 1.15 if seated else 1.95
    h = height
    # torso
    sphere((0, 0, tz), (0.62 * wide, 0.45 * wide, 0.75 * h), sh, rig)
    # head
    hz = tz + 0.75 * h + 0.78
    sphere((0, 0, hz), (0.72, 0.68, 0.74), sk, rig)
    sphere((-0.72, 0, hz), (0.12, 0.08, 0.16), sk, rig)  # ears
    sphere((0.72, 0, hz), (0.12, 0.08, 0.16), sk, rig)
    face(rig, (0, -0.6, hz + 0.05), size=0.62, look=look, brows=brows, mouth=mouth, lids=lids, skin=sk, mouth_at=(0, -0.62, hz - 0.33))
    if hat == 'hair':
        sphere((0, 0.08, hz + 0.32), (0.74, 0.7, 0.48), mat('hair', (0.03, 0.025, 0.02), 0.8, bump=('noise', 60, 0.6)), rig)
    elif hat == 'wrap':
        wrap = mat('wrap', (0.85, 0.3, 0.08), 0.6, bump=('noise', 20, 0.2))
        sphere((0, 0.05, hz + 0.45), (0.8, 0.76, 0.6), wrap, rig)
        sphere((0.25, 0.05, hz + 1.0), (0.42, 0.36, 0.3), wrap, rig)
        torus((0, 0.02, hz + 0.25), 0.72, 0.09, mat('wrapband', (0.1, 0.5, 0.45), 0.5), parent=rig)
        for x in (-0.74, 0.74):
            sphere((x, -0.05, hz - 0.25), (0.08, 0.08, 0.08), mat('gold', (1.0, 0.75, 0.2), 0.2, spec=1.0), rig)
    elif hat == 'cap':
        cap = mat('cap', (0.75, 0.05, 0.05), 0.5)
        sphere((0, 0.05, hz + 0.35), (0.76, 0.72, 0.5), cap, rig)
        box((0, 0.75, hz + 0.25), (0.42, 0.35, 0.04), cap, bevel=0.03, parent=rig)  # brim backwards
    # legs
    if seated:
        for x in (-0.28, 0.28):
            tube([(x * wide, 0, tz - 0.55), (x * wide, -0.75, tz - 0.6), (x * wide, -0.85, tz - 1.4)], 0.2, pa, rig)
            sphere((x * wide, -1.0, tz - 1.55), (0.2, 0.32, 0.14), shoe, rig)
    else:
        for x in (-0.25, 0.25):
            tube([(x, 0, tz - 0.6), (x, 0, tz - 1.2), (x, 0, tz - 1.85)], 0.2, pa, rig)
            sphere((x, -0.12, tz - 1.95), (0.2, 0.32, 0.14), shoe, rig)
    # arms
    sx = 0.6 * wide
    poses = {
        'lap': [((-sx, 0, tz + 0.4), (-sx - 0.2, -0.3, tz - 0.1), (-0.35, -0.6, tz - 0.45)), ((sx, 0, tz + 0.4), (sx + 0.2, -0.3, tz - 0.1), (0.35, -0.6, tz - 0.45))],
        'belly': [((-sx, 0, tz + 0.4), (-sx - 0.25, -0.35, tz), (-0.2, -0.55, tz - 0.15)), ((sx, 0, tz + 0.4), (sx + 0.25, -0.35, tz), (0.2, -0.55, tz - 0.05))],
        'cross': [((-sx, 0, tz + 0.4), (-sx - 0.1, -0.5, tz + 0.05), (0.3, -0.55, tz + 0.2)), ((sx, 0, tz + 0.4), (sx + 0.1, -0.5, tz), (-0.3, -0.6, tz + 0.1))],
        'rail': [((-sx, 0, tz + 0.4), (-sx - 0.3, -0.1, tz - 0.2), (-sx - 0.2, -0.2, tz - 0.6)), ((sx, 0, tz + 0.4), (sx + 0.3, 0, tz + 1.4), (sx + 0.15, 0, tz + 2.3))],
        'point': [((-sx, 0, tz + 0.4), (-sx - 0.7, -0.6, tz + 0.5), (-sx - 1.5, -0.8, tz + 0.6)), ((sx, 0, tz + 0.4), (sx + 0.3, 0, tz + 1.4), (sx + 0.15, 0, tz + 2.3))],
    }
    for arm in poses[arms]:
        tube(list(arm), 0.15, sh if True else sk, rig)
        sphere(arm[2], (0.19, 0.19, 0.19), sk, rig)
    return rig


# ================================================================== animatable rigs
# Every child is created in LOCAL coordinates of its parent empty, so moving/scaling/rotating
# the empty animates the whole part. Variants (brows, mouths, arm poses) are groups toggled by
# scaling their empty to 0.

def child_empty(parent, loc, name):
    o = empty((0, 0, 0), name)
    o.parent = parent
    o.location = loc
    return o


def face_rig(parent, center, size=1.0, mouth_at=None, iris=(0.22, 0.12, 0.05)):
    white = mat('eyewhite', (0.95, 0.95, 0.93), 0.12)
    irism = mat(f'iris{iris}', iris, 0.15)
    pupil = mat('pupil', (0.01, 0.01, 0.01), 0.08)
    hi = mat('hilite', (1, 1, 1), 0.2, emit=((1, 1, 1), 3.0))
    dark = mat('browdark', (0.05, 0.03, 0.02), 0.5)
    mouthm = mat('mouthin', (0.18, 0.02, 0.03), 0.4)
    tongue = mat('tongue', (0.85, 0.3, 0.35), 0.35, sss=0.2)
    teeth = mat('teeth', (0.97, 0.96, 0.92), 0.2)
    s = size
    cx, cy, cz = center
    F = {'eyes': [], 'looks': [], 'brows': {}, 'mouths': {}}
    for side in (-1, 1):
        e = child_empty(parent, (cx + side * 0.34 * s, cy, cz), 'eye')
        sphere((0, 0, 0), (0.3 * s, 0.22 * s, 0.36 * s), white, e)
        lk = child_empty(e, (0, 0, 0), 'look')
        sphere((0, -0.17 * s, -0.03 * s), (0.16 * s, 0.08 * s, 0.18 * s), irism, lk)
        sphere((0, -0.23 * s, -0.03 * s), (0.085 * s, 0.04 * s, 0.1 * s), pupil, lk)
        sphere((-0.05 * s, -0.27 * s, 0.06 * s), (0.035 * s, 0.02 * s, 0.035 * s), hi, lk, sub=0)
        F['eyes'].append(e)
        F['looks'].append(lk)
    by = cz + 0.48 * s
    for kind in ('angry', 'worried', 'none'):
        g = child_empty(parent, (0, 0, 0), f'brow_{kind}')
        for side in (-1, 1):
            ex = cx + side * 0.34 * s
            if kind == 'angry':
                pts = [(ex + side * 0.2 * s, cy - 0.2 * s, by + 0.1 * s), (ex, cy - 0.24 * s, by), (ex - side * 0.22 * s, cy - 0.2 * s, by - 0.12 * s)]
            elif kind == 'worried':
                pts = [(ex + side * 0.2 * s, cy - 0.2 * s, by - 0.06 * s), (ex, cy - 0.24 * s, by + 0.02 * s), (ex - side * 0.2 * s, cy - 0.2 * s, by + 0.12 * s)]
            else:
                pts = [(ex + side * 0.2 * s, cy - 0.2 * s, by - 0.02 * s), (ex, cy - 0.24 * s, by + 0.06 * s), (ex - side * 0.2 * s, cy - 0.2 * s, by - 0.02 * s)]
            tube(pts, 0.05 * s, dark, g)
        F['brows'][kind] = g
    mx, my, mz = mouth_at if mouth_at else (cx, cy, cz - 0.5 * s)
    for kind in ('yell', 'o', 'grit', 'flat', 'smile'):
        g = child_empty(parent, (mx, my, mz), f'mouth_{kind}')
        if kind == 'yell':
            sphere((0, -0.02 * s, -0.05 * s), (0.42 * s, 0.14 * s, 0.32 * s), mouthm, g)
            sphere((0, -0.08 * s, -0.24 * s), (0.26 * s, 0.12 * s, 0.1 * s), tongue, g)
            box((0, -0.12 * s, 0.2 * s), (0.3 * s, 0.04 * s, 0.05 * s), teeth, bevel=0.02 * s, parent=g)
        elif kind == 'o':
            sphere((0, -0.02 * s, 0), (0.17 * s, 0.1 * s, 0.21 * s), mouthm, g)
        elif kind == 'grit':
            sphere((0, -0.02 * s, 0), (0.4 * s, 0.12 * s, 0.14 * s), mouthm, g)
            box((0, -0.12 * s, 0), (0.36 * s, 0.04 * s, 0.09 * s), teeth, bevel=0.025 * s, parent=g)
        elif kind == 'smile':  # open happy grin: dark D-shape with teeth on top and tongue
            sphere((0, -0.02 * s, -0.08 * s), (0.36 * s, 0.12 * s, 0.22 * s), mouthm, g)
            box((0, -0.11 * s, 0.07 * s), (0.27 * s, 0.04 * s, 0.05 * s), teeth, bevel=0.02 * s, parent=g)
            sphere((0, -0.07 * s, -0.2 * s), (0.2 * s, 0.1 * s, 0.08 * s), tongue, g)
        else:
            tube([(-0.2 * s, -0.12 * s, 0.02 * s), (0, -0.14 * s, -0.02 * s), (0.2 * s, -0.12 * s, 0.02 * s)], 0.035 * s, dark, g)
        F['mouths'][kind] = g
    return F


def set_face(F, brows='angry', mouth='yell', look=(0, 0), talk=0.0, blink=0.0, sleepy=0.0, wide=0.0):
    for k, g in F['brows'].items():
        g.scale = (1, 1, 1) if k == brows else (0, 0, 0)
    for k, g in F['mouths'].items():
        if k == mouth:
            open_ = 1.0 + talk * (0.9 if k in ('yell', 'o') else 0.35)
            g.scale = (1 + talk * 0.1, 1, open_)
        else:
            g.scale = (0, 0, 0)
    ez = max(0.08, (1 - blink) * (1 - 0.45 * sleepy) * (1 + 0.15 * wide))
    for e in F['eyes']:
        e.scale = (1 + 0.1 * wide, 1, ez)
    for lk in F['looks']:
        lk.location = (look[0] * 0.08, 0, look[1] * 0.08)


def poop_rig(loc, size=1.0, rot_z=0.0, tint=0.0, name='poop', sign=None):
    rig = empty(loc, name)
    rig.rotation_euler = (0, 0, rot_z)
    c = (0.13 + tint, 0.055 + tint * 0.4, 0.018)
    body = mat(f'poopbody{tint}', c, 0.22, sss=0.12, coat=0.6, bump=('noise', 18, 0.15))
    s = size
    torus((0, 0, 0.42 * s), 1.0 * s, 0.48 * s, body, parent=rig)
    sphere((0, 0, 0.5 * s), (1.0 * s, 1.0 * s, 0.5 * s), body, rig)
    torus((0.05 * s, 0, 1.12 * s), 0.74 * s, 0.4 * s, body, parent=rig)
    sphere((0, 0, 1.15 * s), (0.78 * s, 0.78 * s, 0.45 * s), body, rig)
    torus((-0.04 * s, 0, 1.7 * s), 0.46 * s, 0.31 * s, body, parent=rig)
    sphere((0.0, 0, 1.75 * s), (0.5 * s, 0.5 * s, 0.32 * s), body, rig)
    tube([(0, 0, 1.9 * s), (0.08 * s, 0, 2.18 * s), (0.28 * s, 0, 2.3 * s)], 0.17 * s, body, rig)
    F = face_rig(rig, (0, -1.02 * s, 1.12 * s), size=0.9 * s, mouth_at=(0, -1.42 * s, 0.5 * s))
    if sign:
        g = child_empty(rig, (1.1 * s, -0.6 * s, 1.9 * s), 'sign')
        box((0, 0, 0), (0.75 * s, 0.06 * s, 0.38 * s), mat('signbg', (0.85, 0.93, 1.0), 0.4), bevel=0.15 * s, parent=g)
        bpy.ops.object.text_add(location=(0, 0, 0))
        t = bpy.context.object
        t.data.body = sign
        t.data.align_x = 'CENTER'
        t.data.align_y = 'CENTER'
        t.data.extrude = 0.03
        t.data.size = 0.45 * s
        t.rotation_euler = (math.radians(90), 0, 0)
        t.data.materials.append(mat('signtext', (0.15, 0.35, 0.75), 0.4))
        t.parent = g
        t.location = (0, -0.08 * s, 0)
    return rig, F


def person_rig(loc, skin=(0.36, 0.2, 0.11), shirt=(0.15, 0.4, 0.9), pants=(0.12, 0.14, 0.22), seated=True, wide=1.0,
               hat=None, poses=('lap',), name='person', height=1.0):
    rig = empty(loc, name)
    sk = mat(f'skin{skin}', skin, 0.45, sss=0.3)
    sh = mat(f'shirt{shirt}', shirt, 0.6, bump=('noise', 30, 0.08))
    pa = mat(f'pants{pants}', pants, 0.7)
    shoe = mat('shoe', (0.05, 0.05, 0.06), 0.35)
    tz = 1.15 if seated else 1.95
    h = height
    torso = child_empty(rig, (0, 0, tz), 'torso')
    sphere((0, 0, 0), (0.62 * wide, 0.45 * wide, 0.75 * h), sh, torso)
    head = child_empty(torso, (0, 0, 0.75 * h + 0.78), 'head')
    sphere((0, 0, 0), (0.72, 0.68, 0.74), sk, head)
    sphere((-0.72, 0, 0), (0.12, 0.08, 0.16), sk, head)
    sphere((0.72, 0, 0), (0.12, 0.08, 0.16), sk, head)
    F = face_rig(head, (0, -0.6, 0.05), size=0.62, mouth_at=(0, -0.62, -0.33))
    if hat == 'hair':
        sphere((0, 0.08, 0.32), (0.74, 0.7, 0.48), mat('hair', (0.03, 0.025, 0.02), 0.8, bump=('noise', 60, 0.6)), head)
    elif hat == 'wrap':
        wrap = mat('wrap', (0.85, 0.3, 0.08), 0.6, bump=('noise', 20, 0.2))
        sphere((0, 0.05, 0.45), (0.8, 0.76, 0.6), wrap, head)
        sphere((0.25, 0.05, 1.0), (0.42, 0.36, 0.3), wrap, head)
        torus((0, 0.02, 0.25), 0.72, 0.09, mat('wrapband', (0.1, 0.5, 0.45), 0.5), parent=head)
        for x in (-0.74, 0.74):
            sphere((x, -0.05, -0.25), (0.08, 0.08, 0.08), mat('gold', (1.0, 0.75, 0.2), 0.2, spec=1.0), head)
    elif hat == 'cap':
        cap = mat('cap', (0.75, 0.05, 0.05), 0.5)
        sphere((0, 0.05, 0.35), (0.76, 0.72, 0.5), cap, head)
        box((0, 0.75, 0.25), (0.42, 0.35, 0.04), cap, bevel=0.03, parent=head)
    if seated:
        for x in (-0.28, 0.28):
            tube([(x * wide, 0, tz - 0.55), (x * wide, -0.75, tz - 0.6), (x * wide, -0.85, tz - 1.4)], 0.2, pa, rig)
            sphere((x * wide, -1.0, tz - 1.55), (0.2, 0.32, 0.14), shoe, rig)
    else:
        for x in (-0.25, 0.25):
            tube([(x, 0, tz - 0.6), (x, 0, tz - 1.2), (x, 0, tz - 1.85)], 0.2, pa, rig)
            sphere((x, -0.12, tz - 1.95), (0.2, 0.32, 0.14), shoe, rig)
    sx = 0.6 * wide
    # arm poses in TORSO space (z relative to torso centre)
    P = {
        'lap': [((-sx, 0, 0.4), (-sx - 0.2, -0.3, -0.1), (-0.35, -0.6, -0.45)), ((sx, 0, 0.4), (sx + 0.2, -0.3, -0.1), (0.35, -0.6, -0.45))],
        'belly': [((-sx, 0, 0.4), (-sx - 0.25, -0.35, 0), (-0.2, -0.55, -0.15)), ((sx, 0, 0.4), (sx + 0.25, -0.35, 0), (0.2, -0.55, -0.05))],
        'beg': [((-sx, 0, 0.4), (-sx - 0.2, -0.6, 0.3), (-0.12, -0.8, 0.75)), ((sx, 0, 0.4), (sx + 0.2, -0.6, 0.3), (0.12, -0.8, 0.75))],
        'cross': [((-sx, 0, 0.4), (-sx - 0.1, -0.5, 0.05), (0.3, -0.55, 0.2)), ((sx, 0, 0.4), (sx + 0.1, -0.5, 0), (-0.3, -0.6, 0.1))],
        'nose': [((-sx, 0, 0.4), (-sx - 0.1, -0.5, 0.05), (0.3, -0.55, 0.2)), ((sx, 0, 0.4), (sx + 0.5, -0.3, 0.75), (sx + 0.3, -0.7, 1.3))],
        'rail': [((-sx, 0, 0.4), (-sx - 0.3, -0.1, -0.2), (-sx - 0.2, -0.2, -0.6)), ((sx, 0, 0.4), (sx + 0.3, 0, 1.4), (sx + 0.15, 0, 2.3))],
        'point': [((-sx, 0, 0.4), (-sx - 0.7, -0.6, 0.5), (-sx - 1.5, -0.8, 0.6)), ((sx, 0, 0.4), (sx + 0.3, 0, 1.4), (sx + 0.15, 0, 2.3))],
        'slap': [((-sx, 0, 0.4), (-sx - 0.4, -0.2, 1.2), (-sx - 0.3, -0.1, 2.2)), ((sx, 0, 0.4), (sx + 0.3, 0, 1.4), (sx + 0.15, 0, 2.3))],
    }
    arms = {}
    for p in poses:
        g = child_empty(torso, (0, 0, 0), f'arms_{p}')
        for arm in P[p]:
            tube(list(arm), 0.15, sh, g)
            sphere(arm[2], (0.19, 0.19, 0.19), sk, g)
        arms[p] = g
    return {'rig': rig, 'torso': torso, 'head': head, 'F': F, 'arms': arms}


def set_pose(R, pose):
    for k, g in R['arms'].items():
        g.scale = (1, 1, 1) if k == pose else (0, 0, 0)
