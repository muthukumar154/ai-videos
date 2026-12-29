exec(compile(open(os.path.join(os.path.dirname(_own), 's10_body.py')).read(), 's10_body.py', 'exec'), globals())
RUN, RISE = .28, .17; SLOPE = RISE / RUN; LAND = -8; EDGE = (LAND + .5) * RUN   # step LAND is the landing they come from
RAIL = -.965; CLIMB = []
def tread(y): return max(LAND, math.floor(y / RUN + .5)) * RISE
def nodes(m):
    t = m.node_tree; g = t.nodes.new('ShaderNodeNewGeometry'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], sp.inputs[0])
    def put(sock, v): t.links.new(v, sock) if hasattr(v, 'links') else setattr(sock, 'default_value', v)
    def ma(op, a, b=0, c=0, clamp=False):
        n = t.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)): put(n.inputs[i], v)
        return n.outputs[0]
    def noise_(scale, stretch=(1, 1, 1), detail=5, rough=.6):
        mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; t.links.new(g.outputs['Position'], mp.inputs[0]); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; t.links.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
    def ramp(v, lo, hi, a=0, b=1):
        n = t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; put(n.inputs[0], v)
        for i, x in enumerate((lo, hi, a, b)): put(n.inputs[i + 1], x)
        return n.outputs[0]
    def mix(f, a, b, kind='MIX'):
        n = t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = kind; put(n.inputs[0], f)
        for i, v in ((6, a), (7, b)): put(n.inputs[i], (*v, 1) if isinstance(v, tuple) else v)
        return n.outputs[2]
    tint = next(n for n in t.nodes if n.type == 'MIX' and n.blend_type == 'MULTIPLY'); return t, sp.outputs, ma, noise_, ramp, mix, tint.inputs[7], put
def stair_wall():
    """School stairwell: cream above, a green painted band below that follows the stairs, a dark line between, damp, hand grease and flaking."""
    m = F.surface('painted_plaster_wall', 1.8, (1, 1, 1)).copy(); m.name = 'stair-wall'; t, P, ma, noise_, ramp, mix, out, put = nodes(m)
    h = ma('SUBTRACT', P[2], ma('MULTIPLY', ma('MAXIMUM', P[1], EDGE), SLOPE)); h = ma('ADD', h, ma('MULTIPLY', ma('SUBTRACT', noise_(3), .5), .03))
    streak = ramp(noise_(2.2, (1, 1, .16), 6), .5, .72); blot = ramp(noise_(1.1, (1, 1, .7), 7, .68), .48, .68); fine = noise_(9, (1, 1, .5), 6)
    cream = mix(ma('MULTIPLY', streak, .65), (.50, .47, .36), (.20, .18, .13)); cream = mix(ma('MULTIPLY', blot, .5), cream, (.24, .22, .17))
    green = mix(ramp(fine, .35, .7), (.10, .25, .20), (.06, .16, .135)); flake = ramp(noise_(4.6, (1, 1, .8), 8, .7), .635, .66); green = mix(flake, green, (.34, .32, .26))
    grease = ma('MULTIPLY', ma('MULTIPLY', ramp(h, .75, 1.0), ramp(h, 1.5, 1.2)), ramp(noise_(2.7), .42, .62)); low_ = ramp(h, .5, .05)
    c = mix(ramp(h, 1.022, 1.028), green, cream); c = mix(ma('MULTIPLY', ramp(h, .996, 1.002), ramp(h, 1.052, 1.046)), c, (.13, .035, .025)); c = mix(ma('MULTIPLY', grease, .55), c, (.05, .042, .032)); c = mix(ma('MULTIPLY', low_, ramp(fine, .2, .6, .45, .9)), c, (.05, .042, .035)); put(out, mix(1, c, (1.5, 1.5, 1.5), 'MULTIPLY'))
    b = t.nodes['Principled BSDF']; r = b.inputs['Roughness']; t.links.remove(r.links[0]); put(r, ma('ADD', ramp(h, 1.022, 1.028, .5, .82), ma('MULTIPLY', ma('SUBTRACT', fine, .5), .35))); return m
