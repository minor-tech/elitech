"""Realistic caricature skit (Cycles path tracing): huge heads, thin bodies, one uncut handheld phone shot.
Run with the bpy 5.x wheel:  python skit.py OUT_DIR PLAN.json W H SAMPLES frame,frame | START STEP
PLAN.json (scripts/skit_plan.py) holds per-frame acting: mouths, poses, camera."""
import numpy as np
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector, Matrix, Euler, noise
OUT, PLAN, W, H, SPP = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); REST = sys.argv[6:]
os.makedirs(OUT, exist_ok=True); random.seed(5); pi = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = sc.collection
sc.render.engine = 'CYCLES'; C = sc.cycles; C.device = 'CPU'; C.samples = SPP; C.use_adaptive_sampling = True; C.adaptive_threshold = .04
C.use_denoising = True; C.denoiser = 'OPENIMAGEDENOISE'; C.denoising_prefilter = 'FAST'; C.denoising_quality = 'BALANCED'; C.max_bounces = 4; C.diffuse_bounces = 2; C.glossy_bounces = 2; C.transmission_bounces = 2; C.sample_clamp_indirect = 4; C.caustics_reflective = C.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPO', '.45'))
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95; sc.render.use_motion_blur = False

# ------------------------------------------------------------------ materials
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, nt.nodes['Principled BSDF']
def N(nt, t, **k):
    n = nt.nodes.new('ShaderNode' + t)
    for a, v in k.items():
        if a in n.inputs: n.inputs[a].default_value = v
        else: setattr(n, a, v)
    return n
def ramp(nt, fac, stops):
    r = N(nt, 'ValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1)
    nt.links.new(fac, r.inputs['Fac']); return r.outputs['Color']
def coords(nt): return N(nt, 'TexCoord').outputs['Object']
def bump(nt, b, layers, dist=.004):
    """layers: (height socket, strength)"""
    prev = None
    for h, s in layers:
        n = N(nt, 'Bump', Strength=s, Distance=dist); nt.links.new(h, n.inputs['Height'])
        if prev: nt.links.new(prev, n.inputs['Normal'])
        prev = n.outputs['Normal']
    nt.links.new(prev, b.inputs['Normal'])
def noi(nt, v, scale, detail=6, rough=.55):
    n = N(nt, 'TexNoise', Scale=scale, Detail=detail, Roughness=rough); nt.links.new(v, n.inputs['Vector']); return n.outputs[0]
def plain(name, c, rough=.6, bs=0, bscale=60, spec=.4, metal=0, coat=0, emit=0):
    m, nt, b = nodes(name); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    v = coords(nt)
    if bs:
        col = ramp(nt, noi(nt, v, bscale * .25), [(.3, tuple(x * .72 for x in c)), (.7, tuple(min(1, x * 1.15) for x in c))]); nt.links.new(col, b.inputs['Base Color']); bump(nt, b, [(noi(nt, v, bscale), bs)])
    if emit: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def skin(name, dark, light, blush):
    m, nt, b = nodes(name); v = coords(nt)
    base = ramp(nt, noi(nt, v, 5, 8, .6), [(.3, dark), (.72, light)])
    mix = N(nt, 'Mix', data_type='RGBA'); mix.inputs['Factor'].default_value = .0; nt.links.new(base, mix.inputs['A']); mix.inputs['B'].default_value = (*blush, 1)
    sp = ramp(nt, noi(nt, v, 42, 3), [(.62, (0, 0, 0)), (.72, (.35, .35, .35))]); nt.links.new(sp, mix.inputs['Factor'])
    at = N(nt, 'Attribute', attribute_name='mouth'); mm = N(nt, 'Mix', data_type='RGBA'); nt.links.new(at.outputs['Fac'], mm.inputs['Factor']); nt.links.new(mix.outputs['Result'], mm.inputs['A']); mm.inputs['B'].default_value = (.03, .004, .006, 1)
    nt.links.new(mm.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value = .22; b.inputs['Subsurface Radius'].default_value = (.03, .012, .006); b.inputs['Subsurface Scale'].default_value = .6
    rr = N(nt, 'MapRange'); rr.inputs['To Min'].default_value = .42; rr.inputs['To Max'].default_value = .62; nt.links.new(noi(nt, v, 9), rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = .55; b.inputs['Coat Weight'].default_value = .05; b.inputs['Coat Roughness'].default_value = .25
    vor = N(nt, 'TexVoronoi', Scale=190); nt.links.new(v, vor.inputs['Vector']); bump(nt, b, [(noi(nt, v, 16, 5), .16), (vor.outputs['Distance'], .28), (noi(nt, v, 260, 2), .18)], .003)
    return m
def cloth(name, c1, c2, scale=26, kind='plaid', weave=420):
    m, nt, b = nodes(name); v = coords(nt); b.inputs['Roughness'].default_value = .88; b.inputs['Sheen Weight'].default_value = .25
    if kind == 'plaid':
        fs = []
        for ax in ('X', 'Z'):
            w = N(nt, 'TexWave', Scale=scale, bands_direction=ax); nt.links.new(v, w.inputs['Vector']); fs.append(w.outputs[1])
        a = N(nt, 'Math', operation='MAXIMUM'); nt.links.new(fs[0], a.inputs[0]); nt.links.new(fs[1], a.inputs[1])
        nt.links.new(ramp(nt, a.outputs[0], [(.9, c1), (.97, c2)]), b.inputs['Base Color'])
    elif kind == 'kitenge':
        vo = N(nt, 'TexVoronoi', Scale=scale); nt.links.new(v, vo.inputs['Vector'])
        nt.links.new(ramp(nt, vo.outputs['Distance'], [(0, (.9, .62, .05)), (.16, (.9, .62, .05)), (.2, (.02, .05, .16)), (.34, c1), (.46, c2), (.6, (.02, .05, .16))]), b.inputs['Base Color'])
        nt.nodes[-1].color_ramp.interpolation = 'CONSTANT'
    else: nt.links.new(ramp(nt, noi(nt, v, 6), [(.3, c1), (.75, c2)]), b.inputs['Base Color'])
    w1 = N(nt, 'TexWave', Scale=weave / 6); nt.links.new(v, w1.inputs['Vector']); bump(nt, b, [(noi(nt, v, 9, 4), .7), (noi(nt, v, weave), .3)], .012); return m

# ------------------------------------------------------------------ geometry
def link(o, parent=None, m=None):
    if o.name not in COL.objects: COL.objects.link(o)
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def empty(loc=(0, 0, 0), parent=None, name='e'):
    o = bpy.data.objects.new(name, None); COL.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def mesh_bm(name, fn):
    bm = bmesh.new(); fn(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); return bpy.data.objects.new(name, me)
def ball(loc, r, m, parent=None, rot=(0, 0, 0), seg=40):
    o = mesh_bm('ball', lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)); o.location, o.scale, o.rotation_euler = loc, (r if isinstance(r, tuple) else (r,) * 3), rot; return link(o, parent, m)
def cube(loc, s, m, parent=None, rot=(0, 0, 0), bev=.01):
    def f(bm):
        bmesh.ops.create_cube(bm, size=2); [setattr(v, 'co', Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))) for v in bm.verts]
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=3, affect='EDGES')
    o = mesh_bm('cube', f); o.location, o.rotation_euler = loc, rot
    o.data.shade_smooth() if bev > .02 else o.data.shade_flat(); return link(o, parent, m)
