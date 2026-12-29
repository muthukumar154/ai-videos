"""Moves a downloaded body onto the first cast's skeleton, joint to joint, so every movement in the film still works.
Run: Blender -b --factory-startup -P blender/fit_person.py -- father|wife|meena|selvam   ->  assets/people/<look>/<who>.blend"""
import bpy, os, sys
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import film as F
WHO = sys.argv[-1]; LOOK, GLB, K = {'father': ('kurta', 'indian_man_in_kurta', .955 / 1.8448), 'wife': ('saree', 'indian_woman_in_saree', None), 'meena': ('teen', 'indian_teenager', None), 'selvam': ('shirt', 'indian_man_in_pattern_shirt', None), 'arun': ('arun', 'arun', None)}[WHO]; n0 = F.CAST[WHO][0]
F.fresh(); got = F.bring(f'{F.A}/people/{n0}/{n0}.fbx'); rig = next(o for o in got if o.type == 'ARMATURE'); old = next(o for o in got if o.type == 'MESH')
for b in rig.data.bones: b.name = b.name.replace('Bip02', 'Bip01')
rig.animation_data_clear(); bpy.context.view_layer.update(); T = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{F.A}/sketchfab/{GLB}.glb'); new = [o for o in bpy.data.objects if o not in was]; src = next(o for o in new if o.type == 'ARMATURE')
src.data.pose_position = 'REST'; bpy.context.view_layer.update(); full = {b.name.rsplit('_', 1)[0].strip('_'): b.name for b in src.data.bones}
K = K or T('Bip01 Pelvis').z / (src.matrix_world @ src.data.bones[full['Hips']].head_local).z; print('SCALE', K)
S = lambda n: (src.matrix_world @ src.data.bones[full[n]].head_local) * K
M = {}   # his bone -> (film bone, 4x4 move)
def seg(names, film, a, b, ta, tb):
    a, b, ta, tb = S(a), S(b), T(ta), T(tb); d, e = b - a, tb - ta; u = d.normalized(); s = e.length / d.length; q = u.rotation_difference(e.normalized()).to_matrix(); st = Matrix.Identity(3)
    for i in range(3):
        for j in range(3): st[i][j] += (s - 1) * u[i] * u[j]
    m = Matrix.Translation(ta) @ (q @ st).to_4x4() @ Matrix.Translation(-a)
    for n in names: M[full[n]] = (film, m)
B = 'Bip01 '; seg(['Hips'], B + 'Pelvis', 'Hips', 'Spine', B + 'Pelvis', B + 'Spine'); seg(['Spine'], B + 'Spine', 'Spine', 'Spine1', B + 'Spine', B + 'Spine1'); seg(['Spine1'], B + 'Spine1', 'Spine1', 'Spine2', B + 'Spine1', B + 'Spine2'); seg(['Spine2'], B + 'Spine2', 'Spine2', 'Neck', B + 'Spine2', B + 'Neck'); seg(['Neck', 'Neck1', 'Neck2'], B + 'Neck', 'Neck', 'Head', B + 'Neck', B + 'Head')
for n in ('Head', 'LeftEye', 'RightEye', 'HeadTop_End'): M[full[n]] = (B + 'Head', Matrix.Translation(T(B + 'Head') - S('Head')))
for side, x in (('Left', 'L '), ('Right', 'R ')):
    P = B + x; seg([side + 'Shoulder'], P + 'Clavicle', side + 'Shoulder', side + 'Arm', P + 'Clavicle', P + 'UpperArm'); seg([side + 'Arm'], P + 'UpperArm', side + 'Arm', side + 'ForeArm', P + 'UpperArm', P + 'Forearm'); seg([side + 'ForeArm', side + 'ForeArm1', side + 'ForeArm2'], P + 'Forearm', side + 'ForeArm', side + 'Hand', P + 'Forearm', P + 'Hand')
    seg([side + 'Hand'], P + 'Hand', side + 'Hand', side + 'HandMiddle1', P + 'Hand', P + 'Finger2')
    for i, f in enumerate(('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')):
        h = side + 'Hand' + f; seg([h + '1'], P + f'Finger{i}', h + '1', h + '2', P + f'Finger{i}', P + f'Finger{i}1'); seg([h + '2'], P + f'Finger{i}1', h + '2', h + '3', P + f'Finger{i}1', P + f'Finger{i}2'); last = M[full[h + '2']][1]
        for z in '34': M[full[h + z]] = (P + f'Finger{i}2', Matrix.Translation(T(P + f'Finger{i}2') - last @ S(h + '3')) @ last)
    seg([side + 'UpLeg'], P + 'Thigh', side + 'UpLeg', side + 'Leg', P + 'Thigh', P + 'Calf'); seg([side + 'Leg'], P + 'Calf', side + 'Leg', side + 'Foot', P + 'Calf', P + 'Foot')
    a, b, ta, tb = S(side + 'Foot'), S(side + 'ToeBase'), T(P + 'Foot'), T(P + 'Toe0'); yaw = Vector((b.x - a.x, b.y - a.y, 0)).rotation_difference(Vector((tb.x - ta.x, tb.y - ta.y, 0))).to_matrix().to_4x4(); ft = Matrix.Translation((ta.x, ta.y, 0)) @ yaw @ Matrix.Translation((-a.x, -a.y, 0))
    M[full[side + 'Foot']] = (P + 'Foot', ft)
    for n in ('ToeBase', 'Toe_End'): M[full[side + n]] = (P + 'Toe0', ft)
