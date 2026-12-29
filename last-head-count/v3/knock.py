"""Shots 6 and 7, the knock. Fifteen seconds, 360 frames, five camera set-ups in one unchanged set.
blender -b -P knock.py -- still            one frame of each set-up
blender -b -P knock.py -- render 1 360     frames to render/knock/"""
import sys, os, time, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film as F, bpy
from mathutils import Vector, Matrix
arg = sys.argv[sys.argv.index('--') + 1:]; still = arg[0] == 'still'; OUT = os.path.join(F.ROOT, 'render', 'knock-v3'); LOOK = os.path.join(F.ROOT, 'v3', 'looks')
s = F.fresh(*((1280, 720) if still else (1920, 1080))); KNOCK = (68, 92, 116)
hinges = F.gate(gap=.2); F.night(fog=.014)
def hair(mesh, rig, length=.013, count=30000, lift=.35, stray=.16):
    """Short black hair, because this head only has painted stubble. One mesh of thin blades that follows the head bone."""
    import random; R = random.Random(7); bpy.context.view_layer.update(); W = rig.parent.matrix_world.inverted() @ mesh.matrix_world; I = W.inverted(); P = [W @ v.co for v in mesh.data.vertices]; top = max(p.z for p in P); front = min(p.y for p in P if p.z > top - .1)
    ok = [p.z > top - .05 - (p.y - front) * .72 and p.z > top - .19 for p in P]; mesh.data.calc_loop_triangles(); T = [t.vertices[:] for t in mesh.data.loop_triangles if all(ok[i] for i in t.vertices)]
    area = [((P[b] - P[a]).cross(P[c] - P[a])).length / 2 for a, b, c in T]; mid = Vector((0, front + .1, top - .11)); V = []; Q = []
    for a, b, c in R.choices(T, area, k=count):
        u, v = R.random(), R.random(); u, v = (1 - u, 1 - v) if u + v > 1 else (u, v); p = P[a] + (P[b] - P[a]) * u + (P[c] - P[a]) * v; n = (p - mid).normalized(); comb = Vector((.25 * (1 if p.x > 0 else -1), .55, -.25)); comb -= n * comb.dot(n)
        d = (n * lift + comb + Vector((R.gauss(0, stray), R.gauss(0, stray), R.gauss(0, stray)))).normalized(); L = length * R.uniform(.6, 1.15); w = n.cross(d).normalized() * .00045; k = len(V); V += [I @ (p - w - n * .001), I @ (p + w - n * .001), I @ (p + d * L)]; Q.append((k, k + 1, k + 2))
    m = bpy.data.meshes.new('hair'); m.from_pydata(V, [], Q); o = bpy.data.objects.new('hair', m); bpy.context.collection.objects.link(o); o.parent = mesh.parent; o.matrix_parent_inverse = mesh.matrix_parent_inverse.copy(); o.matrix_basis = mesh.matrix_basis.copy()
    x = bpy.data.materials.new('hair'); x.use_nodes = True; b = x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.006, .005, .0045, 1); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .2; m.materials.append(x)
    head = next(b.name for b in rig.data.bones if b.name.endswith('Head')); o.vertex_groups.new(name=head).add(range(len(V)), 1, 'REPLACE'); o.modifiers.new('rig', 'ARMATURE').object = rig; print('hair blades', len(Q)); return o
selv, rig, body = F.person('selvam', (.18, -.6, 0), 0, 'm_idle_breathe_02', start=40); wife, wrig, wbody = F.person('wife', (-.1, .85, 0), 180, 'f_idle_breathe_02', start=30, dead=True)
locks = hair(body, rig, .021, 90000, .27, .16)   # his own hair is only painted on
# torch in the right hand
black = bpy.data.materials.new('torch'); black.use_nodes = True; black.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .02, 1)
bpy.context.view_layer.update(); hand = rig.matrix_world @ rig.pose.bones['Bip01 R Hand'].tail; print('right hand', [round(v, 2) for v in hand])
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.018, depth=.19, location=hand + Vector((0, .05, -.05)), rotation=(math.radians(-60), 0, 0)); torch = bpy.context.object; torch.data.materials.append(black); torch.modifiers.new('e', 'BEVEL').width = .003
beam = F.light('SPOT', hand + Vector((0, .14, -.1)), hand + Vector((-.25, 1.0, -.75)), (1, .72, .42), 45, .02, 48, 'beam')
for o in (torch, beam):
    c = o.constraints.new('CHILD_OF'); c.target = rig; c.subtarget = 'Bip01 R Hand'; c.inverse_matrix = (rig.matrix_world @ rig.pose.bones['Bip01 R Hand'].matrix).inverted()