def cyl(p, q, r, m, parent=None, r2=None, seg=28):
    p, q = Vector(p), Vector(q); d = q - p
    o = mesh_bm('cyl', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)); o.location = (p + q) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return link(o, parent, m)
def tube(pts, rad, m, parent=None, res=10, cyc=False):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 5; cu.resolution_u = res; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); s.use_cyclic_u = cyc; o = bpy.data.objects.new('tube', cu); tube_set(o, pts, rad); return link(o, parent, m)
def tube_set(o, pts, rad=None):
    bp = o.data.splines[0].bezier_points
    for i, p in enumerate(pts):
        bp[i].co = p; bp[i].handle_left_type = bp[i].handle_right_type = 'AUTO'
        if rad is not None: bp[i].radius = rad[i] if isinstance(rad, (list, tuple)) else rad
_u = bmesh.new(); bmesh.ops.create_uvsphere(_u, u_segments=28, v_segments=16, radius=1); _u.verts.ensure_lookup_table(); UV = [tuple(v.co) for v in _u.verts]; UF = [tuple(v.index for v in f.verts) for f in _u.faces]; _u.free()
def blob(parts, voxel, m, parent=None, smooth=6, disp=None):
    """union of spheres/capsules -> voxel remesh -> smooth: an organic, sculpted surface"""
    V, Fc = [], []
    for p in parts:
        if len(p) == 2: a, b, r1, r2 = p[0], p[0], p[1], p[1]
        else: a, b, r1, r2 = p
        a, b = Vector(a), Vector(b); r1 = r1 if isinstance(r1, tuple) else (r1,) * 3; r2 = r2 if isinstance(r2, tuple) else (r2,) * 3
        n = 1 if a == b else max(2, int((b - a).length / (min(*r1, *r2) * .35)) + 1)
        for i in range(n):
            t = i / max(1, n - 1); r = [x + (y - x) * t for x, y in zip(r1, r2)]; c = a.lerp(b, t); k = len(V)
            V += [(c.x + x * r[0], c.y + y * r[1], c.z + z * r[2]) for x, y, z in UV]; Fc += [tuple(j + k for j in q) for q in UF]
    me0 = bpy.data.meshes.new('blob'); me0.from_pydata(V, [], Fc); me0.update()
    o = link(bpy.data.objects.new('blob', me0)); bpy.context.view_layer.objects.active = o
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); o.modifiers.clear(); o.data = me; me.materials.clear(); me.materials.append(m); me.shade_smooth()
    if disp:
        a, sc_ = disp
        for v in me.vertices: v.co += v.normal * (noise.fractal(v.co * sc_, 1, 2, 4) * a)
    if parent: o.parent = parent
    return o

