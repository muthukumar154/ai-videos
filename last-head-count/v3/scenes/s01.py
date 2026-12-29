"""s01: the old door. Planks with their own grain, iron strap hinges, a mounted bolt, scuffed plaster."""
def G(name):
    """Small helper to write a material as formulas."""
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
    def pic(f, v, data=False, box=True):
        o = n('TexImage', {0: v}); q = o.node; q.image = bpy.data.images.load(f'{F.A}/surfaces/{f}.jpg', check_existing=True)
        if data: q.image.colorspace_settings.name = 'Non-Color'
        if box: q.projection = 'BOX'; q.projection_blend = .2
        return o
    n.pic = pic; n.put = lambda k, v: put(b.inputs[k], v); return m, n
def wood():
    m, n = G('door-wood'); uv = n('UVMap'); P = n('NewGeometry'); z = n('SeparateXYZ', {0: P}, 2); rnd = n('ObjectInfo', {}, 5)
    c = n.pic('weathered_brown_planks_col', uv, box=False); wear = n('Attribute', {}, 2, attribute_name='wear'); fine = n.noise(P, 9.); big = n.noise(P, 2.3)
    c = n.mix(1., c, n.mix(rnd, (.42, .36, .31), (.80, .66, .52)), 'MULTIPLY')
    c = n.mix(n.M('MULTIPLY', n.ramp(n.M('ADD', wear, n.M('MULTIPLY', n.M('SUBTRACT', fine, .5), .9)), .5, .85), .75), c, (.30, .23, .165))      # corners rubbed to paler wood
    low = n.ramp(n.M('ADD', z, n.M('MULTIPLY', n.M('SUBTRACT', big, .5), .9)), .02, .6, 1., 0.); c = n.mix(n.M('MULTIPLY', low, .72), c, (.030, .024, .019))      # wet and dirt climbing from the floor
    c = n.mix(n.M('MULTIPLY', n.ramp(big, .5, .68), .5), c, (.035, .026, .02)); n.put('Base Color', c)
    r = n.pic('weathered_brown_planks_rough', uv, True, False); n.put('Roughness', n.ramp(n.M('ADD', r, n.M('MULTIPLY', n.M('SUBTRACT', fine, .5), .5)), .1, 1., .42, .92))
    n.put('Normal', n('Bump', {0: .75, 1: .006, 'Height': n.M('ADD', n.pic('weathered_brown_planks_col', uv, True, False), n.M('MULTIPLY', n.noise(P, 45.), .25))})); return m
def iron():
    m, n = G('door-iron'); P = n('NewGeometry'); k = n.noise(P, 26.); c = n.mix(n.ramp(k, .42, .62), n.mix(1., n.pic('rusty_metal_02_col', n.scale(P, (2.5,) * 3)), (.5, .42, .38), 'MULTIPLY'), (.045, .046, .05)); n.put('Base Color', c); n.put('Metallic', n.ramp(k, .42, .62, .25, .85)); n.put('Roughness', n.ramp(k, .35, .7, .85, .42)); n.put('Normal', n('Bump', {0: .5, 1: .003, 'Height': n.noise(P, 90.)})); return m