F.light('SPOT', (-.75, -1.0, .85), (.2, -.45, 1.62), (1, .7, .4), 36, .05, 50, 'bounce').data.volume_factor = 0
# street lamp behind her, so she is a clear shape against lit mist
F.light('SPOT', (-.5, 7.5, 4.4), (-.1, .9, 1.1), (.55, .73, 1), 2600, .15, 62, 'street'); F.light('AREA', (-1.5, 1.9, 2.4), (-.1, .85, 1.45), (.45, .62, 1), 34, .5, name='rim').data.volume_factor = 0; F.light('AREA', (-3, -4, 3.4), (0, 0, 1.2), (.3, .45, .8), 26, 2, name='fill')
# only when we look at her: a thin cold light from the side finds wet hair, one side of the face and the edge of the saree
hers = [F.light('AREA', (-1.05, .5, 1.95), (-.12, .8, 1.5), (.55, .72, 1), 4.6, .2, name='her-side'), F.light('AREA', (.9, 1.5, 1.9), (-.05, .85, 1.35), (.45, .62, 1), 9, .3, name='her-edge')]
for l in hers: l.data.volume_factor = 0
for f in range(145, 361, 3):   # she sways, very slightly and never quite evenly
    u = min(1, (f - 145) / 20); wife.rotation_euler.y = math.radians(u * (.95 * math.sin(f / 21) + .3 * math.sin(f / 8.7 + 1))); wife.rotation_euler.x = math.radians(u * .5 * math.sin(f / 27 + 2)); wife.keyframe_insert('rotation_euler', frame=f)
def tuck(o):
    """Her skin came through the blouse in one spot. All skin that lies under cloth on the chest moves inwards."""
    from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
    me = o.data; cloth = [tuple(q.vertices) for q in me.polygons if me.materials[q.material_index].name.startswith('outfit')]; skin = {i for q in me.polygons if me.materials[q.material_index].name.startswith(('AvatarBody', 'AvatarHead')) for i in q.vertices}; P = [v.co.copy() for v in me.vertices]; tree = BVHTree.FromPolygons(P, cloth); same = lambda i: tuple(round(x, 4) for x in P[i]); E = {}
    for q in cloth:
        for a, b in zip(q, q[1:] + q[:1]): k = tuple(sorted((same(a), same(b)))); E[k] = E.get(k, 0) + 1
    rim_ = [(Vector(a) * (1 - u) + Vector(b) * u) for (a, b), c in E.items() if c == 1 for u in (0, .33, .67)]; kd = KDTree(len(rim_)); [kd.insert(q, i) for i, q in enumerate(rim_)]; kd.balance(); n = 0; top = max(p.z for p in P)
    for i in skin:
        p = P[i]
        if not top - .55 < p.z < top - .15 or abs(p.x) > .2: continue
        at, _, _, d = tree.find_nearest(p); edge = kd.find(at)[2] if at else 0
        if at and d < .015 and edge > .002: me.vertices[i].co = p - me.vertices[i].normal * .012 * min(1, (edge - .002) / .005); n += 1
    print('TUCK', n, 'skin points')