import time as _T; _t0 = _T.time()
def lap(s): print('LAP', s, round(_T.time() - _t0, 1), flush=True)
class Face:
    """huge head: sculpted skull, bulging eyes with lids, brows, jaw that drops, lips, teeth, tongue"""
    def __init__(s, parent, sk, w=1.0, chub=0.0, lipc=(.32, .11, .09), brow=.012, iris=(.09, .035, .012)):
        s.r = empty(parent=parent, name='head'); c = chub
        P = [((0, .03, .15), (.255 * w, .28, .27)), ((0, -.05, -.04), (.215 * w, .215, .27)), ((0, -.06, -.25), ((.155 + .06 * c) * w, .165, .14)), ((0, -.15, -.32), (.082, .07, .07)), ((0, .1, -.12), (.18 * w, .18, .22)),
             ((0, -.235, .055), (0, -.292, -.085), (.026, .03, .03), (.043, .046, .038)), ((0, -.21, -.2), (.108 * w, .065, .075)), ((0, .03, -.28), (0, .05, -.52), .085, .075)]
        for x in (-1, 1): P += [((x * .125 * w, -.135, -.10), (.092 + .03 * c, .085 + .012 * c, .095 + .02 * c)), ((x * .095 * w, -.196, .10), (.095, .052, .042)), ((x * .052, -.268, -.1), (.031, .038, .027))]
        if c: P += [((0, -.07, -.33), (.165, .15, .11))]
        s.h = blob(P, .0095, sk, s.r, 22, (.0025, 7)); s.w = w
        # jaw drop + smile as shape keys on the sculpt
        n = len(s.h.data.vertices); B = np.empty(n * 3, np.float32); s.h.data.vertices.foreach_get('co', B); s.B = B = B.reshape(-1, 3); x, y, z = B.T
        f = np.clip((-.205 - z) / .06, 0, 1) * np.clip((.12 - y) / .16, 0, 1) * np.clip((z + .56) / .12, 0, 1); s.dj = np.stack([-x * .06 * f, .022 * f, -.085 * f], 1)
        q = np.exp(-((np.abs(x) - .13 * w) ** 2 + (z + .13) ** 2 * 1.2) / .0045) * (y < -.05); s.dg = np.stack([.012 * q * np.sign(x), -.018 * q, .032 * q], 1)
        s.front = np.where((y < -.10) & (np.abs(x) < .16) & (z < -.10) & (z > -.36))[0]; s.h.data.attributes.new('mouth', 'FLOAT', 'POINT')
        dark, teeth, tong = plain('mouth', (.035, .006, .008), .5), plain('teeth', (.82, .76, .62), .18, coat=.5), plain('tongue', (.42, .10, .10), .3, .3, 90)
        s.te = blob([((x * .0165, -.268 + abs(x) ** 2 * .0021, -.199), (.0088, .007, .0135)) for x in range(-4, 5)], .0028, teeth, s.r, 1); s.to = ball((0, -.240, -.25), (.05, .03, .014), tong, s.r)
        lm = skin('lips', tuple(x * .8 for x in lipc), lipc, lipc); lm.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .35
        s.lu = tube([(0, 0, 0)] * 5, [.003, .0105, .0095, .0105, .003], lm, s.r, 12); s.ll = tube([(0, 0, 0)] * 5, [.003, .012, .0145, .012, .003], lm, s.r, 12)
        s.eye, s.lid, s.brow = [], [], []
        em, nt, b = nodes('eye'); v = coords(nt); sep = N(nt, 'VectorMath', operation='LENGTH'); mul = N(nt, 'VectorMath', operation='MULTIPLY'); mul.inputs[1].default_value = (1, 0, 1); nt.links.new(v, mul.inputs[0]); nt.links.new(mul.outputs[0], sep.inputs[0])
        nt.links.new(ramp(nt, sep.outputs['Value'], [(0, (.004, .004, .004)), (.19, (.004, .004, .004)), (.22, iris), (.42, tuple(x * 1.7 for x in iris)), (.47, (.02, .012, .008)), (.52, (.72, .66, .58)), (.95, (.62, .38, .32))]), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .08; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02
        hair = plain('brow', (.008, .006, .005), .6)
        for x in (-1, 1):
            e = empty((x * .098 * w, -.196, .012), s.r); s.eye.append(ball((0, 0, 0), .058, em, e))
            L = []
            for up in (1, 0):
                def half(bm):
                    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z < -.02], context='VERTS')
                o = mesh_bm('lid', half); o.scale = (.0635,) * 3; so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .1; link(o, e, sk); L.append(o)
            s.lid.append(L); B = empty((x * .1 * w, -.262, .118), s.r); s.brow.append(B)
            for i in range(90):
                u = random.uniform(-1, 1); zz = random.uniform(-1, 1) * .8 * brow * (1.1 - .55 * max(0, u)); base = Vector((x * u * .07, .014 * u * u + .012, zz - .018 * u * u + .008)); d = Vector((x * random.uniform(.012, .020), -.003, random.uniform(-.004, .004)))
                tube([base, base + d * .5 + Vector((0, -.003, 0)), base + d], [.0021, .0017, .0004], hair, B, 2)
        for x in (-1, 1):      # ears
            blob([((x * .25 * w, .03, .02), (x * .278 * w, .055, .06), (.018, .035, .04), (.018, .035, .045)), ((x * .262 * w, .04, -.05), (.018, .028, .035))], .008, sk, s.r, 3)
            tube([(x * .272 * w, .0, -.055), (x * .292 * w, .02, .02), (x * .298 * w, .06, .098), (x * .288 * w, .095, .07), (x * .276 * w, .09, 0)], .0105, sk, s.r)
    def set(s, mouth=0, grin=0, look=(0, 0), lid=0, brow=0, sad=0, wide=0):
        """mouth 0..1, lid 0 open..1 shut, brow -1 angry..1 raised"""
        V = s.B + s.dj * mouth + s.dg * grin; F_ = V[s.front]; wd = (.088 + .018 * grin - .018 * mouth) * s.w; o = .085 * mouth; zc = -.213; c = .022 * grin - .016 * sad
        def seat(x, z, out):       # lips sit on the face surface wherever the jaw has moved it
            k = np.argsort((F_[:, 0] - x) ** 2 + (F_[:, 2] - z) ** 2)[:6]; return (x, float(F_[k, 1].mean()) - out, z)
        up = [(-wd, c), (-wd * .5, .013 + .008 * mouth + c * .3), (0, .009 + .010 * mouth), (wd * .5, .013 + .008 * mouth + c * .3), (wd, c)]; lo = [(-wd, c), (-wd * .55, -.012 - o * .74), (0, -.016 - o), (wd * .55, -.012 - o * .74), (wd, c)]
        tube_set(s.lu, [seat(x, zc + z, .001) for x, z in up]); tube_set(s.ll, [seat(x, zc + z, .002) for x, z in lo])
        # carve the open mouth: skin between the lips is pushed inside and goes dark
        X, Z = F_[:, 0], F_[:, 2] - zc; hi = np.interp(X, *zip(*up)); lw = np.interp(X, *zip(*lo)); ins = np.clip(np.minimum(hi - Z, Z - lw) / .008, 0, 1) * (np.abs(X) < wd * .97) * min(1, mouth * 8 + (grin > .5) * 1.0)
        V[s.front, 1] += .085 * ins; mk = np.zeros(len(V), np.float32); mk[s.front] = np.clip(ins * 1.6, 0, 1); me = s.h.data; me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.attributes['mouth'].data.foreach_set('value', mk); me.update()
        yl = seat(0, zc + .02, 0)[1]; show = mouth > .1 or grin > .5; s.te.location.y = yl + .268 + .010; s.te.location.z = -.009 + .010 * mouth; s.te.scale = (1, 1, 1 if show else .001)
        s.to.location = (0, yl + .034, zc - .012 - .070 * mouth); s.to.scale = (.05, .03, .014) if mouth > .15 else (.001,) * 3
        for i, x in enumerate((-1, 1)):
            s.eye[i].rotation_euler = (look[1], 0, look[0]); s.eye[i].scale = (.058 * (1 + .08 * wide),) * 3
            a = 0
            s.lid[i][0].rotation_euler = (math.radians(-20 + 58 * lid - 13 * wide * (1 - lid) + 9 * max(0, -brow) * (1 - lid)), x * -.10 * (1 if brow < 0 else -.4), 0)
            s.lid[i][1].rotation_euler = (math.radians(180 + 36 - 30 * lid + 8 * wide), 0, 0)
            s.brow[i].location.z = .118 + .040 * max(0, brow) - .012 * max(0, -brow) + .012 * wide; s.brow[i].rotation_euler = (0, x * (-.38 * min(0, brow) * -1 + .22 * sad), 0)

