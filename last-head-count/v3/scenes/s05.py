"""s05: the nightly count. A torch crosses the sleepers and stops on Meena."""
import numpy as np
from mathutils.bvhtree import BVHTree
LEAN = []   # (rig, what(f) -> [(bone, world axis, degrees)]): turns laid on top of the recording, about any axis
_bends = bends
def bends():
    _bends(); up = bpy.context.view_layer.update; up()
    for rig, what in LEAN:
        I = rig.matrix_world.inverted().to_3x3()
        for n, ax, a in what(s.frame_current):
            q = rig.pose.bones['Bip01 ' + n]; q.matrix = Matrix.Translation(q.head) @ Matrix.Rotation(rad(a), 4, (I @ Vector(ax)).normalized()) @ Matrix.Translation(-q.head) @ q.matrix; up()
# The render reads the recording again and would undo every bend and lean that is not keyed. So the recording is switched off once a frame is posed.
_hold, _arms = hold, arms
def hold(f):
    for o in bpy.data.objects:
        if o.type == 'ARMATURE' and o.animation_data: o.animation_data.use_nla = True
    s.frame_set(f); _hold(f)
def arms():
    _arms()
    for o in bpy.data.objects:
        if o.type == 'ARMATURE' and o.animation_data: o.animation_data.use_nla = False
    bpy.context.view_layer.update()
def aged(name, base, scale, tint, foot=.9, streak=.55):
    """Old lime plaster: a real surface, darkened by rain streaks, damp near the ground and specks of mould."""
    m = F.surface(base, scale, tint).copy(); m.name = name; t = m.node_tree; L = t.links; p = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeNewGeometry'); c = p.inputs['Base Color']; src = c.links[0].from_socket
    def nz(sc, stretch, detail, a, b, lo, hi):
        mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(g.outputs['Position'], mp.inputs[0]); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = .65; L.new(mp.outputs[0], n.inputs[0]); r = t.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'
        for i, v in zip((1, 2, 3, 4), (a, b, lo, hi)): r.inputs[i].default_value = v
        L.new(n.outputs[0], r.inputs[0]); return r.outputs[0]
    def mul(a, b): q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L.new(a, q.inputs[0]); L.new(b, q.inputs[1]); return q.outputs[0]
    streaks = nz(5, (1, 1, .09), 6, .46, .66, 1, streak); blot = nz(1.7, (1, 1, .7), 8, .4, .68, 1.08, .62); specks = nz(38, (1, 1, .6), 3, .66, .76, 1, .5)
    sep = t.nodes.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sep.inputs[0]); wob = nz(3, (1, 1, 1), 5, .3, .7, -.35, .35); ad = t.nodes.new('ShaderNodeMath'); L.new(sep.outputs[2], ad.inputs[0]); L.new(wob, ad.inputs[1]); damp = t.nodes.new('ShaderNodeMapRange'); damp.interpolation_type = 'SMOOTHSTEP'; L.new(ad.outputs[0], damp.inputs[0])
    for i, v in zip((1, 2, 3, 4), (0, foot, .42, 1)): damp.inputs[i].default_value = v
    k = mul(mul(streaks, blot), mul(specks, damp.outputs[0])); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(src, x.inputs[6]); L.new(k, x.inputs[7]); L.new(x.outputs[2], c)
    b2 = t.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .3; b2.inputs['Distance'].default_value = .008; L.new(nz(4, (1, 1, 1), 5, .25, .75, 0, 1), b2.inputs['Height']); L.new(p.inputs['Normal'].links[0].from_socket, b2.inputs['Normal']); L.new(b2.outputs[0], p.inputs['Normal']); return m
