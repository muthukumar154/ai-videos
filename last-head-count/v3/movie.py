"""Every shot except 6-7 (knock.py) and the two black ones. Same people, gate and colours from film.py.
blender -b -P movie.py -- s05 still 40 120       stills to shots/looks/
blender -b -P movie.py -- s05 preview            960x540, every second frame, to render/preview/s05/
blender -b -P movie.py -- s05 final              1920x1080, every frame, to render/final/s05/"""
import sys, os, time, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film as F, bpy
from mathutils import Vector, Euler, Matrix, Quaternion, noise
arg = sys.argv[sys.argv.index('--') + 1:]; NAME, MODE = arg[:2]; R = random.Random(11); rad = math.radians
LEN = dict(s99=24, s01=168, s02=96, s03=120, s04=96, s05=144, s08=120, s09=72, s10=192, s11=120, s12=144, s13=168, s14=120); N = LEN[NAME]
FULL = MODE == 'final' or os.environ.get('FULL'); s = F.fresh(*((1920, 1080) if FULL else (960, 540)))
if not FULL: s.eevee.taa_render_samples = 16; s.eevee.volumetric_tile_size = '8'; s.eevee.volumetric_samples = 64
def curves(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for bag in st.channelbags: yield from bag.fcurves
def key(o, path, pts, index=-1, mode='BEZIER'):
    """pts: (frame, value) pairs."""
    for f, v in pts:
        if index >= 0: getattr(o, path)[index] = v
        else: setattr(o, path, v)
        o.keyframe_insert(path, index=index, frame=f)
    for c in curves(o):
        if c.data_path == path:
            for k in c.keyframe_points: k.interpolation = mode
def shot(at, to, lens, focus, stop, by=(0, 0, 0)):
    c = F.camera(at, to, lens, focus, stop); key(c, 'location', [(1, Vector(at)), (N, Vector(at) + Vector(by))], mode='LINEAR'); return c
def aim(o, pts):
    """A light that sweeps: (frame, place, target)."""
    for f, a, b in pts: o.location = a; q = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler('XYZ', o.rotation_euler) if f != pts[0][0] else (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); o.rotation_euler = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def plain(name, col, rough=.85, glow=0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if glow: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = glow
    return m
EXTRA = ['Male_Adult_02', 'Female_Adult_02', 'Male_Adult_04', 'Female_Adult_04']; CLOTH = [(.10, .10, .13), (.20, .06, .05), (.13, .12, .09), (.05, .09, .12), (.18, .13, .06)]
def worn(n, part, c):
    """Textured but darkened: brown skin, dull clothes, real hair shapes."""
    key_ = f'{n}-{part}-{c}'; m = bpy.data.materials.get(key_)
    if m: return m
    m = bpy.data.materials.new(key_); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .9 if part != 'head' else .6; x = F.tex(t, f'{F.A}/people/{n}/{part}.png')
    if part == 'opacity': t.links.new(x.outputs[1], b.inputs['Alpha']); b.inputs['Base Color'].default_value = (.012, .01, .009, 1); return m
    q = t.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; t.links.new(x.outputs[0], q.inputs[6]); q.inputs[7].default_value = (.36, .24, .17, 1) if part == 'head' else (.3 + c[0], .3 + c[1], .3 + c[2], 1); t.links.new(q.outputs[2], b.inputs['Base Color']); return m
def extra(i, at, face=0, move=None, start=0, dark=False):
    """A person in the crowd, seen only in the dark, so plain colours are enough."""
    n = EXTRA[i % 4]; got = F.bring(f'{F.A}/people/{n}/{n}.fbx'); rig = next(o for o in got if o.type == 'ARMATURE'); mesh = next(o for o in got if o.type == 'MESH'); c = CLOTH[i % 5]
    used = {v for q in mesh.data.polygons for v in q.vertices}; stray = [v.index for v in mesh.data.vertices if v.index not in used]
    if stray: import bmesh; bm = bmesh.new(); bm.from_mesh(mesh.data); bm.verts.ensure_lookup_table(); [bm.verts.remove(v) for v in [bm.verts[k] for k in stray]]; bm.to_mesh(mesh.data); bm.free()
    for k, m in enumerate(mesh.data.materials): mesh.data.materials[k] = plain('dead', (.03, .035, .04)) if dark else worn(n, 'head' if 'head' in m.name else 'body' if 'body' in m.name else 'opacity', c)
    for b in rig.data.bones: b.name = b.name.replace('Bip02', 'Bip01')
    rig.animation_data_clear(); F_move(rig, move, start); e = bpy.data.objects.new(n, None); bpy.context.collection.objects.link(e); rig.parent = e; e.location = at; e.rotation_euler.z = rad(face + 180); return e, rig, mesh
VILLAGE = ['arun', 'amma', 'anna', 'akka']; SHIRTS = [(.23, .24, .22), (.12, .16, .22), (.30, .22, .12), (.18, .07, .05), (.16, .20, .13), (.34, .32, .27)]; HUES = [.5, .62, .38, .9, .72, .28]
def villager(i, at, face=0, move=None, start=0):
    """A Tamil villager with their own clothes colour: young man, older woman in a saree, man, younger woman in a saree."""
    who = VILLAGE[i % 4]; F.TINT.clear(); F.TINT.update(outfit_top=SHIRTS[(i * 5 + 1) % 6], outfit_bottom=[(.05, .05, .055), (.09, .075, .055), (.045, .06, .09)][i % 3], hue=HUES[(i * 5 + i // 4) % 6]); e, rig, mesh = F.person(who, at, face); F.TINT.clear(); F_move(rig, move, start); return e, rig, mesh
def F_move(rig, move, start, repeat=6, pace=.8):
    if not move: return
    g = F.bring(f'{F.A}/moves/{move}.max.fbx'); src = next(o for o in g if o.type == 'ARMATURE')
    for b in src.data.bones: b.name = b.name.replace('Bip02', 'Bip01')
    a = src.animation_data.action.copy(); sl = src.animation_data.action_slot or a.slots[0]; a = F.fit(a, sl.identifier, src, rig); slot = next(q for q in a.slots if q.identifier == sl.identifier); rig.animation_data_create()
    tall = max(range(3), key=lambda i: abs((src.matrix_world @ src.data.bones['Bip01 Pelvis'].matrix_local).col[i].z))
    for l in a.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for c in bag.fcurves:
                    if c.data_path.endswith('Pelvis"].location') and ('run' in move or 'walk' in move):
                        K = c.keyframe_points; f0, v0, f1, v1 = K[0].co[0], K[0].co[1], K[-1].co[0], K[-1].co[1]
                        for q in K: q.co[1] -= (v1 - v0) * (q.co[0] - f0) / (f1 - f0) + (0 if c.array_index == tall else v0)
                        c.update()
    for o in g: bpy.data.objects.remove(o)
    k = rig.animation_data.nla_tracks.new().strips.new(move, 1, a); k.action_slot = slot; k.action_frame_start, k.action_frame_end = a.frame_range; k.scale = pace; k.repeat = repeat = max(repeat, math.ceil((N + start + 5) / ((a.frame_range[1] - a.frame_range[0]) * pace))); k.frame_start = 1 - start; k.frame_end = k.frame_start + (a.frame_range[1] - a.frame_range[0]) * pace * repeat
def loosen(rig, words):
    """Takes the recorded movement off some bones so they can be posed by hand."""
    for t in rig.animation_data.nla_tracks:
        for st in t.strips:
            for l in st.action.layers:
                for x in l.strips:
                    for bag in x.channelbags:
                        for c in list(bag.fcurves):
                            if any(w in c.data_path for w in words): bag.fcurves.remove(c)
RUNNERS = []; PUSH = []; BENDS = []
def bend(rig, **deg):
    """Leans the back, neck or legs on top of the recorded movement. Plus is forwards (towards the chest), minus is backwards."""
    BENDS.append((rig, deg))
def bends():
    up = bpy.context.view_layer.update
    for rig, deg in BENDS:
        b = rig.pose.bones; up(); side = (b['Bip01 R Thigh'].head - b['Bip01 L Thigh'].head).normalized()
        for n, a in deg.items():
            q = b['Bip01 ' + n.replace('_', ' ')]; q.matrix = Matrix.Translation(q.head) @ Matrix.Rotation(rad(-a), 4, side) @ Matrix.Translation(-q.head) @ q.matrix; up()
def hold(f):
    """Runners stay exactly where the shot wants them, whatever travel the recording has."""
    bends()
    for e, x, y0, v, off, slope in RUNNERS: y = y0 + v * f / 24; e.location = (x + .05 * math.sin(f / 9 + off), y, max(0, (y + .1) * slope))
    bpy.context.view_layer.update()
    for e, x, y0, v, off, slope in RUNNERS: p = next(o for o in e.children if o.type == 'ARMATURE'); q = p.matrix_world @ p.pose.bones['Bip01 Pelvis'].head; e.location.x -= q.x - x - .05 * math.sin(f / 9 + off); e.location.y -= q.y - (y0 + v * f / 24)
    bpy.context.view_layer.update()
    for t, girl, dad, x in PUSH:  # his palms stay on her upper back, always in front of him
        a, b = (g.matrix_world @ g.pose.bones['Bip01 Pelvis'].head for g in (girl, dad)); t.location = (a.x + x * .8, max(a.y - .13, b.y + .28), a.z + .27)
    bpy.context.view_layer.update()
GRIPS = []
def grip(rig, side, curl=(35, 60, 45), thumb=20):
    """Curls the fingers towards the palm, joint by joint."""
    if rig.animation_data: loosen(rig, [f'{side} Finger'])
    GRIPS.append((rig, side, curl, thumb))
def fingers():
    up = bpy.context.view_layer.update
    for rig, side, curl, thumb in GRIPS:
        b = rig.pose.bones; F_ = lambda n: b[f'Bip01 {side} Finger{n}']
        for q in b:
            if f'{side} Finger' in q.name: q.matrix_basis = Matrix()
        up(); a = (F_(2).head - b[f'Bip01 {side} Hand'].head).normalized(); c = (F_(1).head - F_(4).head).normalized(); palm = c.cross(a) if side == 'R' else a.cross(c); axis = a.cross(palm).normalized()
        for n in '01234':
            for j, t in enumerate(('', '1', '2')):
                q = F_(n + t); v = (thumb, thumb * .8, thumb * .6)[j] if n == '0' else curl[j]; M = Matrix.Translation(q.head) @ Matrix.Rotation(rad(v), 4, axis) @ Matrix.Translation(-q.head); q.matrix = M @ q.matrix; up()
PINCH = []; FIRST = (42, 84, 40)
def pinch(rig, side, thumb, first, rest=((62, 82, 48), (68, 86, 50), (72, 88, 52))):
    """Thumb and first finger close on two points (empties); the other three fingers fold away."""
    loosen(rig, [f'{side} Finger']); PINCH.append([rig, side, thumb, first, rest, None])
def pinches():
    up = bpy.context.view_layer.update
    for P in PINCH:
        rig, side, thumb, first, rest, done = P[:6]; b = rig.pose.bones; B = lambda n: b[f'Bip01 {side} Finger{n}']
        if done:
            for n, m in done.items(): b[n].matrix_basis = m
            up(); continue
        for q in b:
            if f'{side} Finger' in q.name: q.matrix_basis = Matrix()
        up(); I = rig.matrix_world.inverted(); a = (B(2).head - b[f'Bip01 {side} Hand'].head).normalized(); c = (B(1).head - B(4).head).normalized(); palm = c.cross(a) if side == 'R' else a.cross(c); palm.normalize(); flex = a.cross(palm).normalized()
        def chain(n):
            h = [B(n + x).head.copy() for x in ('', '1', '2')]; return h + [h[2] + (h[2] - h[1]).normalized() * (h[2] - h[1]).length * (.95 if n == '1' else .85)]
        def solve(n, goal, axes, start, low, high, want):
            pts = chain(n)
            def fk(v):
                q = [p.copy() for p in pts]; R = Quaternion(); out = []
                for j, turns in enumerate(axes):
                    for ax, i in turns: s_ = Quaternion(R @ ax, rad(v[i])); R = s_ @ R; q = q[:j + 1] + [q[j] + s_ @ (x - q[j]) for x in q[j + 1:]]; out.append((j, s_))
                return q, out
            cost = lambda v: ((fk(v)[0][3] - goal).length / k_) ** 2 * 4e5 + sum(((x - w) / 60) ** 2 for x, w in zip(v, want)); tries = []
            for f_ in (0, .35, .7, 1): tries.append([a_ + (b_ - a_) * f_ for a_, b_ in zip(low, high)])
            v = min([list(start)] + tries, key=cost); step = 16; best = cost(v)
            while step > .05:
                hit = False
                for i in range(len(v)):
                    for d in (step, -step):
                        z = v[:]; z[i] = min(high[i], max(low[i], z[i] + d)); m = cost(z)
                        if m < best: v, best, hit = z, m, True
                if not hit: step /= 2
            print('PINCH finger', n, [round(x) for x in v], 'misses by mm', round((fk(v)[0][3] - goal).length / k_ * 1000, 1))
            for j, s_ in fk(v)[1]: q = B(n + ('', '1', '2')[j]); q.matrix = Matrix.Translation(q.head) @ s_.to_matrix().to_4x4() @ Matrix.Translation(-q.head) @ q.matrix; up()
        raw = chain('1'); k_ = 1 / rig.matrix_world.to_scale().x; g1, g0 = I @ first.matrix_world.translation, I @ thumb.matrix_world.translation
        def fold(n, cv):
            for x, v in zip(('', '1', '2'), cv): q = B(n + x); q.matrix = Matrix.Translation(q.head) @ Matrix.Rotation(rad(v), 4, flex) @ Matrix.Translation(-q.head) @ q.matrix; up()
        fold('1', FIRST)
        touch = B('11').head.lerp(B('12').head, .62) + c * .0085 * k_; miss = rig.matrix_world @ g1 * 0 if False else (rig.matrix_world @ g1 - rig.matrix_world @ touch)
        if miss.length > .0008 and len(P) < 14:
            A_ = next(x for x in ARMS if x[0] == rig and x[1] == side)[2]; A_.location += A_.parent.matrix_world.to_quaternion().inverted() @ miss; P.append(0); up(); print('PINCH hand moved by mm', round(miss.length * 1000, 1)); arms(); return
        T = chain('0'); td = (T[1] - T[0]).normalized(); tf = td.cross((g0 - T[0]) - td * (g0 - T[0]).dot(td)).normalized(); tw = td.cross(tf)
        solve('0', g0, [[(tw, 1), (tf, 0)], [(tf, 2)], [(tf, 3)]], (10, 0, 15, 15), (-40, -45, -5, -10), (60, 45, 50, 60), (10, 0, 18, 18))
        for n, cv in zip('234', rest):
            for x, v in zip(('', '1', '2'), cv): q = B(n + x); q.matrix = Matrix.Translation(q.head) @ Matrix.Rotation(rad(v), 4, flex) @ Matrix.Translation(-q.head) @ q.matrix; up()
        KI = thumb.parent.matrix_world.inverted() @ rig.matrix_world; print('PINCH joints in key space, mm', {n: [round(x * 1000) for x in KI @ q] for n, q in [('wrist', b[f'Bip01 {side} Hand'].head)] + [('f' + n + x, B(n + x).head) for n in '01' for x in ('', '1', '2')]}, 'flex', [round(x, 2) for x in KI.to_quaternion() @ flex], 'palm', [round(x, 2) for x in KI.to_quaternion() @ palm], 'raw knuckle/len', [round(x * 1000) for x in KI @ raw[0]], [round((raw[i + 1] - raw[i]).length / k_ * 1000) for i in range(3)], 'thumb', [round((T[i + 1] - T[i]).length / k_ * 1000) for i in range(3)])
        P[5] = {q.name: q.matrix_basis.copy() for q in b if f'{side} Finger' in q.name}
ARMS = []
def reach(rig, side, at, elbow=(0, 0, -1), point=None, across=None):
    """The hand goes to a place and the arm follows. elbow: the way the elbow hangs. point: where the fingers point. across: from little finger to first finger."""
    if rig.animation_data: loosen(rig, [f'{side} UpperArm', f'{side} Forearm'] + ([f'{side} Hand"'] if point else []))
    t = bpy.data.objects.new('goal', None); bpy.context.collection.objects.link(t); t.location = at; ARMS.append((rig, side, t, Vector(elbow), point and Vector(point), across and Vector(across))); return t
def arms():
    """Bends every posed arm for this frame: two bones, solved exactly. Blender's own solver misreads these skeletons."""
    up = bpy.context.view_layer.update
    for rig, side, t, elbow, point, across in ARMS:
        b = rig.pose.bones; U, L, H = (b[f'Bip01 {side} {n}'] for n in ('UpperArm', 'Forearm', 'Hand')); W = rig.matrix_world; I = W.inverted(); R3 = I.to_3x3()
        for q in (U, L) + ((H,) if point else ()): q.matrix_basis = Matrix()
        up(); T = I @ t.matrix_world.translation; S, E, G = U.head.copy(), L.head.copy(), H.head.copy(); l1, l2 = (E - S).length, (G - E).length; d = T - S; D = min(d.length, (l1 + l2) * .999); d.normalize(); x = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0, l1 * l1 - x * x)); k = R3 @ elbow; k -= d * k.dot(d); k.normalize(); E2 = S + d * x + k * h; T = S + d * D
        def turn(bone, pivot, q): bone.matrix = Matrix.Translation(pivot) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pivot) @ bone.matrix; up()
        turn(U, S, (E - S).rotation_difference(E2 - S)); turn(L, L.head.copy(), (H.head - L.head).rotation_difference(T - L.head))
        if point:
            Q = t.matrix_world.to_quaternion(); point, across = Q @ point, Q @ across; roll = Q.angle * (1 if Q.axis.dot(point) > 0 else -1)
            if abs(roll) > .01: turn(L, L.head.copy(), Quaternion((H.head - L.head).normalized(), roll * .55))
            f = lambda n: b[f'Bip01 {side} Finger{n}'].head
            def frame(a, c): a = a.normalized(); c = (c - a * c.dot(a)).normalized(); return Matrix((a, c, a.cross(c))).transposed()
            turn(H, H.head.copy(), (frame(R3 @ point, R3 @ across) @ frame(f(2) - H.head, f(1) - f(4)).inverted()).to_quaternion())
    fingers(); pinches(); lids()
LIDS = []
def asleep(rig):
    """Closes the eyes: these faces move their lids by sliding the lid bones, not by turning them."""
    for o in rig.children:
        if o.type == 'MESH' and o.data.shape_keys: o.data.shape_keys.key_blocks['asleep'].value = 1; return
    if rig.animation_data: loosen(rig, ['EyeBlink'])
    LIDS.append(rig)
def lids():
    for rig in LIDS:
        b = rig.pose.bones
        for q in b:
            if 'EyeBlink' in q.name: q.matrix_basis = Matrix()
        bpy.context.view_layer.update(); down = (b['Bip01 Neck'].head - b['Bip01 Head'].head); eyes = (b['Bip01 LEye'].head - b['Bip01 REye'].head).normalized(); down = (down - eyes * down.dot(eyes)).normalized(); k = 1 / rig.matrix_world.to_scale().x
        for q in b:
            if 'EyeBlink' in q.name: q.matrix = Matrix.Translation(down * k * .001 * (EYE[0] if 'Top' in q.name else EYE[1])) @ q.matrix
        bpy.context.view_layer.update()
EYE = tuple(float(x) for x in os.environ.get('EYE', '12,-2').split(','))
def cloth(name, x0, x1, y0, y1, height, mat, z=.02, rough=.035, n=60):
    """A blanket. height(u, v) gives the body underneath."""
    V = []; Q = []
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n, j / n; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v; h = height(u, v); V.append((x, y, z + h + rough * (noise.noise((x * 5, y * 3, z)) * .8 + noise.noise((x * 14, y * 6, 3)) * .35) * min(1, h * 9 + .25)))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; Q.append((a, a + 1, a + n + 2, a + n + 1))
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], Q); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.materials.append(mat)
    for p in m.polygons: p.use_smooth = True
    return o