def hand(kind, sk, parent):
    z = -.052; P = [((0, 0, -.03), (.03, .016, .036))]
    fx = (-.022, -.0075, .0075, .022)
    for i, x in enumerate(fx):
        if kind == 'point' and i == 0 or kind == 'open': sp = (x * 1.7 if kind == 'open' else x); P.append(((x, 0, z), (sp, -.004, z - .058 + .006 * abs(i - 1.4)), .0088, .0072))
        else: P += [((x, -.002, z), (x, -.022, z - .014), .0095, .009), ((x, -.022, z - .014), (x, -.028, z + .012), .009, .008)]
    P.append(((-.024, -.004, -.018), (-.05 if kind == 'open' else -.02, -.018 if kind == 'open' else -.034, -.045), .011, .009)); return blob(P, .0042, sk, parent, 3)

class Guy:
    def __init__(s, x, y, sk, w, chub, lipc, hz):
        s.root = empty((x, y, 0)); s.sk = sk; s.hips = empty((0, 0, .62), s.root); s.chest = empty((0, 0, .40), s.hips); s.neck = empty((0, -.005, .14), s.chest)
        s.f = Face(s.neck, sk, w, chub, lipc); s.f.r.location = (0, 0, hz); s.arms = []
    def arm(s, side, m, r, cuff=None, hands=('open', 'fist', 'point')):
        A = dict(side=side, t=tube([(0, 0, 0)] * 4, r, m, s.chest, 12), h={}); A['w'] = empty(parent=s.chest)
        for k in hands: A['h'][k] = hand(k, s.sk, A['w']); A['h'][k].scale = (1.45 * (-1 if side > 0 else 1), 1.45, 1.45)
        s.arms.append(A); return A
    def pose(s, i, tgt, kind, roll=0, sh=(.15, 0, .05), l1=.27, l2=.27, bend=(0, .5, -1), fwd=None):
        A = s.arms[i]; S = Vector((sh[0] * A['side'], sh[1], sh[2])); T = Vector(tgt); d = T - S; L = min(d.length, l1 + l2 - .005); d = d.normalized(); T = S + d * L
        a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); hh = math.sqrt(max(0, l1 * l1 - a * a)); b = Vector((bend[0] * A['side'], bend[1], bend[2])); b = (b - d * b.dot(d)).normalized(); E_ = S + d * a + b * hh
        tube_set(A['t'], [S, S.lerp(E_, .55), E_, T]); dr = (Vector(fwd) if fwd else (T - E_)).normalized(); A['w'].location = T
        A['w'].rotation_euler = (dr.to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler()
        for k, o in A['h'].items(): o.hide_render = k != kind
    def legs(s, m, r, shoe, sp=.075):
        for x in (-1, 1): tube([(x * .055, 0, .64), (x * sp, -.015, .36), (x * sp, .0, .075)], [r * 1.15, r, r * 1.05], m, s.root, 12); shoe(x * sp)

# ------------------------------------------------------------------ the two stars
sk1, sk2 = skin('skin1', (.13, .055, .028), (.245, .115, .06), (.26, .09, .055)), skin('skin2', (.19, .085, .045), (.33, .165, .09), (.36, .13, .085))
suit = cloth('suit', (.115, .12, .135), (.20, .19, .17), 9, 'plaid'); shirt = cloth('shirt', (.72, .72, .70), (.84, .84, .82), kind='p'); tie = cloth('tie', (.42, .015, .02), (.55, .03, .03), kind='p'); blk = plain('shoe', (.012, .011, .011), .25, .15, 40, coat=.4); hair1 = plain('hair', (.007, .006, .006), .85, 1.0, 330)
M = Guy(-.36, 0, sk1, .88, 0, (.20, .085, .065), .53)      # thin, tall, serious
# jacket three sizes too big, with real folds
blob([((-.17, 0, .055), (.17, 0, .055), (.085, .085, .06), (.085, .085, .06)), ((0, 0, .03), (0, 0, -.2), (.155, .092, .08), (.128, .088, .08)), ((0, .005, -.2), (0, .005, -.45), (.13, .09, .08), (.165, .108, .05))], .011, suit, M.chest, 4, (.014, 7))
cube((0, -.088, .015), (.043, .012, .10), shirt, M.chest, (.10, 0, 0), .01); tube([(0, -.103, .10), (.004, -.112, .02), (-.004, -.112, -.10), (.0, -.116, -.19)], [.010, .015, .021, .008], tie, M.chest).scale = (1.2, 1.03, 1); ball((0, -.106, .105), (.02, .015, .016), tie, M.chest).location.y += .008
for x in (-1, 1):
    tube([(x * .05, -.06, .13), (x * .063, -.107, .03), (x * .036, -.116, -.09), (x * .006, -.110, -.2)], [.016, .026, .024, .008], suit, M.chest).scale = (1, 1, 1)
    tube([(x * .02, -.07, .125), (x * .055, -.055, .135), (x * .075, .0, .13)], [.012, .016, .014], shirt, M.chest)
for z in (-.24, -.33): ball((.006, -.122, z), (.011, .005, .011), blk, M.chest)
trou = cloth('trou', (.10, .105, .118), (.18, .17, .155), 9, 'plaid')
M.legs(trou, [.066, .06, .07][1], lambda x: (blob([((x, -.02, .035), (x * 1.15, -.17, .026), (.05, .06, .034), (.04, .055, .024)), ((x, .02, .05), (.044, .046, .05))], .008, blk, M.root, 3)), .085)
for sd in (-1, 1): M.arm(sd, suit, [.064, .062, .058, .066])
blob([((0, .045, .19), (.232, .262, .245)), ((0, .09, .02), (.21, .2, .2))], .012, hair1, M.f.r, 8, (.0015, 60))
for i in range(60):     # thin proud moustache
    u = random.uniform(-1, 1); b = Vector((u * .058, -.272 + .02 * u * u, -.172 - .008 * abs(u))); tube([b, b + Vector((u * .012, -.006, -.006)), b + Vector((u * .022, -.004, -.013))], [.0019, .0016, .0004], hair1, M.f.r, 2)

dress = cloth('dress', (.75, .09, .05), (.03, .32, .30), 13, 'kitenge'); apr = cloth('apron', (.86, .55, .03), (.95, .68, .07), kind='p'); hair2 = plain('hair2', (.012, .008, .007), .6, .9, 120); pink = plain('roller', (.92, .16, .38), .45, 1, 150)
G = Guy(.38, .02, sk2, 1.1, 1.0, (.30, .07, .075), .50)     # Mama Salon
blob([((-.12, 0, .05), (.12, 0, .05), (.062, .07, .055), (.062, .07, .055)), ((0, 0, .03), (0, 0, -.18), (.125, .085, .07), (.10, .078, .07)), ((0, 0, -.2), (0, 0, -.52), (.115, .09, .07), (.185, .13, .06))], .011, dress, G.chest, 4, (.010, 8))
blob([((0, -.065, -.02), (0, -.088, -.18), (.075, .03, .06), (.095, .032, .06)), ((0, -.09, -.2), (0, -.125, -.46), (.105, .03, .05), (.13, .032, .04))], .01, apr, G.chest, 4, (.006, 10)); tube([(-.06, -.07, .03), (-.05, -.02, .13), (0, .05, .13), (.05, -.02, .13), (.06, -.07, .03)], .009, apr, G.chest); cube((.0, -.128, -.27), (.055, .008, .04), cloth('pk', (.75, .45, .02), (.85, .55, .04), kind='p'), G.chest, (.12, 0, 0), .006)
G.legs(sk2, .036, lambda x: (blob([((x, -.01, .035), (x * 1.1, -.12, .028), (.036, .04, .026), (.036, .035, .018))], .007, sk2, G.root, 3), cube((x * 1.05, -.06, .012), (.05, .11, .012), plain('slip', (.05, .25, .8), .6), G.root, bev=.011), tube([(x - .045, -.08, .02), (x, -.09, .062), (x + .05, -.08, .02)], .012, plain('strap', (.9, .9, .9), .5), G.root)))
for sd in (-1, 1): G.arm(sd, sk2, [.04, .036, .031, .026]); tube([(sd * .115, 0, .055), (sd * .17, 0, .02), (sd * .2, 0, -.035)], [.06, .066, .062], dress, G.chest)
blob([((0, .05, .19), (.284, .262, .245)), ((0, .1, .0), (.25, .19, .2))], .012, hair2, G.f.r, 3, (.004, 30))
for row, (el, n, r) in enumerate(((18, 7, .27), (46, 6, .275), (74, 3, .275))):    # pink rollers with hair wound round them
    for i in range(n):
        az = math.radians(-180 + (i + .5 * (row % 2) + .25) * 360 / n) if row else math.radians(180 + (i + .5) * 180 / n - 0); e = math.radians(el + 14); d = Vector((math.cos(az) * math.cos(e) * 1.1, math.sin(az) * math.cos(e), math.sin(e))); 
        c = Vector((0, .04, .15)) + d * (r + .012); t = Vector((-math.sin(az), math.cos(az), 0)); cyl(c - t * .064, c + t * .064, .038, pink, G.f.r); cyl(c - t * .036, c + t * .036, .0425, hair2, G.f.r)
        for q in (-1, 1): cyl(c + t * .064 * q, c + t * .066 * q, .029, plain('hole', (.12, .01, .04), .8), G.f.r)
gold = plain('gold', (.95, .62, .2), .22, metal=1)
for x in (-1, 1):
    me = mesh_bm('ring', lambda bm: None); bpy.data.meshes.remove(me.data) if False else None
    tube([(x * .305 + math.sin(a) * .0, .035 + math.sin(a) * .052, -.135 + math.cos(a) * .052) for a in [i * pi / 4 for i in range(8)]], .0065, gold, G.f.r, 8, True)
comb = empty(parent=G.arms[0]['w']); cm = plain('comb', (.02, .10, .34), .3, coat=.4)
cube((0, -.045, -.05 + .02), (.014, .012, .23), cm, comb, bev=.008).location = (0, -.03, .10)
for i in range(17): cube((.055, -.03, .315 - i * .0165), (.05, .005, .0042), cm, comb, bev=.0015)

lap('stars')
def wallmat(name, c, sc_=1):
    m, nt, b = nodes(name); v = coords(nt); sx = N(nt, 'SeparateXYZ'); nt.links.new(v, sx.inputs[0]); a = noi(nt, v, 2.2, 10, .65); base = ramp(nt, a, [(.35, tuple(x * .62 for x in c)), (.52, c), (.72, tuple(min(1, x * 1.25) for x in c))])
    ad = N(nt, 'Math', operation='ADD'); mu = N(nt, 'Math', operation='MULTIPLY'); mu.inputs[1].default_value = .55; nt.links.new(noi(nt, v, 5, 8), mu.inputs[0]); nt.links.new(sx.outputs['Z'], ad.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1])
    mr = N(nt, 'MapRange'); mr.inputs['From Min'].default_value = -.95; mr.inputs['From Max'].default_value = -.35; nt.links.new(ad.outputs[0], mr.inputs['Value']); mx = N(nt, 'Mix', data_type='RGBA'); nt.links.new(mr.outputs['Result'], mx.inputs['Factor']); mx.inputs['A'].default_value = (.24, .115, .055, 1); nt.links.new(base, mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .85; bump(nt, b, [(noi(nt, v, 24, 8), .55), (a, .5)], .02); return m
turq = wallmat('turq', (.10, .46, .47)); cube((-.55, 1.35, 1.55), (1.05, .08, 1.55), turq, bev=0); cube((2.05, 1.35, 1.55), (.95, .08, 1.55), turq, bev=0); cube((.8, 1.35, 2.6), (.32, .08, .5), turq, bev=0)
wood = plain('wood', (.17, .075, .035), .6, .8, 30); [cube((x, 1.29, 1.04), (.03, .09, 1.06), wood) for x in (.5, 1.1)]; cube((.8, 1.29, 2.1), (.33, .09, .03), wood)
cube((.8, 2.6, 1.0), (.7, .02, 1.1), plain('in', (.05, .035, .03), .9), bev=0); cube((.66, 2.4, 1.25), (.2, .02, .3), plain('mirror', (.55, .6, .62), .08, metal=1)); cube((.8, 2.0, .45), (.2, .2, .04), plain('seat', (.5, .03, .04), .4), bev=.02)
CUR = []      # bead curtain
for i in range(13):
    x = .53 + i * .045; m = plain(f'bead{i%4}', ((.75, .08, .1), (.9, .65, .1), (.1, .35, .7), (.85, .85, .8))[i % 4], .3, coat=.4); CUR.append((x, tube([(x, 1.25, 2.06), (x, 1.25, 1.6), (x, 1.25, 1.1), (x, 1.25, .62 + .1 * (i % 3))], .0085, m)))
iron = plain('iron', (.42, .36, .32), .42, .5, 14, metal=.7)
def mabati(bm):
    nx, ny = 260, 6; vs = [[bm.verts.new(((i / nx - .5) * 4.6, -(j / ny) * .85, .022 * math.sin(i / nx * 4.6 / .076 * 2 * pi))) for i in range(nx + 1)] for j in range(ny + 1)]
    [bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i])) for j in range(ny) for i in range(nx)]
