"""s03: a village burial ground at dawn. Earth mounds are pushed open from below. Nobody is shown."""
def G(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    def put(s_, v):
        if hasattr(v, 'is_output'): t.links.new(v, s_)
        else: s_.default_value = (*v, 1) if s_.type == 'RGBA' and len(v) == 3 else v
    def n(kind, inp={}, out=0, **at):
        q = t.nodes.new('ShaderNode' + kind); [setattr(q, k, v) for k, v in at.items()]; [put(q.inputs[k], v) for k, v in inp.items()]; return q.outputs[out]
    n.M = lambda op, a, c=0: n('Math', {0: a, 1: c}, operation=op)
    n.mix = lambda f, a, c, how='MIX': n('Mix', {0: f, 6: a, 7: c}, 2, data_type='RGBA', blend_type=how)
    n.ramp = lambda x, a, c, lo=0., hi=1.: n('MapRange', {0: x, 1: a, 2: c, 3: lo, 4: hi}, interpolation_type='SMOOTHSTEP')
    n.noise = lambda v, sc, det=5., rough=.6: n('TexNoise', {'Vector': v, 'Scale': sc, 'Detail': det, 'Roughness': rough})
    n.scale = lambda v, k: n('Mapping', {0: v, 3: k})
    def pic(f, v, data=False):
        o = n('TexImage', {0: v}); q = o.node; q.image = bpy.data.images.load(f'{F.A}/surfaces/{f}.jpg', check_existing=True); q.projection = 'BOX'; q.projection_blend = .3
        if data: q.image.colorspace_settings.name = 'Non-Color'
        return o
    n.pic = pic; n.put = lambda k, v: put(b.inputs[k], v); return m, n
def earth(name, keys=None, clod=False, opens=None):
    """Red village soil. `fresh` marks dug earth (darker, damp, crumbly), `deep` the inside of the hole; both come in as the mound opens."""
    m, n = G(name)
    if clod: P = n('VectorMath', {0: n('TexCoord', {}, 3), 1: n('ObjectInfo', {}, 0)}, operation='ADD'); fresh = .85; deep = 0.
    else:
        on = n('Value'); mv = n('Value'); mv.default_value = 0   # the grain follows the soil as it breaks, so nothing stretches
        for f, v in opens or []: mv.default_value = v; mv.keyframe_insert('default_value', frame=f)
        P = n('Attribute', {}, 1, attribute_name='rest')
        if opens: P = n('Mix', {0: mv, 4: n('Attribute', {}, 1, attribute_name='rest0'), 5: P}, 1, data_type='VECTOR')
        on.default_value = 0
        for f, v in keys or []: on.default_value = v; on.keyframe_insert('default_value', frame=f)
        fr = n('Attribute', {}, 2, attribute_name='fresh'); fresh = n.M('ADD', n.M('MULTIPLY', fr, .3), n.M('MULTIPLY', n('Attribute', {}, 2, attribute_name='rim'), on)); deep = n.M('MULTIPLY', n('Attribute', {}, 2, attribute_name='deep'), on)
    a = n.pic('dirt_floor_col', n.scale(P, (.62,) * 3)); big = n.noise(P, .8, 6.); mid = n.noise(P, 7., 8., .7); fine = n.noise(P, 60., 6., .75)
    old = n.mix(1., a, n.mix(n.ramp(big, .35, .65), (.36, .285, .225), (.64, .53, .43)), 'MULTIPLY'); new = n.mix(n.ramp(mid, .3, .7), (.038, .025, .018), (.135, .086, .058)); new = n.mix(n.ramp(fine, .5, .72, 0., .5), new, (.21, .145, .10))
    c = n.mix(n('Clamp', {0: n.M('ADD', fresh, n.M('MULTIPLY', n.M('SUBTRACT', mid, .5), n.M('MULTIPLY', fresh, 1.2)))}), old, new); c = n.mix(deep, c, (.003, .002, .0015)); n.put('Base Color', c); n.put('Roughness', .95); n.put('Specular IOR Level', .15)
    n.put('Normal', n('Bump', {0: .9, 1: .022, 'Height': n.M('ADD', n.M('MULTIPLY', a, .35), n.M('ADD', n.M('MULTIPLY', mid, .5), n.M('ADD', n.M('MULTIPLY', fine, .35), n.M('MULTIPLY', n.noise(P, 24., 8., .75), .7))))})); return m
def old_stone():
    m, n = G('grave-stone'); P = n('NewGeometry'); L = n('TexCoord', {}, 3); r = n('ObjectInfo', {}, 5); z = n('SeparateXYZ', {0: L}, 2); k = n.noise(P, 5., 9., .7); lich = n.noise(P, 13., 5.); c = n.mix(1., n.pic('concrete_floor_col', n.scale(P, (1.3,) * 3)), n.mix(r, (.34, .30, .26), (.62, .58, .52)), 'MULTIPLY')
    c = n.mix(n.ramp(k, .42, .72, 0., n.M('MULTIPLY', r, .55)), c, (.50, .49, .44)); c = n.mix(n.M('MULTIPLY', n.ramp(n.M('ADD', lich, n.M('MULTIPLY', n.M('SUBTRACT', k, .5), .8)), .5, .78), .6), c, (.052, .055, .040)); c = n.mix(n.ramp(n.M('ADD', z, n.M('MULTIPLY', n.M('SUBTRACT', k, .5), .6)), .05, .38, .85, 0.), c, (.13, .072, .045))
    n.put('Base Color', c); n.put('Roughness', .92); n.put('Normal', n('Bump', {0: .9, 1: .02, 'Height': n.M('ADD', k, n.M('MULTIPLY', n.noise(P, 55.), .3))})); return m
def simple(name, a, b_, sc=8., rough=.9, sub=0):
    m, n = G(name); q = n('VectorMath', {0: n('TexCoord', {}, 3), 1: n('ObjectInfo', {}, 0)}, operation='ADD'); r = n('ObjectInfo', {}, 5); n.put('Base Color', n.mix(n('Clamp', {0: n.M('ADD', n.ramp(n.noise(q, sc), .35, .65, 0., .7), n.M('MULTIPLY', r, .4))}), a, b_)); n.put('Roughness', rough); n.put('Specular IOR Level', .2)
    if sub: n.put('Subsurface Weight', sub)
    return m
def mesh(name, V, Q, mat, link=True, smooth=True, **at):
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], Q); m.materials.append(mat); m.polygons.foreach_set('use_smooth', [smooth] * len(m.polygons))
    for k, v in at.items():
        if k.startswith('rest'): m.attributes.new(k, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', [c for p in v for c in p])
        else: m.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', v)
    return put(m) if link else m
def put(m, at=(0, 0, 0), rot=(0, 0, 0), k=1.0):
    o = bpy.data.objects.new(m.name, m); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = rot; o.scale = (k,) * 3 if isinstance(k, (int, float)) else k; return o
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def ground(x, y): return .10 * noise.noise((x * .33, y * .33, 1)) + .035 * noise.noise((x * 1.2, y * 1.2, 4)) + .012 * noise.noise((x * 4.5, y * 4.5, 7)) + .005 * noise.noise((x * 15, y * 15, 2))
class Mound:
    def __init__(o, i, x, y, w, l, h, turn, live): o.i, o.x, o.y, o.w, o.l, o.h, o.a, o.live = i, x, y, w, l, h, rad(turn), live
    def uv(o, x, y): dx, dy = x - o.x, y - o.y; c, s_ = math.cos(o.a), math.sin(o.a); return (dx * c + dy * s_) / o.w, (-dx * s_ + dy * c) / o.l
    def xy(o, u, v): c, s_ = math.cos(o.a), math.sin(o.a); a, b = u * o.w, v * o.l; return o.x + a * c - b * s_, o.y + a * s_ + b * c
    def r(o, x, y): u, v = o.uv(x, y); return (abs(u) ** 2.4 + abs(v) ** 2.8) ** (1 / 2.6) + .16 * noise.noise((x * 1.9, y * 1.9, o.i * 3.7)) + .05 * noise.noise((x * 7, y * 7, o.i))
    def before(o, x, y):
        r = o.r(x, y); d = noise.voronoi((x * 6, y * 6, o.i))[0]; return ground(x, y) + (o.h * (1 - r * r) ** .75 if r < 1 else -.25 * (r - 1)) + (.03 * noise.noise((x * 3, y * 3, 9 + o.i)) + .022 * (.5 - d[0]) + .010 * noise.noise((x * 18, y * 18, 3))) * sm(1.12, .8, r)
    def heave(o, x, y):
        r = o.r(x, y); q = Vector((x * 5.2, y * 5.2, o.i * 2.)) + noise.noise_vector((x * 6, y * 6, 1)) * .35; d, p = noise.voronoi(q); lift = noise.cell(p[0] * 7.3); k = sm(.85, .25, r); return k * (.10 + .10 * abs(lift) + .030 * noise.noise((x * 13, y * 13, o.i)) + .020 * noise.noise((x * 29, y * 29, o.i))) - .11 * sm(.13, .0, d[1] - d[0]) * sm(.95, .5, r)
    def after(o, x, y):
        r = o.r(x, y); u, v = o.uv(x, y); an = math.atan2(v, u); rh = .56 + .13 * noise.noise((math.cos(an) * 1.6, math.sin(an) * 1.6, o.i * 5.)) + .07 * noise.noise((x * 9, y * 9, o.i * 2.))
        q = Vector((x * 8, y * 8, o.i * 4.)) + noise.noise_vector((x * 10, y * 10, 5)) * .4; d, p = noise.voronoi(q); ce = noise.cell_vector(p[0] * 5.1); d2 = noise.voronoi((x * 21, y * 21, o.i * 6.))[0]; lump = .022 * sm(.0, .35, d2[1] - d2[0]) + .012 * noise.noise((x * 31, y * 31, 4)) + (.012 + .045 * abs(ce[0])) * sm(.0, .28, d[1] - d[0]) + .026 * ((q - p[0]).x * ce[1] + (q - p[0]).y * ce[2]); side = .5 + .5 * math.sin(an); throw = (.3 + .75 * side) * (1 + .7 * noise.noise((math.cos(an) * 1.1, math.sin(an) * 1.1, o.i * 9.)))
        z = ground(x, y) + (o.h * (1 - min(1, r) ** 2) ** .75 if r < 1 else -.25 * (r - 1)) * (.38 + .25 * side) + throw * .17 * math.exp(-((r - rh - .16) / .24) ** 2) + (lump + .012 * noise.noise((x * 24, y * 24, 6))) * sm(1.3, .95, r)
        hole = sm(rh + .015, rh - .13, r + .05 * noise.noise((x * 13, y * 13, 8))); return z * (1 - hole) + (ground(x, y) - .8 + .1 * noise.noise((x * 5, y * 5, 2))) * hole, hole, rh, r
def s03():
    """Graves pushed open from below. Only the ground moves, nobody is shown."""
    sky((.34, .42, .56), .4, .014, (.98, .86, .78)); t = s.world.node_tree; bg = next(q for q in t.nodes if q.type == 'BACKGROUND')   # dawn: warm at the horizon, cold above
    tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); rp = t.nodes.new('ShaderNodeValToRGB'); t.links.new(tc.outputs[0], sp.inputs[0]); t.links.new(sp.outputs[2], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.80, .53, .37, 1); e[1].position = .75; e[1].color = (.10, .16, .30, 1)
    for p, c in ((.09, (.62, .47, .39, 1)), (.24, (.40, .37, .39, 1))): e.new(p).color = c
    bg.inputs[1].default_value = .62
    MO = [Mound(*q) for q in ((0, -1.0, 1.55, .60, 1.12, .36, 7, 1), (1, 1.15, 2.75, .56, 1.08, .33, -6, 2), (2, -2.75, 4.7, .6, 1.1, .3, 3, 0), (3, .05, 5.9, .58, 1.1, .36, 10, 3), (4, 3.05, 5.6, .52, .95, .26, -11, 0), (5, -1.75, 8.9, .6, 1.1, .32, -4, 0), (6, 1.9, 9.4, .55, 1.1, .3, 5, 0), (7, 4.9, 9.7, .6, 1.1, .34, -3, 0), (8, -4.9, 8.4, .6, 1.1, .3, 8, 0), (9, .2, 13, .6, 1.1, .3, 0, 0), (10, -3.8, 13.2, .6, 1.1, .36, 6, 0), (11, 3.7, 14, .6, 1.1, .3, -8, 0))]
    START = {1: 22, 2: 52, 3: 74}; soil = earth('soil')
    # the field: fine near the camera, coarse far away
    def axis(a, lo, hi, b, d=.04):
        L = [lo]
        while L[-1] < hi: L.append(L[-1] + d)
        g = d
        while L[-1] < b: g *= 1.13; L.append(L[-1] + g)
        g = d; H = [lo]
        while H[-1] > a: g *= 1.13; H.append(H[-1] - g)
        return H[:0:-1] + L
    X, Y = axis(-34, -3.4, 3.6, 34), axis(-4, -1.2, 7.5, 60); k = len(X); V = [(x, y, ground(x, y) + (.5 * noise.noise((x * .09, y * .09, 3)) * sm(12, 30, y))) for y in Y for x in X]; Q = []
    inside = lambda x, y: any(abs(x - m.x) < 1 and abs(y - m.y) < 1.5 and m.r(x, y) < .8 for m in MO)
    for j in range(len(Y) - 1):
        for i in range(k - 1):
            if not inside((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2): a = j * k + i; Q.append((a, a + 1, a + k + 1, a + k))
    fr = [.35 * sm(1.6, 1.0, min(m.r(x, y) for m in MO)) if y < 16 and abs(x) < 7 else 0. for x, y, z in V]; mesh('field', V, Q, soil, rest=V, fresh=fr, deep=[0.] * len(V))
    for m in MO:
        st = START.get(m.live); OP = [(1, 0), (st + 23, 0), (st + 28, .16), (st + 36, .22), (st + 41, .72), (st + 46, .93), (st + 62, 1)] if st else []; mat = earth(f'soil{m.i}', [(st + 23, 0), (st + 42, 1)], opens=OP) if st else soil; d = .017 if m.y < 3.5 else .026 if m.y < 7 else .05; nu, nv = int(2.8 * m.w / d), int(2.8 * m.l / d); P = [m.xy(-1.4 + 2.8 * i / nu, -1.4 + 2.8 * j / nv) for j in range(nv + 1) for i in range(nu + 1)]; B = [(x, y, m.before(x, y)) for x, y in P]
        Q = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        if not st: mesh(f'mound{m.i}', B, Q, mat, rest=B, fresh=[.45 * sm(1.15, .8, m.r(x, y)) for x, y in P], deep=[0.] * len(B)); continue
        A_ = [m.after(x, y) for x, y in P]; H = [m.heave(x, y) for x, y in P]; o = mesh(f'mound{m.i}', B, Q, mat, rest=[(x, y, a[0]) for (x, y), a in zip(P, A_)], rest0=B, fresh=[.45 * sm(1.15, .8, a[3]) for a in A_], rim=[sm(a[2] + .40, a[2] + .06, a[3] + .16 * noise.noise((x * 8, y * 8, 5))) for (x, y), a in zip(P, A_)], deep=[sm(.0, .24, a[1]) for a in A_])
        o.shape_key_add(name='Basis'); h_ = o.shape_key_add(name='heave'); op = o.shape_key_add(name='open'); h_.data.foreach_set('co', [c for b, h in zip(B, H) for c in (b[0], b[1], b[2] + h)]); 
        def wall_(b, a):   # the torn side of the hole: roots and ledges, not a smooth curtain
            k = min(1, a[1] * 6) * min(1, (1 - a[1]) * 6); q = noise.noise_vector((b[0] * 4, b[1] * 4, a[0] * 14)) * .13 + noise.noise_vector((b[0] * 16, b[1] * 16, a[0] * 34)) * .035; return (b[0] + q.x * k, b[1] + q.y * k, a[0] + q.z * k * .8)
        op.data.foreach_set('co', [c for b, a in zip(B, A_) for c in wall_(b, a)])
        for f, v in ((1, 0), (st, 0), (st + 4, .38), (st + 9, .26), (st + 20, .32), (st + 25, .85), (st + 30, .68), (st + 37, 1), (st + 46, .15)): h_.value = v; h_.keyframe_insert('value', frame=f)
        for f, v in OP: op.value = v; op.keyframe_insert('value', frame=f)
        fc = {c.data_path: c for c in curves(o.data.shape_keys)}; m.now = lambda x, y, z1, f, m=m, a=fc['key_blocks["heave"].value'], b=fc['key_blocks["open"].value']: (lambda z0: z0 + a.evaluate(f) * m.heave(x, y) + b.evaluate(f) * (z1 - z0))(m.before(x, y))
    # crumbs and lumps of earth
    cl = earth('clod', clod=True); C = []
    for q in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.object; me = o.data; bpy.data.objects.remove(o); st = Vector((1, R.uniform(.6, .95), R.uniform(.5, .8)))
        for v in me.vertices: p = v.co.copy(); d = noise.voronoi(p * 1.5 + Vector((q * 9, 0, 0)))[0]; v.co = Vector(a * b for a, b in zip(p, st)) * (.80 + .28 * (d[1] - d[0]) + .30 * noise.noise(p * 2.3 + Vector((0, q * 7, 0))) + .14 * noise.noise(p * 6 + Vector((0, 0, q))))
        me.materials.append(cl); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); C.append(me)
    size = lambda big=.05: min(big, .006 / max(.02, R.random()) ** .62); spin = lambda: tuple(R.uniform(0, 6.3) for _ in range(3))
    top = lambda x, y: max([ground(x, y)] + [(m.after(x, y)[0] if m.live else m.before(x, y)) for m in MO if abs(x - m.x) < 1.1 and abs(y - m.y) < 1.8])
    for m in MO[:9]:
        for _ in range(110 if m.y < 7 else 40):
            an = R.uniform(0, 6.283); q = R.uniform(1.0, 1.0 + .75 * R.random() ** .7); x, y = m.xy(q * math.cos(an) * 1.08, q * math.sin(an))
            if not m.live or m.r(x, y) > 1.1: r = size(.035); put(R.choice(C), (x, y, top(x, y) + r * .25), spin(), r)
    for m in MO:
        if not m.live: continue
        st = START[m.live]
        for _ in range(170):   # thrown up, falls, rolls a little, lies still
            r = size(.055); u, v = R.uniform(-.55, .55), R.uniform(-.55, .55); x, y = m.xy(u, v); q0 = st + R.choice([1, 2, 3, 22, 23, 24, 25, 34, 36, 37, 38, 39, 40, 41, 42]) ; late = q0 > st + 30; an = math.atan2(v * m.l, u * m.w) + m.a + R.uniform(-.5, .5); sp_ = R.uniform(.35, 1.25) * (1.25 if late else .8); vz = R.uniform(.5, 2.0) * (1.1 if late else .65); z = m.before(x, y) + .10; o = put(R.choice(C), (x, y, z - .16), spin(), r); o.keyframe_insert('location', frame=q0 - 1); o.keyframe_insert('rotation_euler', frame=q0 - 1); vx, vy = sp_ * math.cos(an), sp_ * math.sin(an); w = [R.uniform(-.5, .5) for _ in range(3)]; f = q0; air = True; pz = z
            while f <= min(N, q0 + 34):
                x += vx / 24; y += vy / 24; g_ = (m.after(x, y)[0] if m.r(x, y) < .8 else top(x, y)) + r * .15
                if air:
                    pz += vz / 24; vz -= 9.8 / 24
                    if pz <= g_ and vz < 0:
                        hl = m.after(x, y)[1] if m.r(x, y) < .8 else 0
                        if .003 < hl < .97: pz = g_; vx = vy = 0; x += (m.x - x) * .14; y += (m.y - y) * .14   # on the edge: it tips back into the hole
                        else:
                            air = False; pz = g_
                            if hl: vx = vy = 0
                if not air: pz = g_; vx *= .78; vy *= .78; w = [a * .8 for a in w]
                o.location = (x, y, pz); o.rotation_euler = [a + b for a, b in zip(o.rotation_euler, w)]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); f += 1
                if not air and abs(vx) + abs(vy) < .02: break
        for _ in range(230):   # (keeps the dice in step, so grass and flowers stay where they were approved)
            size(); an = R.uniform(0, 6.283); q = R.uniform(.62, 1.12); x, y = m.xy(q * math.cos(an), q * math.sin(an))
            if m.after(x, y)[1] <= .05: R.choice(C); spin(); R.randint(23, 36); R.randint(42, 47)
        D = random.Random(70 + m.i); laid = []
        for _ in range(420):   # lumps that ride up with the breaking earth and stay half sunk in the rim
            r = min(.06, .011 / max(.03, D.random()) ** .55); an = D.uniform(0, 6.283); q = D.uniform(.58, 1.0); x, y = m.xy(q * math.cos(an), q * math.sin(an)); z1, hole, *_ = m.after(x, y)
            if hole > .003 or any((x - a) ** 2 + (y - b) ** 2 < (.95 * (r + c)) ** 2 for a, b, c in laid): continue
            laid.append((x, y, r)); o = put(D.choice(C), (x, y, 0), (D.uniform(-.35, .35), D.uniform(-.35, .35), D.uniform(0, 6.3)), (r * 1.1, r * 1.1, r * .75)); f0 = st + D.randint(13, 27)
            for f in range(f0, min(N, st + 62) + 3, 2): o.location.z = m.now(x, y, z1, f) - r * .12 - (r * 1.4 + .02) * (1 - sm(0, 9, f - f0)); o.keyframe_insert('location', index=2, frame=f)
        # a breath of dust where the ground gives way
        dm = bpy.data.materials.new(f'dust{m.i}'); dm.use_nodes = True; dt = dm.node_tree; dt.nodes.clear(); nd = lambda k, **at: (lambda q: ([setattr(q, a, b) for a, b in at.items()], q)[1])(dt.nodes.new('ShaderNode' + k)); L_ = dt.links.new
        ou = nd('OutputMaterial'); vo = nd('VolumePrincipled'); vo.inputs['Color'].default_value = (.72, .52, .38, 1); vo.inputs['Anisotropy'].default_value = .3; L_(vo.outputs[0], ou.inputs['Volume']); tc_ = nd('TexCoord'); le = nd('VectorMath', operation='LENGTH'); L_(tc_.outputs[3], le.inputs[0]); fa = nd('MapRange', interpolation_type='SMOOTHSTEP'); L_(le.outputs[1], fa.inputs[0]); fa.inputs[1].default_value, fa.inputs[2].default_value, fa.inputs[3].default_value, fa.inputs[4].default_value = .15, .98, 1, 0
        nz = nd('TexNoise', noise_dimensions='4D'); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 4; L_(tc_.outputs[3], nz.inputs['Vector']); wi = nz.inputs['W']; nr = nd('MapRange'); L_(nz.outputs[0], nr.inputs[0]); nr.inputs[1].default_value, nr.inputs[2].default_value = .42, .72; m1 = nd('Math', operation='MULTIPLY'); L_(fa.outputs[0], m1.inputs[0]); L_(nr.outputs[0], m1.inputs[1]); m2 = nd('Math', operation='MULTIPLY'); L_(m1.outputs[0], m2.inputs[0]); L_(m2.outputs[0], vo.inputs['Density'])
        for f, v in ((st, 0), (st + 5, .25), (st + 20, .12), (st + 27, .55), (st + 35, .5), (st + 43, 1.3), (st + 60, .7), (st + 95, .15)): m2.inputs[1].default_value = v; m2.inputs[1].keyframe_insert('default_value', frame=f)
        for f, v in ((st, 0), (st + 95, 1.6)): wi.default_value = v; wi.keyframe_insert('default_value', frame=f)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(m.x, m.y, .45)); o = bpy.context.object; o.name = 'dust'; o.data.materials.append(dm); key(o, 'scale', [(st, (.7, 1.0, .45)), (st + 45, (.95, 1.3, .7)), (st + 95, (1.3, 1.6, .95))]); key(o, 'location', [(st, (m.x, m.y, .4)), (st + 95, (m.x + .25, m.y, .75))])
    # old stones, none alike
    stone = old_stone()
    def slab(kind, w, h, th, at, rot, seed):
        nx, nz, ny = 22, 30, 5; V, Q, ix = [], [], {}
        tops = dict(round=lambda a: 1 - .34 * abs(a) ** 2.6, point=lambda a: 1 - .42 * abs(a) ** 1.15, broken=lambda a: .78 + .15 * a - .10 * max(0, a - .6) + .09 * noise.noise((a * 2, seed, 0)) + .02 * noise.noise((a * 11, seed, 1)), rough=lambda a: .92 - .25 * a * a + .16 * noise.noise((a * 2, seed, 4)), stump=lambda a: .6 - .22 * a + .16 * noise.noise((a * 5, seed, 2)))[kind]
        def vert(i, j, l):
            if (i, j, l) not in ix:
                a = 2 * i / nx - 1; b = j / nz; c = 2 * l / ny - 1; ed = max(abs(a), 0) ** 10; tp = b ** 12; x = a * w / 2 * (1 - .05 * abs(c) ** 3) * (1 + .05 * noise.noise((seed, b * 3, a > 0))); z = b * h * tops(a) * (1 - .015 * abs(c) ** 3); y = c * th / 2 * (1 - .28 * ed) * (1 - .25 * tp); p = Vector((x, y, z)); p += noise.noise_vector(p * 7 + Vector((seed * 5, 0, 0))) * .014 + noise.noise_vector(p * 26 + Vector((seed * 3, 0, 0))) * .005; ix[i, j, l] = len(V); V.append(p)
            return ix[i, j, l]
        for i in range(nx):
            for j in range(nz): Q.append((vert(i, j, 0), vert(i + 1, j, 0), vert(i + 1, j + 1, 0), vert(i, j + 1, 0))); Q.append((vert(i, j, ny), vert(i, j + 1, ny), vert(i + 1, j + 1, ny), vert(i + 1, j, ny)))
        for l in range(ny):
            for j in range(nz): Q.append((vert(0, j, l), vert(0, j + 1, l), vert(0, j + 1, l + 1), vert(0, j, l + 1))); Q.append((vert(nx, j, l), vert(nx, j, l + 1), vert(nx, j + 1, l + 1), vert(nx, j + 1, l)))
            for i in range(nx): Q.append((vert(i, nz, l), vert(i + 1, nz, l), vert(i + 1, nz, l + 1), vert(i, nz, l + 1)))
        o = mesh('stone', V, Q, stone); o.location = at; o.rotation_euler = tuple(rad(a) for a in rot); return o
    ST = [('round', .50, .92, .11, (-9, 7, 10)), ('broken', .54, .80, .10, (6, -11, -14)), ('rough', .36, .62, .2, (-4, 9, 25)), ('point', .42, .95, .12, (-13, -5, 8)), ('stump', .5, .7, .13, (5, 6, -16)), ('broken', .46, .9, .1, (-7, 10, 5)), ('round', .44, .8, .12, (11, -8, 12)), ('rough', .4, .9, .18, (-3, 12, -20)), ('point', .5, .85, .11, (6, -14, 18)), ('stump', .5, .8, .12, (0, 5, 0)), ('round', .5, .9, .1, (-6, 8, 9)), ('rough', .45, .8, .2, (4, -9, 0))]
    for m, (kd, w, h, th, ro) in zip(MO, ST): x, y = m.xy(R.uniform(-.12, .12), 1.22); slab(kd, w, h + .14, th, (x, y, ground(x, y) - .14), ro, m.i + 1.5)
    slab('broken', .5, .42, .1, (1.62, 3.55, ground(1.62, 3.55) + .03), (-84, 6, 40), 31)   # the piece that broke off lies in the grass
    # dry grass
    T = []; dry = simple('dry-grass', (.30, .215, .10), (.12, .085, .045), 5., .85)
    for q in range(6):
        V, Q = [], []
        for b in range(R.randint(34, 60)):
            a = R.uniform(0, 6.283); r0 = .05 * R.random() ** .5; h = R.uniform(.07, .30); ln = R.uniform(.1, .75) * h; w = R.uniform(.0012, .0028); px, py = r0 * math.cos(a), r0 * math.sin(a); a += R.uniform(-.6, .6); dx, dy = math.cos(a), math.sin(a); base = len(V)
            for j in range(5): u = j / 4; ww = w * (1 - u * .85); d = ln * u ** 1.8; z = h * u * (1 - .28 * u * u) - .01; V += [(px + dx * d - dy * ww, py + dy * d + dx * ww, z), (px + dx * d + dy * ww, py + dy * d - dx * ww, z)]
            Q += [(base + 2 * j, base + 2 * j + 1, base + 2 * j + 3, base + 2 * j + 2) for j in range(4)]
        T.append(mesh(f'tuft{q}', V, Q, dry, False))
    done = 0
    while done < 560:
        y = -1.3 + 17 * R.random() ** 1.5; x = R.uniform(-1, 1) * (1.8 + (y + 1.9) * .75)
        if noise.noise((x * .8, y * .8, 12)) + .25 * R.random() < .02 and R.random() < .85: continue
        if any(m.r(x, y) < 1.12 for m in MO): continue
        o = put(R.choice(T), (x, y, ground(x, y)), (0, 0, R.uniform(0, 6.3)), R.uniform(.5, 1.15)); done += 1
        if y < 7:
            ph = R.uniform(0, 6)
            for f in range(1, N + 12, 12): o.rotation_euler[0] = .05 * math.sin(f * .09 + ph + x); o.keyframe_insert('rotation_euler', index=0, frame=f)
    # withered marigold garlands
    MG = []
    for q, (a, b) in enumerate((((.50, .17, .015), (.22, .075, .015)), ((.52, .29, .03), (.24, .11, .02)), ((.15, .06, .02), (.07, .03, .015)))):
        mt = simple(f'marigold{q}', a, b, 60., .8, .1); V, Q = [], []
        for ring in range(6):
            el = rad(8 + ring * 15); cnt = 15 - ring * 2
            for p in range(cnt): an = 6.283 * p / cnt + ring * .5 + R.uniform(-.15, .15); l = R.uniform(.8, 1.1) * (1 - ring * .06); c, s_ = math.cos(an), math.sin(an); e_ = el + R.uniform(-.2, .2); wd = .24; i0 = len(V); tip = Vector((c * math.cos(e_), s_ * math.cos(e_), math.sin(e_) * .8)) * l; sd = Vector((-s_, c, 0)) * wd; mid_ = tip * .6 + Vector((0, 0, -.05)); V += [tip * .1, mid_ - sd, tip - sd * .75 + Vector((0, 0, -.12 * R.random())), tip * 1.02, tip + sd * .75 + Vector((0, 0, -.12 * R.random())), mid_ + sd]; Q += [(i0, i0 + 1, i0 + 2, i0 + 3), (i0, i0 + 3, i0 + 4, i0 + 5)]
        MG.append(mesh(f'flower{q}', V, Q, mt, False))
    def garland(pts, n_=46):
        P = [Vector(p) for p in pts]; L = [0]
        for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
        for i in range(n_):
            if R.random() < .06: continue
            d = L[-1] * i / (n_ - 1); j = max(0, min(len(P) - 2, next((q for q in range(len(L) - 1) if L[q + 1] >= d), len(P) - 2))); p = P[j].lerp(P[j + 1], (d - L[j]) / max(1e-6, L[j + 1] - L[j])); put(R.choice(MG), p + Vector((R.uniform(-.006, .006), R.uniform(-.006, .006), 0)), spin(), R.uniform(.017, .027))
    def lay(cx, cy, rx0, ry0, turn, a0=0., a1=6.0): return [(lambda x, y: (x, y, top(x, y) + .014))(cx + rx * math.cos(a) * math.cos(turn) - ry * math.sin(a) * math.sin(turn) + .03 * noise.noise((a * 2, cx, 0)), cy + rx * math.cos(a) * math.sin(turn) + ry * math.sin(a) * math.cos(turn) + .03 * noise.noise((a * 2, cy, 5))) for a, rx, ry in ((lambda a: (a, rx0 * (1 + .9 * noise.noise((a * .9, cx, 2))), ry0 * (1 + .9 * noise.noise((a * .9, cy, 6)))))(a0 + (a1 - a0) * i / 60) for i in range(61))]
    garland(lay(.10, 1.5, .24, .13, .5, .3, 5.0), 50); garland(lay(3.0, 4.9, .25, .3, 0), 50); garland(lay(-2.65, 4.2, .24, .33, .2, .4, 5.2), 46); garland(lay(1.75, 1.25, .3, .1, -.4, 0, 3.6), 30)
    # a scrap of white cloth, half under the soil
    cw, n = G('shroud-cloth'); L = n('TexCoord', {}, 2); q = n('TexCoord', {}, 3); k = n.noise(q, 6., 6.); wv = n.M('ADD', n('TexWave', {0: L, 1: 90.}, bands_direction='X'), n('TexWave', {0: L, 1: 90.}, bands_direction='Y')); n.put('Base Color', n.mix(n.ramp(k, .42, .66, 0., .75), (.36, .285, .20), (.13, .085, .055))); n.put('Roughness', 1.); n.put('Specular IOR Level', .05); n.put('Normal', n('Bump', {0: .4, 1: .002, 'Height': wv}))
    V, Q, n1, n2 = [], [], 70, 46
    for j in range(n2 + 1):
        for i in range(n1 + 1):
            u, v = i / n1, j / n2; a, b = (u - .5) * .70, (v - .5) * .44 * (1 - .25 * u); w = .05 * noise.noise((u * 2, v * 2, 3)); x, y = .72 + a * .85 - b * .5 + w, 1.02 + a * .5 + b * .85 + w * .6; fold = max(0, 1 - abs(noise.noise((u * 1.1 + 3, v * 3.4 - u * 1.2, 8))) * 5) ** 2 + .35 * max(0, 1 - abs(noise.noise((u * 2.6, v * 6 + u * 2.5, 3))) * 5) ** 2; z = max(top(x, y), ground(x, y)) + .008 + .036 * fold * sm(0, .3, u + .12) * sm(0, .16, v) * sm(1, .84, v) * sm(1.02, .8, u) + .003 * noise.noise((u * 14, v * 11, 1)) - .05 * sm(.16, 0, u + .06 * noise.noise((v * 9, 0, 0))); V.append((x, y, z))
    for j in range(n2):
        for i in range(n1):
            if (i > n1 - 3 or j < 1) and noise.noise((i * .35, j * .35, 2)) > .02: continue
            a = j * (n1 + 1) + i; Q.append((a, a + 1, a + n1 + 2, a + n1 + 1))
    o = mesh('cloth', V, Q, cw); uv = o.data.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', ((l.vertex_index % (n1 + 1)) / n1, (l.vertex_index // (n1 + 1)) / n2 * .6)) for l in o.data.loops]; o.shape_key_add(name='Basis'); w_ = o.shape_key_add(name='wind')
    for i, v in enumerate(o.data.vertices): u, q = (i % (n1 + 1)) / n1, (i // (n1 + 1)) / n2; w_.data[i].co.z += .035 * sm(.6, 1, u) * (.5 + noise.noise((u * 5, q * 5, 4)))
    for f in range(1, N + 9, 8): w_.value = .35 + .35 * math.sin(f * .21) + .2 * math.sin(f * .47); w_.keyframe_insert('value', frame=f)
    # a broken clay water pot, left as is the custom
    clay = simple('clay', (.24, .085, .04), (.10, .045, .028), 9.); pr = [(0.02, 0), (.07, .005), (.115, .04), (.135, .09), (.125, .14), (.09, .18), (.062, .195), (.06, .215), (.08, .23)]; V, Q = [], []
    for i in range(111): u = i / 110 * (len(pr) - 1); j = min(int(u), len(pr) - 2); r, z = ((lambda a, b, c, d, t: .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))(pr[max(0, j - 1)][q], pr[j][q], pr[j + 1][q], pr[min(len(pr) - 1, j + 2)][q], u - j) for q in (0, 1)); V += [(r * math.cos(6.2832 * a / 160), r * math.sin(6.2832 * a / 160), z) for a in range(160)]
    for i in range(110):
        for a in range(160):
            an = (a / 160 * 6.283 + 1.6) % 6.283 - 3.14
            if ((an / 1.0) ** 2 + ((i / 2.75 - 27) / 13) ** 2) ** .5 + .22 * noise.noise((a * .11, i * .11, 2)) > 1: Q.append((i * 160 + a, i * 160 + (a + 1) % 160, (i + 1) * 160 + (a + 1) % 160, (i + 1) * 160 + a))
    o = mesh('pot', V, Q, clay); o.modifiers.new('thick', 'SOLIDIFY').thickness = .007; o.location = (-2.05, 2.75, ground(-2.05, 2.75) + .10); o.rotation_euler = (rad(74), 0, rad(118))
    # what stands behind: palms, thorn trees, a low line of scrub in the mist
    for x, y, h, a in ((-10, 44, 8.4, 20), (-7.4, 48, 7.6, 130), (6.5, 46, 8.0, 250), (3.2, 52, 7.2, 60)): prop('coconut_palm', (x, y, -.2), a, h)
    for q in (q for q in bpy.data.materials if q.node_tree and not q.name.startswith(('soil', 'clod'))):   # no glints on the wet-looking palm leaves
        for b in q.node_tree.nodes:
            if b.type == 'BSDF_PRINCIPLED' and 'Tree' in q.name or b.type == 'BSDF_PRINCIPLED' and 'Mat' in q.name: [q.node_tree.links.remove(l) for k_ in ('Roughness', 'Metallic', 'Specular IOR Level') for l in list(b.inputs[k_].links)]; b.inputs['Roughness'].default_value = 1; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = 0
    lf = simple('leaf', (.045, .055, .025), (.02, .026, .014), 3.); bark = simple('bark', (.05, .035, .025), (.02, .016, .012))
    def tree(seed, H, spread, n_):
        V, Q = [], []; hubs = []
        for q in range(17): a = R.uniform(0, 6.28); d = spread * R.random() ** .6; hubs.append(Vector((d * math.cos(a), d * math.sin(a), H * R.uniform(.42, .95) - d * .12)))
        for _ in range(n_):
            c = R.choice(hubs) + Vector([max(-1.7, min(1.7, R.gauss(0, 1))) for _ in range(3)]) * spread * R.choice((.12, .17, .2)); a, b = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .6))).normalized() * .085, Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * .05; i = len(V); V += [c - a, c + b, c + a, c - b]; Q.append((i, i + 1, i + 2, i + 3))
        nl = len(Q)
        for h in hubs:
            p0 = Vector((0, 0, -.2)); m1 = Vector((h.x * .10, h.y * .10, H * .34)); P = [p0, m1 * .5, m1, (m1 + h) / 2 + Vector((0, 0, .1)), h]; i0 = len(V)
            for j, p in enumerate(P): r = .085 * (1 - j / 5.2); V += [p + Vector((r * math.cos(a * 1.257), r * math.sin(a * 1.257), 0)) for a in range(5)]
            Q += [(i0 + j * 5 + a, i0 + j * 5 + (a + 1) % 5, i0 + j * 5 + 5 + (a + 1) % 5, i0 + j * 5 + 5 + a) for j in range(4) for a in range(5)]
        m = mesh('tree', V, Q, lf, False); m.materials.append(bark); m.polygons.foreach_set('material_index', [0] * nl + [1] * (len(Q) - nl)); return m
    A1, A2, A3 = tree(1, 5.0, 2.0, 15000), tree(2, 3.8, 1.7, 11000), tree(3, 1.7, 1.6, 4500)
    put(A1, (9.6, 23, 0), (0, 0, 1)); put(A2, (-8.2, 21, 0), (0, 0, 2)); put(A1, (-14, 30, 0), (0, 0, 4), 1.2); put(A2, (15, 27, 0), (0, 0, 5), 1.3)
    for i in range(40): put(R.choice((A3, A3, A3, A2)), (-30 + i * 1.75 + R.uniform(-.8, .8), R.uniform(31, 40), -.2), (0, 0, R.uniform(0, 6)), R.uniform(.7, 1.3))
    u = F.light('SUN', (-15, 15, 5.2), (0, 0, 0), (1, .74, .52), 4.6, .02); u.data.volume_factor = .5
    shot((-.32, -1.95, 1.22), (.02, 3.6, .42), 32, 3.9, 4, (.05, .3, -.02))