def frozen(mesh, f=1):
    """The person as a plain shape in one pose, light enough to copy hundreds of times."""
    s.frame_set(f); d = bpy.context.evaluated_depsgraph_get(); e = mesh.evaluated_get(d); m = bpy.data.meshes.new_from_object(e); m.transform(mesh.matrix_world); m.materials.clear(); m.materials.append(plain('dead', (.03, .035, .04))); return m
def metal_door(w=1.0, h=2.05, grille=False, at=(0, 0, 0)):
    """The terrace and tank room door. Returns the hinge; the door closes the opening on the line y."""
    m = F.surface('rusty_metal_02', 1.1, (.55, .62, .6), .5); x, y, z = at; e = bpy.data.objects.new('door-hinge', None); bpy.context.collection.objects.link(e); e.location = (x - w / 2, y, z); bpy.context.view_layer.update(); top = z + h
    if grille:
        F.box('door-low', (w, .04, 1.25), (x, y, z + .625), m, .006, e); F.box('door-top', (w, .04, .14), (x, y, top - .07), m, .006, e)
        for sx in (-1, 1): F.box(f'door-side{sx}', (.12, .04, h - 1.25), (x + sx * (w / 2 - .06), y, z + 1.25 + (h - 1.25) / 2), m, .006, e)
        for i in range(1, 6): F.box(f'door-bar{i}', (.016, .016, h - 1.35), (x - w / 2 + .12 + (w - .24) * i / 6, y, z + 1.25 + (h - 1.35) / 2), m, .003, e)
    else:
        F.box('door-leaf', (w, .04, h), (x, y, z + h / 2 + .012), m, .006, e)
        for zz in (.25, 1.0, 1.75): F.box(f'door-rib{zz}', (w - .04, .03, .06), (x, y - .03, z + zz), m, .005, e)
    F.box('door-handle', (.03, .06, .2), (x + w / 2 - .12, y - .06, z + 1.05), F.surface('rusty_metal_02', .5, (.9, .9, .9), .8), .006, e); return e