o = mesh_bm('mabati', mabati); o.location, o.rotation_euler = (.7, 1.4, 3.16), (.22, 0, 0); link(o, None, iron); [cyl((x, .62, 0), (x, .62, 2.96), .028, wood) for x in (-1.45, 2.8)]
sign = plain('sign', (.93, .90, .78), .7, .5, 8); cube((.1, 1.2, 2.62), (1.12, .02, .27), sign, rot=(0, .018, 0)); FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'LuckiestGuy.ttf')
def txt(t, loc, size, m, rot=0):
    c = bpy.data.curves.new('t', 'FONT'); c.body, c.size, c.align_x, c.align_y, c.extrude = t, size, 'CENTER', 'CENTER', .002
    if os.path.exists(FT): c.font = bpy.data.fonts.load(FT)
    o = bpy.data.objects.new('t', c); o.location, o.rotation_euler = loc, (pi / 2, rot, 0); return link(o, None, m)
txt('MAMA ROLLERS', (.1, 1.176, 2.75), .155, plain('ink', (.02, .06, .22), .7), .018); txt('SALON', (.1, 1.176, 2.53), .30, plain('red', (.66, .03, .03), .6, .4, 30), .018)
cube((-.62, 1.24, 1.12), (.40, .03, .36), plain('glass', (.05, .06, .07), .06, spec=.8), bev=0); [cube((x, 1.2, 1.12), (.012, .012, .37), plain('bar', (.55, .5, .45), .5, metal=.6)) for x in (-.98, -.8, -.62, -.44, -.26)]; [cube((-.62, 1.2, z), (.4, .03, .022), wood) for z in (.75, 1.49)]
for x, z, c, r in ((-1.27, 1.25, (.85, .45, .5), .04), (1.42, 1.45, (.9, .75, .3), -.05), (1.78, 1.38, (.45, .65, .8), .03)): cube((x, 1.262, z), (.13, .004, .18), plain('post', c, .8, .5, 9), rot=(0, r, 0), bev=0)
def soil():
    m, nt, b = nodes('soil'); v = coords(nt); a = noi(nt, v, 1.1, 12, .7); nt.links.new(ramp(nt, a, [(.3, (.20, .092, .045)), (.55, (.36, .185, .10)), (.75, (.46, .27, .16))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .97; bump(nt, b, [(a, .8), (noi(nt, v, 30, 8), .6), (noi(nt, v, 160, 4), .4)], .03); return m
sm = soil()
def grd(bm):
    bmesh.ops.create_grid(bm, x_segments=170, y_segments=170, size=9)
    for v in bm.verts: v.co.z = noise.fractal(v.co * .9, 1, 2, 5) * .035 - .02
o = mesh_bm('ground', grd); link(o, None, sm); st = plain('stone', (.33, .23, .17), .9, .7, 20)
for i in range(170):
    x, y = random.uniform(-2.4, 2.6), random.uniform(-2.2, 1.2); r = random.uniform(.004, .017) * (2 if random.random() < .06 else 1); ball((x, y, .0), (r, r * random.uniform(.6, 1.2), r * .6), st, seg=10)
yel = plain('jerry', (.86, .55, .02), .45, .3, 25); cube((-1.18, .92, .22), (.12, .085, .20), yel, rot=(0, 0, .3), bev=.035); tube([(-1.24, .90, .41), (-1.22, .905, .47), (-1.14, .93, .47), (-1.12, .94, .41)], .014, yel); cyl((-1.09, .95, .41), (-1.09, .95, .455), .024, plain('cap', (.6, .05, .04), .5))
ch = plain('chair', (.10, .22, .62), .4, .2, 30, coat=.2); cube((1.72, .85, .42), (.21, .2, .015), ch, rot=(0, 0, -.4), bev=.012); cube((1.80, 1.03, .68), (.2, .015, .2), ch, rot=(-.15, 0, -.4), bev=.012); [cyl((1.72 + dx, .85 + dy, 0), (1.72 + dx * .9, .85 + dy * .9, .41), .016, ch) for dx in (-.17, .17) for dy in (-.16, .16)]
# street beyond the corner, out of focus
for i, (x, y, w_, h_, c) in enumerate(((-4.2, 5, 1.1, 2.4, (.62, .42, .25)), (-3.0, 7.5, 1.3, 3.6, (.5, .5, .52)), (-6.4, 6, 1.2, 1.9, (.65, .2, .15)), (4.6, 4.2, 1.2, 2.6, (.75, .66, .42)), (6.2, 6, 1.4, 3.8, (.45, .5, .55)))): cube((x, y, h_), (w_, 1, h_), wallmat(f'b{i}', c), bev=0); [cube((x + dx, y - 1.01, z), (.2, .02, .28), plain('win', (.06, .07, .08), .1), bev=0) for dx in (-.55, .1, .7) for z in (1.4, 2.6, 4.2) if z < h_ * 2 - .4]
lf = plain('leaf', (.055, .15, .03), .7, 1, 8)
for x, y, z in ((-2.6, 3.4, 2.7), (-3.1, 3.7, 2.4), (-2.2, 3.8, 2.5), (3.7, 3, 2.9), (4.2, 3.3, 2.6)): blob([((x, y, z), .62), ((x + .4, y, z - .2), .45), ((x - .4, y + .1, z - .1), .5)], .09, lf, None, 1, (.22, 3.2)); cyl((x, y, 0), (x, y, z), .07, wood)

lap('place')
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky')
for t in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING'):
    try: sky.sky_type = t; break
    except TypeError: pass
for k, v in dict(sun_disc=False, sun_elevation=math.radians(52), sun_rotation=math.radians(215)).items(): setattr(sky, k, v)
nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = float(os.environ.get('SKY', '.09'))
L = bpy.data.lights.new('sun', 'SUN'); L.energy = 4.6; L.angle = .012; L.color = (1, .93, .82); lo = bpy.data.objects.new('sun', L); COL.objects.link(lo); lo.rotation_euler = Vector((.42, .62, -1.0)).to_track_quat('-Z', 'Y').to_euler()
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); COL.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.dof.use_dof = True; cd.dof.aperture_fstop = 4

F = json.load(open(PLAN))
def apply(f):
    q = F[f]
    for g, k in ((M, 'man'), (G, 'mama')):
        a = q[k]; g.root.location.x, g.root.location.y = a['pos']; g.root.rotation_euler = (0, 0, a['yaw']); g.hips.rotation_euler = (a['lean'], a.get('side', 0), 0); g.hips.location.z = .62 + a.get('bob', 0)
        g.f.r.rotation_euler = tuple(a['head']); g.f.set(**a['face'])
        for i in (0, 1): t = a['arms'][i]; g.pose(i, t['to'], t['hand'], t.get('roll', 0), fwd=t.get('fwd'), sh=(.175, 0, .05) if k == 'man' else (.15, 0, .03), l1=.27 if k == 'man' else .24, l2=.29 if k == 'man' else .25)
    for i, (x, o) in enumerate(CUR): d = .02 * math.sin(f * .05 + i * .7); tube_set(o, [(x, 1.25, 2.06), (x + d * .3, 1.25, 1.6), (x + d * .7, 1.25, 1.1), (x + d * 1.2, 1.25, .62 + .1 * (i % 3))])
    c = q['cam']; cam.location = c['loc']; d = Vector(c['tgt']) - cam.location; cam.rotation_euler = (d.to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(c['roll'], 3, 'Z')).to_euler(); cd.lens = c['lens']; cd.dof.focus_distance = (Vector(c['focus']) - cam.location).length
import time
fr = [int(x) for x in REST[0].split(',')] if len(REST) == 1 else list(range(0, len(F), 2))[int(REST[0])::int(REST[1])]
for f in fr:
    p = os.path.join(OUT, f'{f:04d}.jpg')
    if os.path.exists(p) and len(REST) != 1: continue
    t0 = time.time(); apply(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
print('SKIT DONE', flush=True)