missing = [b.name for b in src.data.bones if b.name not in M]; print('UNMAPPED', missing)
body = [o for o in new if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers) and 'Cornea' not in o.data.materials[0].name]
import bmesh
for o in body:   # the download is cut open along its texture seams: sew the clothes together
    if o.data.materials[0].name.startswith('outfit'):
        n = len(o.data.vertices); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); b.to_mesh(o.data); b.free(); print('SEWN', o.data.materials[0].name, n, '->', len(o.data.vertices))
        if o.data.attributes.get('custom_normal'): o.data.attributes.remove(o.data.attributes['custom_normal'])
for o in body:
    names = [g.name for g in o.vertex_groups]; W = o.matrix_world.copy(); P0 = [(W @ v.co) * K for v in o.data.vertices]; G = [[(names[g.group], g.weight) for g in v.groups if g.weight > 1e-5] for v in o.data.vertices]
    o.parent = None; o.modifiers.clear(); o.matrix_world = Matrix.Identity(4)
    if o.data.shape_keys: o.shape_key_clear()
    o.vertex_groups.clear(); groups = {}
    for v, p, g in zip(o.data.vertices, P0, G):
        g = [(n, w) for n, w in g if n in M]; t = sum(w for _, w in g)
        if not t: raise RuntimeError(f'{o.name}: a point with no bone')
        q = Vector(); add = {}
        for n, w in g: q += (M[n][1] @ p) * (w / t); add[M[n][0]] = add.get(M[n][0], 0) + w / t
        v.co = q
        for n, w in add.items(): (groups.get(n) or groups.setdefault(n, o.vertex_groups.new(name=n))).add([v.index], w, 'REPLACE')
bpy.ops.object.select_all(action='DESELECT')
for o in body: o.select_set(True)
bpy.context.view_layer.objects.active = body[0]; bpy.ops.object.join(); man = bpy.context.object; man.name = f'{LOOK}-{WHO}'; man.data.name = f'{LOOK}-{WHO}'
for p in man.data.polygons: p.use_smooth = True
def close_eyes():
    """A shape called 'asleep': the upper lid slides down over the eyeball until it meets the lower lid."""
    names = [m.name.split('.')[0] for m in man.data.materials]; of = {n: set() for n in names}
    for p in man.data.polygons: of[names[p.material_index]].update(p.vertices)
    man.shape_key_add(name='Basis'); key = man.shape_key_add(name='asleep'); key.value = 0; V = np.array([v.co for v in man.data.vertices]); moved = 0
    for eye in ('AvatarLeftEyeball', 'AvatarRightEyeball'):
        E = V[list(of[eye])]; c = (E.max(0) + E.min(0)) / 2; r = (E.max(0) - E.min(0))[[0, 2]].mean() / 2; H = np.array(sorted(of['AvatarHead'] | of['AvatarEyelashes'])); head = np.isin(H, list(of['AvatarHead'])); d = V[H] - c; rad = np.linalg.norm(d, axis=1); az = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); el = np.degrees(np.arcsin(d[:, 2] / rad))
        near = head & (rad > .9 * r) & (rad < 1.6 * r) & (d[:, 1] < 0); bins = np.arange(-60, 61, 6); up, lo = [], []
        for a in bins:
            e = np.sort(el[near & (abs(az - a) < 6)]); e = e[abs(e) < 65]
            if len(e) < 4: up.append(0); lo.append(0); continue
            g = np.diff(e); k = g.argmax(); ok = g[k] > 8; up.append(e[k + 1] if ok else 0); lo.append(e[k] if ok else 0)
        print('LIDS', eye, 'radius', round(r, 4), 'top', np.round(up).astype(int).tolist(), 'bottom', np.round(lo).astype(int).tolist()); sm = lambda q: np.convolve(np.pad(q, 1, mode='edge'), [.25, .5, .25], 'valid'); U, L = np.interp(az, bins, sm(up)), np.interp(az, bins, sm(lo)); top = 42; upper = (el > (U + L) / 2) & (el < top) & (abs(az) < 60) & (rad < 2.2 * r) & (d[:, 1] < 0) & (U > L)
        ne = top - (top - el) * (top - (L - 1)) / np.maximum(top - U, 5); ne = np.where(upper, np.maximum(ne, L - 14), el); nr = np.where(upper, np.maximum(rad, 1.05 * r), rad); a, e = np.radians(az), np.radians(ne); N = c + np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1) * nr[:, None]
        for i in np.where(upper)[0]: key.data[int(H[i])].co = N[i]; moved += 1
    print('LID POINTS', moved)
if WHO == 'meena':   # long hair lies on top of the cloth, not through it
    hair = {i for p in man.data.polygons if man.data.materials[p.material_index].name.startswith('haircut') for i in p.vertices}; neck = T('Bip01 Neck')
    for i in hair:
        v = man.data.vertices[i].co; k = min(1, max(0, (neck.z + .03 - v.z) / .05))
        if k: d = Vector((v.x - neck.x, v.y - neck.y, 0)); v += d.normalized() * .022 * k
    close_eyes()
P = np.array([v.co for v in man.data.vertices]); print('FITTED verts', len(P), 'size', (P.max(0) - P.min(0)).round(2), 'low', P[:, 2].min().round(3), 'mats', [m.name for m in man.data.materials])
out = f'{F.A}/people/{LOOK}/{WHO}.blend'; bpy.data.libraries.write(out, {man}, fake_user=True); print('SAVED', out)