def wall_with_hole(w, h, W, H, mat, y=0, t=.22, x=0, z=0):
    F.box('wall-l', ((W - w) / 2, t, H), (x - w / 2 - (W - w) / 4, y + t / 2, z + H / 2), mat, .01); F.box('wall-r', ((W - w) / 2, t, H), (x + w / 2 + (W - w) / 4, y + t / 2, z + H / 2), mat, .01); F.box('wall-t', (w, t, H - h), (x, y + t / 2, z + h + (H - h) / 2), mat, .01)
def sky(col, power, fog, tint=(.7, .8, 1)):
    F.night(fog=fog); t = s.world.node_tree; b = next(n for n in t.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = power; t.nodes.remove(next(n for n in t.nodes if n.type == 'PRINCIPLED_VOLUME')); s.eevee.volumetric_end = 90
    m = bpy.data.materials.new('mist'); m.use_nodes = True; q = m.node_tree; q.nodes.clear(); o = q.nodes.new('ShaderNodeOutputMaterial'); v = q.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = fog; v.inputs['Color'].default_value = (*tint, 1); v.inputs['Anisotropy'].default_value = .3; q.links.new(v.outputs[0], o.inputs['Volume']); F.box('mist', (70, 110, 9), (0, 35, 4.4), m, 0)
def step(o, base, frames, size, path='location', index=1, decay=4):
    for f in range(1, N + 1):
        a = sum(size * math.exp(-(f - k) / decay) * math.cos((f - k) * 2) for k in frames if f >= k); getattr(o, path)[index] = base + a; o.keyframe_insert(path, index=index, frame=f)
plaster = lambda: F.surface('worn_plaster_wall', 2.2, (.62, .58, .5)); COLD = (.5, .68, 1); WARM = (1, .72, .42)  # torch close to a tungsten bulb, so skin stays brown and not orange
def rim(at, to, power, size=.6): o = F.light('AREA', at, to, COLD, power, size, name='rim'); o.data.volume_factor = 0; return o  # cool edge light that lifts a person off the dark

def s01():
    """The question: an old wooden door in the dark, somebody's feet behind it."""
    F.night(fog=.006, sky=.004); wall_with_hole(1.0, 2.1, 8, 3.2, F.surface('painted_plaster_wall', 1.8, (.42, .5, .5))); F.box('floor', (8, 9, .1), (0, -1, -.05), F.surface('concrete_floor', 2, (.4, .36, .32)), 0); w = F.surface('weathered_brown_planks', 1.3, (.6, .5, .42))
    for i in range(5): F.box(f'plank{i}', (.193, .04, 2.05), (-.4 + i * .2, .06, 1.05), w, .006)
    for z in (.4, 1.65): F.box(f'cross{z}', (.98, .03, .11), (0, .03, z), w, .006)
    for x in (-.53, .53): F.box(f'frame{x}', (.07, .28, 2.14), (x, .1, 1.07), w, .006)
    F.box('bolt', (.26, .025, .03), (.36, .0, 1.12), F.surface('rusty_metal_02', .5, (.9, .9, .9), .8), .005)
    F.light('SPOT', (.2, 3.6, .55), (0, 0, .0), COLD, 900, .05, 60, 'outside').data.volume_factor = .04
    for sx in (-1, 1): b = F.box(f'foot{sx}', (.1, .26, .3), (sx * .11 - 2.2, .55, .15), plain('foot', (.02, .02, .02))); key(b, 'location', [(70, sx * .11 - 1.3), (98 + sx * 5, sx * .11 + .02)], 0)
    F.light('AREA', (-2.4, -2.2, 2.6), (0, 0, 1.1), COLD, 75, .8); shot((.12, -4.1, .8), (0, 0, .86), 40, 4.0, 2.8, (-.06, .75, 0))
def houses(xs, side):
    for i, y in enumerate(xs):
        h = R.uniform(3, 4.6) + (2.6 if R.random() < .3 else 0); w = R.uniform(4.2, 5.6); t = R.choice([(.62, .55, .42), (.42, .52, .5), (.6, .44, .4), (.55, .56, .52)]); m = F.surface('worn_plaster_wall', 2.4, t); x = side * (3.6 + R.uniform(0, .5) + 2); F.box(f'house{side}{i}', (4, w, h), (x, y, h / 2), m, .02); f = x - side * 2; k = plain('hole', (.01, .012, .015))
        F.box(f'door{side}{i}', (.06, .95, 2.05), (f - side * .01, y - .7, 1.02), F.surface('weathered_brown_planks', 1.3, (.6, .5, .42)) if i % 3 else k, .004); F.box(f'win{side}{i}', (.06, 1, 1), (f - side * .01, y + 1, 1.6), k, .004); F.box(f'shade{side}{i}', (.9, w * .9, .07), (f - side * .4, y, 2.6), F.surface('rusty_metal_02', 1.4, (.7, .7, .7), .3), .005); F.box(f'step{side}{i}', (.6, 1.6, .18), (f - side * .3, y - .7, .09), F.surface('concrete_floor', 2, (.6, .58, .55)))
def settle(rig, height, mat, x0, x1, y0, y1, name, n=70, gap=.002, soft=3):
    """A soft thing (pillow, folded cloth) pressed down by whoever lies on it. height(u, v) is its shape when nobody does."""
    from mathutils.bvhtree import BVHTree
    s.frame_set(3); s.frame_set(1); hold(1); arms(); d = bpy.context.evaluated_depsgraph_get(); T = []
    for m in rig.children:
        if m.type == 'MESH': e = m.evaluated_get(d); me = e.to_mesh(); W = e.matrix_world; T.append(BVHTree.FromPolygons([W @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])); e.to_mesh_clear()
    H = [[0] * (n + 1) for _ in range(n + 1)]; base = height(None, None)
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = i / n, j / n; h = base + height(u, v); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
            for t in T:
                q = t.ray_cast(Vector((x, y, base - .3)), Vector((0, 0, 1)), 2)[0]
                if q: h = min(h, max(base + .004, q.z - gap))
            H[i][j] = h
    for _ in range(soft): H = [[min(H[i][j], sum(H[a][b] for a in (max(i - 1, 0), i, min(i + 1, n)) for b in (max(j - 1, 0), j, min(j + 1, n))) / 9) for j in range(n + 1)] for i in range(n + 1)]
    V = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, H[i][j]) for i in range(n + 1) for j in range(n + 1)]; Q = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], Q); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.materials.append(mat); [setattr(p, 'use_smooth', True) for p in m.polygons]; return o
