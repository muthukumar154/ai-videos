exec(compile(open(os.path.join(os.path.dirname(_own), 's10_body.py')).read(), 's10_body.py', 'exec'), globals())
INSIDE = []; OUT = {}; HITS = []
BAR = [-.38 + .76 * i / 6 for i in range(7)]   # 1..5 are bars, 0 and 6 the edges of the opening
lunge = lambda f, soft=3.2: sum((smooth((f - k + 4) / 4) if f < k else math.exp(-(f - k) / soft)) for k in HITS if k - 4 <= f)   # they throw themselves at the door, then it eases
def on_bar(b, sd, bar, z, hinge, curl=(66, 74, 44), tilt=.18, elbow=.5):
    """The fist closes round an upright bar: palm against one side, fingers over the front, thumb behind."""
    sx = -1 if sd == 'R' else 1; M = hinge.matrix_world; q = M.to_quaternion(); p = Vector((BAR[bar] + sx * .031 + .5, .073, z - .02)); return b.hand(sd, M @ p, (sx * elbow, .35, -1), q @ Vector((-sx * .1, -1, tilt)), q @ Vector((-sx * .05, tilt, 1)), curl, 'wrap')
def inside(f):
    p = lunge(f)
    for n, (b, x, y, yaw, lean, hands, look) in enumerate(INSIDE):
        b.load(f); own = lunge(f - n % 2, 3.2 + n * .4); wob = .018 * math.sin(f / (6.5 + n) + n * 2); b.tilt('Spine1', lean * .5 + 5 * own, (1, 0, 0)); b.tilt('Spine2', lean * .5 + 4 * own, (1, 0, 0)); ly, ln = track(look, f)[:2]; [b.reset(q) for q in ('Neck', 'Head') if n < 3]; b.tilt('Neck', -lean * .4 - 3 * own + ln * .4); b.tilt('Head', -lean * .4 - 4 * own + ln * .6); b.tilt('Neck', ly * .45, (0, 0, 1)); b.tilt('Head', ly * .55 + 2 * math.sin(f / 5 + n), (0, 0, 1))
        P = b.at('Pelvis'); b.shift(Vector((x + wob - P.x, y - .045 * own + .02 * math.sin(f / 9 + n) - P.y, 0)))
        for sd in 'LR':
            job = hands.get(sd)
            if job is None: continue
            if job[0] == 'bar': OUT[(n, sd)] = on_bar(b, sd, job[1], job[2], OUT['hinge'], elbow=job[3] if len(job) > 3 else .5)
            else:   # an open hand comes out between the bars, towards him
                g = smooth((f - job[3]) / 14); w = Vector((.035 * math.sin(f / 5.3), .03 * math.sin(f / 4.1), .025 * math.sin(f / 6.1))) * g; T = Vector(job[1]).lerp(Vector(job[2]), g) + w; c = 16 + 12 * math.sin(f / 5) - 8 * g; OUT[(n, sd)] = b.hand(sd, T, (.6, .3, -1), (.22, -1, .16 + .1 * math.sin(f / 7)), (-.75, -.1, .62), (c, c * 1.2, c * .8), 8)
        b.write()
