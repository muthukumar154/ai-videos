"""Used by s10.py and s11.py: poses a person in plain arithmetic (one scene update per frame), and gives the faces fear."""
import heapq
smooth = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
def track(pts, f):
    """Smooth value between (frame, value...) points."""
    if f <= pts[0][0]: return pts[0][1:]
    for a, b in zip(pts, pts[1:]):
        if f <= b[0]: k = smooth((f - a[0]) / (b[0] - a[0])); return tuple(p + (q - p) * k for p, q in zip(a[1:], b[1:]))
    return pts[-1][1:]
class Body:
    def __init__(o, e, rig, mesh):
        o.e, o.rig, o.mesh = e, rig, mesh; B = rig.data.bones; o.order = []; todo = [b for b in B if not b.parent]
        while todo: b = todo.pop(0); o.order.append(b.name); todo += list(b.children)
        o.up = {n: B[n].parent.name if B[n].parent else None for n in o.order}; o.rel = {n: (B[n].parent.matrix_local.inverted() @ B[n].matrix_local if B[n].parent else B[n].matrix_local.copy()) for n in o.order}; o.irel = {n: m.inverted() for n, m in o.rel.items()}
        o.below = {n: [c.name for c in B[n].children_recursive] for n in o.order}
        for n in o.order: o.below[n].sort(key=o.order.index)
        o.moved = set()
        for t in (rig.animation_data.nla_tracks if rig.animation_data else ()):
            for k in t.strips:
                for l in k.action.layers:
                    for q in l.strips:
                        for bag in q.channelbags: o.moved |= {c.data_path.split('"')[1] for c in bag.fcurves if '"' in c.data_path}
        bpy.context.view_layer.update(); W = rig.matrix_world; o.scale = W.to_scale().x; R_ = lambda n: W @ B['Bip01 ' + n].head_local; o.rest = {n: (W @ B['Bip01 ' + n].matrix_local).to_quaternion() for n in ('L Foot', 'R Foot', 'Head')}
        z0 = e.matrix_world.translation.z; o.leg = (R_('R Thigh') - R_('R Calf')).length + (R_('R Calf') - R_('R Foot')).length; o.ankle = R_('R Foot').z - z0; o.ball = Vector((0, math.hypot(*(R_('R Toe0') - R_('R Foot')).xy), 0)).y; o.tip = o.ball + .075; o.hipw = abs(R_('R Thigh').x - R_('L Thigh').x) / 2
    def take(o):
        """Reads the recorded movement straight from its curves and lets go of it, or Blender would play it over the pose again when it renders."""
        k = o.rig.animation_data.nla_tracks[0].strips[0]; o.clip = (k.frame_start, k.scale, k.action_frame_start, k.action_frame_end - k.action_frame_start); o.act = k.action; o.act.use_fake_user = True; o.C = {}
        for l in o.act.layers:
            for q in l.strips:
                for bag in q.channelbags:
                    if bag.slot != k.action_slot: continue
                    for c in bag.fcurves:
                        if '"' in c.data_path: o.C.setdefault(c.data_path.split('"')[1], {}).setdefault(c.data_path.split('.')[-1], []).append((c.array_index, c))
        o.rig.animation_data_clear(); o.moved = set(o.C)
    def played(o, n, x):
        L = [0, 0, 0]; Q = [1, 0, 0, 0]; C = o.C[n]
        for i, c in C.get('location', ()): L[i] = c.evaluate(x)
        for i, c in C.get('rotation_quaternion', ()): Q[i] = c.evaluate(x)
        return Matrix.Translation(L) @ Quaternion(Q).normalized().to_matrix().to_4x4()
    def load(o, f):
        f0, k, a0, n = o.clip; x = a0 + ((f - f0) / k) % n; o.W = o.rig.matrix_world.copy(); o.go = Vector(); I = Matrix(); o.L = {q: o.rel[q] @ (o.played(q, x) if q in o.moved else I) for q in o.order}; o.P = {}
        for n in o.order: o.P[n] = o.P[o.up[n]] @ o.L[n] if o.up[n] else o.L[n].copy()
    def at(o, n): return o.W @ o.P['Bip01 ' + n].translation
    def shift(o, v): o.W = Matrix.Translation(v) @ o.W; o.go += v
    def reset(o, n): n = 'Bip01 ' + n; o.L[n] = o.rel[n].copy(); o.fall(n)
    def fall(o, n):
        o.P[n] = o.P[o.up[n]] @ o.L[n] if o.up[n] else o.L[n]
        for c in o.below[n]: o.P[c] = o.P[o.up[c]] @ o.L[c]
    def turn(o, n, q):
        """Turns a bone, and all it carries, by a world rotation about its own joint."""
        n = 'Bip01 ' + n; Wq = o.W.to_quaternion(); l = Wq.inverted() @ q @ Wq; h = o.P[n].translation.copy(); P = Matrix.Translation(h) @ l.to_matrix().to_4x4() @ Matrix.Translation(-h) @ o.P[n]; o.L[n] = o.P[o.up[n]].inverted() @ P if o.up[n] else P; o.fall(n)
    def tilt(o, n, deg, axis=(1, 0, 0)): o.turn(n, Quaternion(axis, rad(deg)))
    def limb(o, u, l, end, T, pole, keep=.995):
        for n in (u, l): o.reset(n)
        S, E, G = o.at(u), o.at(l), o.at(end); a, b = (E - S).length, (G - E).length; d = T - S; D = min(d.length, (a + b) * keep); D = max(D, abs(a - b) * 1.05); d.normalize(); x = (a * a - b * b + D * D) / (2 * D); h = math.sqrt(max(0, a * a - x * x)); k = Vector(pole); k -= d * k.dot(d); k.normalize(); E2 = S + d * x + k * h; T2 = S + d * D
        o.turn(u, (E - S).rotation_difference(E2 - S)); E = o.at(l); o.turn(l, (o.at(end) - E).rotation_difference(T2 - E)); return (T - T2).length
    def hand(o, sd, T, pole, point=None, across=None, curl=None, thumb=20, spread=0):
        """Wrist to T. point: where the fingers point, across: from little finger to first finger."""
        miss = o.limb(f'{sd} UpperArm', f'{sd} Forearm', f'{sd} Hand', Vector(T), pole)
        if point:
            o.reset(f'{sd} Hand'); f = lambda n: o.at(f'{sd} Finger{n}')
            def frame(a, c): a = a.normalized(); c = (c - a * c.dot(a)).normalized(); return Matrix((a, c, a.cross(c))).transposed()
            q = (frame(Vector(point), Vector(across)) @ frame(f(2) - o.at(f'{sd} Hand'), f(1) - f(4)).inverted()).to_quaternion(); q.normalize(); ax = (o.at(f'{sd} Hand') - o.at(f'{sd} Forearm')).normalized(); tw = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(ax), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
            o.turn(f'{sd} Forearm', Quaternion(ax, tw * .5)); q2 = (frame(Vector(point), Vector(across)) @ frame(f(2) - o.at(f'{sd} Hand'), f(1) - f(4)).inverted()).to_quaternion(); o.turn(f'{sd} Hand', q2)
        if curl: o.fist(sd, curl, thumb)
        return miss
    def fist(o, sd, curl, thumb=20):
        F_ = lambda n: f'{sd} Finger{n}'
        T_ = '01234' if thumb is not None else '1234'; wrap = thumb == 'wrap'; thumb = 0 if wrap else thumb
        for n in T_:
            for j in ('', '1', '2'):
                if 'Bip01 ' + F_(n + j) in o.P: o.reset(F_(n + j))
        a = (o.at(F_(2)) - o.at(f'{sd} Hand')).normalized(); c = (o.at(F_(1)) - o.at(F_(4))).normalized(); palm = c.cross(a) if sd == 'R' else a.cross(c); axis = a.cross(palm).normalized()
        for n in T_:
            for j, t in enumerate(('', '1', '2')):
                v = curl[j] if n != '0' else (thumb, thumb * .8, thumb * .6)[j]
                if n in '34': v *= 1.06
                o.turn(F_(n + t), Quaternion(axis, rad(v)))
        if wrap:   # the thumb closes over the first finger
            for x, nxt, (p_, a_, c_) in (('0', '01', (.6, .8, .15)), ('01', '02', (.8, .5, -.35)), ('02', None, (.5, .15, -.85))):
                q = o.P['Bip01 ' + F_(x)]; d = (o.at(F_(nxt)) - o.at(F_(x))) if nxt else (o.at(F_('02')) - o.at(F_('01'))); o.turn(F_(x), d.rotation_difference(palm * p_ + a * a_ + c * c_))
    def write(o):
        b = o.rig.pose.bones
        for n in o.order: b[n].matrix_basis = o.irel[n] @ o.L[n]
        o.e.location += o.go