def low(rig, names):
    """Height of the lowest body point carried by each bone, to set her down exactly."""
    s.frame_set(3); s.frame_set(1); hold(1); arms(); d = bpy.context.evaluated_depsgraph_get(); out = {}
    for m in rig.children:
        if m.type != 'MESH': continue
        G = {g.index: g.name for g in m.vertex_groups}; e = m.evaluated_get(d); me = e.to_mesh(); W = e.matrix_world
        for v, o in zip(me.vertices, m.data.vertices):
            if not o.groups: continue
            g = G[max(o.groups, key=lambda x: x.weight).group][6:]
            if g in names: out[g] = min(out.get(g, 9), (W @ v.co).z)
        e.to_mesh_clear()
    return out
def prop(name, at, turn=0, size=None, lie=0, tint=1.0, file=None):
    """A downloaded Sketchfab object: one mesh, standing on its lowest point at `at`. size is its longest side in metres."""
    was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{F.A}/sketchfab/{name}.glb'); new = [o for o in bpy.data.objects if o not in was]; M = [o for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere')]; bpy.context.view_layer.update()
    for o in M: w = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(w); o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o not in M: bpy.data.objects.remove(o)
    if 'tuk' in name:   # the download leans back: level its front and back wheels
        Q = [v.co for o in M for v in o.data.vertices]; ys = [q.y for q in Q]; a, b = min(ys), max(ys); fr = min((q for q in Q if q.y < a + .3 * (b - a)), key=lambda q: q.z); bk = min((q for q in Q if q.y > b - .4 * (b - a)), key=lambda q: q.z); an = math.atan2(bk.z - fr.z, bk.y - fr.y); print('LEVEL', name, round(math.degrees(an), 1)); [o.data.transform(Matrix.Rotation(-an, 4, 'X')) for o in M]
    P = [v.co for o in M for v in o.data.vertices]; lo = Vector([min(q[i] for q in P) for i in range(3)]); hi = Vector([max(q[i] for q in P) for i in range(3)]); k = size / max(hi - lo) if size else 1; e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); T = Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
    for o in M: o.data.transform(T); o.parent = e
    for m in {m for o in M for m in o.data.materials if m}:
        b = next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None)
        if b and tint != 1 and b.inputs['Base Color'].links: h = m.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .8; h.inputs['Value'].default_value = tint; c = b.inputs['Base Color']; m.node_tree.links.new(c.links[0].from_socket, h.inputs['Color']); m.node_tree.links.new(h.outputs[0], c)
    e.rotation_euler = Euler((rad(lie), 0, rad(turn)), 'XYZ'); e.location = at; return e
