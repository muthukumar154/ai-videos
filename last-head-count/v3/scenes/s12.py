"""s12: the terrace. Her head on his lap, seen from behind and a little to the side."""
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
def night_sky():
    """Dark blue, a little lighter low down, thin clouds and a few small stars."""
    w = s.world; t = w.node_tree; L = t.links; b = next(n for n in t.nodes if n.type == 'BACKGROUND'); t.nodes.remove(next(n for n in t.nodes if n.type == 'PRINCIPLED_VOLUME')); N_ = t.nodes.new; g = N_('ShaderNodeNewGeometry')
    neg = N_('ShaderNodeVectorMath'); neg.operation = 'SCALE'; neg.inputs[3].default_value = -1; L.new(g.outputs['Incoming'], neg.inputs[0]); d = neg.outputs[0]; sep = N_('ShaderNodeSeparateXYZ'); L.new(d, sep.inputs[0])
    ramp = N_('ShaderNodeValToRGB'); L.new(sep.outputs[2], ramp.inputs[0]); e = ramp.color_ramp.elements; e[0].position = 0; e[0].color = (.030, .045, .075, 1); e[1].position = .45; e[1].color = (.006, .012, .030, 1)
    mp = N_('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 4.5); L.new(d, mp.inputs[0]); cl = N_('ShaderNodeTexNoise'); cl.inputs['Scale'].default_value = 2.6; cl.inputs['Detail'].default_value = 9; cl.inputs['Roughness'].default_value = .58; L.new(mp.outputs[0], cl.inputs[0]); cm = N_('ShaderNodeMapRange'); cm.interpolation_type = 'SMOOTHSTEP'; cm.inputs[1].default_value = .46; cm.inputs[2].default_value = .72; L.new(cl.outputs[0], cm.inputs[0])
    mx = N_('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(cm.outputs[0], mx.inputs[0]); L.new(ramp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.050, .066, .098, 1)
    vo = N_('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 55; L.new(d, vo.inputs[0]); sv = N_('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], sv.inputs[0]); near = N_('ShaderNodeMapRange'); near.inputs[1].default_value = .06; near.inputs[2].default_value = .025; L.new(vo.outputs['Distance'], near.inputs[0]); some = N_('ShaderNodeMapRange'); some.inputs[1].default_value = .72; some.inputs[2].default_value = 1; some.inputs[4].default_value = 5; L.new(sv.outputs[0], some.inputs[0])
    def mul(a, c): q = N_('ShaderNodeMath'); q.operation = 'MULTIPLY'; L.new(a, q.inputs[0]); L.new(c, q.inputs[1]); return q.outputs[0]
    inv = N_('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(cm.outputs[0], inv.inputs[1]); st = mul(mul(near.outputs[0], some.outputs[0]), inv.outputs[0]); add = N_('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.inputs[0].default_value = 1; L.new(mx.outputs[2], add.inputs[6]); L.new(st, add.inputs[7]); L.new(add.outputs[2], b.inputs[0]); b.inputs[1].default_value = 1
def flicker(f): return 1 + .09 * noise.noise((f * .11, 3.1, 0)) + .07 * noise.noise((f * .34, 7.7, 0)) - .16 * max(0, noise.noise((f * .06, 1.3, 5)) - .25)
def town():
    rr = random.Random(5); far = [plain(f'far{i}', c, .95) for i, c in enumerate([(.05, .055, .065), (.035, .042, .055), (.028, .036, .052)])]; glow = plain('far-window', (1, .5, .18), glow=.7); dull = plain('far-window2', (.7, .5, .3), glow=.2)
    for row, (y0, n, gap) in enumerate(((22, 9, 5.2), (36, 12, 5.6), (56, 15, 7))):
        for i in range(n):
            x = (i - n / 2 + .5) * gap + rr.uniform(-1.4, 1.4); y = y0 + rr.uniform(-3, 4); w = rr.uniform(3.2, 5.6); top = rr.uniform(-3.4, -.6) + row * .55 + (1.6 if rr.random() < .2 else 0); F.box(f'town{row}{i}', (w, 4, 10), (x, y, top - 5), far[row], 0)
            F.box(f'edge{row}{i}', (w + .3, .2, .5), (x, y - 1.95, top + .2), far[row], 0)
            if rr.random() < .55: F.box(f'stair{row}{i}', (1.6, 2, 1.7), (x + rr.uniform(-1, 1), y, top + .85), far[row], 0)
            if rr.random() < .45: bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.6, depth=1.1, location=(x + rr.uniform(-1.4, 1.4), y - .6, top + .75)); bpy.context.object.data.materials.append(far[row])
            if rr.random() < .34 and row:
                wx, wz, k = x + rr.uniform(-1.2, 1.2), top - rr.uniform(.9, 1.8), glow if rr.random() < .55 else dull
                for q in (-1, 1): F.box(f'lit{row}{i}{q}', (.24, .05, rr.uniform(.5, .62)), (wx + q * .15, y - 2.02, wz), k, 0)
    for x, y, h, a in ((-9, 20, 11, 20), (7.5, 26, 11, 140), (14.5, 24, 10, 75)): prop('coconut_palm', (x, y, -8.5), a, h, tint=.35)
def eyes_really_shut(o):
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
        w = np.where(el > mid, np.clip((U + 24 - el) / 10, 0, 1), np.clip((el - (L - 10)) / 6, 0, 1)) * (head & front) * np.clip((80 - abs(az)) / 14, 0, 1); paint[H] = np.maximum(paint[H], w); ring[H] |= head & front & (el > U + 24) & (el < U + 34) & (abs(az) < 35)
        q = head & front & (abs(az) < 40) & (el <= mid) & (el > L - 6); print('LIDS', eye, 'rim', np.round(np.array(rim_) / r, 2).tolist(), 'r', round(float(r), 4), 'open', np.round(np.array(up) - np.array(lo)).tolist(), 'lower rim radius', np.round(rr[q].min() / r, 2) if q.any() else None, np.round(rr[q].max() / r, 2) if q.any() else None, 'upper lashes', int(ul.sum()), 'rise', np.round((el - U)[ul].max()) if ul.any() else None, 'out', np.round(rr[ul].max() / r, 2) if ul.any() else None, 'lower lashes', int(ll.sum()))
    at = o.data.attributes.new('lidpaint', 'FLOAT', 'POINT'); at.data.foreach_set('value', paint.astype('f'))
    m = next(m for m in o.data.materials if m.name.startswith('AvatarHead')); t = m.node_tree; p = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); s_ = p.inputs['Base Color'].links[0].from_socket
    while s_.node.type != 'TEX_IMAGE': s_ = next(i for i in s_.node.inputs if i.type == 'RGBA' and i.links).links[0].from_socket   # back to the face picture itself
    im = s_.node.image; W, h_ = im.size; px = np.empty(W * h_ * 4, 'f'); im.pixels.foreach_get(px); px = px.reshape(h_, W, 4); uv = o.data.uv_layers.active.data; C = [px[int(uv[l].uv[1] % 1 * (h_ - 1)), int(uv[l].uv[0] % 1 * (W - 1)), :3] for l in range(len(o.data.loops)) if ring[o.data.loops[l].vertex_index]]; col = np.median(np.array(C), axis=0); col = np.where(col <= .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4) * .9; print('LID SKIN', len(C), np.round(col, 3))
    ln = t.nodes.new('ShaderNodeAttribute'); ln.attribute_name = 'lidpaint'; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; fc = t.nodes.new('ShaderNodeMath'); fc.operation = 'MULTIPLY'; fc.inputs[1].default_value = .92; goes = [l.to_socket for l in s_.links]; t.links.new(ln.outputs['Fac'], fc.inputs[0]); t.links.new(fc.outputs[0], mx.inputs[0]); t.links.new(s_, mx.inputs[6]); mx.inputs[7].default_value = (*col.tolist(), 1)
    for g in goes: t.links.new(mx.outputs[2], g)