def old_wall():
    m, n = G('scuffed-wall'); P = n('NewGeometry'); xyz = n('SeparateXYZ', {0: P}).node.outputs; x, z = xyz[0], xyz[2]; q = n.scale(P, (1 / 1.8,) * 3)
    paint = n.pic('painted_plaster_wall_col', q); under = n.mix(1., n.pic('worn_plaster_wall_col', n.scale(P, (.7,) * 3)), (.66, .57, .45), 'MULTIPLY'); big = n.noise(P, 1.1); mid = n.noise(P, 4.2, 9., .68); streak = n.noise(n.scale(P, (7., 7., .45)), 1., 6.)
    c = n.mix(1., paint, n.mix(n.ramp(big, .35, .65), (.34, .44, .43), (.52, .57, .52)), 'MULTIPLY')
    near = n.ramp(n('Math', {0: x}, operation='ABSOLUTE'), .56, .82, .085, 0.); foot = n.ramp(z, .0, .5, .10, 0.)
    chip = n.ramp(n.M('ADD', n.M('ADD', mid, near), n.M('ADD', foot, n.M('MULTIPLY', n.M('SUBTRACT', big, .5), .25))), .645, .66)
    c = n.mix(n.M('MULTIPLY', n.ramp(streak, .5, .72), .55), c, (.07, .075, .065))
    touch = n('VectorMath', {0: P, 1: (.76, 0, 1.14)}, 1, operation='DISTANCE'); c = n.mix(n.M('MULTIPLY', n.ramp(n.M('ADD', touch, n.M('MULTIPLY', n.M('SUBTRACT', mid, .5), .6)), .04, .34, 1., 0.), .55), c, (.06, .05, .038))      # years of hands beside the bolt
    c = n.mix(chip, c, under); damp = n.ramp(n.M('ADD', z, n.M('MULTIPLY', n.M('SUBTRACT', n.noise(P, 2.6), .5), 1.0)), .03, .55, 1., 0.); c = n.mix(n.M('MULTIPLY', damp, .7), c, (.045, .04, .032))
    line = n('TexNoise', {'Vector': P, 'Scale': 1.7, 'Detail': 7., 'Distortion': .6}); crack = n.M('MULTIPLY', n.ramp(n('Math', {0: n.M('SUBTRACT', line, .5)}, operation='ABSOLUTE'), .0, .0045, 1., 0.), n.ramp(big, .5, .6)); c = n.mix(n.M('MULTIPLY', crack, .8), c, (.02, .02, .018))
    n.put('Base Color', c); n.put('Roughness', n.mix(chip, n.ramp(mid, .3, .7, .55, .85), .95) if 0 else n.ramp(mid, .3, .7, .6, .92))
    h = n.M('SUBTRACT', n.M('ADD', n.M('MULTIPLY', paint, .35), n.M('MULTIPLY', n.noise(P, 14.), .4)), n.M('ADD', n.M('MULTIPLY', chip, .55), n.M('MULTIPLY', crack, .5))); n.put('Normal', n('Bump', {0: .7, 1: .012, 'Height': h})); return m
def old_floor():
    m, n = G('door-floor'); P = n('NewGeometry'); y = n('SeparateXYZ', {0: P}, 1); k = n.noise(P, 2.2, 8.); c = n.mix(1., n.pic('concrete_floor_col', n.scale(P, (.5,) * 3)), (.44, .39, .34), 'MULTIPLY'); c = n.mix(n.M('MULTIPLY', n.ramp(k, .42, .66), .6), c, (.09, .068, .05)); c = n.mix(n.ramp(y, -.22, -.02, 0., .6), c, (.03, .026, .02))
    n.put('Base Color', c); n.put('Roughness', n.ramp(k, .35, .65, .45, .9)); n.put('Normal', n('Bump', {0: .5, 1: .006, 'Height': n.noise(P, 38.)})); return m