def s02():
    """The empty town at dawn."""
    sky((.36, .45, .6), .55, .035, (.9, .92, 1)); F.box('road', (60, 160, .1), (0, 40, -.05), F.surface('dirt_floor', 3, (.62, .52, .42)), 0); houses([2 + i * 5.9 for i in range(9)], -1); houses([0 + i * 6.1 for i in range(9)], 1); F.light('SUN', (0, 60, 9), (0, 0, 0), (1, .74, .5), 1.6, .03); m = plain('pole', (.05, .05, .05))
    for i in range(6):
        y = 3 + i * 9; F.box(f'pole{i}', (.13, .13, 6.4), (2.75, y, 3.2), m); F.box(f'arm{i}', (1.3, .08, .08), (2.75, y, 6), m)
        for x in (-.55, 0, .55):
            c = bpy.data.curves.new('wire', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .012; p = c.splines.new('POLY'); p.points.add(12)
            for k in range(13): u = k / 12; p.points[k].co = (2.75 + x, y + 9 * u, 6.05 - 1.6 * u * (1 - u), 1)
            o = bpy.data.objects.new('wire', c); bpy.context.collection.objects.link(o); c.materials.append(m)
    for x, y, rz in ((-1.3, 5.2, 25), (-1.05, 5.75, 80)): b = F.box(f'slipper{x}', (.095, .25, .03), (x, y, .02), plain('slipper', (.05, .10, .2)), .012); b.rotation_euler.z = rad(rz)
    p = F.box('paper', (.21, .3, .002), (0, 0, 0), plain('paper', (.7, .68, .6)), 0); 
    for f in range(1, N + 1, 6): t = f / N; p.location = (1.8 - 2.6 * t, 6.5 - 1.2 * t, .06 + .16 * abs(math.sin(t * 9))); p.rotation_euler = (t * 7, t * 5, t * 4); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
    prop('store_one', (4.75, 9.2, 0), 180); prop('old_village_house_-_indian_game_asset', (-6.8, 16, -1.2), 90); prop('old_indian_village_house', (5.9, 20, 0), 90); prop('autorikshaw_-_indian_tuk_tuk', (-2.0, 8.6, 0), 24, 2.7); prop('hindustan_ambassador', (1.2, 14.5, 0), -68, 4.4); prop('vintage_bicycle', (.95, 4.9, 0), 28, 1.75, 86)
    for x, y, h, a in ((-7.5, 22, 10, 0), (7.4, 27, 11, 130), (-6.5, 33, 11, 70)): prop('coconut_palm', (x, y, 0), a, h)
    shot((-.5, -1.5, .95), (.05, 20, 1.9), 30, 7, 5.6, (0, .9, 0))
def s03():
    """Graves pushed open from below. Only the ground moves, nobody is shown."""
    sky((.34, .42, .56), .4, .04, (.9, .93, 1)); g = F.surface('dirt_floor', 1.6, (.5, .38, .3)); c = F.surface('concrete_floor', 1.5, (.62, .6, .56)); m = cloth('field', -14, 14, -4, 24, lambda u, v: .05 + .1 * noise.noise((u * 9, v * 9, 1)), g, -.08, .02, 120); F.light('SUN', (-6, 30, 7), (0, 0, 0), (1, .72, .5), 1.5, .04)
    rows = [(-1.15, 1.3, 1), (1.05, 2.7, 2), (-2.6, 5.2, 0), (.1, 5.8, 3), (2.9, 6.3, 0), (-1.6, 9.6, 0), (1.7, 10, 0), (4.6, 10.4, 0), (-4.7, 9.0, 0)]
    for i, (x, y, live) in enumerate(rows):
        cloth(f'mound{i}', x - .75, x + .75, y - 1.25, y + 1.25, lambda u, v: .3 * max(0, 1 - (2 * u - 1) ** 2) ** .7 * max(0, 1 - (2 * v - 1) ** 4) ** .6, g, -.04, .07, 50); F.box(f'stone{i}', (.62, .1, .85), (x, y + 1.32, .4), c, .03).rotation_euler = (rad(R.uniform(-5, 5)), rad(R.uniform(-6, 6)), 0)
        e = bpy.data.objects.new(f'lid{i}', None); bpy.context.collection.objects.link(e); e.location = (x - .5, y, .22); bpy.context.view_layer.update(); F.box(f'slab{i}', (1.0, 1.95, .09), (x, y, .27), c, .015, e)
        if live:
            t = {1: 22, 2: 52, 3: 74}[live]; key(e, 'rotation_euler', [(t, 0), (t + 4, rad(-7)), (t + 9, rad(-4)), (t + 20, rad(-5)), (t + 25, rad(-19)), (t + 31, rad(-15)), (t + 40, rad(-17)), (t + 46, rad(-34))], 1)
            for k in range(46):
                r = R.uniform(.012, .05); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(g); o.scale = (1, R.uniform(.6, 1), R.uniform(.5, .9)); a = Vector((x + R.uniform(-.45, .5), y + R.uniform(-.9, .9), .32 + r)); b = a + Vector((-R.uniform(.45, .9), R.uniform(-.1, .1), 0)); b.z = r * .7 + .03; q = t + R.choice([1, 2, 3, 21, 22, 24, 42, 43]); key(o, 'location', [(q, a), (q + 5, (a + b) / 2 + Vector((0, 0, .1))), (q + 11, b)])
    shot((-.35, -1.9, .62), (.05, 4, .42), 32, 3.6, 3.5, (.05, .3, .02))
def school():
    """The school block behind the gate, inside is -Y."""
    w = plaster(); d = plain('hole', (.008, .01, .014)); c = F.surface('concrete_floor', 2, (.5, .5, .48)); F.box('school', (26, 6, 7), (0, -19, 3.5), w, .02); F.box('terrace-edge', (26.4, .2, .8), (0, -15.9, 7.4), w, .02); F.box('floor2', (26, 2.2, .2), (0, -15, 3.5), c); F.box('floor3', (26, 2.2, .2), (0, -15, 6.95), c); F.box('rail', (26, .1, .9), (0, -14, 4.1), w)
    for i in range(9): x = -12.6 + i * 3.15; F.box(f'post{i}', (.3, .3, 7), (x, -14, 3.5), w)
    for i in range(8):
        for z in (1.6, 5.1): x = -11 + i * 3.15; F.box(f'sw{i}{z}', (1.3, .05, 1.2), (x, -15.99, z), plain('lamp-window', (1, .5, .18), glow=1.3) if (i, z) in ((2, 5.1), (5, 1.6)) else d, .003)
    F.box('tank', (2.2, 2.2, 1.9), (7, -18, 8.9), c, .05); F.box('stairhead', (3, 3, 2.4), (-6, -18, 8.2), w)
def s04():
    """The school at dusk, high walls, the iron gate shut."""
    F.gate(gap=.06); school(); sky((.20, .20, .36), .5, .012, (.95, .85, .9)); F.light('SUN', (-20, -40, 6), (0, 0, 0), (1, .45, .25), 1.4, .05); F.light('AREA', (3, 9, 6), (0, 0, 1.6), COLD, 260, 4); F.light('POINT', (-4.7, -15.2, 5.4), (0, 0, 0), WARM, 40, .2)
    for i in range(16):
        for sx in (-1, 1): x = sx * (2.3 + i * .75); F.box(f'glass{sx}{i}', (.05, .02, R.uniform(.08, .17)), (x, 0, 2.55), plain('glass', (.12, .2, .16), .15), .002).rotation_euler.y = rad(R.uniform(-25, 25))
    for x, y, h, a in ((-8.6, -5, 11, 20), (9.4, -7, 10, 150), (13, -4, 12, 80)): prop('coconut_palm', (x, y, 0), a, h)
    prop('autorikshaw_-_indian_tuk_tuk', (-3.6, 2.2, 0), 205, 2.7)
    shot((2.3, 10.5, 1.1), (.1, -4, 3.1), 30, 11, 8, (-.3, -1.3, .1))
def s05():
    """The nightly count: a torch crosses the sleepers and stops on Meena."""
    F.night(fog=.008, sky=.01); F.box('floor', (14, 9, .1), (0, -1, -.05), F.surface('concrete_floor', 1.8, (.55, .52, .48)), 0); F.box('back', (14, .2, 3.4), (0, -2.1, 1.7), F.surface('painted_plaster_wall', 1.8, (.6, .68, .62)), 0); mats = [plain(f'mat{i}', c) for i, c in enumerate([(.22, .05, .04), (.05, .10, .16), (.18, .13, .05), (.07, .13, .08), (.16, .16, .15)])]
    def cover(i, x, to, head): return cloth(f'blanket{i}', x - .42, x + .42, .22, to, lambda u, v: (.23 if v > .1 else .23 * v / .1) * max(0, 1 - abs(2 * u - 1) ** 2.4) ** .55 * (1 - .28 * math.sin(v * 3.1) ** 6) * (1 if head or v < .93 else max(0, (1 - v) / .07) * .35 + .65), mats[i % 5], .015, .045)
    for i, x in enumerate((-4.0, -3.05, -2.1, -1.15, .92, 1.9, 2.85)): F.box(f'mat{i}', (.8, 2, .02), (x, -.75, .01), mats[(i + 2) % 5]); cover(i, x, -1.62, True)
    F.box('matM', (.8, 1.8, .02), (0, -.7, .01), mats[2]); e, rig, _ = F.person('meena', (0, .08, .11), 0, 'f_idle_breathe_02'); e.rotation_euler.x = rad(-90); asleep(rig); bend(rig, Spine1=5, Spine2=6, Neck=8, Head=3); L = low(rig, ('Pelvis', 'Spine', 'Head')); e.location.z += .022 - min(L['Pelvis'], L['Spine']); L = low(rig, ('Pelvis', 'Spine', 'Spine2', 'Neck', 'Head')); print('BED', {k: round(v, 3) for k, v in L.items()}); hd = rig.matrix_world @ rig.pose.bones['Bip01 Head'].head; print('head at', [round(v, 2) for v in hd])
    puff = lambda u, v: .02 if u is None else .115 * (max(0, 1 - abs(2 * u - 1) ** 3.2) * max(0, 1 - abs(2 * v - 1) ** 3.2)) ** .45; settle(rig, puff, mats[4], hd.x - .27, hd.x + .27, hd.y - .27, hd.y + .09, 'pillow'); cover(9, 0, -1.0, False)
    prop('vintage_hurricane_lantern', (.47, -1.5, 0), 30, .33)
    t = F.light('SPOT', (0, 0, 0), (0, 0, 1), WARM, 170, .03, 26, 'torch'); t.data.volume_factor = .25; F.light('AREA', (3, 1, 3), (0, -1, 0), COLD, 30, 1.5).data.specular_factor = 0; rim((1.1, -1.75, .9), (0, -1.2, .2), 2.5)
    c = F.camera((-2.9, 1.5, 1.35), (-3.1, -1.1, .1), 38, 2.9, 2.8); mix = lambda a, b, u: Vector(a).lerp(Vector(b), u); T = []; C = []
    for f in list(range(1, N, 4)) + [N]:
        u = min(1, max(0, (f - 6) / 78)); u = u * u * (3 - 2 * u); w = min(1, max(0, (f - 84) / 60)); to = mix((-3.6, -1.0, .1), (0, -1.4, .2), u); eye = mix(mix((-3.0, 1.35, 1.35), (-.1, -.62, 1.08), u), (-.05, -.95, .95), w); shake = Vector((.03 * math.sin(f / 5), .03 * math.cos(f / 7), 0)) * (1 - w)
        T.append((f, mix((-3.3, 1.5, 1.5), (-.75, -.25, 1.42), u), to + shake)); C.append((f, eye, to)); c.data.dof.focus_distance = (eye - to).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
    aim(t, T); aim(c, C)
def s08():
    """Hundreds of them stand at the wall, all still."""
    F.gate(gap=.06); F.night(fog=.02); shapes = []
    for i in range(4):
        for m, f in (('m_idle_drunk_01', 20), ('f_idle_breathe_02', 50)): e, rig, mesh = extra(i, (0, 0, 0), 180, m, 10 * i, True); bpy.context.view_layer.update(); shapes.append(frozen(mesh, f)); [bpy.data.objects.remove(o) for o in (mesh, rig, e)]
    n = 0
    while n < 340:
        x, y = R.uniform(-13, 13), .7 + 22 * R.random() ** 1.3; o = bpy.data.objects.new(f'dead{n}', R.choice(shapes)); bpy.context.collection.objects.link(o); o.location = (x, y, 0); z = R.uniform(-.25, .25); o.scale = (1, 1, R.uniform(.92, 1.06)); a = R.uniform(.6, 1.8); p = R.uniform(0, 6)
        for f in range(1, N + 25, 24): o.rotation_euler = (rad(a * math.sin(p + f / 17)), rad(a * math.cos(p + f / 23)), z); o.keyframe_insert('rotation_euler', frame=f)
        n += 1
    for x in (-7, .5, 8): F.light('SPOT', (x, 26, 7.5), (x * .7, 4, 0), COLD, 9000, .3, 75, 'street')
    F.light('AREA', (-4, -6, 7), (0, 1, 1), COLD, 60, 3); shot((-.6, -7.5, 4.3), (.2, 7, .9), 32, 9.5, 5.6, (.25, .9, .25))
def s09():
    """His hand lifts the bolt."""
    F.gate(gap=.2); F.night(fog=.014); b = bpy.data.objects['bolt']; e, rig, body = F.person('selvam', (.34, -.62, 0), 0, 'm_idle_breathe_02', 40); grip(rig, 'R', (28, 62, 42), 34); g = reach(rig, 'R', (.2, -.17, 1.2), (.7, -.4, -1), (-.15, .85, .45), (-1, -.1, .1))
    key(g, 'location', [(1, Vector((.27, -.36, 1.12))), (20, Vector((.165, -.15, 1.262))), (34, Vector((.16, -.145, 1.262))), (60, Vector((.19, -.15, 1.382)))]); key(b, 'location', [(36, Vector((0, -.05, 1.24))), (60, Vector((.03, -.055, 1.36)))])
    F.light('SPOT', (-.5, 7.5, 4.4), (-.1, .9, 1.1), COLD, 2600, .15, 62); F.light('SPOT', (-.7, -1.1, .8), (.1, -.1, 1.25), WARM, 55, .05, 50).data.volume_factor = 0; rim((.9, .5, 1.9), (.15, -.15, 1.25), 6, .4); shot((-.42, -.72, 1.42), (.08, -.06, 1.23), 50, .82, 3.5, (.03, .05, .1))
def s10():
    """The stairs: he pushes Meena up in front of him, everyone runs."""
    F.night(fog=.014, sky=.006); w = F.surface('painted_plaster_wall', 1.8, (.6, .68, .62)); c = F.surface('concrete_floor', 1.6, (.55, .52, .48)); run, rise = .28, .17
    for i in range(24): F.box(f'step{i}', (2.1, run, .5), (0, i * run, i * rise - .25), c, .012)
    for sx in (-1, 1): F.box(f'side{sx}', (.2, 11, 9), (sx * 1.15, 2.5, 2.5), w, 0)
    F.box('low-floor', (9, 7, .1), (0, -3.6, -.22), c, 0); F.box('top', (2.1, 3, .1), (0, 24 * run + 1.3, 24 * rise - .22), c); slope = rise / run
    def climb(e, x, y0, v, off=0): RUNNERS.append((e, x, y0, v, off, slope))
    e, m, _ = F.person('meena', (0, 0, 0), 0); F_move(m, 'f_run_neutral', 4, 12); climb(e, .14, -1.2, .7); e2, d, dad = F.person('father', (0, 0, 0), 0); F_move(d, 'm_walk_fast_01', 0, 12); climb(e2, -.2, -1.66, .7, 1)
    for side, x in (('R', -.04),): t = reach(d, side, (0, 0, 0), (x * 6, 0, -1)); PUSH.append((t, m, d, x))
    for q in dad.data.materials:
        if 'opacity' in q.name.lower() or 'hair' in q.name.lower():
            for b in q.node_tree.nodes:
                if b.type == 'BSDF_PRINCIPLED': [q.node_tree.links.remove(l) for l in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .15
    for i, (x, y) in enumerate(((-.6, -.5), (.55, -.35), (-.1, -1.0), (.7, -1.5), (-.72, -1.7), (.15, -2.1), (-.4, -2.7), (.6, -2.9))): e3, _, _ = extra(i, (0, 0, 0), R.uniform(-12, 12), 'm_run_neutral' if i % 2 == 0 else 'f_run_neutral', i * 5); climb(e3, x, y - 2.4, .7, i)
    a = F.light('SPOT', (0, -5, 2.4), (0, 2, 1.4), COLD, 2600, .15, 70, 'below'); F.light('AREA', (0, 5.6, 6.2), (0, 2, 1.5), COLD, 60, 1); t = F.light('SPOT', (.5, 6.0, 5.4), (0, 2.0, 2.2), WARM, 170, .04, 44, 'torch'); t.data.volume_factor = 0; key(t.data, 'energy', [(f, 420 * R.uniform(.55, 1.15)) for f in range(1, N, 5)])
    c = F.camera((.3, 6.3, 5.3), (-.02, 1.8, 2.1), 34, 3.6, 3.2)
    for f in range(1, N + 1, 3): c.location = (.3 + .025 * math.sin(f / 5), 4.9 + .9 * f / N, 4.35 + .55 * f / N + .03 * math.sin(f / 3.1)); y_ = -1.4 + .7 * f / 24; q = (Vector((-.02, y_, .95 + max(0, y_ + .3) * .607)) - c.location).to_track_quat('-Z', 'Y').to_euler(); q.y += rad(1.6 * math.sin(f / 7)); c.rotation_euler = q; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
def terrace():
    F.box('terrace-floor', (30, 30, .2), (0, -8, -.1), F.surface('concrete_floor', 2.2, (.42, .42, .42)), 0)
def s11():
    """The terrace door is shut on living people. Their hands beat on it."""
    F.night(fog=.014); terrace(); wall_with_hole(1.0, 2.05, 5, 2.9, plaster()); h = metal_door(grille=True); base = [30 + k * 9 + R.randint(-2, 2) for k in range(10)]; key(h, 'rotation_euler', [(1, rad(-15)), (13, 0)], 2, 'QUAD' if False else 'BEZIER'); step(h, 0, [14] + base, .018, decay=3)
    for i, (x, y) in enumerate(((-.22, .5), (.2, .56), (0, .95), (-.42, 1.05), (.42, 1.1))):
        _, q, _ = extra(i, (x, y, 0), 180 + R.uniform(-8, 8), 'm_idle_nervous_01', 20 + i * 13)
        for sd, dx, cx in (('R', -.12, 1), ('L', .12, -1)):
            if i > 2: continue
            hx, hz = x + dx + R.uniform(-.02, .02), 1.42 + .1 * i + R.uniform(-.05, .1); g = reach(q, sd, (hx, .2, hz), (0, .3, -1), (0, -.12, 1), (cx, 0, 0)); grip(q, sd, (8, 14, 10), 6)
            for k in base[(i + (sd == 'L')) % 2::2]: [(setattr(g, 'location', v), g.keyframe_insert('location', frame=f)) for f, v in ((k - 5, (hx, .22, hz + .03)), (k, (hx, .075, hz)), (k + 2, (hx, .08, hz)))]
    e, rig, _ = F.person('father', (.68, -.6, 0), 24, 'm_try_door_inwards', 30); F.box('inner', (5, .1, 3), (0, 4.2, 1.5), plaster(), 0); F.light('SPOT', (.2, 3.7, 2.5), (0, 0, 1.4), WARM, 700, .08, 80, 'stairs').data.volume_factor = .3; F.light('AREA', (0, .35, 2.5), (0, .5, 1.5), WARM, 9, .5); F.light('AREA', (-3, -3.5, 3.5), (0, 0, 1.2), COLD, 190, 1.5); F.light('SPOT', (-.7, -1.6, 1.2), (-.1, .4, 1.5), WARM, 45, .05, 40).data.volume_factor = 0; rim((2.2, -.5, 2.4), (.68, -.6, 1.5), 25); shot((-.95, -2.5, 1.5), (.08, 0, 1.38), 38, 2.6, 3.2, (.12, .25, 0))
def s12():
    """The terrace. Her head on his lap, seen from behind."""
    F.night(fog=.012, sky=.03); terrace(); w = plaster(); F.box('ledge', (7, .55, .44), (0, .1, .22), w, .02); F.box('parapet', (30, .2, .8), (0, 1.5, .4), w, .02)
    for i in range(14): x = -20 + i * 3 + R.uniform(-.8, .8); H = R.uniform(1, 4); F.box(f'town{i}', (R.uniform(2, 3.4), 3, H + 6), (x, 26 + R.uniform(0, 6), H / 2 - 3), plain('far', (.02, .025, .035)), 0)
    e, rig, _ = F.person('father', (-.25, .12, 0), 0, 'm_sit_chair_breathe_01'); e2, r2, _ = F.person('meena', (1.47, .13, .5), 0, 'f_idle_breathe_02'); e2.rotation_euler = Euler((rad(-90), 0, rad(90)), 'XYZ'); asleep(r2); bend(r2, Spine1=32, Spine2=22, Neck=-8, Head=-20, L_Thigh=-12, L_Calf=31, R_Thigh=5, R_Calf=1, L_Foot=22, R_Foot=28); L = low(r2, ('Pelvis', 'L Thigh', 'R Thigh')); e2.location.z += .42 - L['Pelvis']; L = low(r2, ('Pelvis', 'Spine', 'Spine2', 'Head', 'L Calf', 'R Calf', 'L Foot', 'R Foot', 'L Hand', 'R Hand')); print('LAP', {k: round(v, 3) for k, v in L.items()}); hd = r2.matrix_world @ r2.pose.bones['Bip01 Head'].head; print('head at', [round(v, 2) for v in hd], 'thighs', [[round(v, 2) for v in rig.matrix_world @ rig.pose.bones['Bip01 ' + n].head] for n in ('L Thigh', 'R Thigh', 'L Calf', 'R Calf')]); sh = min((r2.matrix_world @ r2.pose.bones[f'Bip01 {q} UpperArm'].head for q in 'LR'), key=lambda v: v.y); print('shoulder', [round(v, 2) for v in sh]); near = min('LR', key=lambda q: (r2.matrix_world @ r2.pose.bones[f'Bip01 {q} UpperArm'].head).y); print('head at shoulder', near, [round(v, 2) for v in sh]); reach(r2, near, (sh.x + .37, sh.y - .075, .478), (0, -1, -.6), (1, .12, -.05), (0, 1 if near == 'R' else -1, .25)); reach(rig, 'R', sh + Vector((-.075, .03, .075)), (.8, -.5, -.3), (1, -.1, -.12), (.1, 1, .1)); grip(rig, 'R', (12, 18, 12), 8)
    prop('vintage_hurricane_lantern', (-1.0, .08, .44), 20, .33); fl = plain('flame', (1, .5, .16), glow=14); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.011, location=(-1.0, .08, .565)); bpy.context.object.scale = (1, 1, 2.2); bpy.context.object.data.materials.append(fl); bpy.context.object.visible_shadow = False; F.light('POINT', (-1.0, -.09, .62), (0, 0, 0), WARM, 5, .03)
    F.light('SPOT', (3.5, 22, 9), (0, 0, .8), COLD, 9000, .4, 50, 'moon'); F.light('AREA', (-3, -2.5, 3), (0, 0, .7), COLD, 90, 1.5); F.light('SPOT', (-1.9, -1.3, .3), (.2, .1, .7), WARM, 85, .05, 70, 'lamp'); rim((.6, 1.3, 2.3), (.4, .1, .7), 55, .8); shot((.75, -3.3, 1.55), (.3, .2, .62), 38, 3.1, 3.5, (-.05, .3, -.04))
def padlock():
    steel = F.surface('rusty_metal_02', .35, (1, .95, .85), .8); F.box('hasp', (.2, .012, .045), (.27, -.055, 1.1), steel, .004); brass = plain('brass', (.35, .23, .09), .35); brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .9; F.box('lock', (.062, .026, .056), (.27, -.085, 1.03), brass, .006)
    bpy.ops.mesh.primitive_torus_add(major_radius=.02, minor_radius=.0042, location=(.27, -.085, 1.062), rotation=(rad(90), 0, 0)); bpy.context.object.data.materials.append(steel); return steel
KN = (50, 66, 82)
def s13():
    """The tank room door. He listens. Three small knocks from inside."""
    F.night(fog=.012); terrace(); wall_with_hole(.9, 1.9, 7, 2.7, plaster()); h = metal_door(.9, 1.9); step(h, 0, KN, .006, decay=3); padlock(); e, q, _ = F.person('father', (.02, -.62, 0), 0, 'm_listen_door', 20); st = q.animation_data.nla_tracks[0].strips[0]; st.scale = 2.0; st.frame_start = -138; st.frame_end = -138 + 2 * (st.action_frame_end - st.action_frame_start); key(e, 'rotation_euler', [(1, 0), (KN[0] + 1, 0), (KN[0] + 5, rad(-4)), (KN[0] + 13, rad(-2.6)), (KN[1] + 1, rad(-2.6)), (KN[1] + 5, rad(-5.5)), (KN[1] + 13, rad(-4.4)), (KN[2] + 1, rad(-4.4)), (KN[2] + 5, rad(-7.5)), (KN[2] + 14, rad(-6.4)), (104, rad(-6.4)), (150, rad(-.4)), (N, 0)], 0); F.box('dark-room', (3, .1, 3), (0, 2, 1.5), plain('hole', (.01, .01, .012)), 0)
    F.light('SPOT', (-1.7, -1.7, .3), (.1, -.3, 1.2), WARM, 115, .05, 60, 'lamp'); rim((1.5, -.35, 2.2), (.05, -.6, 1.4), 12); F.light('SPOT', (4, -5, 6), (0, 0, 1), COLD, 1300, .3, 40, 'moon'); shot((-1.75, -1.95, 1.4), (.02, -.15, 1.25), 38, 2.4, 3.2, (.35, .32, .02))
def s14():
    """The key turns."""
    F.night(fog=.01); wall_with_hole(.9, 1.9, 7, 2.7, plaster()); metal_door(.9, 1.9); steel = padlock(); k = bpy.data.objects.new('key', None); bpy.context.collection.objects.link(k); k.location = (.27, -.1, 1.026); bpy.context.view_layer.update()
    F.box('hole', (.004, .002, .014), (.27, -.0985, 1.026), plain('hole', (.01, .01, .012)), 0); F.box('shaft', (.005, .045, .008), (.27, -.118, 1.026), steel, .001, k); bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=.014, depth=.003, location=(.27, -.152, 1.026), rotation=(0, rad(90), 0)); o = bpy.context.object; o.data.materials.append(steel); o.parent = k; o.matrix_parent_inverse = k.matrix_world.inverted()
    e, rig, _ = F.person('father', (.46, -.5, 0), 8, 'm_idle_breathe_02', 20); g = reach(rig, 'R', (.045, -.2, -.03), (.8, -.3, -1), (.04, 1, -.1), (-1, .04, .12)); g.parent = k; th, fi = (bpy.data.objects.new(n, None) for n in ('thumb', 'first'))
    for o_, at in ((th, (-.0085, -.056, .002)), (fi, (.0015, -.053, -.001))): bpy.context.collection.objects.link(o_); o_.parent = k; o_.location = at
    pinch(rig, 'R', th, fi)
    ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))   # the key, and the hand that holds it, move as one
    for f in range(1, N + 1, 2):
        shake = (1 - .75 * ease((f - 70) / 12)); inn = ease((f - 4) / 26); out = 1 - inn; turn = 6 * ease((f - 60) / 8) + 66 * ease((f - 82) / 17) - 3 * ease((f - 99) / 6)
        k.location = (.27 + out * .006 + .0007 * shake * out * math.sin(f * 1.1), -.1 - .042 * out, 1.026 + out * .004 + .0012 * shake * out * math.sin(f * 1.7 + 1)); k.rotation_euler = (rad(1.1 * shake * out * math.sin(f * 1.3)), rad(turn + 1.5 * shake * math.sin(f * 1.45) * (f < 80)), rad(1.2 * shake * out * math.cos(f * 1.2)))
        k.keyframe_insert('rotation_euler', frame=f); k.keyframe_insert('location', frame=f)
    F.light('SPOT', (-.35, -.75, .8), (.27, -.1, 1.04), WARM, 20, .03, 45, 'lamp'); F.light('AREA', (1.4, -1.6, 2.2), (.27, -.1, 1.04), COLD, 30, .5); rim((.9, -.05, 1.5), (.3, -.18, 1.03), 5, .3); shot((-.02, -.44, 1.13), (.275, -.12, 1.03), 60, .45, 4, (.03, .03, 0))