tuck(wbody)
dark = F.surface('concrete_floor', 2, (.25, .27, .3)); F.box('lamp-post', (.09, .09, 4.6), (-.5 - .8, 7.6, 2.3), dark)
for x, w, h in ((-9, 7, 4.2), (-1, 5, 3.4), (7, 6, 5.2)): F.box(f'house{x}', (w, 4, h), (x, 17, h / 2), dark, .02)
# clock on a corridor wall, far behind the cameras
Y = -24; F.box('clock-wall', (6, .2, 3.4), (0, Y + .1, 1.7), F.surface('painted_plaster_wall', 1.8, (.6, .68, .62)), 0); before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{F.A}/props/wall_clock/wall_clock_1k.gltf'); clock = [o for o in bpy.data.objects if o not in before]
ys = [(o.matrix_world @ Vector(v)).y for o in clock for v in o.bound_box]; print('clock depth', round(min(ys), 3), round(max(ys), 3))
for o in clock:
    want = {'hours': (2 + 13 / 60) * 30, 'minute': 13 * 6, 'second': 0}.get(next((k for k in ('hours', 'minute', 'second') if k in o.name), ''), None); o.rotation_mode = 'XYZ'; base = o.rotation_euler.copy(); M = o.matrix_world.copy(); o.location = (0, Y - max(ys), 1.95)
    if want is None: continue
    tip = max((M @ v.co for v in o.data.vertices), key=lambda p: p.x ** 2 + p.z ** 2); now = math.degrees(math.atan2(tip.x, tip.z)); turn = math.radians(want - now); print(o.name, 'was', round(now, 1), 'now', round(want, 1)); o.rotation_euler.y = base.y + turn
    if 'second' in o.name:
        for i in range(3): o.rotation_euler.y = base.y + turn + math.radians(6 * (i + 41)); o.keyframe_insert('rotation_euler', frame=1 + 24 * i)
        for l in o.animation_data.action.layers:
            for st in l.strips:
                for bag in st.channelbags:
                    for c in bag.fcurves:
                        for p in c.keyframe_points: p.interpolation = 'CONSTANT'
F.light('AREA', (-1.3, Y - 1.1, 2.9), (0, Y, 1.95), (.5, .66, 1), 20, .35, name='clock-moon'); F.light('SPOT', (1.2, Y - 1.8, 1.0), (.05, Y, 1.9), (1, .72, .42), 26, .04, 30, 'clock-torch')
# three knocks from outside
bolt = bpy.data.objects['bolt']; bolt.parent = hinges[0]; bolt.matrix_parent_inverse = hinges[0].matrix_world.inverted()
for f in range(48, 170):
    a = sum(2.6 * math.exp(-(f - k) / 4.6) * math.cos((f - k) * 1.9) for k in KNOCK if f >= k)
    side = sum(.016 * math.exp(-(f - k) / 5) * math.sin((f - k) * 2.3 + .9) for k in KNOCK if f >= k)
    for h, sg in zip(hinges, (-1, 1)): h.rotation_euler.z = math.radians(a * sg * (1 if sg < 0 else .8)); h.keyframe_insert('rotation_euler', index=2, frame=f); h.location.x = sg * 1.55 + side * (1 if sg < 0 else -.7); h.location.z = abs(side) * .5; h.keyframe_insert('location', frame=f)
# Selvam recoils from the first knock and stays a little further back
for f, deg, y in ((67, 0, -.6), (71, -5, -.66), (80, -2.5, -.65), (91, -2, -.65), (95, -4, -.66), (108, -1.5, -.64), (144, 0, -.6)): q = rig.parent; q.rotation_euler.x = math.radians(deg); q.location.y = y; q.keyframe_insert('rotation_euler', index=0, frame=f); q.keyframe_insert('location', index=1, frame=f)
def move(cam, f0, f1, by):
    p = cam.location.copy(); cam.keyframe_insert('location', frame=f0); cam.location = p + Vector(by); cam.keyframe_insert('location', frame=f1); cam.location = p
    for l in cam.animation_data.action.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for c in bag.fcurves:
                    for q in c.keyframe_points: q.interpolation = 'LINEAR'
SHOTS = [('6a-clock', 1, 48, F.camera((.12, Y - .95, 1.86), (.0, Y, 1.95), 50, .93, 2.8), (0, .12, .01)), ('6b-gate', 49, 144, F.camera((.95, -4.3, 1.25), (-.05, 0, 1.4), 35, 3.8, 3.5), (-.06, .35, 0)),
    ('7a-shoulder', 145, 228, F.camera((-.70, -1.7, 1.62), (.40, .5, 1.42), 45, 2.62, 4), (-.03, -.1, .01)), ('7b-face', 229, 268, F.camera((-.8, -.12, 1.56), (.18, -.5, 1.6), 50, .98, 2.8), (.05, -.02, 0)), ('7c-wife', 269, 360, F.camera((.12, -.62, 1.5), (-.1, .85, 1.5), 60, 1.38, 2.8), (-.01, .14, 0))]