def fabric(name, kind, a, b, rough=.92):
    """Cotton or reed, drawn in metres on the cloth itself: threads, worn colour, creases. a: main colour, b: stripe colour."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; L = t.links; p = t.nodes['Principled BSDF']; N_ = t.nodes.new; p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = .2; uv = N_('ShaderNodeUVMap').outputs[0]
    if kind != 'reed': p.inputs['Sheen Weight'].default_value = .25; p.inputs['Sheen Roughness'].default_value = .5
    sep = N_('ShaderNodeSeparateXYZ'); L.new(uv, sep.inputs[0]); X, Y = sep.outputs[0], sep.outputs[1]
    def op(o, x, y=None, z=None):
        q = N_('ShaderNodeMath'); q.operation = o
        for k, v in enumerate((x, y, z)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[k].default_value = v
            else: L.new(v, q.inputs[k])
        return q.outputs[0]
    def nz(sx, sy, d=4): mp = N_('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, sy, 1); L.new(uv, mp.inputs[0]); n = N_('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = d; L.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
    def band(c, period, width, shift=0): return op('LESS_THAN', op('ABSOLUTE', op('SUBTRACT', op('FRACT', op('ADD', op('DIVIDE', c, period), shift)), .5)), width / period / 2)
    wave = lambda c, period: op('MULTIPLY_ADD', op('SINE', op('MULTIPLY', c, 2 * math.pi / period)), .5, .5)
    if kind == 'check': st = op('ADD', op('MULTIPLY', band(X, .11, .030), .5), op('MULTIPLY', band(Y, .11, .030), .5)); st = op('ADD', st, op('MULTIPLY', op('MAXIMUM', band(X, .11, .005, .32), band(Y, .11, .005, .32)), .4))
    elif kind == 'stripe': st = op('MAXIMUM', band(X, .16, .035), op('MAXIMUM', band(X, .16, .006, .2), band(X, .16, .006, -.2)))
    elif kind == 'border': st = op('MAXIMUM', op('LESS_THAN', X, .07), op('GREATER_THAN', X, .93)); st = op('MAXIMUM', st, band(Y, .6, .012))
    elif kind == 'reed': st = op('MAXIMUM', op('MAXIMUM', op('LESS_THAN', X, .06), band(Y, .62, .05)), op('MULTIPLY', band(Y, .62, .012, .08), .7))
    else: st = op('MULTIPLY', band(X, .021, .0035), .55)
    mx = N_('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(op('MINIMUM', st, 1), mx.inputs[0]); mx.inputs[6].default_value = (*a, 1); mx.inputs[7].default_value = (*b, 1)
    if kind == 'reed': fade = op('MULTIPLY', op('MULTIPLY_ADD', nz(7, 210, 2), 1.1, .42), op('MULTIPLY_ADD', nz(5, 5, 6), .8, .6)); th = op('ADD', op('MULTIPLY', wave(Y, .0055), .8), op('MULTIPLY', wave(X, .085), .15))
    else: fade = op('MULTIPLY', op('MULTIPLY_ADD', nz(260, 34, 2), .34, .83), op('MULTIPLY_ADD', nz(4.5, 4.5, 7), .9, .55)); th = op('ADD', wave(X, .0022), wave(Y, .0022))
    mu = N_('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; L.new(mx.outputs[2], mu.inputs[6]); L.new(fade, mu.inputs[7]); L.new(mu.outputs[2], p.inputs['Base Color'])
    b1 = N_('ShaderNodeBump'); b1.inputs['Strength'].default_value = .55 if kind == 'reed' else .22; b1.inputs['Distance'].default_value = .0015 if kind == 'reed' else .0005; L.new(th, b1.inputs['Height'])
    b2 = N_('ShaderNodeBump'); b2.inputs['Strength'].default_value = .35; b2.inputs['Distance'].default_value = .008; wr = op('ABSOLUTE', op('SUBTRACT', nz(9, 13, 3), .5)); L.new(wr, b2.inputs['Height']); L.new(b1.outputs[0], b2.inputs['Normal']); L.new(b2.outputs[0], p.inputs['Normal']); return m
def sheet_mesh(name, X, Y, Z, mat):
    n, k = X.shape; m = bpy.data.meshes.new(name); idx = np.arange(n * k).reshape(n, k); Q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); m.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], Q.tolist()); u = m.uv_layers.new(name='UVMap'); U = np.stack([(X - X.min()), (Y - Y.min())], -1).reshape(-1, 2); u.data.foreach_set('uv', U[Q.reshape(-1)].reshape(-1)); m.materials.append(mat); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def noise2(X, Y, sx, sy, seed): return np.array([noise.noise((x * sx, y * sy, seed)) for x, y in zip(X.ravel(), Y.ravel())]).reshape(X.shape)
def reed_mat(i, x, y0, y1, mat, w=.82, yaw=0):
    X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, 40), np.linspace(y0, y1, 90), indexing='ij'); Z = .006 + .004 * noise2(X, Y, 3, 2, i) + .02 * np.clip((np.abs(X) / (w / 2) - .9) / .1, 0, 1) ** 2 * np.clip(noise2(X * 0, Y, 1, 1.7, i + 9) + .1, 0, 1); c, d = math.cos(rad(yaw)), math.sin(rad(yaw)); ym = (y0 + y1) / 2; return sheet_mesh(f'reedmat{i}', x + X * c - (Y - ym) * d, ym + X * d + (Y - ym) * c, np.maximum(Z, .003), mat)
def skin(o):
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); V = [ev.matrix_world @ v.co for v in m.vertices]; T = BVHTree.FromPolygons(V, [p.vertices[:] for p in m.polygons]); ev.to_mesh_clear(); return V, T
def drape(name, trees, x0, x1, y0, y1, mat, seed, gap=.012, cell=.011):
    """A cotton sheet that falls over whoever is under it: tight over the body, tent-like between the limbs, loose folds at the sides, creased on the floor."""
    nx, ny = int((x1 - x0) / cell) + 1, int((y1 - y0) / cell) + 1; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij'); B = np.zeros((nx, ny))
    for a in range(nx):
        for b in range(ny):
            for t in trees:
                q = t.ray_cast(Vector((X[a, b], Y[a, b], 1.5)), Vector((0, 0, -1)))[0]
                if q and q.z > B[a, b]: B[a, b] = q.z
    B += gap; H = B.copy(); s1, s2 = 1.5 * cell, .55 * cell   # falls steeply sideways, is held up along the body
    for _ in range(70): P = np.pad(H, 1, mode='edge'); H = np.maximum.reduce([H, P[:-2, 1:-1] - s1, P[2:, 1:-1] - s1, P[1:-1, :-2] - s2, P[1:-1, 2:] - s2])
    def soft(A, k):
        for _ in range(k): P = np.pad(A, 1, mode='edge'); A = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] + 2 * A) / 6
        return A
    H = np.maximum(soft(H, 14), B); H = np.maximum(soft(H, 5), B - .004); H = soft(H, 2)
    free = np.clip((H - B) / .05, 0, 1); high = np.clip(H / .12, 0, 1); side = np.clip(np.abs(np.gradient(H, cell, axis=0)), 0, 1.4) / 1.4; warp = .10 * noise2(X, Y, 3, 3, seed)
    ridge = lambda A: (1 - np.abs(A) * 2.6).clip(-.6, 1) ** 1
    hang = ridge(noise2(X + warp, Y, 1.6, 11, seed + 3)); long = ridge(noise2(X + Y * .35 + warp, Y - X * .5, 7, 2.2, seed + 5)); fine = ridge(noise2(X + warp, Y + warp, 15, 9, seed + 8))
    Z = H + side * (.016 + .02 * free) * hang + (.35 + .65 * high) * .013 * long + .0045 * fine + .010 * (1 - high) * np.clip(ridge(noise2(X, Y, 6, 5, seed + 12)), 0, 1); Z = np.maximum(soft(Z, 1), np.where(B > gap + .01, B - .003, .006))
    ex = np.clip((np.abs(2 * (X - x0) / (x1 - x0) - 1) - .8) / .2, 0, 1); ey = np.clip(((Y - y0) / (y1 - y0) - .88) / .12, 0, 1); X = X + ex * .06 * noise2(X * 0, Y, 1, 3.5, seed + 20) * np.sign(X - (x0 + x1) / 2); Y = Y + ey * .09 * noise2(X, Y * 0, 3, 1, seed + 25) + .05 * np.clip(1 - (Y - y0) / .12, 0, 1) * noise2(X, Y * 0, 4, 1, seed + 30)
    hem = np.clip(1 - (Y - y0) / .03, 0, 1); Z = Z + .006 * hem; o = sheet_mesh(name, X, Y, Z, mat); k = o.modifiers.new('thick', 'SOLIDIFY'); k.thickness = .003; k.offset = -1
    return o
def pillow(T, hd, mat, tag, high, seed, wx=.27, back=.20, front=.10, n=90):
    """A thin old cotton pillow or a folded bundle, pressed down by the head: lumpy filling, creases running in from the seams."""
    def puff(u, v):
        x, y = 2 * u - 1, 2 * v - 1; r = noise.noise((u * 3, v * 3, seed)); body = (max(0, 1 - abs(x) ** 3.4) * max(0, 1 - abs(y) ** 3.0)) ** .5; edge = max(abs(x), abs(y)); a = math.atan2(y, x); crease = 1 - abs(noise.noise((a * 5 + r, edge * 1.5, seed + 4))) * 2.5; w = 1 - abs(noise.noise((u * 7 + r, v * 5 + r * 2, seed + 7))) * 2.6
        return .012 + max(0, high * body * (1 + .22 * r) + .012 * crease * edge ** 2 * body + .007 * w * body)
    U, V_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing='ij'); X, Y = hd.x - wx + 2 * wx * U, hd.y - back + (back + front) * V_; H = np.array([puff(a, b) for a, b in zip(U.ravel(), V_.ravel())]).reshape(n, n); under = np.full((n, n), 9.)
    for a in range(n):
        for b in range(n):
            q = T.ray_cast(Vector((X[a, b], Y[a, b], -.3)), Vector((0, 0, 1)), 2)[0]
            if q: under[a, b] = max(.016, q.z - .002)
    H = np.minimum(H, under)
    for _ in range(2): P_ = np.pad(H, 1, mode='edge'); H = np.minimum(H, (P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:] + H) / 5)
    k = np.abs(2 * U - 1) ** 2, np.abs(2 * V_ - 1) ** 2; return sheet_mesh(tag, X - (X - hd.x) * .10 * k[1], Y - (V_ - .5) * (back + front) * .12 * k[0], H, mat)   # corners stick out, sides pull in
def shut_eyes(o, more=1):
    """Same work as close_eyes() in fit_person.py: the upper lid slides down over the eyeball until it meets the lower lid. The villagers were made without it."""
    names = [m.name.split('.')[0] for m in o.data.materials]; of = {n: set() for n in names}; V = np.array([v.co for v in o.data.vertices]); done = 0
    for p in o.data.polygons: of[names[p.material_index]].update(p.vertices)
    if 'AvatarLeftEyeball' not in of: print('NO EYES', names); return
    for eye in ('AvatarLeftEyeball', 'AvatarRightEyeball'):
        E = V[list(of[eye])]; c = (E.max(0) + E.min(0)) / 2; r = (E.max(0) - E.min(0))[[0, 2]].mean() / 2; H = np.array(sorted(of['AvatarHead'] | of['AvatarEyelashes'])); head = np.isin(H, list(of['AvatarHead'])); d = V[H] - c; rr = np.linalg.norm(d, axis=1); az = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); el = np.degrees(np.arcsin(d[:, 2] / rr)); near = head & (rr > .9 * r) & (rr < 1.6 * r) & (d[:, 1] < 0); bins = np.arange(-60, 61, 6); up, lo = [], []
        for a in bins:
            e = np.sort(el[near & (abs(az - a) < 6)]); e = e[abs(e) < 65]
            if len(e) < 4: up.append(0); lo.append(0); continue
            g = np.diff(e); k = g.argmax(); ok = g[k] > 8; up.append(e[k + 1] if ok else 0); lo.append(e[k] if ok else 0)
        sm = lambda q: np.convolve(np.pad(q, 1, mode='edge'), [.25, .5, .25], 'valid'); U, L = np.interp(az, bins, sm(up)), np.interp(az, bins, sm(lo)); top = 42; upper = (el > (U + L) / 2) & (el < top) & (abs(az) < 60) & (rr < 2.2 * r) & (d[:, 1] < 0) & (U > L); ne = top - (top - el) * (top - (L - more)) / np.maximum(top - U, 5); ne = np.where(upper, np.maximum(ne, L - 14), el); nr = np.where(upper, np.maximum(rr, 1.05 * r), rr); a, e = np.radians(az), np.radians(ne); M = c + np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1) * nr[:, None]
        for i in np.where(upper)[0]: o.data.vertices[int(H[i])].co = M[i]; done += 1
    print('EYES SHUT', o.name, done)
def eyes_really_shut(o, cheek=False):
    """Meena's 'asleep' shape again, done properly: the lid closes past the lower rim, the lashes hang down from that line instead of standing over the lid, and the pale make-up and wet rim painted in the face picture take the colour of the skin beside them."""
    import numpy as np
    names = [m.name.split('.')[0] for m in o.data.materials]; of = {n: set() for n in names}; K = o.data.shape_keys.key_blocks; key = K['asleep']; key.value = 1; V = np.array([v.co for v in K['Basis'].data])
    for p in o.data.polygons: of[names[p.material_index]].update(p.vertices)
    key.data.foreach_set('co', V.astype('f').reshape(-1)); paint = np.zeros(len(V)); ring = np.zeros(len(V), bool)
    for eye in ('AvatarLeftEyeball', 'AvatarRightEyeball'):
        E = V[list(of[eye])]; c = (E.max(0) + E.min(0)) / 2; r = (E.max(0) - E.min(0))[[0, 2]].mean() / 2; H = np.array(sorted(of['AvatarHead'] | of['AvatarEyelashes'])); head = np.isin(H, list(of['AvatarHead'])); lash = ~head; d = V[H] - c; rr = np.linalg.norm(d, axis=1); az = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); el = np.degrees(np.arcsin(d[:, 2] / rr)); front = (d[:, 1] < 0) & (rr < 2.4 * r)
        near = head & (rr > .9 * r) & (rr < 1.6 * r) & front; B, up, lo = [], [], []
        for a in np.arange(-66, 67, 6):
            e = np.sort(el[near & (abs(az - a) < 6)]); e = e[abs(e) < 65]
            if len(e) < 4: continue
            g = np.diff(e); k = g.argmax()
            if g[k] > 8: B.append(a); up.append(e[k + 1]); lo.append(e[k])
        m0, m1 = (up[0] + lo[0]) / 2, (up[-1] + lo[-1]) / 2; B = [B[0] - 9] + B + [B[-1] + 9]; up = [m0] + up + [m1]; lo = [m0] + lo + [m1]; sm = lambda q: np.convolve(np.pad(q, 1, mode='edge'), [.2, .6, .2], 'valid'); U, L = np.interp(az, B, sm(up)), np.interp(az, B, sm(lo)); mid = (U + L) / 2; wide = np.clip((U - L) / 8, 0, 1); line = L - 2.5 * wide - 1; top = 44; rim_ = [np.percentile(rr[near & (abs(az - b_) < 8) & (el <= l_ + .1) & (el > l_ - 5)], 60) if (near & (abs(az - b_) < 8) & (el <= l_ + .1) & (el > l_ - 5)).any() else 1.2 * r for b_, l_ in zip(B, lo)]; Rm = np.interp(az, B, sm(rim_))   # how far out the lower lid stands
        lid = head & front & (abs(az) < 72) & (el > mid) & (el < top) & (wide > 0); ne, nr = el.copy(), rr.copy(); ne[lid] = (top - (top - el) * (top - line) / np.maximum(top - U, 5))[lid]; ne = np.where(lid, np.maximum(ne, line - 5), ne); shut = np.clip((top - el) / np.maximum(top - U, 5), 0, 1) ** 2; nr[lid] = np.maximum(np.maximum(rr, (1.04 + .05 * wide) * r), rr + (Rm * .985 - rr) * shut)[lid]
        ul = lash & front & (el > mid); ll = lash & front & (el <= mid); out = np.clip(rr / r - 1.2, 0, .7); ne[ul] = (line + 1.5 - out * 26)[ul]; nr[ul] = (Rm * 1.02 + out * .38 * r)[ul]; ne[ll] = (line + 2)[ll]; nr[ll] = .97 * r
        a, e = np.radians(az), np.radians(ne); Q = c + np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1) * nr[:, None]; go = lid | ul | ll
        for i in np.where(go)[0]: key.data[int(H[i])].co = Q[i]
        w = np.where(el > mid, np.clip((U + 24 - el) / 10, 0, 1), np.clip((el - (L - 10)) / 6, 0, 1)) * (head & front) * np.clip((80 - abs(az)) / 14, 0, 1); paint[H] = np.maximum(paint[H], w); ring[H] |= head & front & (abs(az) < 35) & ((el < L - 22) & (el > L - 38) if cheek else (el > U + 24) & (el < U + 34))   # the women's brows sit low, so their skin colour is taken under the eye
        q = head & front & (abs(az) < 40) & (el <= mid) & (el > L - 6); print('LIDS', eye, 'rim', np.round(np.array(rim_) / r, 2).tolist(), 'r', round(float(r), 4), 'open', np.round(np.array(up) - np.array(lo)).tolist(), 'lower rim radius', np.round(rr[q].min() / r, 2) if q.any() else None, np.round(rr[q].max() / r, 2) if q.any() else None, 'upper lashes', int(ul.sum()), 'rise', np.round((el - U)[ul].max()) if ul.any() else None, 'out', np.round(rr[ul].max() / r, 2) if ul.any() else None, 'lower lashes', int(ll.sum()))
    at = o.data.attributes.new('lidpaint', 'FLOAT', 'POINT'); at.data.foreach_set('value', paint.astype('f'))
    m = next(m for m in o.data.materials if m.name.startswith('AvatarHead')); t = m.node_tree; p = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); s_ = p.inputs['Base Color'].links[0].from_socket
    while s_.node.type != 'TEX_IMAGE': s_ = next(i for i in s_.node.inputs if i.type == 'RGBA' and i.links).links[0].from_socket   # back to the face picture itself
    im = s_.node.image; W, h_ = im.size; px = np.empty(W * h_ * 4, 'f'); im.pixels.foreach_get(px); px = px.reshape(h_, W, 4); uv = o.data.uv_layers.active.data; C = [px[int(uv[l].uv[1] % 1 * (h_ - 1)), int(uv[l].uv[0] % 1 * (W - 1)), :3] for l in range(len(o.data.loops)) if ring[o.data.loops[l].vertex_index]]; col = np.median(np.array(C), axis=0); col = np.where(col <= .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4) * (.66 if cheek else .9); print('LID SKIN', len(C), np.round(col, 3))
    ln = t.nodes.new('ShaderNodeAttribute'); ln.attribute_name = 'lidpaint'; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; fc = t.nodes.new('ShaderNodeMath'); fc.operation = 'MULTIPLY'; fc.inputs[1].default_value = .92; goes = [l.to_socket for l in s_.links]; t.links.new(ln.outputs['Fac'], fc.inputs[0]); t.links.new(fc.outputs[0], mx.inputs[0]); t.links.new(s_, mx.inputs[6]); mx.inputs[7].default_value = (*col.tolist(), 1)
    for g in goes: t.links.new(mx.outputs[2], g)