_own = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenes', NAME + '.py')
if os.path.exists(_own): exec(compile(open(_own).read(), _own, 'exec'), globals())   # each scene may have its own file, which replaces the function here
globals()[NAME]()
if os.environ.get('CYCLES') == '1':
    s.render.engine = 'CYCLES'; cp = bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type = 'METAL'; cp.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in cp.devices]; c_ = s.cycles; c_.device = 'GPU'; c_.samples = int(os.environ.get('SPP', '48')); c_.use_adaptive_sampling = True; c_.adaptive_threshold = .04; c_.use_denoising = True; c_.denoiser = 'OPENIMAGEDENOISE'; c_.denoising_use_gpu = True
    c_.max_bounces = 5; c_.diffuse_bounces = 3; c_.glossy_bounces = 2; c_.transmission_bounces = 3; c_.transparent_max_bounces = 12; c_.volume_bounces = 0; c_.sample_clamp_indirect = 4; c_.caustics_reflective = c_.caustics_refractive = False; c_.use_light_tree = True; s.render.use_persistent_data = True; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .45
    if hasattr(c_, 'volume_step_rate'): c_.volume_step_rate = 4; c_.volume_max_steps = 64
torch = bpy.data.objects.get('torch')
def picture(f, p): s.frame_set(f); hold(f); arms(); s.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
def facts(frames):
    """blender-motion-state-inspection: feet against the floor, hands against their goals, facing and height, in numbers."""
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']; r2 = lambda v: [round(x, 2) for x in v]; d = bpy.context.evaluated_depsgraph_get
    for f in frames:
        s.frame_set(f); hold(f); arms(); g = d()
        for r in rigs:
            m = next(o for o in r.children_recursive if o.type == 'MESH' and len(o.data.vertices) > 1000); e = m.evaluated_get(g); me = e.to_mesh(); P = [e.matrix_world @ v.co for v in me.vertices]; low = min(P, key=lambda p: p.z); W = r.matrix_world; b = r.pose.bones; at = lambda n: W @ b['Bip01 ' + n].head
            ground = 0 if NAME != 's10' else max(0, math.floor((low.y + .14) / .28) * .17); side = (at('L UpperArm') - at('R UpperArm')).normalized(); print(f, r.parent.name[:14], 'lowest', r2(low), 'over floor', round(low.z - ground, 2), 'height', round(max(p.z for p in P) - low.z, 2), 'pelvis', r2(at('Pelvis')), 'faces', r2(side.cross(Vector((0, 0, 1)))), 'R hand', r2(at('R Hand')), 'L hand', r2(at('L Hand')))
            for q, sd, t, *_ in ARMS:
                if q == r: print('    goal', sd, r2(t.matrix_world.translation), 'missed by', round((t.matrix_world.translation - at(sd + ' Hand')).length, 3))
            e.to_mesh_clear()
if MODE == 'facts': facts([int(x) for x in arg[2:]])
elif MODE == 'still': print(NAME, 'SECONDS', [round(picture(int(f), f'{F.ROOT}/v3/looks/{NAME}-{int(f):03d}.png'), 1) for f in arg[2:]])
else:
    D = f'{F.ROOT}/render/{MODE}-v3/{NAME}'; os.makedirs(D, exist_ok=True); T = []
    for f in range(1, N + 1, 2 if MODE == 'preview' else 1):
        p = f'{D}/{f:04d}.png'
        if not os.path.exists(p): T.append(picture(f, p))
    print('DONE', NAME, len(T), 'frames', round(sum(T) / max(1, len(T)), 2), 's each')
