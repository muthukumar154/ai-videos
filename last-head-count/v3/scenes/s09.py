"""s09: his hand closes round the bolt, strains, slips a little and lifts it out of its hooks.
The hand belongs to the bolt (its goal is parented to it). Each finger joint turns until the flesh touches the iron."""
G9 = {}; HALF = Vector((.25, .015, .015)); GX = .188
ease9 = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
def skin9(m, dirty=1.0):
    """Brown skin seen from very near: fine creases, uneven colour, a little dirt, no wax."""
    t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); L = t.links.new; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = G9['size']; L(t.nodes.new('ShaderNodeTexCoord').outputs['Generated'], mp.inputs[0]); g = mp.outputs[0]
    def noise_(scale, detail, lo, hi, a, z):
        n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; L(g, n.inputs['Vector']); r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = lo, hi, a, z; L(n.outputs[0], r.inputs[0]); return r.outputs[0]
    c = b.inputs['Base Color']; src = c.links[0].from_socket
    for fac, col in ((noise_(70, 5, .42, .72, 0, .55 * dirty), (.50, .40, .34, 1)), (noise_(400, 3, .45, .75, 0, .4), (.62, .50, .44, 1))):
        x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; L(fac, x.inputs[0]); L(src, x.inputs[6]); x.inputs[7].default_value = col; src = x.outputs[2]
    L(src, c); [t.links.remove(l) for l in list(b.inputs['Roughness'].links)]; L(noise_(260, 4, .3, .7, .5, .78), b.inputs['Roughness'])
    v = t.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 750; L(g, v.inputs['Vector']); old = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
    p = t.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .3; p.inputs['Distance'].default_value = .0006; L(v.outputs[0], p.inputs['Height']); old and L(old, p.inputs['Normal'])
    n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 230; n.inputs['Detail'].default_value = 5; L(g, n.inputs['Vector']); p2 = t.nodes.new('ShaderNodeBump'); p2.inputs['Strength'].default_value = .3; p2.inputs['Distance'].default_value = .0015; L(n.outputs[0], p2.inputs['Height']); L(p.outputs[0], p2.inputs['Normal']); L(p2.outputs[0], b.inputs['Normal'])
    b.inputs['Subsurface Weight'].default_value = .06; b.inputs['Specular IOR Level'].default_value = .32
def arm_only(body, rig, side='R'):
    """Only the arm is seen, so only the arm is kept, welded and rounded."""
    ids = {q.index for q in body.vertex_groups if q.name.startswith(f'Bip01 {side} ') and any(w in q.name for w in ('UpperArm', 'Forearm', 'Hand', 'Finger'))}; g = body.vertex_groups.new(name='seen'); me = body.data
    keep = [v.index for v in me.vertices if sum(x.weight for x in v.groups if x.group in ids) > .5]; g.add(keep, 1, 'REPLACE')
    a = me.attributes.get('custom_normal'); a and me.attributes.remove(a)
    for p in me.polygons: p.use_smooth = True
    k = 1 / (body.matrix_world.to_scale().x); m = body.modifiers.new('seen', 'MASK'); m.vertex_group = 'seen'; w = body.modifiers.new('weld', 'WELD'); w.merge_threshold = .0004 * k; c = body.modifiers.new('round', 'SUBSURF'); c.levels = c.render_levels = 2
    n = len(body.modifiers); body.modifiers.move(n - 2, 0); body.modifiers.move(n - 2, 0); print('ARM', len(keep), 'of', len(me.vertices), 'points, modifiers', [q.name for q in body.modifiers], 'scale', round(1 / k, 4), 'materials', [q.name for q in me.materials])