P = lambda r_, n: r_.matrix_world @ r_.pose.bones['Bip01 ' + n].head
def women(o):
    """The women came without an 'asleep' shape: give them one and close their eyes like Meena's."""
    o.shape_key_add(name='Basis'); o.shape_key_add(name='asleep'); eyes_really_shut(o, True)
TRUNK = ('Pelvis', 'Spine', 'Spine1', 'Spine2', 'L Thigh', 'R Thigh')
def lay(who, x, how, yaw, y=.08):
    """Lays one person down asleep and returns them as a still shape: back on the floor, head at pillow height, arms at rest. how: 'back', or 'left' / 'right' for the way they face."""
    for q in (BENDS, LEAN, ARMS, GRIPS, LIDS): q.clear()
    if who == 'meena': e, rig, mesh = F.person('meena', (x, y, .11), 0, 'f_idle_breathe_02'); asleep(rig); eyes_really_shut(mesh)
    else: e, rig, mesh = villager(who, (x, y, .11), 0, 'f_idle_breathe_02' if who % 2 else 'm_idle_breathe_02', 7 * who); shut_eyes(mesh, 9 if who % 4 == 0 else 3) if who % 2 == 0 else women(mesh); [setattr(h.inputs['Value'], 'default_value', h.inputs['Value'].default_value * .66) for m in mesh.data.materials if m.name.startswith('AvatarBody') and who % 2 == 0 for h in m.node_tree.nodes if h.type == 'HUE_SAT']
    e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = Quaternion((0, 0, 1), rad(yaw)) @ Quaternion((0, 1, 0), rad({'back': 0 if who == 'meena' else 5, 'left': -80, 'right': 80}[how])) @ Euler((rad(-90), 0, rad(180))).to_quaternion(); flat = how == 'back'
    bend(rig, Spine1=0, Spine2=0, Neck=6, Head=2) if flat else bend(rig, Spine1=8, Spine2=9, Neck=10, Head=6, L_Thigh=46, L_Calf=-72, R_Thigh=32, R_Calf=-55); deg = BENDS[-1][1]; tilt = [0]; nod = {'back': 0, 'left': -1, 'right': 1}[how]
    LEAN.append((rig, lambda f: [('Spine2', (1, 0, 0), .15 * tilt[0]), ('Neck', (1, 0, 0), .5 * tilt[0]), ('Head', (1, 0, 0), .35 * tilt[0])] if not flat else [('Head', (0, 1, 0), 0 if who == 'meena' else (9 if who % 2 else -12))])); G = {g.index: g.name[6:] for g in mesh.vertex_groups}; bone = [G[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in mesh.data.vertices]; mats_ = [m.name for m in mesh.data.materials]; face = {v for p in mesh.data.polygons if mats_[p.material_index].startswith('AvatarHead') for v in p.vertices}
    def now(): s.frame_set(3); s.frame_set(1); hold(1); arms(); ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); W = ev.matrix_world; V = [W @ v.co for v in m.vertices]; T = BVHTree.FromPolygons(V, [p.vertices[:] for p in m.polygons]); ev.to_mesh_clear(); return V, T
    lo, hi = (-34, 26) if flat else (-15, 70); want = .068 if flat else .100
    for _ in range(7):
        a = (lo + hi) / 2
        if flat: deg.update(Spine1=a * .5, Spine2=a * .5, Neck=6 - a * .25)
        else: tilt[0] = a
        V, T = now(); base = sorted(v.z for v, b in zip(V, bone) if b in TRUNK)[60]; e.location.z += .014 - base; h = min(V[i].z for i in face if bone[i] == 'Head') + .014 - base
        if (h > want) == flat: hi = a
        else: lo = a
    V, T = now(); top = lambda x_, y_: (T.ray_cast(Vector((x_, y_, 1.5)), Vector((0, 0, -1)))[0] or Vector((0, 0, .02))).z; pv, hd = P(rig, 'Pelvis').copy(), P(rig, 'Head').copy(); S_ = {q: P(rig, q + ' UpperArm').copy() for q in 'LR'}; print('LAID', who, how, 'bend', round(a, 1), 'skull', round(h, 3), 'head', [round(q, 2) for q in hd])
    if flat:
        q = 'R' if who == 'meena' or who % 2 else 'L'; o = 'LR'[q == 'L']; sg = 1 if S_[q].x > pv.x else -1; w = Vector((pv.x + sg * .07, pv.y - .17, 0)); w.z = top(w.x, w.y) + .035; reach(rig, q, w, (sg, .1, -.7), (-sg, .1, -.08), (0, -1, 0)); grip(rig, q, (12, 16, 10), 6); reach(rig, o, (S_[o].x - sg * .10, pv.y + .02, .062), (-sg, 0, .1), (0, 1, -.05), (sg, 0, .1)); grip(rig, o, (12, 18, 12), 8)
    else:
        f = nod; lowr = 'L' if S_['L'].z < S_['R'].z else 'R'; upr = 'LR'[lowr == 'L']; reach(rig, lowr, Vector((pv.x + f * .20, pv.y - .08, .05)), (f, 0, -.1), (f * .1, 1, 0), (-1 if lowr == 'R' else 1, 0, 0)); grip(rig, lowr, (8, 12, 8), 6); reach(rig, upr, Vector((pv.x + f * .27, pv.y - .26, .075)), (f * .3, .6, .8), (f * .8, -.5, -.12), (-f * .3, -1, 0)); grip(rig, upr, (16, 24, 16), 10)
    V, T = now(); hd = P(rig, 'Head').copy(); chest = P(rig, 'Spine2').copy(); ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = bpy.data.meshes.new_from_object(ev); m.transform(ev.matrix_world); o = bpy.data.objects.new(f'asleep-{who}', m); bpy.context.collection.objects.link(o)
    for q in (mesh, rig, e): bpy.data.objects.remove(q)
    for q in (BENDS, LEAN, ARMS, GRIPS, LIDS): q.clear()
    return dict(o=o, V=V, T=T, hd=hd, chest=chest, who=who, how=how, x=x, feet=max(v.y for v in V))