def stair_stone():
    m = F.surface('concrete_floor', 1.6, (1, 1, 1)).copy(); m.name = 'stair-stone'; t, P, ma, noise_, ramp, mix, out, put = nodes(m)
    side = ramp(ma('ABSOLUTE', P[0]), .55, 1.02); u = ma('FRACT', ma('ADD', ma('DIVIDE', P[1], RUN), .5)); edge = ma('MULTIPLY', ramp(u, .16, .02), ramp(noise_(7), .35, .6)); back = ramp(u, .72, 1.0)
    c = mix(ramp(noise_(2.4, detail=7), .4, .68), (.46, .40, .34), (.24, .20, .165)); c = mix(ma('MULTIPLY', edge, .6), c, (.62, .56, .48)); c = mix(ma('MULTIPLY', ma('MAXIMUM', side, back), .7), c, (.10, .085, .07)); put(out, c); return m
def stairwell():
    w, c, iron = stair_wall(), stair_stone(), F.surface('rusty_metal_02', .7, (1, .97, .9), .55)
    for i in range(LAND + 1, 24): F.box(f'step{i}', (2.1, RUN + .004, .5), (0, i * RUN, i * RISE - .25), c, .009 + .004 * R.random())
    z0 = LAND * RISE; F.box('landing', (2.1, 4, .5), (0, EDGE - 2, z0 - .25), c, .01)
    for sx in (-1, 1): F.box(f'side{sx}', (.2, 16, 11), (sx * 1.15, 2, 3), w, 0)
    F.box('top', (2.1, 3, .1), (0, 24 * RUN + 1.3, 24 * RISE - .22), c); y = EDGE - 3.6; F.box('back-low', (2.1, .2, 2.1), (0, y, z0 + 1.05), w, .01); F.box('back-up', (2.1, .2, 6), (0, y, z0 + 3.2 + 3), w, .01)
    for sx in (-1, 1): F.box(f'back{sx}', (.45, .2, 1.1), (sx * .825, y, z0 + 2.65), w, .01)
    for i in range(1, 9): F.box(f'grille{i}', (.014, .014, 1.12), (-.6 + 1.2 * i / 9, y, z0 + 2.65), iron, 0)
    for zz in (2.45, 2.85): F.box(f'grille-x{zz}', (1.22, .012, .025), (0, y, z0 + zz), iron, 0)
    F.box('sill', (1.34, .3, .05), (0, y + .06, z0 + 2.09), w, .008)
    def pipe(a, b, r): a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=(b - a).length, location=(a + b) / 2); o = bpy.context.object; o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(iron); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
    rz = lambda y: y * SLOPE + .92; a, b = EDGE, 23 * RUN; pipe((RAIL, a, rz(a)), (RAIL, b, rz(b)), .021); pipe((RAIL, a, rz(a)), (RAIL, a - .25, rz(a) - .03), .021); y = a + .3
    while y < b: pipe((RAIL, y, rz(y) - .015), (-1.05, y, rz(y) - .07), .008); y += 1.12
