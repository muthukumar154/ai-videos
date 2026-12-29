"""s04, a Tamil Nadu government school at dusk. Uses the building kit in s02.py."""
exec(compile(open(os.path.join(F.ROOT, 'v3', 'scenes', 's02.py')).read(), 's02.py', 'exec'), globals())
def shards(x0, x1, y, z, per_metre):
    """Broken bottles set in cement along the top of a wall."""
    T = {n: ([], []) for n in range(3)}; n = int((x1 - x0) * per_metre)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + R.random()) / n; yy = y + R.uniform(-.07, .07); h = R.uniform(.07, .16) * (1.6 if R.random() < .15 else 1); w = R.uniform(.014, .04); a = R.uniform(0, 3.14); d = Vector((math.cos(a), math.sin(a), 0)); lean = Vector((R.uniform(-.35, .35), R.uniform(-.25, .25), 1)); V, Q = T[R.choice((0, 0, 1, 2))]; b = len(V); nn = Vector((-d.y, d.x, 0)) * .0025
        P = [-d * w, d * w, d * w * R.uniform(.1, .9) + lean * h * R.uniform(.4, .8), d * w * R.uniform(-.5, .4) + lean * h, -d * w * R.uniform(.6, 1) + lean * h * R.uniform(.3, .75)]
        for s_ in (-1, 1): V += [Vector((x, yy, z - .01)) + q + nn * s_ + Vector((0, 0, 0 if k < 2 else 0)) for k, q in enumerate(P)]
        Q += [tuple(b + q for q in (0, 1, 2, 3, 4)), tuple(b + 5 + q for q in (4, 3, 2, 1, 0))] + [tuple(b + q for q in (i_, (i_ + 1) % 5, (i_ + 1) % 5 + 5, i_ + 5)) for i_ in range(5)]
    for (V, Q), (nm, c) in zip(T.values(), (('green', (.05, .15, .10)), ('brown', (.16, .065, .02)), ('clear', (.34, .43, .41)))):
        m = plain(f'bottle-{nm}', c, .06); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .55; b.inputs['Specular IOR Level'].default_value = .9; m.surface_render_method = 'DITHERED'
        if V: shape(f'glass-{nm}{x0:.0f}', V, Q, m)
def compound():
    """The street wall: limewash over a painted band, uneven cement on top full of broken glass."""
    for o in list(bpy.data.objects):
        if o.name.startswith(('wall', 'pillar', 'cap', 'ground')): bpy.data.objects.remove(o)
    W = stucco('compound', (.50, .45, .33), (.24, .065, .045), .8, 2.5, .9, 3); C = grey('coping', (.30, .28, .25), 2)
    for s_ in (-1, 1):
        F.box(f'wall{s_}', (12, .24, 2.42), (s_ * 8.05, 0, 1.21), W, .012); F.box(f'pillar{s_}', (.5, .5, 2.95), (s_ * 1.8, 0, 1.475), stucco('pillar', (.50, .45, .33), (.24, .065, .045), .8, 2.95, 1.1, 8), .02); blocks(f'cap{s_}', [((.64, .64, .07), (s_ * 1.8, 0, 2.93)), ((.54, .54, .09), (s_ * 1.8, 0, 3.0))], C, .015)
        n = 90; V = []; Q = []
        for i in range(n + 1):
            x = s_ * 2.05 + s_ * 12 * i / n; z = 2.50 + .022 * noise.noise((x * 1.3, 0, 4)) + .014 * noise.noise((x * 6, 0, 1))
            V += [(x, sy * (.155 + .012 * noise.noise((x * 4, sy, 0))), zz) for sy, zz in ((-1, 2.40), (-1, z - .03), (-.6, z + .012), (.6, z + .012), (1, z - .03), (1, 2.40))]
        for i in range(n): Q += [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for j in range(6)]
        shape(f'coping{s_}', V, Q, C, False); shards(*sorted((s_ * 2.1, s_ * 13.5)), 0, 2.515, 30)
        for i in range(4): F.box(f'rib{s_}{i}', (.34, .3, 2.44), (s_ * (4.9 + i * 2.95), 0, 1.22), W, .015)