def worn_cloth(o):
    """Shirts and Meena's cotton top come as one flat colour: adds a thread pattern, small creases and uneven washing."""
    for m in o.data.materials:
        if not m.name.startswith('outfit_') or m.get('worn'): continue
        m['worn'] = 1; t = m.node_tree; L = t.links; p = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); g = t.nodes.new('ShaderNodeNewGeometry'); c = p.inputs['Base Color']; col = tuple(c.default_value)
        def nz(sc, d): n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = d; L.new(g.outputs['Position'], n.inputs[0]); return n.outputs[0]
        k = t.nodes.new('ShaderNodeMapRange'); k.inputs[1].default_value = .3; k.inputs[2].default_value = .7; k.inputs[3].default_value = .68; k.inputs[4].default_value = 1.05; L.new(nz(9, 8), k.inputs[0]); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[6].default_value = col; L.new(k.outputs[0], x.inputs[7]); L.new(x.outputs[2], c)
        last = p.inputs['Normal'].links[0].from_socket if p.inputs['Normal'].links else None
        for sc, d, st, di in ((900, 1, .25, .0006), (22, 4, .35, .006)):
            b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = di; L.new(nz(sc, d), b.inputs['Height']); last and L.new(last, b.inputs['Normal']); last = b.outputs[0]
        L.new(last, p.inputs['Normal'])