class Climber:
    """Every foot lands on a real step, stays there, and leaves again; hips, arms and head follow."""
    def __init__(o, who, x, y, T, move, lean=8, first=0, look=((1, 0, 0),), left=None, right=None, fall=None, hip=.83, flat=.42, skip=()):
        o.b = Body(*who); o.x, o.T, o.lean, o.look, o.left, o.right, o.fall, o.hip = x, T, lean, look, left, right, fall, hip; e, rig, mesh = who; k = rig.animation_data.nla_tracks[0].strips[0]; pace = 2 * T / (k.action_frame_end - k.action_frame_start); n = k.repeat; k.scale = pace; k.repeat = math.ceil((N + 6 * T) / (2 * T)); r = random.Random(int(x * 1000 + y * 77))
        t = 1 + first * T - 4 * T; o.steps = []; o.k0 = t; y -= .28 * 0; Y = y; i = None; n = 0; b = o.b
        # walk the feet from the start place: on the landing by strides, on the stairs by steps
        y0 = y - 4 * (flat if y < EDGE else RUN); y1 = y0
        while t < N + 5 * T:
            if y1 < EDGE - .10 and i is None: o.steps.append((t, y1, LAND * RISE)); y1 += flat; i = LAND if y1 >= EDGE - .10 else None
            else:
                i = math.floor(y1 / RUN + .5) if i is None else i; i += 0 if not o.steps or o.steps[-1][2] < i * RISE - .001 else 1 + (len(o.steps) in skip); o.steps.append((t, i * RUN + RUN / 2 - .018 - r.uniform(0, .025) - (b.tip - b.ball), i * RISE)); y1 = i * RUN
            t += T
        want = o.k0; k.frame_start = 1; p = phase(rig, k) * 2 * T; k.frame_start = want - p - 2 * T; k.repeat = math.ceil((N + 10 * T) / (2 * T)); k.frame_end = k.frame_start + k.repeat * 2 * T; o.b.take(); o.wob = [r.uniform(-.018, .018) for _ in o.steps]; o.fingers = (r.uniform(38, 58), r.uniform(50, 68), r.uniform(28, 42)); CLIMB.append(o)
    def line(o, t):
        k = (t - o.k0) / o.T; i = min(len(o.steps) - 2, max(0, int(k))); a, b = o.steps[i], o.steps[i + 1]; u = k - i; return Vector((a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u))
    def road(o, t): return sum((o.line(t + o.T * (j - 3.5) / 4) for j in range(8)), Vector((0, 0))) / 8   # where the body is, without jerks
    def foot(o, j, t):
        """Ball of the foot and heel lift. j: 0 left, 1 right."""
        k = int((t - o.k0) // o.T); k -= (k - j) % 2; k = max(j, k); t0, y, z = o.steps[k]; u = (t - t0) / o.T; duty = 1.18; w = o.wob[k]
        if u <= duty: q = u / duty; return Vector((w, y, z)), 12 * (1 - smooth(q / .18)) + 34 * smooth((q - .5) / .5)
        q = (u - duty) / (2 - duty); _, y2, z2 = o.steps[min(k + 2, len(o.steps) - 1)]; sy = smooth(q ** 1.25); up = z2 - z
        return Vector((w + (o.wob[min(k + 2, len(o.wob) - 1)] - w) * q, y + (y2 - y) * sy, z + up * smooth(q / .62) + (.075 + .02 * (up < .01)) * math.sin(math.pi * q))), 34 + 26 * math.sin(math.pi * min(1, q * 1.4)) * (q < .714) - 22 * smooth(q)
    def grab(o, t, ahead, period, off=0):
        """A hand that holds on, lets go, and takes hold further up: the place along the stairs, and how free it is."""
        k = (t + off) / period; n = math.floor(k); u = k - n; place = lambda n: o.road((n + .33) * period - off)[0] + ahead; q = smooth((u - .66) / .34); return place(n) + (place(n + 1) - place(n)) * q, math.sin(math.pi * q)
    def pose(o, f):
        b = o.b; b.load(f); r = o.road(f); drop = 0; sway = .03 * math.sin(math.pi * (f - o.k0) / o.T + math.pi / 2); lean = o.lean; st = 0
        if o.fall: st = track(o.fall, f)[0]; lean += 34 * st; drop = .17 * st
        yaw, nod = track(o.look, f)[:2]; tw = yaw * .33
        b.tilt('Spine1', -lean * .55); b.tilt('Spine2', -lean * .45); b.tilt('Spine1', tw * .5, (0, 0, 1)); b.tilt('Spine2', tw * .5, (0, 0, 1)); b.tilt('Neck', lean * .45 + nod * .4); b.tilt('Head', lean * .4 + nod * .6); b.tilt('Neck', (yaw - tw) * .45, (0, 0, 1)); b.tilt('Head', (yaw - tw) * .55, (0, 0, 1))
        hip = Vector((o.x + sway * .8, r[0] - .10 + .05 * st, r[1] + b.ankle + o.hip * b.leg - drop + .012 * math.cos(2 * math.pi * (f - o.k0) / o.T + 2.4))); b.shift(hip - b.at('Pelvis')); goal = {}
        for j, sd in enumerate('LR'):
            ball, up = o.foot(j, f); a = rad(up); d, h = b.ball, b.ankle; sx = (-1 if sd == 'L' else 1); goal[sd] = (Vector((o.x + sx * b.hipw * .85 + ball.x, ball.y - d * math.cos(a) + h * math.sin(a), ball.z + d * math.sin(a) + h * math.cos(a))), up)
        low_ = 0
        for sd in 'LR':
            H = b.at(f'{sd} Thigh'); g = goal[sd][0]; flat_ = (H.xy - g.xy).length; most = b.leg * .985
            if flat_ < most: low_ = max(low_, H.z - g.z - math.sqrt(most * most - flat_ * flat_))
        b.shift(Vector((0, 0, -low_))); o.low = low_; o.miss = []
        for sd in 'LR':
            g, up = goal[sd]; sx = (-1 if sd == 'L' else 1); o.miss.append(b.limb(f'{sd} Thigh', f'{sd} Calf', f'{sd} Foot', g, (sx * .10, 1, .1))); q = (b.W @ b.P[f'Bip01 {sd} Foot']).to_quaternion(); b.turn(f'{sd} Foot', Quaternion((1, 0, 0), -rad(up)) @ b.rest[f'{sd} Foot'] @ q.inverted()); b.reset(f'{sd} Toe0')
            if up > 0: b.tilt(f'{sd} Toe0', min(up, 45) * .9)
        for sd, job in (('L', o.left), ('R', o.right)):
            b.fist(sd, o.fingers, None)
            if job: job(o, sd, f)
        b.write()
def rail_hand(ahead=.3, off=0):
    def job(o, sd, f): y, free = o.grab(f, ahead, 2.1 * o.T, off); o.b.hand(sd, (RAIL + .035 + .05 * free, y - .055, y * SLOPE + .92 + .045 + .05 * free), (-.6, -.5, -.7), (-.42, .75, .28), (.85, .4, -.1), (38 - 22 * free, 52 - 30 * free, 34 - 18 * free), 24)
    return job
def wall_hand(ahead=.28, off=0, height=1.22):
    def job(o, sd, f): sx = 1 if sd == 'R' else -1; y, free = o.grab(f, ahead, 2.0 * o.T, off); o.b.hand(sd, (sx * (1.05 - .035 - .07 * free), y, max(y, EDGE) * SLOPE + height - .1 + .03 * free), (sx * .3, -.7, -.7), (sx * .12, .5, .85), (0, .85, -.5), (10, 14, 10), 4)
    return job
def push_hand(girl):
    def job(o, sd, f): g = girl.b; p = g.at('Spine2'); o.b.hand(sd, (p.x - .055, p.y - .155 - .012 * math.sin(math.pi * f / o.T), p.z - .015), (.75, -.35, -.75), (.12, .42, .9), (-1, .08, .1), (10, 14, 10), 6)
    return job
def step_hand(o, sd, f):
    """She or he falls forward: the hand goes to the step above, then pushes up again."""
    st = track(o.fall, f)[0]
    if st < .02: return
    t0 = max(o.fall, key=lambda p: p[1])[0]; r = o.road(t0); i = math.floor((r[0] + .55) / RUN + .5); sx = 1 if sd == 'R' else -1; down = Vector((o.x + sx * .17, i * RUN - .04, i * RISE + .03)); here = o.b.at(f'{sd} Hand'); k = smooth(st * 1.5); o.b.hand(sd, here.lerp(down, k), (sx * .8, -.4, .2), (0, 1, .1), (-sx, 0, 0), (12 * k, 16, 10), 6)
def hold(f):
    bpy.context.view_layer.update()
    for c in CLIMB: c.pose(f)
    bpy.context.view_layer.update()
    if os.environ.get('SAY'): print('FEET', f, [(round(c.low, 2), round(max(c.miss), 3)) for c in CLIMB])
def s10():
    """The stairs: he pushes Meena up in front of him, everyone runs. No one stops before the cut."""
    F.night(fog=.006, sky=.006); stairwell(); far = (0, 0, 0)
    m = F.person('meena', far, 0); F_move(m[1], 'f_run_neutral', 0, 12); afraid(m[2], 4, .004, .001); girl = Climber(m, .20, -1.12, 9.6, 'f', 9, 0, ((1, 0, 0), (62, 0, 0), (74, 38, -4), (92, 38, -4), (106, 0, 2), (192, -4, 4)))
    d = F.person('father', far, 0); F_move(d[1], 'm_walk_fast_01', 0, 12)
    for q in d[2].data.materials:
        if 'hair' in q.name.lower():
            for b in q.node_tree.nodes:
                if b.type == 'BSDF_PRINCIPLED': [q.node_tree.links.remove(l) for l in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .15
    afraid(d[2], 4, .003, .0006); Climber(d, -.27, -1.68, 9.6, 'm', 13, 1, ((1, -22, 6), (28, -22, 6), (42, 74, -6), (66, 78, -6), (82, -26, 4), (126, -24, 4), (140, 0, 14), (166, 4, 14), (180, -20, 6), (192, -22, 5)), left=rail_hand(.33), right=push_hand(girl))
    crowd = ((0, .64, -2.05, 9.5, dict(lean=12, fall=((84, 0), (97, 1), (104, .95), (122, 0)), left=step_hand, right=step_hand, look=((1, 0, 0), (130, 0, 8)))), (1, -.60, -2.5, 9.7, dict(lean=14, left=rail_hand(.27, 7), look=((1, 0, 0), (120, 0, 6), (150, -18, 6)))), (2, .06, -2.75, 9.4, dict(lean=9, look=((1, 0, 0), (20, 0, 0), (34, -80, -4), (56, -84, -4), (72, 0, 6)))), (3, .62, -3.15, 9.3, dict(lean=11, right=wall_hand(), look=((1, 0, 0), (104, 0, 4), (118, 62, 0), (134, 62, 0), (150, 0, 6)))),
        (4, -.62, -3.4, 9.0, dict(lean=12, look=((1, 0, 4),))), (6, .02, -3.75, 9.1, dict(lean=10)), (5, .60, -4.2, 9.2, dict(lean=13, look=((1, 0, 0), (60, 0, 0), (76, -70, 0), (96, -70, 0), (112, 0, 0)))), (7, -.52, -4.4, 8.9, dict(lean=10, left=rail_hand(.3, 3))))
    for n, (i, x, y, T, more) in enumerate(crowd):
        v = villager(i, far, 0, 'm_run_neutral' if i % 2 == 0 else 'f_run_neutral' if i % 4 == 3 else 'f_walk_fast_01', 0); Climber(v, x, y, T, '', first=(n * .37) % 1 + n % 2, **more)
        if n < 4: afraid(v[2], 5 + n % 3)
    z0 = LAND * RISE; F.light('SPOT', (0, EDGE - 7.5, z0 + 6.2), (0, EDGE + .2, z0 + .9), COLD, 8000, .35, 40, 'window'); F.light('AREA', (.2, -1.6, 4.6), (0, -1.4, 0), COLD, 100, 1.6); F.light('AREA', (0, 6.4, 6.6), (0, 1.5, 1.2), COLD, 75, 1).data.volume_factor = 0
    t = F.light('SPOT', (.55, 6.0, 5.6), (0, 2.0, 2.2), WARM, 170, .06, 31, 'torch'); t.data.volume_factor = 0; t.data.spot_blend = 1; T = []; E = []   # the one with the torch is above and keeps it on them
    for f in range(1, N + 1, 6): r = girl.road(f); p = Vector((-.04 + .1 * math.sin(f / 13), r[0] - .35, r[1] + 1.5 + .08 * math.sin(f / 7))); T.append((f, (.55 + .04 * math.sin(f / 5), 6.0 + .9 * f / N, 5.6 + .5 * f / N), p)); E.append((f, min(3200, 88 * (p - Vector(T[-1][1])).length ** 2) * R.uniform(.85, 1.08) + 150))
    aim(t, T); key(t.data, 'energy', E)
    c = F.camera((.3, 6.3, 5.3), (-.02, 1.8, 2.1), 34, 3.6, 3.2)
    for f in range(1, N + 1, 3):
        c.location = (.3 + .025 * math.sin(f / 5), 4.9 + .9 * f / N, 4.58 + .52 * f / N + .03 * math.sin(f / 3.1)); y_ = -1.4 + .7 * f / 24; q = (Vector((-.02, y_, .95 + max(0, y_ + .3) * .607)) - c.location).to_track_quat('-Z', 'Y').to_euler(); q.y += rad(1.6 * math.sin(f / 7)); c.rotation_euler = q; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
        a, b_ = girl.road(f), c.location; c.data.dof.focus_distance = max(.9, (Vector((0, a[0], a[1] + 1.4)) - Vector(b_)).length); c.data.dof.keyframe_insert('focus_distance', frame=f)