def s12():
    F.night(fog=.012, sky=.03); night_sky(); F.box('terrace-floor', (30, 16.6, .2), (0, -6.7, -.1), F.surface('concrete_floor', 2.2, (.42, .42, .42)), 0); town(); w = aged('ledge-wall', 'painted_plaster_wall', 1.7, (.60, .57, .50), .35, .6); F.box('ledge', (9, .595, .44), (0, .1225, .22), w, .02); F.box('parapet', (30, .2, .8), (0, 1.5, .4), aged('parapet-wall', 'painted_plaster_wall', 2.3, (.50, .49, .45), .5, .45), .02)
    m = bpy.data.materials.new('haze'); m.use_nodes = True; q = m.node_tree; q.nodes.clear(); o = q.nodes.new('ShaderNodeOutputMaterial'); v = q.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = .010; v.inputs['Color'].default_value = (.7, .8, 1, 1); v.inputs['Anisotropy'].default_value = .3; q.links.new(v.outputs[0], o.inputs['Volume']); F.box('haze', (90, 80, 16), (0, 30, 0), m, 0); s.eevee.volumetric_end = 75; s.eevee.volumetric_samples = 64
    e, rig, fm = F.person('father', (-.27, .10, 0), -14, 'm_sit_chair_breathe_01'); e2, r2, mm = F.person('meena', (1.47, .13, .5), 0, 'f_idle_breathe_02'); e2.rotation_euler = Euler((rad(-90), 0, rad(82)), 'XYZ'); asleep(r2); eyes_really_shut(mm)
    from mathutils.bvhtree import BVHTree
    P = lambda r_, n: r_.matrix_world @ r_.pose.bones['Bip01 ' + n].head
    def skin(o):
        """The person as they are posed at frame 1: points, a tree for finding surfaces, and which bone carries each point."""
        s.frame_set(3); s.frame_set(1); hold(1); arms(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); V = [ev.matrix_world @ v.co for v in m.vertices]; T = BVHTree.FromPolygons(V, [p.vertices[:] for p in m.polygons]); G = {g.index: g.name[6:] for g in o.vertex_groups}; B = [G[max(v.groups, key=lambda x: x.weight).group] if v.groups else '' for v in o.data.vertices]; ev.to_mesh_clear(); return V, T, B
    top = lambda T, x, y, z=2: (T.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)))[0] or Vector((0, 0, .44))).z
    bend(r2, Spine1=8, Spine2=10, Neck=6, Head=-4, L_Thigh=-6, L_Calf=22, R_Thigh=3, R_Calf=4, L_Foot=20, R_Foot=26); deg = BENDS[-1][1]
    LEAN.append((rig, lambda f: [('Spine', (1, 0, 0), -4), ('Spine1', (1, 0, 0), -7), ('Spine2', (1, 0, 0), -8), ('Spine1', (0, 1, 0), 3), ('Spine2', (0, 1, 0), 4), ('Spine2', (0, 0, 1), -7), ('Neck', (1, 0, 0), -12), ('Neck', (0, 0, 1), -10), ('Head', (0, 0, 1), -14), ('Head', (1, 0, 0), -14 + 1.2 * math.sin(f / 30)), ('Head', (0, 1, 0), 5)]))
    FV, FT, FB = skin(fm); knee = P(rig, 'R Calf').copy(); hip = P(rig, 'R Thigh').copy(); rest = hip.lerp(knee, .78) + Vector((-.03, 0, 0)); print('his thigh', [round(x, 2) for x in hip], [round(x, 2) for x in knee], 'top', round(top(FT, rest.x, rest.y, .75), 3), 'his head', [round(x, 2) for x in P(rig, 'Head')])
    lap = BVHTree.FromPolygons(FV, [p.vertices[:] for p in fm.data.polygons if all('Thigh' in FB[v] or 'Pelvis' in FB[v] for v in p.vertices)])
    lo, hi = -14, 74   # raises or lowers her upper back until the head just lies on his thigh
    for _ in range(7):
        a = (lo + hi) / 2; deg.update(Spine1=8 + a * .3, Spine2=10 + a * .35, Neck=6 + a * .35, Head=-4 - a * .4); V, T, B = skin(mm); pel = min(v.z for v, b in zip(V, B) if b in ('Pelvis', 'L Thigh', 'R Thigh')); H = [v for v, b in zip(V, B) if b == 'Head']; c = sum(H, Vector()) / len(H); move = Vector((rest.x - c.x, rest.y - c.y, .428 - pel)); e2.location += move
        gap = min([(v + move).z - q.z for v in H[::7] for q in [lap.ray_cast(Vector((v.x + move.x, v.y + move.y, 1.2)), Vector((0, 0, -1)))[0]] if q] or [9])
        if gap > -.03: hi = a
        else: lo = a
    V, T, B = skin(mm); print('LAP bend', round(a, 1), 'head over thigh', round(gap, 3), {k: round(min(v.z for v, b in zip(V, B) if b == k), 3) for k in ('Head', 'Spine2', 'Spine', 'Pelvis', 'L Calf', 'R Calf', 'L Foot', 'R Foot')})
    ins = lambda t_, vv: sum(1 for v in vv if (lambda q: q[0] and (v - q[0]).dot(q[1]) < -.01)(t_.find_nearest(v))); 
    near = min('LR', key=lambda q: P(r2, f'{q} UpperArm').y); far = 'LR'[near == 'L']; sh = P(r2, f'{near} UpperArm').copy(); sf = P(r2, f'{far} UpperArm').copy(); pv = P(r2, 'Pelvis').copy(); hd = P(r2, 'Head').copy(); ax = (pv - (sh + sf) / 2); ax.z = 0; ax.normalize(); si = Vector((-ax.y, ax.x, 0))   # ax: towards her feet, si: towards the parapet
    w1 = pv - ax * .13 - si * .06; w1.z = top(T, w1.x, w1.y) + .062; reach(r2, near, w1, -si * 1 - ax * .2 + Vector((0, 0, -.7)), si + ax * .35 + Vector((0, 0, -.12)), -ax + si * .35); grip(r2, near, (12, 16, 10), 6)
    w2 = pv + ax * .10 + si * .12; w2.z = top(T, w2.x, w2.y) + .03; reach(r2, far, w2, si + Vector((0, 0, -.9)), ax - si * .1 + Vector((0, 0, -.12)), -si - ax * .1); grip(r2, far, (14, 18, 12), 6)
    V, T, B = skin(mm); s1, el = P(r2, f'{near} UpperArm').copy(), P(r2, f'{near} Forearm').copy(); along = (el - s1).normalized(); ts = s1.lerp(el, .22) - si * .015; ts.z = top(T, ts.x, ts.y) + .034   # his hand holds her upper arm
    reach(rig, 'R', ts, (-.35, -1, -.35), along + Vector((0, 0, -.05)), si + Vector((0, 0, .45))); grip(rig, 'R', (18, 24, 16), 10)
    crown = max(H, key=lambda v: v.z) + move * 0; hc = sum([v for v, b in zip(V, B) if b == 'Head'], Vector()) / len(H); tl = hc - ax * .10 + si * .02; tl.z = top(T, tl.x, tl.y, hc.z + .3) + .036; g2 = reach(rig, 'L', tl - ax * .05, (-.8, .1, -.8), ax + Vector((0, 0, -.1)), -si); grip(rig, 'L', (10, 16, 10), 6)
    print('inside each other:', ins(FT, V), 'of', len(V), 'hands', [round(x, 2) for x in ts], [round(x, 2) for x in tl])
    prop('vintage_hurricane_lantern', (-1.0, .08, .44), 20, .33); fl = plain('flame', (1, .5, .16), glow=14); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.011, location=(-1.0, .08, .565)); fo = bpy.context.object; fo.data.materials.append(fl); fo.visible_shadow = False
    lit = [(F.light('POINT', (-1.0, -.09, .62), (0, 0, 0), WARM, 5, .03), 5), (F.light('SPOT', (-1.9, -1.3, .3), (.2, .1, .7), WARM, 85, .05, 70, 'lamp'), 85)]
    for f in range(1, N + 1):
        k = flicker(f); fo.scale = (1.05 - .1 * k, 1.05 - .1 * k, 2.2 * k ** 1.6); fo.keyframe_insert('scale', frame=f)
        for l, p in lit: l.data.energy = p * k; l.data.keyframe_insert('energy', frame=f)
    F.light('SPOT', (3.5, 22, 9), (0, 0, .8), COLD, 9000, .4, 50, 'moon'); F.light('SUN', (20, 0, 14), (0, 30, 0), COLD, .25, .02).data.volume_factor = 0; F.light('AREA', (-3, -2.5, 3), (0, 0, .7), COLD, 90, 1.5); rim((.6, 1.3, 2.3), (.4, .1, .7), 55, .8)
    shot((1.7, -2.85, 1.66), (.30, .2, .93), 41, 3.4, 3.5, (-.12, .3, -.04))