ROWS = [75, 222, 372, 520, 669, 818, 966, 1112, 1262, 1410, 1558, 1711, 1861]   # joints between the boards in the picture, of 1932
def board(name, at, length, width, thick, mat, row, shift, upright=True, seed=0, worn_=.0045):
    """One real board: grain along it, wavy worn edges, not quite flat. `at` is its middle; front faces -Y."""
    nl = max(12, int(length / .018)); prof = []; a = thick / 2; W = width / 2; nw = max(6, int(width / .016))
    for i in range(nw + 1): prof.append((-W + width * i / nw, -a))
    prof += [(W, -a * .2), (W, a), (-W, a), (-W, -a * .2)]; k = len(prof); V, UV, wear = [], [], []; v0, v1 = (1 - (ROWS[row + 1] - 6) / 1932), (1 - (ROWS[row] + 6) / 1932)
    for j in range(nl + 1):
        l = -length / 2 + length * j / nl; end = min(l + length / 2, length / 2 - l)
        for i, (w, d) in enumerate(prof):
            side = max(0, abs(w) - (W - .012)) / .012; bite = max(0, noise.noise((l * 5, seed * 7.1 + (w > 0) * 3, 1)) - .05) * worn_ * 2.4 + abs(noise.noise((l * 23, seed * 3.3 + (w > 0) * 5, 2))) * worn_ * .5
            w2 = w - math.copysign(bite * side, w); d2 = d + (side ** 2 * .004 + bite * side * .8 + .0022 * noise.noise((l * 2.5, w * 11, seed * 5)) if i <= nw else 0)
            if end < .001 and i <= nw: d2 += .003
            V.append((w2, d2, l) if upright else (l, d2, w2)); UV.append((shift + (l + length / 2) / 2.55, v0 + (v1 - v0) * min(1, max(0, (w + W) / width)))); wear.append(min(1, side * .7 + max(0, 1 - end / .025) * .6))
    Q = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(nl) for i in range(k)]
    if not upright: Q = [q[::-1] for q in Q]
    Q += [tuple(range(k))[::-1 if upright else 1], tuple(range(nl * k, nl * k + k))[::1 if upright else -1]]
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], Q); u = m.uv_layers.new(name='UVMap'); [setattr(u.data[l.index], 'uv', UV[l.vertex_index]) for l in m.loops]; m.attributes.new('wear', 'FLOAT', 'POINT').data.foreach_set('value', wear); m.materials.append(mat); [setattr(p, 'use_smooth', len(p.vertices) == 4) for p in m.polygons]
    o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); o.location = at; return o