def phase(rig, k):
    """The film frame, counted from the start of the strip, at which the left leg is furthest in front; and the length of one cycle."""
    n0 = k.frame_start; n = (k.action_frame_end - k.action_frame_start) * k.scale; a = b = 0
    for i in range(16): t = n0 + n * i / 16; s.frame_set(int(t), subframe=t % 1); W = rig.matrix_world; d = (W @ rig.pose.bones['Bip01 L Foot'].head - W @ rig.pose.bones['Bip01 R Foot'].head).y; w = 2 * math.pi * i / 16; a += d * math.cos(w); b += d * math.sin(w)
    return (math.atan2(b, a) / (2 * math.pi)) % 1
def afraid(mesh, jaw=9, brow=.005, wide=.0016, amount=1, talk=None):
    """A frightened face: the jaw drops, the inner brows rise, the eyes open wide. Lower and upper lip are told apart by walking over the skin."""
    me = mesh.data = mesh.data.copy(); names = [m.name.split('.')[0] for m in me.materials]; of = {}
    for p in me.polygons: of.setdefault(names[p.material_index], set()).update(p.vertices)
    if 'AvatarHead' not in of: return None
    up_z = lambda S: [me.vertices[i].co for i in S]; V = me.vertices; W = mesh.matrix_world.to_scale().x
    if not me.shape_keys: mesh.shape_key_add(name='Basis')
    key_ = mesh.shape_key_add(name='afraid'); key_.value = amount; H = of['AvatarHead']; el, er = (sum(up_z(of[n]), Vector()) / len(of[n]) for n in ('AvatarLeftEyeball', 'AvatarRightEyeball')); tu, tl = up_z(of['AvatarTeethUpper']), up_z(of['AvatarTeethLower']); fy = max if tu[0].y > 0 and el.y > sum(V[i].co.y for i in H) / len(H) else min; F1 = 1 if fy is max else -1
    front = fy(q.y for q in tu); zm = (min(q.z for q in tu if abs(q.y - front) < .012) + max(q.z for q in tl if abs(q.y - front) < .012)) / 2; cx = (el.x + er.x) / 2
    at = {}; near = {}
    for i in H: at.setdefault(tuple(round(x, 5) for x in V[i].co), []).append(i)
    rep = {i: g[0] for g in at.values() for i in g}
    for e in me.edges:
        a, b = e.vertices
        if a in rep and b in rep: a, b = rep[a], rep[b]; d = (V[a].co - V[b].co).length; near.setdefault(a, []).append((b, d)); near.setdefault(b, []).append((a, d))
    def walk(goal):
        s0 = min((i for i in near), key=lambda i: (V[i].co - goal).length); D = {s0: 0}; Q = [(0, s0)]
        while Q:
            d, i = heapq.heappop(Q)
            if d > D[i]: continue
            for j, l in near[i]:
                if d + l < D.get(j, 9): D[j] = d + l; heapq.heappush(Q, (d + l, j))
        return D
    up, dn = walk(Vector((cx, front + F1 * .012, zm + .016))), walk(Vector((cx, front + F1 * .012, zm - .019))); ear = Vector((cx, front - F1 * .085, zm + .035)); c, s_ = math.cos(rad(jaw)), math.sin(rad(jaw)); n = 0
    def drop(q, w): y, z = q.y - ear.y, q.z - ear.z; a = -F1 * rad(jaw) * w; return Vector((q.x, ear.y + y * math.cos(a) - z * math.sin(a), ear.z + y * math.sin(a) + z * math.cos(a)))
    share = {i: smooth(.5 + (up.get(i, 9) - dn.get(i, 9)) / .022) for i in near}
    for _ in range(14): share = {i: .4 * w + .6 * sum(share[j] for j, _l in near[i]) / len(near[i]) for i, w in share.items()}   # no saw teeth along the lips
    for i in H:
        q = V[i].co.copy(); r = rep[i]; w = share.get(r, 0); back = smooth((F1 * (q.y - ear.y) - .0) / .05); low = smooth((q.z - (zm - .085)) / .04); w *= back * low; p = drop(q, w); g = lambda x, z, sx, sz: math.exp(-((q.x - x) / sx) ** 2 - ((q.z - z) / sz) ** 2)
        if F1 * (q.y - front) > -.045:
            for e in (el, er): sx = 1 if e.x > cx else -1; p.z += brow * g(cx + sx * .013, e.z + .025, .013, .012) - brow * .3 * g(cx + sx * .048, e.z + .02, .014, .01); d = q - e; rr = math.hypot(d.x, d.z); p.z += wide * smooth((d.z + .001) / .004) * smooth((.024 - rr) / .012) - wide * .4 * smooth((-d.z - .003) / .004) * smooth((.022 - rr) / .012)
            for sx in (-1, 1): k = g(cx + sx * .027, zm, .010, .010); p.z -= .0012 * k
        key_.data[i].co = p; n += w > .5
    for i in of['AvatarTeethLower']: key_.data[i].co = drop(V[i].co, 1) + Vector((0, -F1 * .016, -.004))   # behind the lip, not through it
    for i in of['AvatarTeethUpper']: key_.data[i].co = V[i].co + Vector((0, -F1 * .013, .001))
    for i in of.get('AvatarEyelashes', ()):
        q = V[i].co; e = min((el, er), key=lambda e: abs(e.x - q.x)); key_.data[i].co = q + Vector((0, 0, wide * smooth((q.z - e.z + .001) / .004)))
    print('AFRAID', mesh.name, 'mouth', round(zm, 3), 'front', round(front, 3), F1, 'jaw points', n); return key_