def outside(f):
    b = OUT['father']; b.load(f); yaw, x, y, dz = track(((1, 28, .74, -.53, 0), (19, 24, .73, -.46, 0), (46, 158, .87, -.225, -.02), (120, 163, .87, -.205, -.10)), f); hurt = lunge(f, 5) * smooth((f - 34) / 10); ear = smooth((f - 30) / 20); q0 = Quaternion((0, 0, 1), rad(yaw)); R3 = Quaternion((0, 0, 1), rad(yaw))
    P = b.at('Pelvis'); piv = Matrix.Translation(P) @ q0.to_matrix().to_4x4() @ Matrix.Translation(-P); b.shift(Vector()); W = b.W; e = OUT['e']; e.rotation_euler.z = rad(yaw + 180); e.location = (0, 0, 0); bpy.context.view_layer.update(); b.load(f); P = b.at('Pelvis'); b.shift(Vector((x - P.x, y - P.y, dz)))
    side = q0 @ Vector((1, 0, 0)); bow = 9 + 13 * ear + 6 * hurt; push = 1 - smooth((f - 10) / 8); b.tilt('Spine1', -(bow * .3 + 9 * push), side); b.tilt('Spine2', -bow * .35, side); b.tilt('Neck', -bow * .3, side); b.tilt('Head', -bow * .55, side); b.tilt('Neck', track(((1, 12), (22, 18), (48, 0), (74, 8), (120, -4)), f)[0], (0, 0, 1))
    for sd in 'LR':   # shoulders rise when the door is struck
        b.tilt(f'{sd} Clavicle', (1 if sd == 'R' else -1) * -(4 * ear + 5 * hurt), q0 @ Vector((0, 1, 0)))
    H = (b.W @ b.P['Bip01 Head']).to_quaternion() @ b.rest['Head'].inverted(); h = b.at('Head'); M = OUT['hinge'].matrix_world; mq = M.to_quaternion(); bolt = OUT['bolt'].matrix_world.translation
    for sd in 'LR':
        sx = 1 if sd == 'R' else -1; g = smooth((f - (22 if sd == 'L' else 26)) / 21); ear_at = h + H @ Vector((sx * (.107 - .006 * hurt), .035, -.015)); ea, ec = H @ Vector((-sx * .12, -.42, .9)), H @ Vector((0, -.9, -.42))
        if sd == 'L': d0, a0, c0 = M @ Vector((.5 + .40, -.052, 1.36)), mq @ Vector((-.12, .06, 1)), mq @ Vector((1, 0, .12))
        else: d0, a0, c0 = bolt + Vector((.065, -.082, -.006)), Vector((-.55, .8, .25)), Vector((-.25, -.3, 1))
        arc = Vector((.12, -.27, -.40) if sd == 'L' else (-.14, -.24, -.05)) * math.sin(math.pi * g); T = d0.lerp(ear_at, g) + arc; cu = [p_ + (q_ - p_) * g for p_, q_ in zip((8, 10, 8) if sd == 'L' else (48, 62, 40), (12, 16, 12))]; OUT[('f', sd)] = b.hand(sd, T, q0 @ Vector((sx * 1, .25 + .3 * g, -.8)), a0.lerp(ea, g), c0.lerp(ec, g), cu, 10)
    b.write()
def hold(f):
    bpy.context.view_layer.update(); inside(f); outside(f); bpy.context.view_layer.update()
    if os.environ.get('SAY'): print('HANDS miss by', f, {k: round(v, 3) for k, v in OUT.items() if isinstance(v, float)})
def shut(mesh, key_):
    """The lips are only just parted, and the teeth stay out of sight."""
    me = mesh.data; back = {i for p in me.polygons if me.materials[p.material_index].name.startswith('AvatarTeeth') for i in p.vertices}
    for i in back: key_.data[i].co.y += .03