def breathe(objs, chest, per, ph):
    """Everything over the ribs rises and falls together: body, clothes and sheet."""
    for o in objs:
        n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); W = .009 * np.exp(-((co[:, 0] - chest.x) / .2) ** 2 - ((co[:, 1] - chest.y - .06) / .2) ** 2) * np.clip((co[:, 2] - .05) / .12, 0, 1); co[:, 2] += W; o.shape_key_add(name='Basis'); k = o.shape_key_add(name='breath'); k.data.foreach_set('co', co.reshape(-1))
        for f in range(1, N + 9, 6): k.value = .5 + .5 * math.sin(2 * math.pi * f / per + ph); k.keyframe_insert('value', frame=f)
def s05():
    F.night(fog=.008, sky=.014); F.box('floor', (14, 9, .1), (0, -1, -.05), F.surface('concrete_floor', 1.8, (.50, .47, .43)), 0); F.box('back', (14, .2, 3.4), (0, -2.1, 1.7), aged('hall-wall', 'painted_plaster_wall', 1.8, (.50, .60, .54), .6, .7), 0); F.box('skirting', (14, .02, .11), (0, -1.995, .055), F.surface('concrete_floor', 1.2, (.35, .22, .18)), .004)
    reeds = [fabric('reed0', 'reed', (.36, .27, .13), (.13, .035, .028)), fabric('reed1', 'reed', (.33, .26, .14), (.045, .085, .055)), fabric('reed2', 'reed', (.38, .29, .15), (.075, .045, .07))]
    C = [fabric('sheet0', 'check', (.42, .38, .30), (.05, .10, .20)), fabric('sheet1', 'stripe', (.40, .33, .22), (.26, .05, .04)), fabric('sheet2', 'border', (.16, .22, .26), (.40, .32, .16)), fabric('sheet3', 'check', (.30, .12, .09), (.42, .36, .26)), fabric('sheet4', 'stripe', (.24, .29, .22), (.42, .40, .32)), fabric('sheet5', 'border', (.33, .22, .28), (.12, .05, .09)), fabric('meena-sheet', 'border', (.20, .25, .30), (.40, .33, .18))]
    white = fabric('pillowcase', 'tick', (.48, .44, .37), (.13, .18, .28)); bundle = [fabric('bundle0', 'check', (.30, .24, .16), (.22, .06, .04)), fabric('bundle1', 'border', (.14, .18, .22), (.3, .24, .14)), fabric('bundle2', 'stripe', (.36, .30, .24), (.08, .14, .10))]
    #     x, who, lies, turned, sheet starts below the head, sheet, pillow
    for k, (x, who, how, yaw, start, c, pl) in enumerate([(-4.0, 1, 'back', 3, .22, 2, bundle[1]), (-3.05, 0, 'right', -4, .36, 0, bundle[0]), (-2.1, 3, 'back', -3, .22, 1, white), (-1.15, 2, 'left', 5, .38, 4, bundle[2]), (.95, 5, 'right', 3, .28, 5, bundle[0]), (1.95, 4, 'back', -4, .30, 3, bundle[1]), (0, 'meena', 'back', 0, .205, 6, white)]):
        a = lay(who, x, how, yaw); hd = a['hd']; worn_cloth(a['o']); xs = [v.x for v in a['V'] if v.y > hd.y + start]; reed_mat(k, x, -1.80, .16, reeds[k % 3], .86, yaw * .6); sh = drape(f'sheet{k}', [a['T']], min(xs) - .13, max(xs) + .13, hd.y + start, a['feet'] + .14, C[c], 10.0 * k + 3); pillow(a['T'], hd, pl, f'pillow{k}', .105 if how == 'back' else .135, k + .5); breathe([a['o'], sh], a['chest'], R.uniform(82, 104), R.uniform(0, 6))
    prop('vintage_hurricane_lantern', (.50, -1.62, 0), 30, .33)
    for x, y, rz, c in ((-3.5, .55, 12, (.05, .06, .09)), (-3.38, .58, -4, (.05, .06, .09)), (-1.62, .42, 30, (.12, .04, .03)), (-1.5, .36, 8, (.12, .04, .03))): F.box(f'slipper{x}', (.088, .24, .022), (x, y, .012), plain(f'rubber{c}', c, .7), .01).rotation_euler.z = rad(rz)
    t = F.light('SPOT', (0, 0, 0), (0, 0, 1), WARM, 105, .04, 42, 'torch'); t2 = F.light('SPOT', (0, 0, 0), (0, 0, 1), WARM, 170, .04, 23, 'torch-core')
    for q in (t, t2): q.data.spot_blend = 1; q.data.volume_factor = .25
    F.light('AREA', (3, 1, 3), (0, -1, 0), COLD, 45, 2.5).data.specular_factor = 0; rim((1.1, -1.75, .9), (0, -1.2, .2), 2.5)
    c = F.camera((-2.9, 1.5, 1.35), (-3.1, -1.1, .1), 38, 2.9, 2.8); mix = lambda a, b, u: Vector(a).lerp(Vector(b), u); T = []; C_ = []
    for f in list(range(1, N, 4)) + [N]:
        u = min(1, max(0, (f - 6) / 78)); u = u * u * (3 - 2 * u); w = min(1, max(0, (f - 84) / 60)); mid = math.sin(math.pi * u); to = mix((-3.55, -1.22, .15), (0, -1.4, .2), u) + Vector((0, -.12 * mid, 0)); eye = mix(mix((-3.0, .25, 1.40), (-.1, -.62, 1.08), u), (-.05, -.95, .95), w) + Vector((0, -.12 * mid, .06 * mid)); shake = Vector((.03 * math.sin(f / 5), .03 * math.cos(f / 7), 0)) * (1 - w)
        T.append((f, mix((-3.3, .55, 1.5), (-.75, -.25, 1.42), u), to + shake + Vector((0, -.06 * (1 - u), .04)))); C_.append((f, eye, to)); c.data.dof.focus_distance = (eye - to).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
    aim(t, T); aim(t2, T); aim(c, C_)