def radii(body, rig, side):
    T = rig.matrix_world.inverted() @ body.matrix_world; k = rig.matrix_world.to_scale().x; B = rig.data.bones; names = {q.index: q.name for q in body.vertex_groups}; D = {}
    for v in body.data.vertices:
        if not v.groups: continue
        n = names[max(v.groups, key=lambda x: x.weight).group]
        if f'{side} Finger' in n: b = B[n]; d = (b.tail_local - b.head_local).normalized() if not b.children else (b.children[0].head_local - b.head_local).normalized(); p = T @ v.co - b.head_local; D.setdefault(n, []).append((p - d * p.dot(d)).length * k)
    return {n[-2:].strip('r'): round(sorted(q)[len(q) * 6 // 10] * 1000, 1) for n, q in D.items()}
def gap9(p):
    """Distance from a world point to the iron, minus inside."""
    q = G9['bolt'].matrix_world.inverted() @ p; d = Vector([abs(a) - h for a, h in zip(q, HALF)]); o = Vector([max(0, x) for x in d]).length; return o if o else max(d)
def hold(f):
    bends(); g = G9['goal']; g.location = Vector((0, 0, 0)); up = bpy.context.view_layer.update; up()
    if 'at' not in G9:
        G9['at'] = Vector((GX + .02, -.09, 0)); rig = G9['rig']; b = rig.pose.bones; W = rig.matrix_world; BI = G9['bolt'].matrix_world
        for i in range(4):
            g.location = G9['at']; G9['mode'] = 'measure'; up(); arms(); a, c, palm = G9['frame']; I = BI.inverted(); r3 = I.to_3x3(); kn = I @ (sum((W @ b[f'Bip01 R Finger{n}'].head for n in '1234'), Vector()) / 4); a, palm = r3 @ a, r3 @ palm
            want = kn + a * .007 + palm * (.0185 + .015 * (abs(palm.y) + abs(palm.z))); miss = Vector((GX - want.x, -want.y, -want.z)); G9['at'] += miss
        print('HAND palm', [round(x, 2) for x in palm], 'fingers', [round(x, 2) for x in a], 'last miss mm', round(miss.length * 1000, 2)); G9['mode'] = 'solve'; g.location = G9['at']; up(); arms()
    away = 1 - ease9((f - 1) / 19); down = 1 - ease9((f - 15) / 8); q = G9['bolt'].matrix_world.to_quaternion().inverted()
    g.location = G9['at'] + q @ (Vector((.045, -.15, -.02)) * away + Vector((.0, -.012, .034)) * down + Vector((0, 0, .03)) * math.sin(math.pi * away)); G9['f'] = f; G9['mode'] = 'play'; up()
def pinches():
    """Takes the place of the key grip in this scene: the wrap."""
    up = bpy.context.view_layer.update; rig = G9['rig']; b = rig.pose.bones; W = rig.matrix_world; B = lambda n: b['Bip01 R Finger' + n]
    for q in b:
        if 'R Finger' in q.name: q.matrix_basis = Matrix()
    up(); Fo, Ha = b['Bip01 R Forearm'], b['Bip01 R Hand']; rest = lambda q: rig.data.bones[q.name].matrix_local.to_quaternion(); hm = Ha.matrix.copy(); ax_ = (Ha.head - Fo.head).normalized()   # the forearm turns with the hand, as two real bones do
    dq = hm.to_quaternion() @ rest(Ha).inverted() @ rest(Fo) @ Fo.matrix.to_quaternion().inverted(); tw_ = 2 * math.atan2(Vector(dq[1:]).dot(ax_), dq.w); tw_ = (tw_ + math.pi) % (2 * math.pi) - math.pi; G9['roll'] = math.degrees(tw_)
    Fo.matrix = Matrix.Translation(Fo.head) @ Matrix.Rotation(tw_ * .7, 4, ax_) @ Matrix.Translation(-Fo.head) @ Fo.matrix; up(); Ha.matrix = hm; up()
    a = (B('2').head - b['Bip01 R Hand'].head).normalized(); c = (B('1').head - B('4').head).normalized(); palm = c.cross(a).normalized(); flex = a.cross(palm).normalized(); R3 = W.to_3x3().normalized(); G9['frame'] = (R3 @ a, R3 @ c, R3 @ palm); JO = ('', '1', '2')
    if G9['mode'] == 'measure': return
    def tip(n): h1, h2 = B(n + '1').head, B(n + '2').head; return h2 + (h2 - h1) * .88
    def turn(n, j, v, ax): q = B(n + JO[j]); q.matrix = Matrix.Translation(q.head) @ Matrix.Rotation(rad(v), 4, ax) @ Matrix.Translation(-q.head) @ q.matrix; up()
    RAD = dict(zip('01234', ((.0115, .0105, .0095), (.0098, .009, .008), (.0098, .009, .008), (.0095, .0088, .0078), (.0086, .008, .0072))))
    def chain(n): h = [B(n + x).head.copy() for x in JO]; return h + [tip(n)]
    def thumb(v, pts, axes):
        q = [p.copy() for p in pts]; R_ = Quaternion(); out = []
        for j, turns in enumerate(axes):
            for ax, i in turns: s_ = Quaternion(R_ @ ax, rad(v[i])); R_ = s_ @ R_; q = q[:j + 1] + [q[j] + s_ @ (x - q[j]) for x in q[j + 1:]]; out.append((j, s_))
        return q, out
    if G9['mode'] == 'solve':
        S = G9['ang'] = {}
        for n in '1234':
            pts = chain(n); ax = [[(flex, 0)], [(flex, 1)], [(flex, 2)]]
            def fit_(v):   # skin on the iron everywhere: inside is punished hard, air a little
                q, _ = thumb(v, pts, ax); e = ((v[2] - .62 * v[1]) / 22) ** 2
                for j in range(3):
                    for k in range(1, 7):
                        d = (gap9(W @ q[j].lerp(q[j + 1], k / 6)) - RAD[n][j] + .001) * 1000; e += (9 if d < 0 else (.03, .12, .5)[j]) * d * d
                return e
            low, high = (-15, 5, 0), (75, 108, 80); v = min(([x, y, z] for x in range(-12, 60, 12) for y in range(20, 108, 15) for z in range(10, 80, 15)), key=fit_); best = fit_(v); st = 8
            while st > .2:
                hit = False
                for i in range(3):
                    for d in (st, -st):
                        z = v[:]; z[i] = min(high[i], max(low[i], z[i] + d)); m = fit_(z)
                        if m < best: v, best, hit = z, m, True
                if not hit: st /= 2
            for j in range(3): turn(n, j, v[j], flex)
            S[n] = v; print('starts', [round(x * 1000) for x in G9['bolt'].matrix_world.inverted() @ (W @ pts[0])], 'lengths', [round((pts[i + 1] - pts[i]).length * 1000 * W.to_scale().x) for i in range(3)], 'cost', round(best, 1), end=' ')
            print('WRAP finger', n, [round(x) for x in S[n]], 'ends in bolt space mm', [round(x * 1000) for x in G9['bolt'].matrix_world.inverted() @ (W @ tip(n))])
        T = chain('0'); k_ = 1 / W.to_scale().x; g0 = W.inverted() @ (G9['bolt'].matrix_world @ Vector((GX - .034, -.002, -.0245))); td = (T[1] - T[0]).normalized(); tf = td.cross((g0 - T[0]) - td * (g0 - T[0]).dot(td)).normalized(); tw = td.cross(tf); Hi = b['Bip01 R Hand'].matrix.to_3x3().normalized().inverted(); G9['hx'] = (Hi @ tw, Hi @ tf); A_ = [[(tw, 1), (tf, 0)], [(tf, 2)], [(tf, 3)]]; low, high, want = (-50, -45, -10, -10), (75, 45, 60, 70), (15, 0, 20, 25)
        def cost(v):
            q, _ = thumb(v, T, A_); e = ((q[3] - g0).length / k_ * 1000) ** 2 + sum(((x - w) / 25) ** 2 for x, w in zip(v, want))
            for j in range(3):
                for k in range(1, 7): e += 6 * max(0, (RAD['0'][j] - .001 - gap9(W @ q[j].lerp(q[j + 1], k / 6))) * 1000) ** 2
            return e
        v = min(([a_ + (b_ - a_) * f_ for a_, b_ in zip(low, high)] for f_ in (.3, .45, .6, .8)), key=cost); best = cost(v); st = 16
        while st > .1:
            hit = False
            for i in range(4):
                for d in (st, -st):
                    z = v[:]; z[i] = min(high[i], max(low[i], z[i] + d)); m = cost(z)
                    if m < best: v, best, hit = z, m, True
            if not hit: st /= 2
        S['0'] = v; q, _ = thumb(v, T, A_); I = G9['bolt'].matrix_world.inverted(); print('ROLL', round(G9['roll'])); print('WRAP thumb', [round(x) for x in v], 'cost', round(best, 1), 'bolt space mm', [[round(y * 1000) for y in I @ (W @ x)] for x in q], 'elbow', [round(x, 2) for x in W @ b['Bip01 R Forearm'].head], 'wrist', [round(x, 2) for x in W @ b['Bip01 R Hand'].head], 'flesh mm', radii(G9['body'], rig, 'R')); return
    f = G9['f']; S = G9['ang']; OPEN = ((8, 22, 14), (6, 20, 12), (8, 24, 14), (12, 28, 18))
    for i, n in enumerate('1234'):
        t = ease9((f - 17 - i * 1.3) / 9); squeeze = 1 + .015 * math.sin(f * 1.9 + i) * (28 < f < 64)
        for j in range(3): turn(n, j, (OPEN[i][j] * (1 - t) + S[n][j] * t) * (squeeze if j else 1), flex)
    t = ease9((f - 19) / 9); T = chain('0'); v = [x * (1 - t) + y * t for x, y in zip((-8, 0, 4, 6), S['0'])]
    # the thumb axes are kept relative to the hand, so they turn with it
    H = b['Bip01 R Hand'].matrix.to_3x3().normalized()
    tw, tf = H @ G9['hx'][0], H @ G9['hx'][1]
    for j, s_ in thumb(v, T, [[(tw, 1), (tf, 0)], [(tf, 2)], [(tf, 3)]])[1]: q = B('0' + JO[j]); q.matrix = Matrix.Translation(q.head) @ s_.to_matrix().to_4x4() @ Matrix.Translation(-q.head) @ q.matrix; up()
def s09():
    """His hand lifts the bolt."""
    F.gate(gap=.2); F.night(fog=.014); b = bpy.data.objects['bolt']; b.location = (0, -.066, 1.24); m = b.data.materials[0].copy(); b.data.materials[0] = m; nt = m.node_tree   # the rust must travel with the bolt
    for l in [l for l in nt.links if l.from_node.type == 'NEW_GEOMETRY']: nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'], l.to_socket)
    e, rig, body = F.person('selvam', (.28, -.62, 0), 12, 'm_idle_breathe_02', 40); loosen(rig, ['R Finger'])
    g = reach(rig, 'R', (0, 0, 0), (.35, -.5, -1), (-.36, .86, .40), (-1, -.36, -.06)); g.parent = b; G9.update(goal=g, bolt=b, rig=rig, body=body); G9['size'] = [max(v.co[i] for v in body.data.vertices) - min(v.co[i] for v in body.data.vertices) for i in range(3)]; print('SIZE', G9['size']); arm_only(body, rig)
    for m in {q for q in body.data.materials if q.name.startswith('AvatarBody')}: skin9(m)
    hook = F.surface('rusty_metal_02', .35, (.42, .42, .42), .6)
    for x in (-.125, .122): F.box('hook-low', (.024, .072, .005), (x, -.058, 1.2215), hook, .0015); F.box('hook-lip', (.024, .005, .03), (x, -.0925, 1.234), hook, .0015); F.box('hook-back', (.034, .004, .075), (x, -.027, 1.235), hook, .001)
    for f in range(1, N + 1):   # strain, the right end comes up, slips back, comes again, then the left end jumps free
        tilt = 5.2 * ease9((f - 33) / 12) - 2.3 * ease9((f - 45) / 2.2) + 4.6 * ease9((f - 49) / 8) - 5.0 * ease9((f - 57) / 7) + .25 * math.sin(f * 2.1) * (27 < f < 60); free = .085 * ease9((f - 56) / 17); jolt = .004 * math.exp(-(f - 57) / 2.5) * math.cos((f - 57) * 1.9) if f >= 57 else 0
        b.rotation_euler = (0, -rad(tilt), rad(.9 * ease9((f - 57) / 8))); b.location = (.006 * ease9((f - 57) / 12), -.066 - .012 * ease9((f - 58) / 12), 1.24 + .125 * math.sin(rad(max(0, tilt))) + free + jolt); b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
    F.light('SPOT', (-.5, 7.5, 4.4), (-.1, .9, 1.1), COLD, 2600, .15, 62); F.light('SPOT', (-.75, -1.0, 1.0), (.15, -.1, 1.25), (1, .76, .5), 38, .05, 50).data.volume_factor = 0; rim((.75, .5, 1.85), (.22, -.15, 1.25), 8, .3); shot((-.40, -.56, 1.42), (.15, -.09, 1.255), 50, .74, 4, (.03, .03, .06))