def s11():
    """He shuts the terrace door on living people. They hold the bars and throw themselves against it. He cannot listen."""
    F.night(fog=.008); terrace(); wall_with_hole(1.0, 2.05, 5, 2.9, plaster()); h = metal_door(grille=True); base = [30 + k * 9 + R.randint(-2, 2) for k in range(10)]; key(h, 'rotation_euler', [(1, rad(-15)), (13, 0)], 2); step(h, 0, [14] + base, .018, decay=3); HITS.extend([14] + base[::2] + [116]); HITS.sort(); OUT['hinge'] = h
    for f in range(1, 14): h.rotation_euler.z = rad(-15) * (1 - (f / 13) ** 1.6); h.keyframe_insert('rotation_euler', index=2, frame=f)
    iron = F.surface('rusty_metal_02', .4, (.85, .85, .85), .8); bolt = bpy.data.objects.new('bolt', None); bpy.context.collection.objects.link(bolt); bolt.location = (.36, -.045, 1.205); bpy.context.view_layer.update(); OUT['bolt'] = bolt
    def rod(a, b, r, parent): a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=(b - a).length, location=(a + b) / 2); o = bpy.context.object; o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(iron); bpy.context.view_layer.update(); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted() if parent else Matrix(); return o
    h.rotation_euler.z = 0; bpy.context.view_layer.update(); rod((.28, -.045, 1.205), (.485, -.045, 1.205), .009, bolt); rod((.36, -.045, 1.205), (.36, -.1, 1.195), .007, bolt); bolt.parent = h; bolt.matrix_parent_inverse = h.matrix_world.inverted(); key(bolt, 'location', [(1, .36), (14, .36), (19, .45), (N, .45)], 0)
    for x in (.30, .47): F.box(f'keeper{x}', (.022, .036, .045), (x, -.036, 1.205), iron, .004, h)
    F.box('catch', (.05, .05, .06), (.56, -.02, 1.205), iron, .005)
    folk = ((0, -.225, .42, 12, 6, dict(R=('bar', 1, 1.44), L=('bar', 2, 1.35, -.15)), ((1, -6, 0), (34, 8, 2), (58, 14, 0), (76, -10, 0), (100, 6, 3), (120, -4, 0))), (1, .115, .32, -4, 7, dict(R=('bar', 3, 1.31), L=('bar', 4, 1.43)), ((1, -8, 2), (44, -14, 0), (62, 6, 0), (78, 4, 0), (96, -16, -2), (120, -12, 0))), (3, .39, .33, -10, 8, dict(R=('bar', 5, 1.30, .2), L=('bar', 5, 1.41, .3)), ((1, 0, 2), (30, -8, 0), (60, 10, 0), (84, 8, 0), (104, -10, -2), (120, -8, 0))),
        (2, -.02, .50, 6, 10, dict(R=('bar', 3, 1.67)), ((1, 0, 0), (60, 10, 0), (120, 0, 0))), (4, .30, .72, -8, 10, dict(), ((1, 0, 0), (60, 20, -4), (120, 12, 0))))
    for n, (i, x, y, yaw, lean, hands, look) in enumerate(folk):
        v = villager(i, (0, 0, 0), 0, 'm_idle_nervous_01', 0); b = Body(*v); b.take(); f0, k, a0, m = b.clip; b.clip = (f0 - 60 - n * 97, k, a0, m); v[0].rotation_euler.z = rad(yaw + 360); k_ = afraid(v[2], 2.4 + .5 * (n % 3), .006, .002); shut(v[2], k_); INSIDE.append((b, x, y, yaw, lean, hands, look))
    d = F.person('father', (0, 0, 0), 0); F_move(d[1], 'm_idle_breathe_02', 0); b = Body(*d); b.take(); afraid(d[2], 3, .005, -.0035); OUT['father'] = b; OUT['e'] = d[0]
    F.box('inner', (5, .1, 3), (0, 4.2, 1.5), plaster(), 0); F.light('SPOT', (.2, 3.7, 2.5), (0, 0, 1.4), WARM, 700, .08, 80, 'stairs').data.volume_factor = .3; F.light('AREA', (0, .35, 2.5), (0, .5, 1.5), WARM, 9, .5); F.light('AREA', (-3, -3.5, 3.5), (0, 0, 1.2), COLD, 140, 1.5); F.light('SPOT', (-.7, -1.6, 1.2), (.0, .4, 1.5), WARM, 60, .05, 40).data.volume_factor = 0; rim((2.2, -.5, 2.4), (.85, -.25, 1.5), 34); F.light('AREA', (1.0, -2.3, 1.75), (.85, -.25, 1.45), (.72, .82, 1), 13, .7).data.volume_factor = 0; q = F.light('SPOT', (-.1, -1.5, .75), (.85, -.3, 1.45), WARM, 26, .08, 34); q.data.volume_factor = 0; shot((-.95, -2.5, 1.5), (.15, 0, 1.38), 37, 2.6, 3.5, (.14, .25, 0))