for n, a, b, c, by in SHOTS: move(c, a, b, by); k = s.timeline_markers.new(n, frame=a); k.camera = c
gatecam = SHOTS[1][3]; aim = gatecam.rotation_euler.copy()
for f in range(60, 145):
    j = sum(math.exp(-(f - k) / 3) * math.cos((f - k) * 2.1) for k in KNOCK if f >= k); gatecam.rotation_euler = (aim.x + math.radians(.42 * j), aim.y + math.radians(.25 * j), aim.z); gatecam.keyframe_insert('rotation_euler', frame=f)
face = bpy.data.objects['bounce']
def tilt(f):
    """In her own shot the head sinks and tips to one side, too slowly to notice at first."""
    if f < 268: return   # the key on 268 (another camera) already has the pose, so nothing jumps after the cut
    u = max(0, f - 269) / 91; u = u * u * (3 - 2 * u); b = wrig.pose.bones; up = bpy.context.view_layer.update; up(); side = (b['Bip01 R Thigh'].head - b['Bip01 L Thigh'].head).normalized(); tall = (b['Bip01 Head'].head - b['Bip01 Pelvis'].head).normalized(); ahead = tall.cross(side).normalized()
    for n, down, tip in (('Neck', 3 + 1 * u, 2 + 4 * u), ('Head', 4 + 3 * u, 3 + 9 * u)):
        q = b['Bip01 ' + n]; q.matrix = Matrix.Translation(q.head) @ Matrix.Rotation(math.radians(-down), 4, side) @ Matrix.Rotation(math.radians(tip), 4, ahead) @ Matrix.Translation(-q.head) @ q.matrix; up()
KEYS = []   # the head pose is written as real keys: a render reads the recorded movement again and would lose a pose set by hand
for f in range(145, 361, 3):
    s.frame_set(f); tilt(f); KEYS.append((f, [(n, wrig.pose.bones['Bip01 ' + n].matrix_basis.to_quaternion()) for n in ('Neck', 'Head')]))
last_ = {}
for f, P_ in KEYS:
    for n, v in P_:
        if n in last_ and v.dot(last_[n]) < 0: v.negate()
        last_[n] = v; q = wrig.pose.bones['Bip01 ' + n]; q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = v; q.keyframe_insert('rotation_quaternion', frame=f)
def picture(f, path):
    n, a, b, c, by = next(x for x in SHOTS if x[1] <= f <= x[2]); s.camera = c; [setattr(l, 'hide_render', n[:2] not in ('7a', '7c')) for l in hers]; hers[0].location = (-1.1, .72, 1.72) if n[:2] == '7c' else (-1.05, .5, 1.95); hers[0].rotation_euler = (Vector((-.12, .8, 1.5)) - hers[0].location).to_track_quat('-Z', 'Y').to_euler(); hers[0].data.energy = 4.4 if n[:2] == '7c' else 4.6; [setattr(l, 'use_shadow_jitter', n[:2] in ('7a', '7c')) for l in bpy.data.lights]; face.data.energy = 17 if n == '7b-face' else 22 if n[:2] == '7a' else 36; selv.hide_render = body.hide_render = n == '7c-wife'; torch.hide_render = locks.hide_render = n == '7c-wife'; s.frame_set(f); s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
if still:
    for q in [x for x in arg[1:] if '@' in x]: f = int(q.split('@')[1]); print(q, 'SECONDS', round(picture(f, f'{LOOK}/knock-{f:03d}.png'), 1))   # try.sh knock 7c@350: one frame of your choice
    for n, a, b, c, by in [x for x in SHOTS if len(arg) < 2 or x[0][:2] in arg[1:]]: print(n, 'SECONDS', round(picture(70 if n[:2] == '6b' else (a + b) // 2, f'{LOOK}/{n}.png'), 1))
else:
    os.makedirs(OUT, exist_ok=True); T = []
    for f in range(int(arg[1]), int(arg[2]) + 1):
        p = f'{OUT}/{f:04d}.png'
        if not os.path.exists(p): T.append(picture(f, p))
    if T: print(f'DONE {len(T)} frames, {sum(T) / len(T):.2f} s each, slowest {max(T):.1f} s, total {sum(T):.0f} s')