NEAR = 5.0   # how much closer the school stands than in version 2, so the lit room can be read
def hall():
    """Two floors of classrooms behind an open corridor. One room upstairs is lit."""
    was = set(bpy.data.objects); top = 7.0; W = stucco('schoolwall', (.56, .50, .34), (.10, .17, .22), 1.15, 6.9, .9, 5); U = stucco('schoolup', (.56, .50, .34), None, 0, 6.9, .8, 6); C = grey('slabs', (.36, .34, .30), 3); ir = iron('grille'); fr = timber('frame', (.05, .10, .13), .3); lf = timber('leafs', (.05, .13, .17), .4); y0 = -16
    b = F.box('school', (26, .25, top), (0, y0 - .125, top / 2), W, 0); H_ = []; L = []; wood = []; leaf = []; ce = []; lit = ('W', 5.27)
    for lvl in (0, 3.6):
        for i in range(8):
            mid = -11.03 + i * 3.15
            for a, w, h, zc in ((mid + .62, 1.55, 1.45, lvl + 1.68), (mid - .85, .95, 2.15, lvl + 1.09)):
                H_.append(((w, .8, h), (a, y0 - .1, zc))); room = lvl > 0 and -7.6 < a < -1.2; win = w > 1
                wood += [((.06, .1, h), (a + sx * (w / 2 - .03), y0 - .05, zc)) for sx in (-1, 1)] + [((w, .1, .06), (a, y0 - .05, zc + h / 2 - .03))]
                if win: bars(L, a - w / 2, a + w / 2, zc - h / 2, zc + h / 2, y0 - .06, 'x', .14); wood.append(((.05, .08, h), (a, y0 - .1, zc))); ce.append(((w + .25, .2, .06), (a, y0 + .04, zc - h / 2 - .02)))
                shut = R.random()
                for sx in (-1, 1):
                    q = w / 2 - .04
                    if room and win: continue
                    elif win and shut < .7: leaf.append(((q, .03, h - .1), (a + sx * q / 2, y0 - .16, zc)))
                    elif win: leaf.append(((q, .03, h - .1), (a + sx * (w / 2 + q / 2 - .03), y0 + .12, zc), sx * R.uniform(5, 20)))
                    elif not room: leaf.append(((q, .035, h - .06), (a + sx * q / 2, y0 - .16, zc - .02)))
                    elif sx > 0: leaf.append(((.035, q, h - .06), (a + w / 2 - .06, y0 + .2, zc - .02), 14))
    cut(b, H_); d = plain('hole', (.008, .01, .014)); X0, X1 = -7.75, -1.35
    F.box('dark-low', (26, .1, 3.5), (0, y0 - 1.2, 1.75), d, 0); F.box('dark-l', (X0 + 13, .1, 3.4), ((X0 - 13) / 2, y0 - 1.2, 5.2), d, 0); F.box('dark-r', (13 - X1, .1, 3.4), ((13 + X1) / 2, y0 - 1.2, 5.2), d, 0)
    I = stucco('classroom', (.50, .47, .36), (.12, .20, .20), 4.75, 7, .5, 9); blocks('room', [((X1 - X0, .1, 3.3), ((X0 + X1) / 2, y0 - 5.4, 5.25)), ((.1, 5.3, 3.3), (X0, y0 - 2.9, 5.25)), ((.1, 5.3, 3.3), (X1, y0 - 2.9, 5.25))], I); F.box('ceiling', (X1 - X0, 5.4, .06), ((X0 + X1) / 2, y0 - 2.95, 6.82), stucco('ceil', (.52, .50, .44), None, 0, 9, .3, 2), 0); blocks('beam', [((.22, 5.2, .3), (-4.6, y0 - 2.9, 6.66))], C)
    blocks('board', [((2.6, .04, 1.25), (-4.4, y0 - 5.32, 5.35))], plain('blackboard', (.012, .022, .018), .7)); blocks('fan', [((.03, .03, .42), (-3.3, y0 - 2.4, 6.58)), ((.2, .2, .1), (-3.3, y0 - 2.4, 6.36))] + [((.95, .13, .012), (-3.3 + .5 * math.cos(rad(a)), y0 - 2.4 + .5 * math.sin(rad(a)), 6.35), a) for a in (20, 140, 260)], plain('fan', (.20, .17, .13), .5))
    F.box('body', (25.9, 5, .2), (0, -19, top - .1), C, 0); blocks('ends', [((.25, 6, top), (sx * 12.9, -19, top / 2)) for sx in (-1, 1)], W); blocks('floors', [((26.2, 2.3, .2), (0, -14.95, 3.5)), ((26.6, 2.7, .16), (0, -14.8, 6.98)), ((26.2, .06, .26), (0, -13.8, 3.47))], C, .015); blocks('parapet', [((26.4, .16, .75), (0, -15.7, 7.42)), ((26.5, .3, .07), (0, -15.7, 7.82))], U, .01)
    posts = [((.28, .28, 7), (-12.6 + i * 3.15, -13.95, 3.5)) for i in range(9)]; blocks('posts', posts, W, .015); rail = [((26, .13, .09), (0, -13.95, 4.44))]
    for i in range(8): rail += [((.05, .06, .74), (-12.6 + i * 3.15 + .14 + (j + .5) * 2.87 / 13, -13.95, 3.98)) for j in range(13)]
    blocks('rail', rail, stucco('railing', (.50, .45, .34), None, 0, 4.4, 1.0, 11), .006)
    blocks('grilles', L, ir); blocks('frames', wood, fr); blocks('leaves', leaf, lf); blocks('sills', ce, C, .01)
    for x in (-9.7, 3.2, 9.6): pipe(f'down{x}', [(x, -13.75, 7.1), (x, -13.75, .3)], .055, plain('drain', (.22, .22, .21), .6))
    F.box('stairhead', (3, 3, 2.3), (-8.8, -18, 8.2), U, .02); F.box('stairtop', (3.4, 3.4, .12), (-8.8, -18, 9.4), C, .02)   # stair head and water tank on the terrace
    pl = plain('watertank', (.018, .019, .022), .45); blocks('stand', [((1.9, 1.9, .5), (4.4, -18, 7.3))], U, .02)
    for j in range(6): bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=.80 - .015 * (j % 2), depth=.27, location=(4.4, -18, 7.7 + j * .25)); o = bpy.context.object; o.data.materials.append(pl); q = o.modifiers.new('e', 'BEVEL'); q.width = .05; q.segments = 2; [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    bpy.ops.mesh.primitive_cone_add(vertices=36, radius1=.78, radius2=.25, depth=.25, location=(4.4, -18, 9.2)); bpy.context.object.data.materials.append(pl); pipe('tankpipe', [(5.0, -17.3, 7.7), (5.0, -16.6, 7.5), (5.0, -15.55, 7.5), (5.0, -15.55, 5)], .03, plain('drain', (.22, .22, .21), .6)); pipe('flagpole', [(4.9, -7, 0), (4.93, -7, 9)], .035, plain('drain', (.22, .22, .21), .6))
    e = bpy.data.objects.new('school-all', None); bpy.context.collection.objects.link(e)
    for o in [o for o in bpy.data.objects if o not in was and o is not e and not o.parent]: o.parent = e
    e.location.y = NEAR
def s04():
    """The school at dusk: glass on the wall, one lit classroom, somebody walks past inside."""
    quick(); F.gate(gap=.06); compound(); hall(); sky((.20, .20, .36), .5, .009, (.95, .9, .95)); dawn_sky((.50, .27, .24), (.25, .21, .36), (.045, .075, .20), .42, (1.0, .42, .20), (-.75, -1, .02), .12, .3)
    high = ground('yard', -14, 14, 11.5, -14, [lambda y: -.75 + .02 * y * y * .3, lambda y: .45 + .02 * y * y * .3, lambda y: 3 + .2 * y], 260, 220, (.40, .34, .27), .04); litter(high, 420, -7, 7, 7.5, .35, 5)
    weeds('weeds', [(sx * R.uniform(2.1, 9), R.uniform(.16, .4), R.uniform(.06, .3)) for sx in (-1, 1) for _ in range(38)], high)
    k = Nodes('gatepaint'); n = k.noise(3.4, detail=8, rough=.7); low_ = k.rng(k.z, .9, .05, 0, .16); c = k.mix(k.noise(1.3), (.045, .10, .075), (.085, .15, .11)); c = k.mix(k.rng(k.math('ADD', n, low_), .585, .63), c, k.mix(k.noise(22), (.10, .035, .014), (.24, .10, .04))); c = k.mix(k.math('MULTIPLY', k.rng(k.noise((11, 11, .6), detail=5), .5, .7), .55), c, (.05, .028, .016)); k.done(c, k.rng(n, .4, .65, .45, .9), k.math('ADD', k.math('MULTIPLY', k.noise(1.8, detail=1), 2.5), n), .35, .03)
    for o in bpy.data.objects:
        if o.name.startswith('leaf') and o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(k.m)
    blocks('gate-ribs', [q for sx in (-1, 1) for q in [((.035, .02, 1.1), (sx * .79, .014, .62)), ((1.5, .02, .035), (sx * .79, .014, .62))] + [((.88, .012, .03), (sx * .79 + a * .37, .012, .62 + b * .27), 0, 0, a * b * -37) for a in (-1, 1) for b in (-1, 1)]], k.m, .003)
    M_ = iron('boardframe', (.05, .06, .07)); pc = [pipe(f'arch{sx}', [(sx * 1.95, 0, 2.9), (sx * 1.95, 0, 4.52)], .035, M_) for sx in (-1, 1)]; k = Nodes('schoolboard'); n = k.noise(3.2, detail=8, rough=.7); c = k.mix(k.rng(k.noise(1.1), .3, .7), (.028, .075, .17), (.05, .12, .22)); c = k.mix(k.rng(n, .60, .64), c, (.15, .06, .03)); c = k.mix(k.math('MULTIPLY', k.rng(k.noise((9, 9, .5), detail=5), .5, .7), .6), c, (.02, .022, .025)); k.done(c, .6, n, .2)
    F.box('nameboard', (3.96, .035, .74), (0, 0, 4.12), k.m, .006); blocks('boardedge', [((4.04, .06, .045), (0, 0, 4.12 + sz * .38)) for sz in (-1, 1)] + [((.045, .06, .8), (sx * 2.0, 0, 4.12)) for sx in (-1, 1)], M_, .004); decal('name', 's04_board.png', (0, .02, 4.10), (3.5, .656), (0, 1, 0), (.72, .68, .55), .95, wear=.57)
    pipe('lamparm', [(1.8, .0, 3.0), (1.8, .06, 4.58), (1.75, .14, 4.68), (1.62, .35, 4.75), (1.42, .68, 4.76), (1.2, 1.0, 4.68)], .02, M_); bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=.17, radius2=.05, depth=.13, end_fill_type='NOTHING', location=(1.2, 1.0, 4.63)); bpy.context.object.data.materials.append(M_); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.045, location=(1.2, 1.0, 4.56)); bpy.context.object.data.materials.append(plain('bulb', (1, .66, .32), glow=28)); bpy.context.object.visible_shadow = False
    l = F.light('SPOT', (1.2, 1.0, 4.54), (.1, .0, 1.2), WARM, 800, .05, 130, 'gatelamp'); l.data.volume_factor = .4; key(l.data, 'energy', [(f, 800 * (1 if R.random() < .8 else R.uniform(.55, .85))) for f in range(1, N + 1, 4)])
    F.light('POINT', (-5.3, NEAR - 19.6, 6.35), (0, 0, 0), (1, .58, .25), 620, .06, name='classroom'); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.05, location=(-5.3, NEAR - 19.6, 6.35)); bpy.context.object.data.materials.append(plain('bulb', (1, .66, .32), glow=28)); bpy.context.object.visible_shadow = False
    e, rig, mesh = villager(2, (-7.0, NEAR - 17.1, 3.6), 90, None); F_move(rig, 'm_walk_fast_01', 6); P_ = []
    for f in range(1, N + 1): s.frame_set(f); P_.append((rig.matrix_world @ rig.pose.bones['Bip01 Pelvis'].head).copy())   # the recording has its own travel: take it out, then walk him evenly past the window
    key(e, 'location', [(f, Vector((-7.0 + (-.9 - 5.4 * (f - 1) / (N - 1)) - p.x, NEAR - 17.1 + NEAR - 17.0 - p.y, 3.82))) for f, p in enumerate(P_, 1)], mode='LINEAR'); print('WALK', [round(p.x, 2) for p in P_[::8]])
    F.light('SUN', (-22, -40, 7), (0, 0, 0), (1, .42, .22), 1.6, .03); F.light('AREA', (5, 10, 7), (0, 0, 1.6), COLD, 230, 5).data.volume_factor = 0
    for x, y, h, a in ((-9.4, -4, 11, 20), (9.0, -4.5, 10, 150), (12.5, -3, 12, 80), (-12.5, -5, 9, 200)): prop('coconut_palm', (x, y, 0), a, h)
    span(mend_auto(prop('autorikshaw_-_indian_tuk_tuk', (-3.35, 1.6, high(-3.35, 1.6)), 205, 2.7)))
    pc = grey('polecement', (.30, .29, .27), 7); F.box('pole', (.18, .15, 8), (6.6, 1.2, 4), pc, .02); blk = plain('pole', (.03, .03, .03)); wire((6.6, 1.2, 7.5), (-16, 3.2, 7.9), .5, blk, .012); wire((6.6, 1.2, 7.2), (-16, 3.2, 7.6), .6, blk, .012)
    shot((2.3, 10.5, 1.1), (-.1, -4, 3.12), 35, 11, 8, (-.3, -1.3, .1))
