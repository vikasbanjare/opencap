"""Kailasa temple (Cave 16, Ellora) as code. build() -> dict of joined meshes; 1 unit = 1 metre, courtyard floor z=0, gate faces -y.
Every carved piece is made once as a numpy part and stamped many times into a few big meshes.
Test stills: Blender -b --factory-startup -P temple.py -- drone front tower lotus frieze back gate"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, time
import numpy as np
import lib
pi = math.pi
def stone(cols=('#857664', '#a99781', '#ccb99c'), dirt='#1c1510', reach=.8):
    """optional material: cut basalt with grime in the recesses, so the carving reads from far away. build(mat=temple.stone())"""
    m = lib.ground('templestone', cols, .55, .5, .04, streak=.45); nt = m.node_tree
    if 'grime' in nt.nodes: return m
    b = nt.nodes['Principled BSDF']; L = nt.links.new; src = b.inputs['Base Color'].links[0].from_socket; ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.name = 'grime'; ao.samples = 16; ao.inputs['Distance'].default_value = reach
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .25; mr.inputs[2].default_value = .85; mr.inputs[3].default_value = .8; mr.inputs[4].default_value = 0; L(ao.outputs['AO'], mr.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mr.outputs[0], mx.inputs[0]); L(src, mx.inputs[6]); mx.inputs[7].default_value = lib.rgb(dirt); L(mx.outputs[2], b.inputs['Base Color']); return m
KEYS = ('shikhara', 'roof', 'walls', 'plinth', 'nandi', 'gate', 'pillars', 'elephants')
layout = dict(unit='metre', floor_z=0, gate_y=(-2.0, 5.2), nandi_centre=(0, 14.2), pillar_xy=(9.4, 15.6), elephant_xy=(11.6, 10.4),
              hall_y=(28, 46), hall_roof_z=16.2, lotus_centre=(0, 36.4, 16.2), tower_axis=(0, 52.4), plinth_top_z=8.0, frieze_z=(1.1, 4.1), back_y=62.7)
stage_z = [('tower top', 30.8), ('tower tiers', 25.0), ('hall roof', 16.2), ('pillars and walls', 8.0), ('elephants', 4.1), ('courtyard floor', 0.0)]

# ---------- parts: (verts Nx3, loop vertex indices, loop counts) ----------
def mk(v, f): return np.array(v, float).reshape(-1, 3), np.array([i for q in f for i in q], int), np.array([len(q) for q in f], int)
def cat(ps):
    k = 0; V = []; L = []; N = []
    for v, l, n in ps: V.append(v); L.append(l + k); N.append(n); k += len(v)
    return np.concatenate(V), np.concatenate(L), np.concatenate(N)
def T(p, x=0, y=0, z=0, rz=0, s=1):
    v, l, n = p; s = np.array(s if hasattr(s, '__len__') else (s, s, s), float); v = v * s
    if s.prod() < 0: l = l[::-1]; n = n[::-1]
    if rz: c, q = math.cos(rz), math.sin(rz); v = np.stack([v[:, 0] * c - v[:, 1] * q, v[:, 0] * q + v[:, 1] * c, v[:, 2]], 1)
    return v + (x, y, z), l, n
def rx(p, a):
    v, l, n = p; c, q = math.cos(a), math.sin(a); return np.stack([v[:, 0], v[:, 1] * c - v[:, 2] * q, v[:, 1] * q + v[:, 2] * c], 1), l, n
def ry(p, a):
    v, l, n = p; c, q = math.cos(a), math.sin(a); return np.stack([v[:, 0] * c + v[:, 2] * q, v[:, 1], -v[:, 0] * q + v[:, 2] * c], 1), l, n
def grid(rings, closed=True, caps=True):
    """rings of equal length -> skin"""
    R = len(rings); n = len(rings[0]); f = []
    for k in range(R - 1):
        for i in range(n if closed else n - 1): j = (i + 1) % n; f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if caps: f.append(tuple(reversed(range(n)))); f.append(tuple((R - 1) * n + i for i in range(n)))
    return mk(np.concatenate([np.array(r, float) for r in rings]), f)
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def mould(poly, prof, seg=1.1, caps=True):
    """sweep a wall profile [(out, z), ...] round a counter-clockwise outline, mitred at the corners"""
    P = [np.array(p, float) for p in poly]; m = len(P); pts = []; off = []
    nr = []
    for i in range(m): d = P[(i + 1) % m] - P[i]; d = d / np.linalg.norm(d); nr.append(np.array((d[1], -d[0])))
    for i in range(m):
        a, b = nr[i - 1], nr[i]; pts.append(P[i]); off.append((a + b) / (1 + a @ b)); L = np.linalg.norm(P[(i + 1) % m] - P[i]); k = max(1, int(L / seg))
        for j in range(1, k): pts.append(P[i] + (P[(i + 1) % m] - P[i]) * j / k); off.append(b)
    pts = np.array(pts); off = np.array(off)
    return grid([np.column_stack([pts + off * o, np.full(len(pts), z)]) for o, z in prof], True, caps)
def cb(x, y, z, w, d, h, c=.03, t=1.0):
    """box with worn (chamfered) edges; x,y centre, z bottom"""
    a, b = w / 2, d / 2; c = min(c, a * .45, b * .45, h * .45); R = []
    for zz, e in ((z, c), (z + c, 0), (z + h - c, 0), (z + h, c)):
        k = 1 + (t - 1) * (zz - z) / h; A = a * k; B = b * k; g = c
        R.append([(x - A + g, y - B + e, zz), (x + A - g, y - B + e, zz), (x + A - e, y - B + g, zz), (x + A - e, y + B - g, zz), (x + A - g, y + B - e, zz), (x - A + g, y + B - e, zz), (x - A + e, y + B - g, zz), (x - A + e, y - B + g, zz)])
    return grid(R)
def bx(x, y, z, w, d, h):
    v, f = lib.box(x, y, z, w, d, h); return mk(v, f)
def lathe(prof, n=16, rot=0.0, x=0, y=0):
    a = rot + np.arange(n) * 2 * pi / n; return grid([np.column_stack([x + np.cos(a) * r, y + np.sin(a) * r, np.full(n, z)]) for r, z in prof])
def ell(c, r, n=10, m=7, R=None):
    r = r if hasattr(r, '__len__') else (r, r, r); rs = []
    for j in range(1, m): t = pi * (1 - j / m); a = np.arange(n) * 2 * pi / n; rs.append(np.column_stack([np.sin(t) * np.cos(a) * r[0], np.sin(t) * np.sin(a) * r[1], np.full(n, np.cos(t) * r[2])]))
    v, l, k = grid(rs)
    if R: v = (ry if R[0] == 'y' else rx)((v, l, k), R[1])[0]
    return v + np.array(c), l, k
def tub(pts, rs, n=10, flat=1.0):
    """tube through points with a radius at each"""
    P = [np.array(p, float) for p in pts]; R = []; rs = rs if hasattr(rs, '__len__') else [rs] * len(P); a = np.arange(n) * 2 * pi / n; u = None
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d = d / (np.linalg.norm(d) + 1e-9)
        if u is None: u = np.cross(d, (0, 1, 0) if abs(d[1]) < .8 else (1, 0, 0))
        u = u - d * (u @ d); u = u / np.linalg.norm(u); w = np.cross(d, u); R.append(p + np.outer(np.cos(a), u) * rs[i] + np.outer(np.sin(a), w) * rs[i] * flat)
    return grid(R)
def smooth_path(pts, rs, k=3):
    """Catmull-Rom through points, k steps each"""
    P = np.array([list(p) + [r] for p, r in zip(pts, rs)], float); o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k): t = j / k; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(P[-1]); o = np.array(o); return o[:, :3], o[:, 3]
def arch(r, sect, a0=-42, a1=222, n=16, sz=1.0):
    """horseshoe band in the xz plane facing -y; sect = closed [(dr, y), ...]"""
    return grid([[(math.cos(a) * (r + d), y, math.sin(a) * (r + d) * sz) for d, y in sect] for a in np.radians(np.linspace(a1, a0, n + 1))])
def organic(parts, voxel, faces, smooth=3):
    """melt overlapping solids into one carved skin, then thin it to about `faces` faces"""
    v, l, n = cat(parts); me = bpy.data.meshes.new('tmp'); me.from_pydata(v.tolist(), [], np.split(l, np.cumsum(n)[:-1])); o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0
    q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = smooth
    def ev():
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return o.evaluated_get(dg).data
    c = len(ev().polygons) * 2
    if c > faces: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = faces / c
    e = ev(); V = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', V); L = np.empty(len(e.loops), int); e.loops.foreach_get('vertex_index', L); N = np.empty(len(e.polygons), int); e.polygons.foreach_get('loop_total', N)
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return V.reshape(-1, 3), L, N
def tomesh(name, parts, mat, rough=1.0):
    v, l, n = cat(parts); v = v.copy(); rs = np.random.RandomState(4); w = np.zeros_like(v)
    for a, fr, k in ((.013, 1.1, 5), (.0055, 4.5, 6)):   # hand-cut unevenness: no line stays ruler straight
        for i in range(k): d = rs.normal(size=3) * fr; w += np.outer(np.sin(v @ d + rs.uniform(0, 6.3)), rs.normal(size=3)) * a / k ** .5
    v += w * rough; me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(l)); me.loops.foreach_set('vertex_index', l.astype(np.int32)); me.polygons.add(len(n))
    me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(n)[:-1]]).astype(np.int32)); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(38)); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def edges(poly):
    m = len(poly)
    for i in range(m): a = np.array(poly[i], float); d = np.array(poly[(i + 1) % m], float) - a; L = np.linalg.norm(d); d /= L; yield a, d, L, math.atan2(d[1], d[0])
def row(poly, sp, part, z, off=0.0, margin=0.0, s=1, minlen=0, pick=None, ends=False):
    """stamp part(s) along every side of an outline, centred; local -y looks outward"""
    out = []; c = 0
    for i, (a, d, L, rz) in enumerate(edges(poly)):
        if L < minlen or (pick and not pick(i, a, d, L)): continue
        U = L - 2 * margin; k = max(1, int(round(U / sp)))
        for j in range(k + 1 if ends else k):
            t = margin + (j * U / k if ends else (j + .5) * U / k); p = a + d * t + np.array((d[1], -d[0])) * off; q = part[c % len(part)] if isinstance(part, list) else part; c += 1; out.append(T(q, p[0], p[1], z, rz, s))
    return out

# ---------- living forms ----------
def figure(pose='stand', faces=1150, vox=.0115):
    """a carved deity or attendant, 1 unit tall, facing -y, feet at z=0"""
    lady = pose in ('lady', 'lady2'); dz = -.39 if pose == 'seat' else 0; s = .028 if pose in ('stand', 'lady', 'lady2', 'guard') else 0; P = []; B = lambda c, r, **k: P.append(ell((c[0], c[1], c[2] + dz), r, **k))
    B((s, 0, .515), (.088 if lady else .08, .058, .062)); B((s * .4, -.004, .605), (.05 if lady else .062, .045, .07)); B((-s * .3, -.005, .705), (.083 if lady else .1, .056, .085))
    if lady: B((-.042, -.052, .715), .036); B((.036, -.052, .715), .036)
    B((-s * .3, 0, .79), (.03, .03, .05)); h = (-s * .6, -.012, .865); B(h, (.046, .05, .058)); B((h[0], -.058, .857), (.01, .014, .016))
    P.append(T(lathe([(.052, 0), (.056, .018), (.044, .03), (.048, .05), (.036, .075), (.038, .09), (.018, .12), (.012, .135)], 12), h[0], h[1] + .004, .893 + dz))
    for q in (-1, 1): B((h[0] + q * .052, .004, .84), (.014, .012, .024)); B((q * .118 - s * .3, 0, .752), (.034, .034, .034))
    P.append(T(arch(.043, [(-.008, -.014), (.008, -.018), (.01, .02), (-.01, .02)], 170, 370, 12, .9), -s * .3, -.044, .772 + dz)); P.append(T(lathe([(.09, 0), (.096, .012), (.09, .03)], 14), s, 0, .53 + dz, 0, (1, .72, 1)))
    def limb(p, r): a, b = smooth_path([(x, y, z + dz) for x, y, z in p], r, 3); P.append(tub(a, b, 8))
    def leg(a, b, c, k=1.0): limb([a, b, c], [.052 * k, .037, .023]); P.append(ell((c[0], c[1] - .025, c[2] + dz - .018), (.022, .045, .018))); P.append(ell((c[0], c[1], c[2] + dz + .015), (.03, .03, .012)))
    def arm(q, e, w, item=None):
        a = (q * .118 - s * .3, 0, .75); limb([a, e, w], [.03, .025, .017]); P.append(ell((w[0], w[1], w[2] + dz), .023)); m = [(a[i] + e[i]) / 2 for i in range(3)]; P.append(ell((m[0], m[1], m[2] + dz), (.034, .034, .012)))
        if item == 'disc': P.append(ell((w[0], w[1] - .005, w[2] + .045 + dz), (.036, .012, .036)))
        if item == 'lotus': P.append(tub([(w[0], w[1], w[2] - .03 + dz), (w[0] * 1.03, w[1], w[2] + .05 + dz)], .009, 6)); P.append(ell((w[0] * 1.03, w[1], w[2] + .065 + dz), (.03, .026, .024)))
        if item == 'staff': P.append(tub([(w[0], w[1] - .01, .02), (w[0], w[1] - .01, w[2] + .16)], .011, 6)); [P.append(tub([(w[0], w[1] - .01, w[2] + .12), (w[0] + k * .03, w[1] - .01, w[2] + .15), (w[0] + k * .026, w[1] - .01, w[2] + .21)], [.01, .01, .006], 6)) for k in (-1, 0, 1)]
    if pose == 'seat':
        for q in (-1, 1): leg((q * .06, 0, .51), (q * .225, -.08, .49), (-q * .04, -.17, .475 + q * .012), 1.35)
        arm(-1, (-.2, -.03, .62), (-.17, -.13, .54)); arm(1, (.19, -.04, .62), (.13, -.14, .7)); arm(-1, (-.21, .01, .72), (-.23, -.02, .87), 'lotus'); arm(1, (.21, .01, .72), (.23, -.02, .87), 'disc'); P.append(T(lathe([(.2, 0), (.25, .015), (.22, .04), (.26, .06), (.24, .075)], 18), 0, -.05, -.05, 0, (1.05, .85, 1)))
    elif pose == 'dance':
        leg((-.05, 0, .5), (-.13, -.07, .29), (-.03, 0, .04)); leg((.05, -.01, .5), (.17, -.1, .43), (.05, -.12, .29))
        for q, e, w, it in ((-1, (-.23, -.01, .72), (-.3, -.03, .83), 'disc'), (1, (.23, -.01, .72), (.3, -.03, .83), 'lotus'), (-1, (-.2, -.03, .66), (-.31, -.05, .67), None), (1, (.19, -.04, .66), (.06, -.13, .68), None), (-1, (-.17, .01, .82), (-.17, -.01, .95), None), (1, (.17, .01, .82), (.17, -.01, .95), None)): arm(q, e, w, it)
    elif pose == 'war':
        leg((-.05, 0, .5), (-.16, -.06, .33), (-.17, 0, .04)); leg((.05, 0, .5), (.14, -.02, .28), (.25, .01, .04)); arm(-1, (-.23, -.03, .75), (-.34, -.05, .77)); arm(1, (.23, -.01, .77), (.09, -.06, .8)); a, b = smooth_path([(-.3, -.05, .5), (-.38, -.06, .62), (-.35, -.06, .77), (-.38, -.06, .92), (-.3, -.05, 1.02)], [.009, .013, .015, .013, .009]); P.append(tub(a, b, 6))
    elif pose == 'guard':
        leg((-.05 + s, 0, .5), (-.06, -.02, .28), (-.06, 0, .04)); leg((.05 + s, -.01, .5), (.05, -.06, .28), (-.01, -.05, .05)); arm(-1, (-.2, -.02, .62), (-.12, -.07, .53)); arm(1, (.2, -.02, .63), (.2, -.05, .5)); P.append(tub([(.2, -.05, .02), (.2, -.05, .2), (.2, -.05, .3), (.2, -.05, .52)], [.045, .04, .022, .02], 8)); arm(-1, (-.2, .01, .74), (-.22, -.01, .88), 'disc'); arm(1, (.2, .01, .74), (.22, -.01, .88), 'lotus')
    elif lady:
        k = 1 if pose == 'lady' else -1; leg((-.048 + s, 0, .5), (-.05, -.02, .28), (-.045, 0, .04), 1.12); leg((.048 + s, 0, .5), (.08, -.04, .28), (.045, -.01, .04), 1.12); arm(-1, (-.18, .0, .62), (-.13, -.04, .52)); arm(1, (.19, -.02, .67), (.17, -.07, .81), 'lotus'); P.append(tub([(s, -.055, .5), (s, -.05, .3), (s * .5, -.03, .1)], [.02, .016, .01], 6))
        if k < 0: P.append(tub([(-.2, 0, .05), (-.24, -.01, .4), (-.2, -.02, .75), (-.1, 0, 1.0)], [.018, .015, .013, .02], 6)); [P.append(ell((-.2 + .03 * j, 0, .93 + .05 * (j % 2)), (.045, .03, .03))) for j in range(5)]
    else:
        leg((-.05 + s, 0, .5), (-.062, -.02, .28), (-.065, 0, .04)); leg((.05 + s, 0, .5), (.082, -.035, .28), (.055, -.01, .04)); arm(-1, (-.2, -.01, .62), (-.12, -.06, .53)); arm(1, (.19, -.03, .63), (.17, -.11, .73)); arm(-1, (-.2, .01, .74), (-.225, -.01, .88), 'disc'); arm(1, (.2, .01, .74), (.225, -.01, .88), 'staff'); P.append(tub([(s, -.055, .5), (s, -.05, .3), (s * .5, -.03, .16)], [.022, .018, .01], 6))
    if pose != 'seat': P.append(cb(0, .0, -.03, .36, .16, .05, .012))
    return organic(P, vox, faces, 2)
def elephant(faces=9000, front=False, trunk=0):
    """standing elephant facing -y, 3.05 m at the head. front=True: head, chest and forelegs only (for the frieze)"""
    P = []; B = lambda *a, **k: P.append(ell(*a, **k))
    B((0, .0 if front else .3, 1.95), (.86, .8 if front else 1.35, .92), n=16, m=11); B((0, -.55, 1.95), (.76, .62, .92), n=14)
    B((0, -1.25, 2.38), (.5, .55, .6), n=14, m=10); B((-.2, -1.33, 2.76), (.26, .3, .24)); B((.2, -1.33, 2.76), (.26, .3, .24)); B((0, -1.55, 2.12), (.37, .36, .42)); B((0, -1.45, 1.72), (.24, .22, .2))
    tr = ([(0, -1.7, 2.2), (0, -1.98, 1.85), (0, -2.08, 1.35), (0, -2.08, .85), (0, -2.16, .45), (0, -2.42, .32), (0, -2.55, .5)], [(0, -1.7, 2.2), (.02, -1.98, 1.85), (.06, -2.05, 1.35), (.1, -1.98, .9), (.22, -1.95, .55), (.45, -1.98, .5), (.52, -2.0, .75)])[trunk]; a, b = smooth_path(tr, [.34, .27, .215, .175, .15, .13, .1], 4); P.append(tub(a, b, 12))
    for i in range(6, 19, 1): P.append(ell(a[i], (b[i] * 1.17, b[i] * 1.17, .032), n=10, m=5))
    for q in (-1, 1):
        for r, y, z, w, h in ((.085, -1.02, 2.4, .36, .5), (.07, -.86, 2.15, .3, .5), (.06, -.95, 1.86, .17, .32)): P.append(T(ell((0, 0, 0), (w * 1.25, r, h), n=16, m=9), q * (.68 + (.1 if r < .08 else 0)), y, z, q * .5))
        a, b = smooth_path([(q * .24, -1.6, 1.98), (q * .36, -1.98, 1.7), (q * .42, -2.32, 1.66), (q * .4, -2.62, 1.84)], [.12, .11, .09, .05], 3); P.append(tub(a, b, 8)); B((q * .27, -1.6, 1.98), (.15, .15, .14))
        B((q * .4, -1.6, 2.36), (.075, .085, .06)); B((q * .4, -1.58, 2.44), (.12, .1, .035)); y0 = -.62
        for y in ((y0,) if front else (y0, 1.12)):
            a, b = smooth_path([(q * .46, y, 1.9), (q * .5, y + (.06 if y > 0 else -.03), 1.05), (q * .5, y, .5), (q * .5, y, .06)], [.44, .31, .27, .31], 3); P.append(tub(a, b, 12)); P.append(T(lathe([(.3, 0), (.35, .05), (.33, .16), (.27, .24)], 14), q * .5, y - .02, 0)); [B((q * .5 + k * .16, y - .31 + abs(k) * .06, .07), (.075, .06, .075), n=7, m=5) for k in (-1, 0, 1)]; P.append(T(lathe([(.29, .6), (.33, .63), (.33, .69), (.29, .72)], 14), q * .5, y, 0))
    P.append(T(arch(.62, [(-.02, -.05), (.05, -.07), (.05, .06), (-.02, .06)], 0, 360, 22, 1.12), 0, -.93, 1.9)); [B((math.sin(k * .42) * .68, -1.02, 1.9 - math.cos(k * .42) * .76), .085, n=7, m=5) for k in range(-3, 4)]
    a, b = smooth_path([(-.46, -1.3, 2.78), (-.25, -1.6, 2.72), (0, -1.76, 2.56), (.25, -1.6, 2.72), (.46, -1.3, 2.78)], [.06] * 5, 3); P.append(tub(a, b, 6)); B((0, -1.84, 2.46), (.1, .08, .12))
    if not front:
        a, b = smooth_path([(0, 1.6, 2.35), (.02, 1.75, 1.9), (.06, 1.74, 1.4), (.02, 1.72, 1.1)], [.09, .06, .045, .08], 3); P.append(tub(a, b, 7)); P.append(T(arch(.9, [(-.03, -.5), (.055, -.5), (.055, .5), (-.03, .5)], -5, 185, 22, 1.02), 0, .35, 1.98)); [P.append(ell((math.cos(t) * .93, .35 + e, 1.98 + math.sin(t) * .95), .06, n=6, m=4)) for t in np.linspace(.05, pi - .05, 13) for e in (-.5, .5)]
    return organic(P, .042 if front else .034, faces, 3)
def lion(faces=4500, vox=.024):
    """striding lion facing -y, about 1.55 m tall"""
    P = []; B = lambda *a, **k: P.append(ell(*a, **k)); a, b = smooth_path([(0, .85, .98), (0, .4, .95), (0, -.1, .97), (0, -.5, 1.05)], [.25, .23, .3, .34], 3); P.append(tub(a, b, 12)); B((0, .82, .95), (.27, .27, .3)); B((0, -.45, .98), (.32, .3, .37))
    B((0, -.8, 1.35), (.23, .25, .24)); B((0, -1.02, 1.3), (.14, .17, .1)); B((0, -.98, 1.14), (.11, .14, .05)); B((0, -1.17, 1.35), (.055, .04, .035)); B((0, -.98, 1.42), (.09, .12, .06))
    for q in (-1, 1): B((q * .1, -.99, 1.46), .042, n=7); B((q * .19, -.72, 1.57), (.07, .04, .09)); B((q * .09, -1.08, 1.28), (.06, .07, .05))
    B((0, -.62, 1.22), (.34, .27, .42)); B((0, -.42, 1.08), (.36, .3, .44))
    for r, y, m, k in ((.25, -.82, 13, .075), (.32, -.7, 16, .08), (.36, -.55, 18, .085), (.37, -.38, 18, .085)):
        for i in range(m): t = 2 * pi * i / m; B((math.cos(t) * r, y + .06 * math.sin(t), 1.27 + math.sin(t) * r * 1.08 + (y + .6) * -.45), (k, k * .9, k * 1.15), n=7, m=5)
    for q, y, f in ((-1, -.48, -.2), (1, -.48, .14), (-1, .85, .15), (1, .85, -.18)):
        a, b = smooth_path([(q * .19, y, .92), (q * .22, y + (.1 if y > 0 else -.02) + f * .4, .5), (q * .22, y + f * .8, .22), (q * .22, y + f, .07)], [.2 if y > 0 else .17, .115, .08, .09], 3); P.append(tub(a, b, 9)); B((q * .22, y + f - .09, .07), (.105, .16, .07)); [B((q * .22 + k * .055, y + f - .22, .06), (.035, .05, .045), n=6, m=5) for k in (-1, 0, 1)]
    a, b = smooth_path([(0, 1.05, 1.05), (0, 1.35, 1.0), (0, 1.5, 1.3), (0, 1.3, 1.6), (0, 1.0, 1.62)], [.06, .05, .045, .045, .07], 4); P.append(tub(a, b, 8)); B((0, .95, 1.62), (.08, .13, .08)); P.append(cb(0, .08, -.1, .85, 2.3, .12, .03)); return organic(P, vox, faces, 2)
def bull(faces=3500, vox=.024):
    """couchant Nandi facing -y, about 1.5 m at the horns, 2.4 m long"""
    P = []; B = lambda *a, **k: P.append(ell(*a, **k)); B((0, .3, .6), (.5, 1.0, .48), n=14, m=9); B((0, .85, .55), (.55, .5, .48), n=12); B((0, -.4, .66), (.42, .45, .5)); B((0, -.2, 1.12), (.17, .27, .2)); a, b = smooth_path([(0, -.45, .85), (0, -.78, 1.08), (0, -.98, 1.22)], [.36, .26, .2], 3); P.append(tub(a, b, 12)); B((0, -1.08, 1.24), (.18, .24, .18)); B((0, -1.32, 1.12), (.125, .16, .12)); P.append(tub([(0, -.95, 1.0), (0, -.7, .6), (0, -.65, .25)], [.05, .06, .05], 6, 3.0))
    for q in (-1, 1):
        a, b = smooth_path([(q * .1, -1.0, 1.38), (q * .22, -.98, 1.5), (q * .2, -1.02, 1.68)], [.06, .05, .025], 3); P.append(tub(a, b, 7)); B((q * .29, -.96, 1.3), (.13, .05, .07)); B((q * .15, -1.2, 1.28), .035, n=6); a, b = smooth_path([(q * .3, -.45, .45), (q * .42, -.95, .22), (q * .38, -.55, .1)], [.2, .12, .09], 3); P.append(tub(a, b, 8)); a, b = smooth_path([(q * .45, 1.0, .5), (q * .62, .35, .3), (q * .6, .85, .12)], [.32, .18, .1], 3); P.append(tub(a, b, 8))
    P.append(T(arch(.34, [(-.02, -.04), (.05, -.05), (.05, .05), (-.02, .05)], 0, 360, 18, 1.15), 0, -.62, .9)); [B((math.sin(k * .45) * .4, -.72, .9 - math.cos(k * .45) * .45), .06, n=6, m=5) for k in range(-3, 4)]; P.append(cb(0, .15, -.08, 1.35, 2.7, .12, .03)); return organic(P, vox, faces, 2)

# ---------- carved ornament ----------
def kudu(r=.3, n=14, rich=False):
    """horseshoe (chaitya) arch facing -y with a face inside, scrolls at the foot and a leaf on top; springs from z=0"""
    z = r * .72
    if n < 9: return cat([T(arch(r, [(-.15 * r, 0), (-.12 * r, -.45 * r), (.2 * r, -.4 * r), (.24 * r, 0)], -46, 226, n), 0, 0, z), ell((0, -.1 * r, z), (.4 * r, .22 * r, .42 * r), 6, 4), ell((0, -.16 * r, z + 1.3 * r), (.17 * r, .16 * r, .3 * r), 5, 4)])
    P = [T(arch(r, [(-.3 * r, 0), (-.3 * r, -.28 * r), (-.12 * r, -.34 * r), (-.1 * r, -.5 * r), (.12 * r, -.5 * r), (.24 * r, -.3 * r), (.24 * r, 0)], -46, 226, n), 0, 0, z)]
    for q in (-1, 1): P.append(ell((q * r * .98, -.2 * r, z - r * .74), (.26 * r, .24 * r, .22 * r), 8, 5))
    P.append(ell((0, -.16 * r, z + 1.32 * r), (.17 * r, .16 * r, .3 * r), 6, 5)); P.append(cb(0, -.02, z - .62 * r, 1.25 * r, .12 * r, 1.35 * r, .01))
    if rich: P += [ell((0, -.2 * r, z + .05 * r), (.26 * r, .22 * r, .32 * r), 9, 7), ell((0, -.15 * r, z - .38 * r), (.42 * r, .16 * r, .18 * r), 8, 5), ell((0, -.18 * r, z + .4 * r), (.17 * r, .15 * r, .2 * r), 7, 5)]
    else: P.append(ell((0, -.14 * r, z), (.32 * r, .24 * r, .38 * r), 8, 5))
    return cat(P)
STUPI = [(.2, 0), (.24, .05), (.12, .1), (.1, .16), (.24, .26), (.27, .36), (.2, .47), (.08, .53), (.11, .58), (.06, .66), (.015, .85)]
def finial(h=1.0, n=10): return lathe([(r * h, z * h / .85) for r, z in STUPI], n)
def eave(poly, z, h, out, seg=1.0, kud=None, sp=1.6, dent=True, caps=True, minlen=1.0, bead=None):
    """kapota: the heavy rolled eave, with horseshoe arches on it and dentils below"""
    pr = [(-.05, z - .02), (out * .55, z), (out * .9, z - .035 * h), (out, z + .03 * h), (out * 1.02, z + .16 * h), (out * .97, z + .36 * h), (out * .84, z + .56 * h), (out * .62, z + .74 * h), (out * .34, z + .87 * h), (.06, z + .94 * h), (.06, z + h), (-.05, z + h)]
    P = [mould(poly, pr, seg, caps)]
    if kud: P += row(poly, sp, kud, z + .1 * h, out * .9, .15, minlen=minlen)
    if dent: P += row(poly, .34, bx(0, 0, -.16, .16, .3, .17), z, .1, .1, minlen=.6)
    return P
def beads(poly, z, off, r=.07, sp=.2): return row(poly, sp, ell((0, 0, 0), (r, r, r), 5, 4), z, off, .05, minlen=.4)
def base_prof(z, h, o=.45):
    """adhishthana: plinth course, lotus curve, rounded kumuda, recessed neck, top slab"""
    k = h; return [(o, z), (o, z + .14 * k), (o * .85, z + .17 * k), (o * .82, z + .2 * k), (o * .55, z + .3 * k), (o * .45, z + .36 * k), (o * .62, z + .4 * k), (o * .74, z + .46 * k), (o * .74, z + .52 * k), (o * .6, z + .58 * k), (o * .3, z + .62 * k), (o * .22, z + .64 * k), (o * .22, z + .8 * k), (o * .55, z + .82 * k), (o * .62, z + .86 * k), (o * .62, z + .95 * k), (o * .5, z + 1.0 * k), (0, z + 1.0 * k)]
_c = {}
def memo(f):
    def g(*a):
        if (f.__name__, a) not in _c: _c[(f.__name__, a)] = f(*a)
        return _c[(f.__name__, a)]
    return g
@memo
def pil(h, w=.42):
    """wall pilaster with base, banded shaft, pot and cushion capital, abacus and bracket"""
    d = w * .9; P = [cb(0, 0, 0, w * 1.35, d * 1.35, w * .5), cb(0, 0, w * .5, w * 1.15, d * 1.15, w * .22), cb(0, 0, w * .7, w, d, h - w * 2.6, .035)]; z = h - w * 1.9
    P += [cb(0, 0, z - w * 1.05, w * 1.12, d * 1.12, w * .16), cb(0, 0, z - w * .7, w * 1.12, d * 1.12, w * .12)]
    P.append(T(lathe([(.4, 0), (.6, .16), (.68, .32), (.6, .47), (.42, .58), (.7, .84)], 10), 0, 0, z, 0, (w, w, w))); P += [cb(0, 0, z + w * .84, w * 1.5, d * 1.45, w * .22), cb(0, 0, z + w * 1.06, w * 1.1, d * 1.2, w * .3), cb(0, 0, z + w * 1.34, w * 2.0, d * 1.25, w * .56, .05)]
    k = w * .3; P += [T(ell((0, 0, 0), (k, k * .35, k), 6, 4), 0, -d * .5, h * .42)]; return cat(P)
@memo
def column(h, w=.6):
    """free pillar: square block, eight and sixteen sided bands, ribbed cushion, bracket"""
    a = np.arange(32) * 2 * pi / 32; rib = lambda r, z: np.column_stack([np.cos(a) * r * (1 + .05 * np.cos(a * 16)), np.sin(a) * r * (1 + .05 * np.cos(a * 16)), np.full(32, z)])
    P = [cb(0, 0, 0, w * 1.45, w * 1.45, w * .35), cb(0, 0, w * .33, w * 1.1, w * 1.1, h * .36, .04), lathe([(w * .56, h * .36), (w * .56, h * .47), (w * .5, h * .49)], 8, pi / 8), grid([rib(w * .47, h * .47), rib(w * .47, h * .6)]), lathe([(w * .5, h * .58), (w * .56, h * .6), (w * .56, h * .63), (w * .4, h * .65)], 16)]
    c = h * .65; H = h * .17; P += [grid([rib(w * r, c + H * k) for r, k in ((.42, 0), (.62, .15), (.74, .4), (.74, .6), (.6, .85), (.45, 1.0))]), cb(0, 0, h * .815, w * 1.6, w * 1.6, h * .05), cb(0, 0, h * .86, w * 1.1, w * 1.1, h * .05), cb(0, 0, h * .9, w * 2.5, w * 1.05, h * .1, .05), cb(0, 0, h * .9, w * 1.05, w * 2.5, h * .1, .05)]
    P += [T(ell((0, 0, 0), (w * .3, w * .1, w * .3), 10, 5), math.sin(r) * w * .55, -math.cos(r) * w * .55, h * .22, r) for r in (0, pi / 2, pi, -pi / 2)]; return cat(P)
def niche(fig, h=2.5, w=1.25, d=.42):
    """framed niche: sill, two small pillars, rolled lintel, horseshoe pediment, and a figure standing inside"""
    fh = h * .6; P = [cb(0, -d / 2, 0, w * 1.25, d * 1.25, h * .06), cb(0, -d / 2, h * .06, w * 1.12, d * 1.1, h * .05), T(fig, 0, -d * .42, h * .115 + .02, 0, fh)]; q = pil(round(h * .64, 3), round(w * .11, 3)); P += [T(q, k * w * .46, -d * .72, h * .11) for k in (-1, 1)]; P += [cb(k * w * .46, -d * .3, h * .11, w * .1, d * .6, h * .64, .02) for k in (-1, 1)]
    P += eave(rect(-w * .52, w * .52, -d * .8, 0), h * .75, h * .1, w * .13, .5, None, dent=False); P += [T(kudu(w * .24, 14, True), 0, -d * .62, h * .84), cb(0, -d * .3, h * .83, w * .8, d * .6, h * .1, .03)]; P += [T(finial(h * .1, 5), k * w * .45, -d * .6, h * .85) for k in (-1, 1)]; return cat(P)
def jali(w=1.1, h=1.7, d=.3):
    """pierced stone window"""
    P = [cb(k * w / 2, -d / 2, 0, w * .12, d, h, .02) for k in (-1, 1)] + [cb(0, -d / 2, z, w * 1.12, d * 1.1, w * .12, .02) for z in (0, h - w * .1)]; n = 5; m = 8; P += [bx((i + .5 - n / 2) * w * .9 / n + w * .09, -d * .3, w * .1, w * .055, .08, h - w * .18) for i in range(n - 1)] + [bx(0, -d * .3, (j + 1) * h / m, w * .92, .07, w * .055) for j in range(m - 1)]
    P += [T(ell((0, 0, 0), (w * .05, .05, w * .05), 6, 4), (i + .5 - n / 2) * w * .9 / n + w * .09, -d * .3 - .04, (j + 1) * h / m + w * .027) for i in range(n - 1) for j in range(m - 1)]; return cat(P + [cb(0, -d * .55, h, w * 1.3, d * 1.2, h * .07, .02)])
def rail(L, h=.95, d=.3):
    """seat-back parapet with pot-shaped balusters"""
    n = max(2, int(L / .34)); return cat([cb(0, 0, 0, L, d, h * .2), cb(0, 0, h * .78, L, d * 1.15, h * .22), cb(0, .06, h * .15, L, d * .3, h * .7)] + [T(lathe([(.07, 0), (.12, .14), (.12, .26), (.06, .4), (.1, .58)], 8), (i + .5 - n / 2) * L / n, -.05, h * .2) for i in range(n)])
def idol(): return cat([ell((0, 0, .13), (.075, .05, .13), 7, 5), ell((0, 0, .33), (.1, .055, .12), 7, 5), ell((0, 0, .5), (.05, .05, .065), 7, 5), ell((0, 0, .58), (.03, .03, .05), 6, 4)] + [tub([(q * .1, 0, .4), (q * .16, -.02, .28), (q * .09, -.06, .2)], .026, 5) for q in (-1, 1)])
def shrine(kind='kuta', lite=False):
    """parapet shrine models, about 1 wide and 1.75 high. kuta = square with a domed roof, shala = long with a barrel roof, panjara = narrow with a horseshoe front"""
    kn, kr = (8, False) if lite else (12, True); a = dict(kuta=.5, shala=1.12, panjara=.36)[kind]; b = .5 if kind != 'panjara' else .42; R = rect(-a * .8, a * .8, -b * .8, b * .8); P = [mould(R, base_prof(0, .2, .12), 2)]; P.append(mould(R, [(0, .18), (0, .66)], 2)); W = 2 * a * .8
    q = cb(0, 0, 0, .1, .09, .46, .01) if lite else pil(.47, .09); P += [T(q, sx * (a * .8 - .03), sy * (b * .8 - .02), .19, 0 if sy < 0 else pi) for sx in (-1, 1) for sy in (-1, 1)]
    if kind == 'shala': P += [T(q, sx * .32, sy * (b * .8), .19, 0 if sy < 0 else pi) for sx in (-1, 1) for sy in (-1, 1)]
    for r, o in ((0, b * .8), (pi, b * .8), (pi / 2, a * .8), (-pi / 2, a * .8)):
        P.append(T(idol(), math.sin(r) * (o + .03), -math.cos(r) * (o + .03), .21, r, .66))
        if kind == 'shala' and r in (0, pi): P += [T(idol(), k * .6, -math.cos(r) * (o + .03), .21, r, .62) for k in (-1, 1)]
    P += eave(R, .66, .16, .15, 2, kudu(.085, 7), .42, False, minlen=.3); N = rect(-a * .72, a * .72, -b * .72, b * .72); P.append(mould(N, [(0, .8), (0, .9), (.05, .92), (.05, .96), (0, .98), (0, 1.0)], 2))
    if kind == 'kuta':
        P.append(mould(N, [(.02, .98), (.17, .96), (.2, 1.0), (.17, 1.05), (.14, 1.12), (.12, 1.2), (.06, 1.29), (-.05, 1.37), (-.17, 1.42), (-.25, 1.44)], .24)); P += [T(kudu(.15, kn, kr), math.sin(r) * .46, -math.cos(r) * .46, 1.02, r) for r in (0, pi / 2, pi, -pi / 2)]; P.append(T(lathe([(.17, 0), (.2, .02), (.14, .05)], 12), 0, 0, 1.43)); P.append(T(finial(.3, 5 if lite else 9), 0, 0, 1.46)); P += [T(ell((0, 0, 0), (.05, .05, .07), 6, 5), x * .53, y * .53, 1.05) for x in (-1, 1) for y in (-1, 1)]
    else:
        S = [(math.cos(t) * b * .86, 1.12 + math.sin(t) * .36) for t in np.radians(np.linspace(-22, 202, 13))]; S = [(b * .92, .97)] + S + [(-b * .92, .97)]; X = [(-a * .92, 1), (-a * .84, 1), (-a * .84, .95)]
        for c in (-.42, .42): X += [(c * a - .04, .95), (c * a - .04, 1.0), (c * a + .04, 1.0), (c * a + .04, .95)]
        X += [(a * .84, .95), (a * .84, 1), (a * .92, 1)]; P.append(grid([[(x, -y * k, 1.12 + (z - 1.12) * k) for y, z in S] for x, k in X]))
        P += [T(kudu(b * .72, kn, kr), sx * a * .88, 0, .92, sx * pi / 2) for sx in (-1, 1)]; P += [T(kudu(.2, kn, kr), 0, sy * b * .8, .95, 0 if sy < 0 else pi) for sy in (-1, 1)]; P += [T(finial(.26, 5 if lite else 7), x, 0, 1.46) for x in ((-.7, 0, .7) if kind == 'shala' else (0,))]
        if kind == 'panjara': P.append(T(kudu(.27, kn, kr), 0, -b * .74, .93))
    return cat(P)
def petal(L=1.0, w=.5, h=.2):
    """lotus petal lying outward along -y, tip curled up"""
    R = []
    for k in range(7): t = k / 6; ww = w / 2 * (math.sin(pi * min(1, .28 + t * .72)) ** .7) * (1.0 if k < 6 else .12); c = h * (.55 + .45 * math.sin(t * pi * .6)) + (.25 * h * t ** 4); R.append([(x * ww, -t * L, c * (1 - .45 * abs(x) ** 2) - (.1 * h * (abs(x) < .1))) for x in np.linspace(-1, 1, 7)] + [(ww, -t * L * .97, -.02), (-ww, -t * L * .97, -.02)])
    return grid(R)
def lotus(R=5.8, rings=((5.8, 40), (4.55, 32), (3.35, 24), (2.2, 16)), step=.2, top=2.2):
    """the great roof lotus: stepped discs edged with petals, a seed cup and a tall pot finial"""
    P = []; z = 0
    for i, (r, n) in enumerate(rings):
        L = r - (rings[i + 1][0] if i + 1 < len(rings) else r * .55) + .1; P.append(T(lathe([(r * .99, 0), (r * 1.0, step * .35), (r * .97, step * .5), (r * .93, step * .75), (r * .9, step)], 72), 0, 0, z)); q = petal(L * .97, 2 * pi * (r - L * .4) / n * .93, step * .62)
        P += [T(q, math.sin(a) * (r - L), -math.cos(a) * (r - L), z + step * .8, a) for a in np.arange(n) * 2 * pi / n]; z += step
    r = rings[-1][0] * .56; P.append(T(lathe([(r, -.05), (r * 1.08, step), (r, step * 2), (r * .8, step * 2.2), (r * .8, step * 3), (r * .95, step * 3.4), (r * .7, step * 4)], 32), 0, 0, z)); P += [T(petal(r * .55, r * .4, step), math.sin(a) * r * .6, -math.cos(a) * r * .6, z + step * 3.2, a) for a in np.arange(16) * pi / 8]
    P.append(T(finial(top, 20), 0, 0, z + step * 3.8)); return cat(P)
def octdome(r=2.6, h=2.9, n=96):
    """eight-sided ribbed cupola with horseshoe arches, lotus cap and pot finial"""
    a = np.arange(n) * 2 * pi / n; m = ((a + pi / 8) % (pi / 4)) - pi / 8; e = 1 / np.cos(m); e = e / e.max(); u = np.abs(m) / (pi / 8); rib = np.where(u > .86, .035, 0) - .02 * np.cos(m * 8) * (u < .86); e = e + rib; R = []
    for q, z in ((.70, 0), (.93, .0), (1.0, .03), (1.01, .08), (.96, .115), (.965, .14), (1.0, .24), (1.0, .36), (.965, .5), (.89, .64), (.76, .77), (.58, .88), (.38, .955), (.26, .98)): R.append(np.column_stack([np.cos(a) * r * q * e, np.sin(a) * r * q * e, np.full(n, z * h)]))
    P = [grid(R)]; P += [T(kudu(r * (.3 if i % 2 == 0 else .19), n // 5, n > 60), math.sin(t) * r * .88, -math.cos(t) * r * .88, h * (.08 if i % 2 == 0 else .1), t) for i, t in enumerate(np.arange(8) * pi / 4)]
    P += [T(ell((0, 0, 0), .06 * r / 2.6 + .02, 6, 5), math.sin(t) * r * .95, -math.cos(t) * r * .95, h * .125) for t in np.arange(56) * 2 * pi / 56]; P.append(T(lathe([(r * .42, 0), (r * .46, .06 * h), (r * .36, .1 * h), (r * .2, .12 * h)], 32), 0, 0, h * .95)); P += [T(petal(r * .3, r * .2, h * .06), math.sin(t) * r * .2, -math.cos(t) * r * .2, h * 1.0, t) for t in np.arange(16) * pi / 8]; P.append(T(finial(h * .72, 20), 0, 0, h * 1.05)); return cat(P)
def bhadra(h, w, p, y=0.0):
    """square outline, half-size h, with a projecting middle bay on each side"""
    return [(x, yy + y) for x, yy in [(-h, -h), (-w, -h), (-w, -h - p), (w, -h - p), (w, -h), (h, -h), (h, -w), (h + p, -w), (h + p, w), (h, w), (h, h), (w, h), (w, h + p), (-w, h + p), (-w, h), (-h, h), (-h, w), (-h - p, w), (-h - p, -w), (-h, -w)]]
def hara(h, s, cy, z, S, wide=1.0):
    """row of shrine models round a square storey: corners kuta, middle shala, panjara between, low wall linking them"""
    P = []; e = h - .42 * s
    for x in (-1, 1): P += [T(S['kuta'], x * e, cy + y * e, z, 0, s) for y in (-1, 1)]
    for r in (0, pi / 2, pi, -pi / 2):
        c, q = math.sin(r), -math.cos(r); P.append(T(S['shala'], c * (e + .12), cy + q * (e + .12), z, r, (s * wide, s, s * 1.12))); g = (e + 1.05 * s * wide) / 2 + .02
        for k in (-1, 1): P.append(T(S['panjara'], c * e - q * k * g, cy + q * e + c * k * g, z, r, s * .92))
        P.append(T(cb(0, .1, 0, 2 * e, .3 * s, .62 * s), c * e, cy + q * e, z, r))
    return P
def hall_wall(poly, z0, z1, figs, kud, sp=2.3, skip=None, pw=.42, win=None):
    """pilasters at a regular beat with niches, windows and figures between them"""
    H = z1 - z0; P = []; c = 0
    for i, (a, d, L, rz) in enumerate(edges(poly)):
        if L < 1.0 or (skip and skip(i, a, d, L)): continue
        n = np.array((d[1], -d[0])); k = max(1, int(round((L - pw * 1.4) / sp))); st = (L - pw * 1.4) / k; q = pil(round(H, 3), pw)
        for j in range(k + 1): p = a + d * (pw * .7 + j * st) + n * .1; P.append(T(q, p[0], p[1], z0, rz))
        for j in range(k):
            if st < 1.25: continue
            p = a + d * (pw * .7 + (j + .5) * st); h = min(H * .86, st * 1.75); w = min(st * .56, 1.5)
            if win and k > 2 and j % 3 == 1: P.append(T(win, p[0], p[1], z0 + H * .2, rz, (st * .44, 1.2, min(st * .85, H * .5))))
            else: P.append(T(figs[c % len(figs)], p[0], p[1], z0 + H * .03, rz, (w / 1.25, 1, h / 2.5))); c += 1
    return P
def porch(w, d, z, h, figs, kud, S, small_lotus, solid=False):
    """projecting pillared porch facing -y, back edge at y=0"""
    R = rect(-w / 2, w / 2, -d, 0); P = [cb(0, -d / 2, z - .02, w + .3, d + .3, .3)]; e = w / 2 - .5; C = column(round(h - .3, 3), .62)
    for x in ((-e, -e * .36, e * .36, e) if w > 5.5 else (-e, e)): P.append(T(C, x, -d + .5, z + .28))
    P += [T(C, x, -d * .32, z + .28) for x in (-e, e)]; P.append(T(rail(w * .28, 1.0), -w * .33, -d + .3, z + .28)); P.append(T(rail(w * .28, 1.0), w * .33, -d + .3, z + .28)); P += [T(rail(d * .42, 1.0), k * (w / 2 - .25), -d * .72, z + .28, k * pi / 2) for k in (-1, 1)]
    P.append(mould(R, [(-.1, z + h - .05), (.1, z + h), (.1, z + h + .3), (.18, z + h + .34), (.18, z + h + .5), (0, z + h + .52)], 1)); P += eave(R, z + h + .5, .95, .75, .7, kud, 1.35); t = z + h + 1.45; P.append(mould(rect(-w / 2 + .15, w / 2 - .15, -d + .15, 0), [(0, t - .05), (0, t + .5), (.12, t + .55), (.12, t + .75), (0, t + .8)], 1)); P += row(rect(-w / 2 + .15, w / 2 - .15, -d + .15, 0), .55, idol(), t - .02, .03, .2, .85, pick=lambda i, *a: i != 2)
    P.append(T(small_lotus, 0, -d / 2 - .1, t + .78)); return P
def side_shrine(S, figs, kud):
    """one of the five small shrines on the terrace round the tower; 2.7 m square, 7.8 m high"""
    R = bhadra(1.25, .62, .14); P = [mould(R, base_prof(0, .9, .3), 1), mould(R, [(0, .88), (0, 3.3), (.08, 3.35), (.08, 3.5), (0, 3.55)], 1)]
    for x, y, r in ((0, -1.4, 0), (1.4, 0, pi / 2), (0, 1.4, pi), (-1.4, 0, -pi / 2)): P.append(T(figs[int(r * 2) % len(figs)], x, y, .9, r, (.86, .8, .93))); P += [T(pil(2.45, .24), math.sin(r) * 1.28 + math.cos(r) * k, -math.cos(r) * 1.28 + math.sin(r) * k, .9, r) for k in (-1.1, 1.1)]
    P += eave(R, 3.5, .5, .38, .7, kud, .9, True, minlen=.8); P += hara(1.35, .62, 0, 4.0, S, .8); Q = rect(-.72, .72, -.72, .72); P.append(mould(Q, [(0, 3.95), (0, 5.05)], 1)); P += eave(Q, 5.05, .3, .24, .7, None, dent=False); P.append(T(lathe([(.62, 5.3), (.62, 5.75), (.7, 5.8)], 8, pi / 8))); P.append(T(octdome(.92, 1.15, 48), 0, 0, 5.72)); return cat(P)

# ---------- the temple ----------
def build(mat=None, name='temple'):
    t0 = time.time(); _c.clear(); mat = mat or lib.cutstone(); random.seed(16); D = {k: [] for k in KEYS}; k1 = kudu(.36, 16, True); k2 = kudu(.27, 12); S = {k: shrine(k) for k in ('kuta', 'shala', 'panjara')}
    F = {p: figure(p) for p in ('stand', 'dance', 'guard', 'lady', 'lady2', 'war', 'seat')}; mir = lambda p: T(p, s=(-1, 1, 1)); order = [F['stand'], F['lady'], F['dance'], mir(F['guard']), mir(F['lady']), mir(F['stand']), F['guard'], F['lady2'], mir(F['dance'])]
    fl_ = {p: figure(p, 520, .016) for p in F}; ol = [fl_[p] if q else mir(fl_[p]) for p, q in (('stand', 1), ('lady', 1), ('dance', 1), ('guard', 0), ('lady', 0), ('stand', 0), ('guard', 1), ('lady2', 1), ('dance', 0))]; NL = [niche(f) for f in ol]; SL = {k: shrine(k, True) for k in S}; Lt = lion(520, .05)
    N = [niche(f) for f in order]; relief = [T(f, 0, -.1, 0, 0, 1.62) for f in (lambda G: (G['war'], G['lady'], mir(G['war']), G['stand'], G['dance'], mir(G['lady']), G['guard']))({p: figure(p, 700, .013) for p in F})]; J = jali(1.0, 1.7); J = T(J, s=(1, 1, 1 / 1.7)); EF = [elephant(2600, True, 0), elephant(2600, True, 1)]; EF.append(mir(EF[1])); LI = lion(5200); LF = lion(2000, .03); BU = bull(); sl = lotus(1.5, ((1.5, 20), (1.05, 14), (.62, 10)), .13, .75); hx = lambda x0, x1, y0, y1, z0, z1, c=.04: cb((x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0, c)
    # -- plinth with the elephant frieze
    R = [(-4.7, 22.8), (4.7, 22.8), (4.7, 27), (10.8, 27), (10.8, 33.2), (14.0, 33.2), (14.0, 40.8), (10.8, 40.8), (10.8, 47), (12, 47), (12, 62), (-12, 62), (-12, 47), (-10.8, 47), (-10.8, 40.8), (-14, 40.8), (-14, 33.2), (-10.8, 33.2), (-10.8, 27), (-4.7, 27)]; A = D['plinth']
    A.append(mould(R, [(.5, 0), (.5, .3), (.42, .34), (.42, .52), (.2, .7), (.16, .76), (.3, .82), (.36, .9), (.36, 1.0), (.28, 1.08), (.2, 1.1), (-1.0, 1.12), (-1.0, 4.0), (-.25, 4.12), (-.1, 4.18), (-.1, 4.3), (-.05, 4.3)], .9)); A += eave(R, 4.3, .72, .5, .8, k2, 1.7, True, minlen=1.5)
    A.append(mould(R, [(-.2, 4.95), (0, 5.0), (0, 5.2), (-.12, 5.25), (-.12, 7.0), (0, 7.04), (0, 7.2), (.12, 7.28), (.2, 7.42), (.2, 7.55), (.08, 7.62), (.08, 7.7), (.3, 7.76), (.3, 7.96), (.24, 8.0), (-.05, 8.0)], .9)); A += beads(R, 7.24, .1, .075, .26); A += beads(R, 5.1, .02, .06, .3); A += row(R, 1.75, pil(1.8, .3), 5.22, -.05, .2, minlen=1.0, ends=True); A += row(R, 1.75, relief, 5.28, -.06, .2, minlen=2.5)
    A += row(R, 2.0, [EF[0], EF[1], T(LF, 0, -.35, 0, 0, (1.55, 1.05, 1.72)), EF[0], EF[2], T(LF, 0, -.35, 0, 0, (1.55, 1.05, 1.72))], 1.1, -.92, .75, (.93, .62, .98), minlen=2.5)
    for q in (-1, 1):   # stairs to the porch, one each side
        n = 40; A += [bx(q * 5.7, 18.9 + i * .18 + .4, 0, 1.75, .8, .2 * (i + 1)) for i in range(n)]; A.append(hx(*sorted((q * 4.75, q * 6.6)), 26, 27.3, 0, 8.0))
        for x in (4.78, 6.62): A.append(T(ry(rx(grid([[(-.17, 18.6, 0), (.17, 18.6, 0), (.17, 26.3, 0), (-.17, 26.3, 0)], [(-.17, 18.6, .75), (.17, 18.6, .75), (.17, 26.3, 8.75), (-.17, 26.3, 8.75)]]), 0), 0), q * x)); A += [T(cb(0, 0, 0, .48, .2, .16, .03), q * x, 18.9 + j * .5, .95 + j * .5 / 7.7 * 8) for j in range(15)]
        A.append(T(LF, q * 6.62, 18.1, .1, 0, .7))
        A += [T(relief[i], q * 6.8, y, zz, q * pi / 2) for i, (y, zz) in enumerate(((21.6, 1.15), (23.4, 1.15), (25.2, 1.15), (23.7, 3.15), (25.3, 3.15), (25.4, 5.15)))]
        for zz, a in ((.0, 19.0), (.85, 19.8), (2.85, 21.7), (4.85, 23.6), (6.85, 25.5)): A.append(cb(q * 6.75, (a + 26.6) / 2, zz, .3, 26.6 - a, .2 if zz else .5, .04))
    # -- hall and shrine walls
    A = D['walls']; H = 9.5; right = [(1.7, 28), (H, 28), (H, 35.4), (7.4, 35.4), (7.4, 38.6), (H, 38.6), (H, 46), (5.6, 46), (5.6, 50.2), (6.05, 50.2), (6.05, 54.6), (5.6, 54.6), (5.6, 58), (2.2, 58), (2.2, 58.45)]; W = [(1.7, 30.6)] + right; W = W + [(-x, y) for x, y in W[::-1]]; C = [p for p in right if p[0] != 1.7 and p[0] != 7.4 and p[1] not in (35.4, 38.6)]; C = C + [(-x, y) for x, y in C[::-1]]
    A.append(mould(W, base_prof(8, 1.25, .5), .9)); A.append(mould(W, [(0, 9.2), (0, 14.05), (.12, 14.1), (.12, 14.35), (.22, 14.42), (.22, 14.7), (.1, 14.75), (.1, 14.95), (0, 14.98)], .9)); A += beads(C, 14.4, .2, .075, .24); inside = lambda i, a, d, L: abs(a[0]) < 1.8 and a[1] < 31 and not (a[0] > 0 and d[0] > .5) or (7.3 < abs(a[0]) < 9.6 and (abs(a[0]) < 7.5 or abs(d[0]) > .5) and 35 < a[1] < 39)
    A += hall_wall(W, 9.25, 14.05, N, k2, 2.35, inside, .42, J); A.append(hx(-1.75, 1.75, 28, 30.6, 12.4, 14.9)); A += [hx(*sorted((q * 7.4, q * H)), 35.35, 38.65, 12.4, 14.9) for q in (-1, 1)]
    for x, y, r in ((0, 28, 0), (H, 37, pi / 2), (-H, 37, -pi / 2)): A += [T(cat([cb(k * 1.35, .25, 8, .45, .6, 4.5), cb(k * 1.02, .5, 8, .3, .5, 4.4), T(F['guard' if k > 0 else 'lady'], k * 1.95, -.1, 8.55, 0, (2.4 * k, 2.4, 2.4))]), x, y, 0, r) for k in (-1, 1)]; A.append(T(cat([cb(0, .25, 12.2, 3.2, .7, .5), cb(0, .5, 11.9, 2.4, .5, .4)]), x, y, 0, r))
    A += porch_at(porch(7.4, 4.2, 8, 3.7, N, k2, S, sl), 0, 28, 0) + porch_at(porch(5.2, 3.6, 8, 3.7, N, k2, S, sl), H, 37, pi / 2) + porch_at(porch(5.2, 3.6, 8, 3.7, N, k2, S, sl), -H, 37, -pi / 2)
    ss = side_shrine(SL, NL, kudu(.27, 8)); A += [T(ss, x, y, 7.98, r) for x, y, r in ((9.9, 50.2, 0), (-9.9, 50.2, 0), (9.7, 59.3, 0), (-9.7, 59.3, 0), (0, 60.55, 0))]
    # -- hall roof with the lotus and four lions
    A = D['roof']; A += eave(C, 14.95, 1.2, .95, .8, k1, 1.9, True, minlen=1.5); A.append(mould(rect(-9.2, 9.2, 28.3, 46), [(0, 16.0), (0, 16.12), (-.12, 16.2)], 1)); cy = 36.4; A.append(T(lotus(), 0, cy, 16.18))
    for i in range(4): a = pi / 4 + i * pi / 2; A.append(T(LI, math.sin(a) * 3.7, cy - math.cos(a) * 3.7, 16.86, a, 1.12)); A.append(T(cb(0, .08, 0, 1.0, 2.7, .7, .06), math.sin(a) * 3.7, cy - math.cos(a) * 3.7, 16.1, a))
    A += [T(S['kuta'], x * 8.35, y, 16.12, 0, 1.62) for x in (-1, 1) for y in (29.2, 44.6)]; A += [T(S['shala'], 0, 29.1, 16.12, 0, (1.75, 1.45, 1.7))] + [T(S['panjara'], x, 29.1, 16.12, 0, 1.4) for x in (-5.6, 5.6)] + [T(S['shala'], x, 29.1, 16.12, 0, (.95, 1.3, 1.3)) for x in (-3.55, 3.55)][:0]
    for q in (-1, 1): r = q * pi / 2; A += [T(S['shala'], q * 8.4, 36.9, 16.12, r, (1.75, 1.45, 1.7))] + [T(S['panjara'], q * 8.4, y, 16.12, r, 1.4) for y in (32.2, 41.6)]; A.append(cb(q * 8.75, 36.9, 16.1, .4, 14, .8)); A.append(cb(q * 4.6, 28.75, 16.1, 6.6, .4, .8)); A += [T(S['shala'], q * 6.2, 45.1, 16.12, pi, (.8, 1.2, 1.3))]
    # -- tower
    A = D['shikhara']; cy = 52.4; A.append(mould(rect(-5.5, 5.5, 46.2, 57.9), [(0, 16.0), (0, 16.16), (-.1, 16.2)], 1)); z = 16.15; lv = [(5.55, 4.25, 1.5, 3.55, .62), (4.45, 3.3, 1.28, 2.95, .56), (3.5, 2.45, 1.05, 2.4, .5)]
    for h, b, s, up, ov in lv:
        A += hara(h, s, cy, z, S, 1.05 if h > 5 else .95 if h > 4 else .85); B = bhadra(b, b * .45, .16, cy); top = z + up - .62; A.append(mould(B, base_prof(z - .05, .5, .2), 1)); A.append(mould(B, [(0, z + .4), (0, top - .3), (.1, top - .26), (.1, top - .1), (0, top)], 1)); A += row(B, 1.0, pil(round(up - 1.35, 3), .24), z + .42, .04, .14, minlen=.7, ends=True); A += row(B, 1.0, T(ol[1], 0, -.06, s=1.62 * (up - 1.5) / 1.62), z + .5, .02, .14, minlen=.7)
        A += eave(B, top, .64, ov, .7, k2 if h > 4 else kudu(.22, 12), 1.15, True, minlen=.9); A += beads(B, top - .18, .12, .05, .18); z += up
    b = 2.45; A.append(mould(bhadra(b, 1.1, .16, cy), [(.1, z - .05), (.1, z + .1), (0, z + .16), (0, z + .22)], 1)); A += [T(BU, x * 1.95, cy + y * 1.95, z + .24, math.atan2(x, -y), .62) for x in (-1, 1) for y in (-1, 1)]
    A.append(T(lathe([(1.95, 0), (2.0, .12), (1.72, .22), (1.72, 1.02), (1.85, 1.08), (2.0, 1.2), (1.8, 1.28)], 8, pi / 8), 0, cy, z + .2)); A += [T(pil(.8, .2), math.sin(t) * 1.68, cy - math.cos(t) * 1.68, z + .42, t) for t in np.arange(8) * pi / 4 + pi / 8]; A += [T(ol[(i * 3) % 7], math.sin(t) * 1.68, cy - math.cos(t) * 1.68, z + .44, t, .76) for i, t in enumerate(np.arange(8) * pi / 4)]; dz = z + 1.42; A.append(T(octdome(2.4, 2.45), 0, cy, dz))
    # sukanasa: barrel vault on the tower front with the great horseshoe arch and a seated Shiva
    y0 = 44.2; Q = rect(-2.5, 2.5, y0, 49); A.append(mould(Q, base_prof(16.15, .45, .2), .9)); A.append(mould(Q, [(0, 16.55), (0, 17.75), (.1, 17.8), (.1, 17.95), (0, 18)], .9)); A += row(Q, 1.0, pil(1.2, .24), 16.6, .03, .14, ends=True, pick=lambda i, *a: i != 2); A += row(Q, 1.0, T(ol[0], 0, -.05, s=1.07), 16.68, .02, .14, pick=lambda i, *a: i != 2); A += eave(Q, 17.95, .7, .5, .7, k2, 1.25); zc = 19.75; r = 1.95
    S2 = [(math.cos(t) * r, math.sin(t) * r) for t in np.radians(np.linspace(-36, 216, 25))]; A.append(grid([[(x * k, y, zc + zz * k) for x, zz in S2[::-1]] for y, k in ((y0 + .9, 1), (45.6, 1), (45.6, 1.05), (45.8, 1.05), (45.8, 1), (46.8, 1), (46.8, 1.05), (47.0, 1.05), (47.0, 1), (49.4, 1))]))
    bandz = lambda a, b, y, d: [(a, 0), (a, y), (b, y - d), (b, 0)]; A += [T(arch(r, q, -40, 220, 40), 0, y0 + .95, zc) for q in ([(-.62, 0), (-.62, -.35), (-.5, -.42), (-.42, -.42), (-.4, -.3), (-.4, 0)], [(-.42, 0), (-.42, -.55), (-.3, -.62), (-.12, -.62), (-.05, -.5), (-.05, 0)], [(-.08, 0), (-.08, -.75), (.05, -.8), (.24, -.7), (.3, -.5), (.3, 0)])]
    A += [ell((math.cos(t) * (r - .22), y0 + .32, zc + math.sin(t) * (r - .22)), .075, 7, 5) for t in np.radians(np.linspace(-38, 218, 52))]; lf = cat([ell((0, 0, .18), (.17, .16, .24), 8, 6), ell((.07, -.04, .42), (.1, .1, .12), 7, 5), ell((-.06, -.08, .1), (.1, .12, .13), 7, 5)]); A += [T(ry(T(lf, s=(1 if t < pi / 2 else -1, 1, 1)), pi / 2 - t), math.cos(t) * (r + .22), y0 + .5, zc + math.sin(t) * (r + .22)) for t in np.radians(np.linspace(-34, 214, 27))]
    A.append(T(finial(.95, 14), 0, y0 + .6, zc + r + .5)); A.append(hx(-1.5, 1.5, y0 + .85, y0 + 1.2, 18.6, 21.4)); A.append(T(figure('seat', 6000, .0085), 0, y0 + .62, zc - 1.12, 0, 2.6)); A += [T(F['lady'], q * 1.02, y0 + .7, zc - 1.0, 0, (q * 1.1, 1.1, 1.1)) for q in (-1, 1)]; A += [T(BU, q * 2.05, y0 + .75, 18.62, 0, .55) for q in (-1, 1)]
    # -- Nandi pavilion and bridges
    A = D['nandi']; x = 4.35; y0, y1 = 9.9, 18.5; R = [(-x, y0), (-1.6, y0), (-1.6, y0 - .35), (1.6, y0 - .35), (1.6, y0), (x, y0), (x, y1), (-x, y1)]; A.append(mould(R, base_prof(0, 1.3, .45), .9)); A.append(mould(R, [(0, 1.25), (0, 5.3), (.1, 5.35), (.1, 5.6), (0, 5.62)], .9)); A += hall_wall([p for p in rect(-x, x, y0, y1)], 1.3, 5.3, N, k2, 2.6, lambda i, *a: i == 0, .4); A += [T(pil(4.0, .4), q * u, y0 - (.3 if u < 2 else 0), 1.3) for q in (-1, 1) for u in (1.5, 2.3, 4.0)]; A += [T(N[1 if q < 0 else 4], q * 3.15, y0, 1.35, 0, (.9, 1, 1.3)) for q in (-1, 1)]
    A.append(T(F['seat'], 0, y0 - .5, 1.9, 0, 3.0)); se = elephant(2600); A += [T(se, q * .98, y0 - .28, 3.15, -q * .5, (.27, .27, .4)) for q in (-1, 1)]; A.append(cb(0, y0 - .5, 1.3, 2.4, .6, .6, .05))   # Gajalakshmi panel that faces the visitor
    A += eave(R, 5.6, .85, .6, .8, k1, 1.7); A.append(mould(R, [(-.1, 6.4), (0, 6.45), (0, 6.6), (-.15, 6.65), (-.15, 7.2), (0, 7.25), (.15, 7.45), (.15, 7.6), (.25, 7.65), (.25, 7.95), (.2, 8), (-.1, 8)], .9)); A += beads(R, 7.36, .1, .075, .26); A += row(R, .8, T(Lt, 0, 0, 0, pi / 2, .33), 6.64, -.02, .4, minlen=3)
    u = 3.45; v0, v1 = 10.8, 17.6; ym = (v0 + v1) / 2; U = [(-u, v0), (-1.15, v0), (-1.15, v0 + 1.6), (1.15, v0 + 1.6), (1.15, v0), (u, v0), (u, v1), (1.15, v1), (1.15, v1 - 3.4), (-1.15, v1 - 3.4), (-1.15, v1), (-u, v1)]; UC = rect(-u, u, v0, v1); A.append(mould(U, base_prof(8, .8, .35), .9)); A.append(mould(U, [(0, 8.75), (0, 11.9), (.1, 11.95), (.1, 12.2), (0, 12.25)], .9)); ins = lambda i, a, d, L: abs(a[0]) < 1.3 and not (abs(a[1] - v0) < .1 or abs(a[1] - v1) < .1) or (abs(a[0]) < 1.3 and abs(d[1]) > .5)
    A += hall_wall(U, 8.8, 11.9, N, k2, 2.2, ins, .36); A += [cb(0, y, 11.2, 2.4, 1.0, 1.1) for y in (v0 + .5, v1 - .5)]; A += [T(pil(2.5, .3), q * 1.0, y, 8.75, r) for q in (-1, 1) for y, r in ((v0, 0), (v1, pi))]; A.append(T(BU, 0, v1 - 1.75, 8.1, pi, 1.1)); A += eave(UC, 12.2, .95, .8, .8, k1, 1.7); A += [mould(rect(-u + k * .55, u - k * .55, v0 + k * .55, v1 - k * .55), [(.1, 13.1 + k * .33), (.1, 13.22 + k * .33), (0, 13.26 + k * .33), (0, 13.36 + k * .33), (.12, 13.4 + k * .33), (.05, 13.5 + k * .33)], .9) for k in range(3)]; A += beads(UC, 13.31, .02, .06, .24); A.append(T(sl, 0, ym, 14.12, 0, 1.25)); A += [T(LF, a * 2.1, ym + b * 2.1, 14.18, math.atan2(a, -b), .5) for a in (-1, 1) for b in (-1, 1)]
    for a, b in ((4.9, y0 - .1), (y1, 22.7)):
        L = b - a; m = (a + b) / 2; A += [cb(0, m, 7.05, 3.2, L + .5, .9), cb(0, m, 6.8, 2.7, L + .5, .4)]; A += [T(rail(L + .2, 1.0), q * 1.45, m, 7.9, q * pi / 2) for q in (-1, 1)]; A += [T(k2, q * 1.6, m + j * 1.3, 7.15, q * pi / 2) for q in (-1, 1) for j in (-1, 0, 1)]
    # -- gate
    A = D['gate']; X = 20.6; B = 4.9; R1 = [(1.75, -1), (5.7, -1), (5.7, 0), (X, 0), (X, B), (1.75, B)]; GC = [(-X, 0), (-5.7, 0), (-5.7, -1), (5.7, -1), (5.7, 0), (X, 0), (X, B), (-X, B)]; R2 = [(-x, y) for x, y in R1[::-1]]
    for q in (R1, R2): A.append(mould(q, base_prof(0, 1.35, .5), .9)); A.append(mould(q, [(0, 1.3), (0, 5.35), (.1, 5.4), (.1, 5.65), (0, 5.7)], .9)); A += hall_wall(q, 1.35, 5.35, [N[i] for i in (6, 7, 0, 2, 1, 3, 5, 8)], k2, 2.45, lambda i, a, d, L: abs(d[1]) > .5 and abs(a[0]) < 2, .42)
    A += [hx(-1.8, 1.8, -.95, B, 4.5, 5.68), cb(0, -.95, 4.2, 4.3, .5, .55), cb(0, -.75, 4.0, 3.2, .5, .4)] + [cb(q * 1.6, -.9, 0, .5, .5, 4.3) for q in (-1, 1)] + [cb(q * 1.3, -.7, 0, .3, .4, 4.1) for q in (-1, 1)] + [bx(0, -1.3 - .4 * k, 0, 4.2 + .5 * k, .5, .54 - .18 * k) for k in range(3)]; A += [T(LF, q * 2.75, -2.0 + .3, .05, 0, .62) for q in (-1, 1)]
    A += eave(GC, 5.7, 1.0, .75, .8, k1, 1.75); A.append(mould(GC, [(-.1, 6.65), (-.1, 6.8), (-.25, 6.85), (-.25, 7.1), (-.1, 7.15), (-.1, 7.35), (-.4, 7.4)], .9)); g = [(-X + .4, .4), (-5.3, .4), (-5.3, -.6), (-3.4, -.6), (-3.4, 1.6), (3.4, 1.6), (3.4, -.6), (5.3, -.6), (5.3, .4), (X - .4, .4), (X - .4, B - .3), (-X + .4, B - .3)]; gc = [(-X + .4, .4), (-5.3, .4), (-5.3, -.6), (5.3, -.6), (5.3, .4), (X - .4, .4), (X - .4, B - .3), (-X + .4, B - .3)]
    A.append(mould(g, [(0, 7.3), (0, 10.2), (.1, 10.25), (.1, 10.5), (0, 10.55)], .9)); A += hall_wall(g, 7.38, 10.2, NL, k2, 2.9, lambda i, a, d, L: abs(a[0]) < 3.5 and a[1] > -.7 and not (a[0] < 0 and abs(a[1] + .6) < .1 and False) and not (a[0] > 3 and a[1] < -.5 and d[0] > .5), .36, J); A.append(hx(-3.5, 3.5, -.55, 1.8, 9.95, 10.55)); A += [T(column(2.6, .46), q * 1.15, -.2, 7.36) for q in (-1, 1)] + [T(rail(6.7, .95), 0, -.42, 7.36)] + [T(N[6 if q < 0 else 0], q * 2.4, 1.6, 7.4, 0, (.9, .8, .9)) for q in (-1, 1)]
    A += eave(gc, 10.5, .85, .7, .8, k2, 1.75); fr = rect(-5.1, 5.1, -.45, 3.9); A.append(mould(fr, [(0, 11.3), (0, 11.42), (-.12, 11.46), (-.12, 12.25), (.02, 12.3), (.1, 12.4), (.1, 12.55), (0, 12.6)], .9)); A += row(fr, .98, T(elephant(800), 0, 0, 0, pi / 2, .235), 11.44, -.02, .25); A += beads(fr, 12.44, .1, .06, .22); A.append(T(S['shala'], 0, 1.7, 12.55, 0, (3.6, 2.9, 1.75))); A.append(mould([(p[0] * .985, p[1]) for p in gc], [(-.1, 11.25), (-.1, 11.5), (-.16, 11.54)], .9))
    for q in (-1, 1): A += [T(S['kuta'], q * a, .95, 11.48, 0, 1.05) for a in (6.3, 19.4)] + [T(S['kuta'], q * 19.4, 3.8, 11.48, 0, 1.05)] + [T(S['shala'], q * a, .95, 11.48, 0, 1.0) for a in (8.9, 12.9, 16.9)] + [T(S['panjara'], q * a, .95, 11.48, 0, 1.0) for a in (10.9, 14.9)] + [cb(q * 12.9, 1.0, 11.45, 13, .3, .55)]
    # -- victory pillars
    P = [mould(rect(-1.6, 1.6, -1.6, 1.6), base_prof(0, 1.2, .3), .9), mould(rect(-1.25, 1.25, -1.25, 1.25), base_prof(1.15, .9, .2), .9), cb(0, 0, 2.0, 1.9, 1.9, 3.3, .05, .97)]; RR = lambda f: [f(t) for t in (0, pi / 2, pi, -pi / 2)]; at = lambda p, o, z, t, s=1: T(p, math.sin(t) * o, -math.cos(t) * o, z, t, s); P += RR(lambda t: at(N[int(t * 2) % 9], .93, 2.15, t, (.95, .8, 1.18)))
    P += [mould(rect(-.92, .92, -.92, .92), base_prof(5.25, .7, .16), .9)]; Q = rect(-.82, .82, -.82, .82); P.append(cb(0, 0, 5.9, 1.62, 1.62, 5.4, .05, .95)); P += eave(Q, 8.0, .42, .26, .8, kudu(.17, 12), .6, False, minlen=.5); P += eave(Q, 10.75, .42, .26, .8, kudu(.17, 12), .6, False, minlen=.5)
    lz = cat([T(ell((0, 0, 0), (.34, .07, .34), 12, 6)), T(arch(.42, [(0, 0), (0, -.09), (.1, -.09), (.1, 0)], 0, 360, 18))] + [ell((math.cos(t) * .24, -.06, math.sin(t) * .24), (.1, .05, .1), 6, 4) for t in np.arange(8) * pi / 4]); fm = lambda w, h: cat([cb(k * w / 2, 0, 0, .09, .12, h, .02) for k in (-1, 1)] + [cb(0, 0, z, w + .09, .12, .09, .02) for z in (0, h - .09)])
    P += RR(lambda t: at(cat([T(fm(1.2, 1.7), 0, 0, 6.1), T(lz, 0, 0, 6.95), T(fm(1.2, 1.9), 0, 0, 8.6), T(idol(), 0, 0, 8.75, 0, 2.2)]), .8, 0, t)); P += beads(rect(-.8, .8, -.8, .8), 11.35, .05, .07, .2); a = np.arange(48) * 2 * pi / 48; fl = lambda r, z, k=.04: np.column_stack([np.cos(a) * r * (1 + k * np.cos(a * 16)), np.sin(a) * r * (1 + k * np.cos(a * 16)), np.full(48, z)]); P.append(grid([fl(.74, 11.2), fl(.7, 12.2)])); P.append(lathe([(.78, 12.15), (.85, 12.25), (.85, 12.4), (.62, 12.5)], 24)); P.append(grid([fl(r, z, .05) for r, z in ((.6, 12.45), (.95, 12.62), (1.12, 12.95), (1.12, 13.2), (.95, 13.5), (.62, 13.68))]))
    P += [cb(0, 0, 13.65, 1.9, 1.9, .25), cb(0, 0, 13.88, 1.5, 1.5, .25)]; K = rect(-.85, .85, -.85, .85); P.append(mould(K, [(0, 14.1), (.15, 14.2), (.15, 14.35), (0, 14.4), (0, 15.0), (.1, 15.05)], 1)); P += RR(lambda t: at(T(Lt, 0, 0, 0, pi / 2, .27), .86, 14.4, t)); P += eave(rect(-.8, .8, -.8, .8), 15.0, .4, .3, .8, kudu(.15, 12), .6, False, minlen=.5); P += [cb(0, 0, 15.38, 1.1, 1.1, .25), T(finial(.8, 14), 0, 0, 15.6)]; P = cat(P); D['pillars'] = [T(P, 9.4, 15.6), T(P, -9.4, 15.6)]
    # -- free-standing elephants
    E0 = cat([elephant(13000), cb(0, -.3, -.4, 2.3, 4.6, .45, .06)]); D['elephants'] = [T(E0, 11.6, 10.4, .38, 0, 1.12), T(E0, -11.6, 10.4, .38, 0, (-1.12, 1.12, 1.12))]
    out = {}; tot = 0
    for k in KEYS: o = tomesh(f'{name}_{k}', D[k], mat, .6 if k == 'elephants' else 1.0); out[k] = o; tot += len(o.data.polygons)
    print('TEMPLE faces %d, %.1f s' % (tot, time.time() - t0)); return out
def porch_at(P, x, y, rz): return [T(cat(P), x, y, 0, rz)]
def report(o):
    for k, ob in o.items(): v = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); print('PART %-10s faces %7d  min %s  max %s' % (k, len(ob.data.polygons), v.min(0).round(2), v.max(0).round(2)))

SHOTS = dict(drone=(33, (-33, -17, 38), (0, 28, 9)), front=(26, (0, -26, 2.2), (0, 6, 9)), tower=(42, (-11, 25, 26), (0, 50, 22.3)), lotus=(34, (-8.5, 24.5, 23), (0, 37.5, 17)), frieze=(30, (19, 25, 2.2), (10, 34.5, 3.6)), back=(30, (27, 84, 33), (0, 42, 10)), gate=(35, (-7, -11, 1.8), (-2, 0, 5.2)), elephant=(30, (-15.5, 5.6, 2.1), (-11.6, 9.6, 2.3)), arch=(50, (-3, 33, 21.5), (0, 45, 19.9)), wall=(38, (22, 22, 12), (9, 33, 10.5)), top=(30, (0, 10, 48), (0, 37, 14)), nandi=(30, (11.5, 25.5, 11), (0, 15.5, 8.5)), stairs=(28, (-13, 17, 7), (-3, 28, 8)))
if __name__ == '__main__':
    lib.reset(); lib.setup(32); lib.day(44, 148, **(dict(strength=5.2, fill=.42) if 'stone' in lib.args() else {})); o = build(stone() if 'stone' in lib.args() else None); report(o); lib.mesh('floor', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], lib.ground('flags', ('#8d7a63', '#b09a7c', '#cdb899'), .5, .3, .04)); a = [k for k in lib.args() if k != 'stone']; pct = 50
    if 'cycles' in a: a.remove('cycles'); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 14; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; pct = 45
    for k in a or ('drone', 'front', 'tower', 'lotus', 'frieze', 'back'): l, p, t = SHOTS[k]; lib.look(lib.cam(l), p, t); lib.still('temple-' + k, 1, pct)