def rod(name, a, b, r, mat, seg=16):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=(b - a).length, location=(a + b) / 2, rotation=(b - a).to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.name = name; o.data.materials.append(mat); q = o.modifiers.new('edge', 'BEVEL'); q.width = r * .25; q.segments = 2; q.limit_method = 'ANGLE'; [setattr(p, 'use_smooth', len(p.vertices) == 4) for p in o.data.polygons]; return o
def stud(at, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=r, location=at); o = bpy.context.object; o.scale = (1, .5, 1); o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def s01():
    """The question: an old wooden door in the dark, somebody's feet behind it."""
    F.night(fog=.006, sky=.006); wall_with_hole(1.06, 2.1, 8, 3.2, old_wall()); F.box('floor', (8, 9, .1), (0, -1, -.05), old_floor(), 0); w = wood(); fe = iron()
    x = -.4915
    for i, (wd, row, sh, drop) in enumerate(((.178, 1, .05, .0), (.207, 9, .3, .006), (.190, 4, .62, -.004), (.215, 6, .1, .004), (.176, 11, .45, -.002))):
        o = board(f'plank{i}', (x + wd / 2, .06 + R.uniform(-.003, .003), 1.055 + drop), 2.045, wd, .036, w, row, sh, seed=i + 1); o.rotation_euler.y = rad(R.uniform(-.09, .09)); x += wd + R.uniform(.003, .0065)
    for i, (z, row) in enumerate(((.4, 3), (1.63, 10))):
        o = board(f'cross{i}', (0, .027, z), .965, .118, .03, w, row, .2 + i * .33, False, 11 + i); o.rotation_euler.y = rad((.35, -.25)[i])
        for px in (-.42, -.27, -.09, .1, .26, .43): stud((px + R.uniform(-.012, .012), .0115, z + R.uniform(-.03, .03)), R.uniform(.0045, .0065), fe)
    for i, fx in enumerate((-.542, .542)): board(f'frame{i}', (fx, .06, 1.07), 2.14, .092, .2, w, 7 + i * 5 - i * 4, .13 + i * .4, seed=21 + i, worn_=.0035)
    F.box('sill', (1.0, .1, .012), (0, .06, .004), old_floor(), .004)
    for i, z in enumerate((.4, 1.63)):   # strap hinges: a tapered strap over the cross board, a barrel on the frame
        V = [(-.485, z - .022), (-.2, z - .017), (-.11, z - .012), (-.082, z), (-.11, z + .012), (-.2, z + .017), (-.485, z + .022)]; me = bpy.data.meshes.new('strap'); me.from_pydata([(a, .0105, b) for a, b in V] + [(a, .005, b) for a, b in V], [], [tuple(range(7, 14))] + [tuple(range(6, -1, -1))] + [(j, (j + 1) % 7, 7 + (j + 1) % 7, 7 + j) for j in range(7)]); o = bpy.data.objects.new('strap', me); bpy.context.collection.objects.link(o); me.materials.append(fe); q = o.modifiers.new('edge', 'BEVEL'); q.width = .0015; q.segments = 2
        for px in (-.44, -.33, -.21, -.13): stud((px, .004, z + R.uniform(-.004, .004)), .0075, fe)
        F.box('leaf', (.05, .005, .13), (-.535, -.042, z), fe, .0015); [stud((-.54, -.045, z + d), .006, fe) for d in (-.045, .0, .045)]
        for d in (-.044, 0, .044): rod('barrel', (-.497, -.036, z + d - .0205), (-.497, -.036, z + d + .0205), .0105, fe)
        F.box('neck', (.012, .05, .04), (-.491, -.012, z), fe, .002)
    z = 1.12; F.box('plate', (.25, .005, .062), (.352, .0385, z), fe, .0015); [stud((px, .036, z + pz), .0055, fe) for px in (.24, .352, .464) for pz in (-.022, .022)]   # the bolt: plate, two staples, rod, turned-down handle, keeper in the frame
    rod('bolt', (.2, .022, z), (.53, .022, z), .0085, fe, 20); rod('handle', (.352, .02, z), (.352, -.018, z - .012), .006, fe); rod('handle2', (.352, -.016, z - .008), (.352, -.021, z - .062), .0062, fe); stud((.352, -.021, z - .066), .0095, fe).scale = (1, 1, 1)
    for px in (.275, .43): rod('st-a', (px, .038, z + .0135), (px, .01, z + .0135), .0042, fe); rod('st-b', (px, .038, z - .0135), (px, .01, z - .0135), .0042, fe); rod('st-c', (px, .010, z - .0165), (px, .010, z + .0165), .0042, fe)
    F.box('keeper', (.006, .055, .07), (.4945, .015, z), fe, .0015)
    for a, b in (((-.03, .037, 1.335), (.03, .037, 1.335)),): bpy.ops.mesh.primitive_torus_add(major_radius=.042, minor_radius=.0055, major_segments=40, location=(.28, .026, .93), rotation=(rad(82), 0, 0)); o = bpy.context.object; o.data.materials.append(fe); bpy.ops.object.shade_smooth(); stud((.28, .034, .974), .015, fe)   # pull ring
    F.light('SPOT', (.2, 3.6, .55), (0, 0, .0), COLD, 900, .05, 60, 'outside').data.volume_factor = .04
    # somebody walks up: two feet that step and stand, legs and body that shut off the light between the boards
    dark = plain('foot', (.02, .02, .02))
    for sx, F_ in ((-1, [(62, -1.75), (71, -1.02), (83, -1.02), (92, -.36), (104, -.36), (112, -.10)]), (1, [(70, -1.35), (81, -.66), (93, -.66), (103, .13)])):
        o = F.box(f'foot{sx}', (.095, .26, .075), (0, .5, .04), dark, .03); l = rod(f'leg{sx}', (0, .60, .05), (0, .62, .85), .055, dark); l.parent = o; l.matrix_parent_inverse = o.matrix_world.inverted()
        key(o, 'location', F_, 0); key(o, 'location', [(1, .04)] + [q for (a, _), (b, _) in zip(F_[::2], F_[1::2]) for q in ((a, .04), ((a + b) // 2, .085), (b, .04))], 2)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(-2, .64, 1.15)); o = bpy.context.object; o.scale = (.21, .13, .48); o.data.materials.append(dark); key(o, 'location', [(1, -2.1), (62, -1.6), (108, .01), (N, .03)], 0)
    F.light('AREA', (-2.4, -2.2, 2.6), (0, 0, 1.0), COLD, 95, .6); F.light('AREA', (1.6, -3.2, 1.5), (0, 0, .9), COLD, 13, 1.2).data.volume_factor = 0; shot((.12, -4.1, .8), (0, 0, .80), 40, 4.0, 2.8, (-.06, .75, 0))
