"""s02, the empty town at dawn. The small building kit at the top is also used by s04.py."""
import bmesh
import atexit; SPANS = []; atexit.register(lambda: print('SPANS', SPANS))
HERE = os.path.join(F.ROOT, 'v3', 'scenes')
class Nodes:
    """Short words for shader nodes: numbers or sockets both work as inputs."""
    def __init__(k, name): k.m = bpy.data.materials.new(name); k.m.use_nodes = True; k.t = k.m.node_tree; k.b = k.t.nodes['Principled BSDF']; g = k.t.nodes.new('ShaderNodeNewGeometry'); k.pos = g.outputs['Position']; k.nrm = g.outputs['Normal']; q = k.t.nodes.new('ShaderNodeSeparateXYZ'); k.t.links.new(k.pos, q.inputs[0]); k.x, k.y, k.z = q.outputs
    def put(k, sock, v):
        if isinstance(v, bpy.types.NodeSocket): k.t.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and len(sock.default_value) == 4: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(k, op, a, b=0.0): n = k.t.nodes.new('ShaderNodeMath'); n.operation = op; k.put(n.inputs[0], a); k.put(n.inputs[1], b); return n.outputs[0]
    def rng(k, v, a, b, c=0.0, d=1.0): n = k.t.nodes.new('ShaderNodeMapRange'); [k.put(n.inputs[i], q) for i, q in enumerate((v, a, b, c, d))]; return n.outputs[0]
    def mix(k, f, a, b, how='MIX'): n = k.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = how; k.put(n.inputs[0], f); k.put(n.inputs[6], a); k.put(n.inputs[7], b); return n.outputs[2]
    def dull(k, c, sat): n = k.t.nodes.new('ShaderNodeHueSaturation'); n.inputs['Saturation'].default_value = sat; k.put(n.inputs['Color'], c); return n.outputs[0]
    def scaled(k, sc, off=(0, 0, 0), vec=None): n = k.t.nodes.new('ShaderNodeMapping'); n.inputs['Scale'].default_value = sc if isinstance(sc, tuple) else (sc,) * 3; n.inputs['Location'].default_value = off; k.t.links.new(vec or k.pos, n.inputs[0]); return n.outputs[0]
    def noise(k, sc, off=(0, 0, 0), detail=4, rough=.55): n = k.t.nodes.new('ShaderNodeTexNoise'); k.put(n.inputs['Vector'], k.scaled(sc, off)); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = min(detail, 4); n.inputs['Roughness'].default_value = rough; return n.outputs[0]
    def pic(k, name, sc, upright=False, data=False):
        v = k.pos
        if upright: c = k.t.nodes.new('ShaderNodeCombineXYZ'); k.t.links.new(k.z, c.inputs[1]); k.t.links.new(k.math('ADD', k.x, k.y), c.inputs[0]); r = k.t.nodes.new('ShaderNodeCombineXYZ'); k.t.links.new(k.z, r.inputs[0]); k.t.links.new(k.math('ADD', k.x, k.y), r.inputs[1]); v = r.outputs[0]
        n = F.tex(k.t, f'{F.A}/surfaces/{name}.jpg', data); k.put(n.inputs[0], k.scaled(1 / sc, vec=v))
        if not upright: n.projection = 'BOX'; n.projection_blend = .2
        return n.outputs[0]
    def done(k, col, rough=.85, height=None, bump=.4, dist=.02, spec=.3):
        k.put(k.b.inputs['Base Color'], col); k.put(k.b.inputs['Roughness'], rough); k.b.inputs['Specular IOR Level'].default_value = spec
        if height is not None: n = k.t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value = bump; n.inputs['Distance'].default_value = dist; k.put(n.inputs['Height'], height); k.t.links.new(n.outputs[0], k.b.inputs['Normal'])
        return k.m
def stucco(name, col, band=None, band_h=.95, top=3.2, wear=1.0, seed=0.0):
    """Limewashed plaster: cloudy colour, rain streaks from the top, soil splashed at the foot, a painted lower band, chipped spots."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    k = Nodes(name); o = (seed * 3.7, seed * 1.9, seed); c = k.mix(1, k.pic('painted_plaster_wall_col', 2.3), tuple(min(1, q * 2.4) for q in col), 'MULTIPLY'); wob = k.noise(6, o, 3)
    if band: c = k.mix(k.rng(k.math('ADD', k.z, k.math('MULTIPLY', wob, .035)), band_h + .016, band_h + .022, 1, 0), c, k.mix(k.noise(1.4, o), tuple(q * .7 for q in band), band))
    cloud = k.noise(.55, o, 5, .6); c = k.mix(1, c, k.mix(k.rng(cloud, .3, .7), (.66, .66, .68), (1.12, 1.08, 1.0)), 'MULTIPLY')
    run = k.math('MULTIPLY', k.rng(k.noise((5.5, 5.5, .28), o, 6, .62), .47, .74), k.rng(k.z, top - 2.6, top, .22, 1)); c = k.mix(k.math('MULTIPLY', run, .8 * wear), c, (.045, .042, .036))
    foot = k.math('MULTIPLY', k.rng(k.math('ADD', k.z, k.math('MULTIPLY', k.noise(2.6, o, 5), -.9)), -.35, .35, 1, 0), .75); c = k.mix(foot, c, (.27, .19, .13))
    chip = k.math('MULTIPLY', k.rng(k.noise(2.1, (o[0] + 5, o[1], o[2]), 9, .68), .655 - .025 * wear, .665 - .025 * wear), 1.0); c = k.mix(chip, c, k.mix(k.noise(30, o, 2), (.17, .13, .10), (.33, .27, .21)))
    h = k.math('ADD', k.math('MULTIPLY', k.noise(45, o, 3), .12), k.math('MULTIPLY', chip, -.5)); return k.done(c, k.rng(cloud, .3, .7, .78, .95), h, .55, .02, .2)
def timber(name, paint=None, wear=.5):
    """Upright planks, bare or with old paint rubbed through."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    k = Nodes(name); p = k.pic('weathered_brown_planks_col', 1.1, True); c = p
    if paint: c = k.mix(k.rng(k.noise((9, 9, 2.4), (1, 2, 3), 6, .65), .56 - .14 * wear, .62 - .1 * wear, 1, 0), p, k.mix(.45, paint, k.mix(1, p, tuple(min(1, q * 5) for q in paint), 'MULTIPLY')))
    c = k.mix(k.rng(k.z, .5, .0, 0, .6), c, (.12, .08, .055)); return k.done(c, .8, p, .5, .015)
def iron(name, col=(.05, .06, .06)):
    if name in bpy.data.materials: return bpy.data.materials[name]
    k = Nodes(name); c = k.mix(k.rng(k.noise(7, (0, 0, 0), 6, .65), .5, .62), col, (.15, .06, .025)); return k.done(c, .65, k.noise(40), .2)
def grey(name, col=(.34, .32, .29), seed=0.0):
    """Plain cement with stains."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    k = Nodes(name); p = k.dull(k.pic('concrete_floor_col', 1.7), .3); c = k.mix(1, p, tuple(min(1, q * 2.6) for q in col), 'MULTIPLY'); c = k.mix(k.math('MULTIPLY', k.rng(k.noise((2.2, 2.2, .7), (seed, 0, 0), 7, .66), .45, .7), .7), c, (.05, .046, .04)); return k.done(c, .9, p, .5)
def clay(name, col=(.36, .13, .065)):
    """Roof tiles: every tile its own shade, soot and moss."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    k = Nodes(name); a = k.t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'one'; c = k.mix(a.outputs['Fac'], tuple(q * .42 for q in col), tuple(q * 1.25 for q in col)); c = k.mix(k.rng(k.noise(1.6, detail=7, rough=.7), .47, .68, 0, .8), c, (.045, .045, .03)); return k.done(c, .9, k.noise(55), .3)
def tin(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    k = Nodes(name); p = k.pic('rusty_metal_02_col', 1.5); c = k.mix(1, p, (.42, .36, .32), 'MULTIPLY'); c = k.mix(k.rng(k.noise(1.2, detail=6), .42, .65, 0, .85), c, (.12, .055, .028)); m = k.done(c, .6, k.noise(30), .2); return m
def shape(name, V, Q, mat, smooth=False):
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], Q); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.materials.append(mat); [setattr(p, 'use_smooth', smooth) for p in m.polygons]; return o
def blocks(name, L, mat, bevel=0):
    """Many boxes as one object. L: (size, middle) or (size, middle, turn about z, tilt about x, tilt about y) in degrees."""
    V = []; Q = []
    for sz, at, *r in L:
        M = Matrix.Translation(at) @ Euler((rad(r[1]) if len(r) > 1 else 0, rad(r[2]) if len(r) > 2 else 0, rad(r[0]) if r else 0)).to_matrix().to_4x4(); b = len(V); V += [M @ Vector((sz[0] * i / 2, sz[1] * j / 2, sz[2] * l / 2)) for i in (-1, 1) for j in (-1, 1) for l in (-1, 1)]; Q += [tuple(b + q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    o = shape(name, V, Q, mat)
    if bevel: q = o.modifiers.new('edge', 'BEVEL'); q.width = bevel; q.segments = 2
    return o
def pipe(name, pts, r, mat, sag=0):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 2; p = c.splines.new('POLY'); p.points.add(len(pts) - 1)
    for a, b in zip(p.points, pts): a.co = (*b, 1)
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); c.materials.append(mat); return o
def wire(a, b, sag, mat, r=.009): a, b = Vector(a), Vector(b); return pipe('wire', [a.lerp(b, i / 14) - Vector((0, 0, 4 * sag * (i / 14) * (1 - i / 14))) for i in range(15)], r, mat)
def cut(o, L):
    """Real openings: boxes taken out of a wall."""
    c = blocks(o.name + '-cut', L, plain('hole', (.01, .012, .015))); c.hide_render = True; c.hide_viewport = False; c.display_type = 'WIRE'; q = o.modifiers.new('cut', 'BOOLEAN'); q.object = c; q.operation = 'DIFFERENCE'; q.solver = 'EXACT'; return o
def tiled(name, side, xh, xl, y0, y1, zh, zl, mat, w=.21, l=.29):
    """A sloping roof of clay tiles from (xh, zh) down to (xl, zl). side only turns the faces."""
    n = max(1, int((y1 - y0) / w)); L = math.hypot(xl - xh, zl - zh); k = max(1, int(L / l)); V = []; Q = []; A_ = []; nx, nz = -(zl - zh) / L * (1 if xl > xh else -1), abs(xl - xh) / L; nx = abs(nx) * (1 if xl > xh else -1)
    for j in range(k):
        for i in range(n):
            t0, t1 = j / k, (j + 1.12) / k; one = R.random(); dy = R.uniform(-.008, .008); lift = R.uniform(0, .012) + (.03 if R.random() < .03 else 0); b = len(V)
            for t, up in ((t0, 0), (t1, .035)):
                for q in range(6):
                    u = q / 5; y = y0 + (i + u * 1.06) * w + dy; h = .042 * math.sin(math.pi * u) + up + lift + .02 * noise.noise((y * .7, t * 2, xh)); x, z = xh + (xl - xh) * t, zh + (zl - zh) * t; V.append((x + nx * h, y, z + nz * h))
            for q in range(5): Q.append((b + q, b + q + 1, b + q + 7, b + q + 6)); A_.append(one)
    o = shape(name, V, Q, mat, True); a = o.data.attributes.new('one', 'FLOAT', 'FACE'); a.data.foreach_set('value', A_); q = o.modifiers.new('thick', 'SOLIDIFY'); q.thickness = .012; return o
def sheet(name, xh, xl, y0, y1, zh, zl, mat, pitch=.09):
    """Bent, wavy tin."""
    n = int((y1 - y0) / pitch * 4); V = []; Q = []
    for j in range(5):
        for i in range(n + 1): y = y0 + (y1 - y0) * i / n; t = j / 4; V.append((xh + (xl - xh) * t + .03 * noise.noise((y * 1.5, 3, xh)) * t, y, zh + (zl - zh) * t + .014 * math.sin(i * math.pi / 2) + .05 * noise.noise((y * .8, t, xh)) * t))
    for j in range(4):
        for i in range(n): a = j * (n + 1) + i; Q.append((a, a + 1, a + n + 2, a + n + 1))
    o = shape(name, V, Q, mat, True); q = o.modifiers.new('thick', 'SOLIDIFY'); q.thickness = .004; return o
def decal(name, png, at, size, normal, col, strength=.9, rough=.9, wear=.55, up=(0, 0, 1)):
    """Lettering or powder laid on a surface, partly worn away."""
    k = Nodes(name); uv = k.t.nodes.new('ShaderNodeTexCoord'); n = F.tex(k.t, f'{HERE}/{png}'); k.t.links.new(uv.outputs['UV'], n.inputs[0]); a = k.math('MULTIPLY', n.outputs[1], k.math('MULTIPLY', k.rng(k.noise(7, detail=7, rough=.7), wear - .13, wear + .07, 1, .12), strength)); k.done(col, rough); k.put(k.b.inputs['Alpha'], a); k.m.surface_render_method = 'DITHERED'
    N_ = Vector(normal).normalized(); U = Vector(up); X = U.cross(N_).normalized(); P = Vector(at) + N_ * .006; w, h = size; o = shape(name, [P - X * w / 2 - U * h / 2, P + X * w / 2 - U * h / 2, P + X * w / 2 + U * h / 2, P - X * w / 2 + U * h / 2], [(0, 1, 2, 3)], k.m); l = o.data.uv_layers.new(); [setattr(l.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_shadow = False; return o
def mend_auto(e):
    """The download draws the whole auto as see-through (only its glass is), so inner black panels showed in front of the outer ones. Only the glass stays clear; road dust goes on the lower half."""
    for m in {m for o in e.children if o.type == 'MESH' for m in o.data.materials}:
        m.surface_render_method = 'DITHERED'; m.use_transparent_shadow = True; t = m.node_tree; p = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); al = p.inputs['Alpha']; c = p.inputs['Base Color']
        if al.links: g = t.nodes.new('ShaderNodeMapRange'); g.inputs[1].default_value, g.inputs[2].default_value, g.inputs[3].default_value = .62, .8, .45; t.links.new(al.links[0].from_socket, g.inputs[0]); t.links.new(g.outputs[0], al)
        [t.links.remove(l) for l in list(p.inputs['Roughness'].links)]; p.inputs['Roughness'].default_value = .42; [t.links.remove(l) for l in list(p.inputs['Metallic'].links)]; p.inputs['Metallic'].default_value = 0
        if c.links:
            s_ = c.links[0].from_socket; ge = t.nodes.new('ShaderNodeNewGeometry'); z = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(ge.outputs['Position'], z.inputs[0]); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 6; t.links.new(ge.outputs['Position'], no.inputs['Vector']); a = t.nodes.new('ShaderNodeMapRange'); a.inputs[1].default_value, a.inputs[2].default_value, a.inputs[3].default_value, a.inputs[4].default_value = 1.0, .1, .06, .75; t.links.new(z.outputs[2], a.inputs[0]); q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; t.links.new(a.outputs[0], q.inputs[0]); t.links.new(no.outputs[0], q.inputs[1]); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; t.links.new(q.outputs[0], x.inputs[0]); t.links.new(s_, x.inputs[6]); x.inputs[7].default_value = (.27, .17, .11, 1); t.links.new(x.outputs[2], c)
    return e
def span(e):
    """Where a placed model really is."""
    bpy.context.view_layer.update(); P = [o.matrix_world @ v.co for o in e.children for v in o.data.vertices]; SPANS.append((e.name, [round(f(q[i] for q in P), 2) for i in range(3) for f in (min, max)])); return e
def ground(name, x0, x1, y0, y1, tracks, nx, ny, col=(.46, .37, .28), hump=.05):
    """Earth road: soft dips, wheel tracks with tread, damp darker spots. tracks: functions x(y). Returns the height function."""
    def rut(x, y): return max((max(0, 1 - ((x - t(y)) / .16) ** 2) for t in tracks), default=0) * (.55 + .45 * noise.noise((x * .3, y * .35, 7)))
    def high(x, y): return hump * noise.noise((x * .45, y * .3, 2)) + .02 * noise.noise((x * 2.1, y * 1.7, 5)) + .007 * noise.noise((x * 7, y * 7, 1)) - .035 * rut(x, y)
    V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * (j / ny) ** 1.9, 0) for j in range(ny + 1) for i in range(nx + 1)]; A_ = [rut(x, y) for x, y, _ in V]; V = [(x, y, high(x, y)) for x, y, _ in V]
    k = Nodes(name); p = k.dull(k.pic('dirt_floor_col', 2.6), .5); a = k.t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rut'; c = k.mix(1, p, tuple(min(1, q * 1.9) for q in col), 'MULTIPLY'); c = k.mix(k.rng(k.noise(.5, detail=6, rough=.62), .38, .66), c, k.mix(1, c, (.52, .47, .44), 'MULTIPLY')); c = k.mix(k.rng(k.noise(3.1, detail=8, rough=.7), .52, .68, 0, .55), c, (.36, .30, .24)); c = k.mix(k.math('MULTIPLY', a.outputs['Fac'], .72), c, (.075, .055, .042))
    w = k.t.nodes.new('ShaderNodeTexWave'); w.bands_direction = 'Y'; w.inputs['Scale'].default_value = 7; w.inputs['Distortion'].default_value = 1.2; k.t.links.new(k.pos, w.inputs['Vector']); h = k.math('ADD', k.math('MULTIPLY', w.outputs[1], k.math('MULTIPLY', a.outputs['Fac'], .5)), k.math('ADD', k.math('MULTIPLY', p, .6), k.math('MULTIPLY', k.noise(24, detail=6, rough=.7), .7)))
    o = shape(name, V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], k.done(c, k.rng(a.outputs['Fac'], 0, 1, .95, .72), h, .7, .025, .2), True); q = o.data.attributes.new('rut', 'FLOAT', 'POINT'); q.data.foreach_set('value', A_); return high
def litter(high, n, x0, x1, y0, y1, seed=3):
    """Dry leaves, torn paper, small stones. Thicker towards the walls."""
    q = random.Random(seed); kinds = [('leaf', [(.16, .075, .03), (.24, .13, .05), (.09, .07, .03)], .05), ('scrap', [(.5, .47, .4), (.38, .30, .2), (.14, .2, .28)], .06)]
    for nm, cols, sz in kinds:
        for ci, col in enumerate(cols):
            V = []; Q = []
            for _ in range(int(n * (.27 if nm == 'leaf' else .035))):
                x = q.uniform(x0, x1); x = x if q.random() < .4 else (x0 + abs(q.gauss(0, .5)) if q.random() < .5 else x1 - abs(q.gauss(0, .5))); y = y0 + (y1 - y0) * q.random() ** 1.5; a = q.uniform(0, 6.3); r = sz * q.uniform(.5, 1.25); wd = q.uniform(.35, .6) if nm == 'leaf' else q.uniform(.5, 1); b = len(V); up = q.uniform(.1, .5) * r
                for u, v, h in ((-1, 0, up), (0, -wd, 0), (1, 0, up * q.uniform(.3, 1.4)), (0, wd, up * .4)): xx, yy = x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a)); V.append((xx, yy, high(x, y) + .008 + h))
                Q += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3)]
            if V: shape(f'{nm}{ci}', V, Q, plain(f'{nm}{ci}', col, .9))
    V = []; Q = []; ico = bmesh.new(); bmesh.ops.create_icosphere(ico, subdivisions=1, radius=1); iv = [v.co.copy() for v in ico.verts]; iq = [tuple(v.index for v in f.verts) for f in ico.faces]; ico.free()
    for _ in range(int(n * .7)):
        x = q.uniform(x0, x1); y = y0 + (y1 - y0) * q.random() ** 1.6; r = q.uniform(.006, .02) * (2 if q.random() < .06 else 1); b = len(V); t = q.uniform(0, 9)
        for v in iv: w = v * r * (1 + .5 * noise.noise(v * 1.3 + Vector((t, 0, 0)))); V.append((x + w.x * 1.2, y + w.y, high(x, y) + r * .25 + w.z * .65))
        Q += [tuple(b + i for i in f) for f in iq]
    shape('stones', V, Q, grey('stone', (.26, .20, .15)), True)
def weeds(name, spots, high, col=(.10, .13, .04)):
    """Tufts of half-dry grass. spots: (x, y, height)."""
    V = []; Q = []
    for x, y, h in spots:
        for _ in range(R.randint(9, 20)):
            a = R.uniform(0, 6.3); d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((x, y, 0)) + d * R.uniform(0, .05); p.z = high(x, y) - .01; l = h * R.uniform(.45, 1.1); o = R.uniform(.15, .75) * l; w = Vector((-d.y, d.x, 0)) * R.uniform(.002, .0045); b = len(V)
            for t in (0, .5, 1): c = p + d * o * t * t + Vector((0, 0, l * (t - .25 * t * t))); V += [c - w * (1 - t * .9), c + w * (1 - t * .9)]
            Q += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4)]
    k = Nodes(name); k.done(k.mix(k.noise(4), col, (.26, .20, .08)), .8); return shape(name, V, Q, k.m)
def bars(L, x0, x1, z0, z1, at, along='y', step_=.13):
    """Window grille as boxes appended to L. at is the fixed coordinate."""
    P = lambda a, z, w, h: L.append(((.014, w, h), (at, a, z))) if along == 'y' else L.append(((w, .014, h), (a, at, z)))
    n = max(2, int((x1 - x0) / step_)); [P(x0 + (x1 - x0) * i / n, (z0 + z1) / 2, .014, z1 - z0) for i in range(1, n)]; [P((x0 + x1) / 2, z0 + (z1 - z0) * q, x1 - x0, .018) for q in (.08, .5, .92)]
def front(i, side, y, w, h, col, band, door, paint, wins=(1.25,), roof='slab', X=3.75, upper=(), step_h=.3):
    """One house on the street: real openings, doors, grilles, steps, roof edge, pipe, meter. y is its middle; door and wins are measured from it."""
    f = side * X; S = lambda d: f + side * d; P = 'n' if side < 0 else 'e'; wall = stucco(f'lime{i}', col, band, .85 + .12 * (i % 3), h, .7 + .25 * (i % 3), i + 1.0); cem = grey('cement'); pt = timber(f'paint{i}', paint, .3 + .2 * (i % 3)); fr = timber('frame', (.10, .055, .03), .3); ir = iron('grille'); z0 = step_h; H_ = []; L = []; wood = []; leaf = []; ce = []
    H_.append(((.5, 1.0, 2.0), (S(0), y + door, z0 + 1.0)))
    for q in wins: H_.append(((.5, .95, 1.1), (S(0), y + q, 1.72 + z0 * .4)))
    for q in upper: H_.append(((.5, 1.0, 1.25), (S(0), y + q, 4.75)))
    b = F.box(f'house{side}{i}', (4, w, h), (S(2), y, h / 2), wall, 0); cut(b, H_); q = b.modifiers.new('edge', 'BEVEL'); q.width = .02; q.segments = 2; q.limit_method = 'ANGLE'
    for sx in (-1, 1):   # door: two leaves, one a little open now and then
        leaf.append(((.035, .455, 1.9), (S(.2), y + door + sx * .232, z0 + .97))); wood += [((.12, .07, 2.0), (S(.12), y + door + sx * .485, z0 + 1.0)), ((.02, .36, .09), (S(.175), y + door + sx * .232, z0 + .5)), ((.02, .36, .09), (S(.175), y + door + sx * .232, z0 + 1.35))]
    wood += [((.12, 1.04, .08), (S(.12), y + door, z0 + 1.98))]; L.append(((.02, .3, .02), (S(.165), y + door, z0 + 1.08))); L.append(((.03, .06, .08), (S(.15), y + door + .03, z0 + 1.02)))
    for lvl, Z_, hh in [(q, 1.72 + z0 * .4, 1.1) for q in wins] + [(q, 4.75, 1.25) for q in upper]:
        a = y + lvl; bars(L, a - .45, a + .45, Z_ - hh / 2, Z_ + hh / 2, S(.09)); wood += [((.09, .06, hh), (S(.1), a + sx * .455, Z_)) for sx in (-1, 1)] + [((.09, .95, .06), (S(.1), a, Z_ + sx * (hh / 2 - .02))) for sx in (-1, 1)]; ce.append(((.24, 1.2, .07), (S(-.06), a, Z_ - hh / 2 - .03)))
        shut = R.random()   # shutters: closed, half closed or open on a dark room
        for sx in (-1, 1):
            if shut < .45 or (shut < .75 and sx > 0): leaf.append(((.03, .43, hh - .08), (S(.19), a + sx * .22, Z_)))
            else: leaf.append(((.40, .03, hh - .1), (S(-.17), a + sx * .5, Z_), -side * sx * R.uniform(4, 26)))
        if Z_ > 3: ce.append(((.55, 1.4, .07), (S(-.25), a, Z_ + hh / 2 + .16), 0, 0, side * 5))
    ce += [((.75, 1.5, step_h * .5), (S(-.36), y + door, step_h * .25)), ((.4, 1.3, step_h * .5), (S(-.19), y + door, step_h * .75))]
    if roof == 'tile':
        ze, zt = 2.42, 3.15; tiled(f'tiles{i}', side, S(.05), S(-1.25), y - w / 2 - .1, y + w / 2 + .1, zt, ze, clay('clay')); n = 4; ce_top = .5
        for j in range(n): a = y - w / 2 + .25 + (w - .5) * j / (n - 1); a = a + (.3 if abs(a - y - door) < .5 else 0); wood += [((.1, .1, 2.0), (S(-1.0), a, 1.45), R.uniform(-4, 4), 0, R.uniform(-1.2, 1.2)), ((.2, .2, .1), (S(-1.0), a, .42))]
        wood += [((.09, w + .1, .11), (S(-1.0), y, 2.48))]; wood += [((1.45, .05, .07), (S(-.58), y - w / 2 + .15 + (w - .3) * j / 9, 2.74), 0, 0, -side * 29.5) for j in range(10)]
        lo, hi = y - w / 2 + .05, y + w / 2 - .05; d0, d1 = y + door - .62, y + door + .62
        for a, c in ((lo, d0), (d1, hi)):   # the raised sitting ledge along the wall
            if c - a > .3: F.box(f'ledge{i}{a:.1f}', (1.15, c - a, .4), (S(-.57), (a + c) / 2, .2), stucco('ledge', (.30, .085, .05), None, top=2, wear=.8), .03)
        tiled(f'main{i}', side, S(2.1), S(-.25), y - w / 2 - .15, y + w / 2 + .15, h + 1.05, h - .05, clay('clay'))
        shape(f'gable{i}', [(S(0), y + sx * w / 2, h - .03) for sx in (-1, 1)] + [(S(2.1), y + sx * w / 2, h + 1) for sx in (-1, 1)] + [(S(4), y + sx * w / 2, h - .03) for sx in (-1, 1)], [(0, 2, 4), (1, 5, 3)], wall)
    else:
        ce += [((4.15, w + .12, .09), (S(1.95), y, h - .42)), ((.3, w + .1, .07), (S(.08), y, h + .03))]
        if roof == 'tin': sheet(f'tin{i}', S(.02), S(-1.15), y - w * .46, y + w * .46, 2.95, 2.6, tin('tin')); wood += [((1.2, .05, .05), (S(-.55), y + (j - 1.5) * w * .28, 2.73), 0, 0, -side * 16.7) for j in range(4)] + [((.05, w * .92, .05), (S(-1.05), y, 2.58))]
        else: ce.append(((.85, w * .82, .08), (S(-.4), y - .1, 2.72 + .1 * (i % 2)), 0, 0, side * 2))
    pa = y + (w / 2 - .22) * (1 if i % 2 else -1); pipe(f'drain{i}', [(S(-.06), pa, h - .5), (S(-.06), pa, .5), (S(-.14), pa, .32)], .04, plain('drain', (.30, .31, .31), .6)); m = y + door + .85; blocks(f'meter{i}', [((.09, .2, .28), (S(-.04), m, 2.05 + z0 * .3))], plain('meter', (.16, .17, .16), .6), .01); pipe(f'lead{i}', [(S(-.02), m, 2.2), (S(-.02), m + .02, h - .5), (S(-.1), m, h - .3)], .008, plain('pole', (.05, .05, .05)))
    blocks(f'iron{i}', L, ir); blocks(f'wood{i}', wood, fr, .006); blocks(f'leaf{i}', leaf, pt, .004); blocks(f'cem{i}', ce, cem, .015); return S
def poster(side, X, y, z, w, h, seed):
    """A faded, torn bill: colour blocks and lines that cannot be read."""
    q = random.Random(seed); k = Nodes(f'bill{seed}'); base = q.choice([(.5, .42, .2), (.42, .16, .12), (.2, .32, .38), (.5, .48, .42)]); zz = k.rng(k.z, z - h / 2, z + h / 2); ln = k.math('MULTIPLY', k.math('GREATER_THAN', k.math('FRACT', k.math('MULTIPLY', zz, 9)), .5), k.math('GREATER_THAN', k.noise((14, 14, 2), (seed, 0, 0), 2), .47)); c = k.mix(k.math('MULTIPLY', ln, k.math('LESS_THAN', zz, .42)), base, tuple(v * .25 for v in base)); c = k.mix(k.math('GREATER_THAN', zz, .84), c, (.35, .05, .04)); blob = k.rng(k.noise(5.5, (seed, seed, 0), 2), .5, .56); c = k.mix(k.math('MULTIPLY', blob, k.math('GREATER_THAN', zz, .46)), c, (.09, .06, .05)); c = k.mix(.4, c, (.3, .27, .22)); k.done(c, .9); k.put(k.b.inputs['Alpha'], k.rng(k.noise(6, (seed, 2, 1), 7, .7), .60, .61, 1, 0)); k.m.surface_render_method = 'DITHERED'
    x = side * X - side * .008; o = shape(f'bill{seed}', [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2 + .01), (x, y + w / 2 + .006, z + h / 2), (x, y - w / 2, z + h / 2 - .008)], [(0, 1, 2, 3)], k.m); return o
def quick():
    """Even mist and rough walls need fewer samples: keeps a full-size picture inside the time budget."""
    if FULL: e = s.eevee; e.taa_render_samples = 48; e.volumetric_tile_size = '8'; e.volumetric_samples = 64; e.ray_tracing_options.resolution_scale = '4'
def dawn_sky(low_, mid, high_, power, glow=None, glow_dir=(0, 1, .1), glow_size=.8, clouds=.35):
    """Colour rising from the horizon, thin torn clouds and one warm side."""
    t = s.world.node_tree; b = next(n for n in t.nodes if n.type == 'BACKGROUND'); b.inputs[1].default_value = power; g = t.nodes.new('ShaderNodeTexCoord'); x = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Generated'], x.inputs[0]); r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*low_, 1); e[1].position = .75; e[1].color = (*high_, 1); m = e.new(.22); m.color = (*mid, 1); t.links.new(x.outputs[2], r.inputs[0]); c = r.outputs[0]
    def mix(f, a, col, how='MIX'): n = t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = how; t.links.new(f, n.inputs[0]); t.links.new(a, n.inputs[6]); n.inputs[7].default_value = (*col, 1); return n.outputs[2]
    mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 7); t.links.new(g.outputs['Generated'], mp.inputs[0]); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.5; no.inputs['Detail'].default_value = 8; no.inputs['Roughness'].default_value = .6; t.links.new(mp.outputs[0], no.inputs['Vector']); f = t.nodes.new('ShaderNodeMapRange'); f.inputs[1].default_value, f.inputs[2].default_value, f.inputs[4].default_value = .48, .72, clouds; t.links.new(no.outputs[0], f.inputs[0])
    c = mix(f.outputs[0], c, tuple(q * 1.5 for q in (glow or mid)))
    if glow: d = t.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; t.links.new(g.outputs['Generated'], d.inputs[0]); d.inputs[1].default_value = Vector(glow_dir).normalized(); f = t.nodes.new('ShaderNodeMapRange'); f.interpolation_type = 'SMOOTHSTEP'; f.inputs[1].default_value, f.inputs[2].default_value = 1 - glow_size, 1; t.links.new(d.outputs['Value'], f.inputs[0]); c = mix(f.outputs[0], c, glow)
    t.links.new(c, b.inputs[0])
def tower(x, y, h):
    """A temple tower far off in the haze: only its outline is read."""
    m = grey('tower', (.42, .34, .28)); L = [((9, 6, h * .22), (x, y, h * .11))]; z = h * .22
    for i in range(7):
        k = 1 - i * .115; w = 8.2 * k; d = h * .092; L += [((w, 5 * k, d * .78), (x, y, z + d * .39)), ((w + .5, 5 * k + .5, d * .2), (x, y, z + d * .88))]
        for j in range(9): u = (j / 8 - .5) * w; L.append(((.42 * k, .4, d * R.uniform(.55, .8)), (x + u, y - 2.6 * k, z + d * .42)))
        z += d
    L.append(((2.6, 1.6, h * .05), (x, y, z))); blocks('tower', L, m, .05); bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.85, depth=2.8, location=(x, y, z + .55), rotation=(0, rad(90), 0)); bpy.context.object.data.materials.append(m)
    for j in range(5): bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=.16, depth=.8, location=(x + (j - 2) * .6, y, z + 1.7)); bpy.context.object.data.materials.append(m)
def s02():
    """The empty town at dawn: low sun on the right-hand houses, the left side still in blue shade."""
    sky((.36, .45, .6), .5, .0085, (.92, .95, 1)); SUN = Vector((-40, 44, 21)); dawn_sky((.62, .52, .50), (.36, .44, .60), (.10, .18, .38), .6, (1.5, .80, .42), (-.4, 1, .12), .3)
    high = ground('road', -7, 7, -2.5, 95, [lambda y: -1.15 + .25 * math.sin(y * .17), lambda y: .12 + .25 * math.sin(y * .17), lambda y: .75 + .35 * math.sin(y * .11 + 1), lambda y: 2.0 + .35 * math.sin(y * .11 + 1)], 200, 260)
    quick()
    B, C_, G_, Y_, P_ = (.42, .55, .60), (.62, .55, .42), (.40, .54, .42), (.66, .47, .20), (.62, .36, .32); red, blue, brown = (.26, .07, .05), (.08, .17, .27), (.17, .10, .07); dp = [(.07, .20, .25), (.05, .16, .10), (.20, .08, .04), (.10, .16, .30)]
    left = [(4.5, 5.6, 3.05, B, red, -.6, (1.35, -1.95), 'tile', ()), (10.6, 5.4, 6.3, C_, brown, .9, (-1.1,), 'slab', (-1.2, 1.2)), (17.6, 5.8, 3.0, G_, red, 0, (-1.7, 1.7), 'tile', ()), (24.2, 5.6, 3.7, P_, brown, -1, (1,), 'tin', ()), (30.6, 5.6, 6.6, Y_, red, 1, (-1,), 'slab', (-1.2, 1.2)), (37, 5.8, 3.1, C_, blue, 0, (1.6,), 'tile', ()), (43.6, 5.8, 3.8, B, brown, 0, (1.6,), 'tin', ()), (51, 6, 6.4, P_, red, 0, (1.6,), 'slab', (-1.2, 1.2))]
    right = [(3.7, 5.6, 3.7, Y_, red, -.9, (1.1,), 'tin', ()), (14.9, 5.8, 3.05, P_, blue, .2, (-1.7, 1.7), 'tile', ()), (21.6, 5.8, 6.5, C_, red, -1, (.9,), 'slab', (-1.2, 1.2)), (28.4, 5.6, 3.6, B, brown, 0, (1.6,), 'tin', ()), (35, 5.8, 3.0, G_, red, 0, (1.6,), 'tile', ()), (41.8, 5.8, 6.4, Y_, brown, 0, (1.6,), 'slab', (-1.2, 1.2)), (49, 6, 3.4, P_, blue, 0, (1.6,), 'tin', ())]
    for sd, row, k0 in ((-1, left, 0), (1, right, 20)):
        for i, (y, w, h, c, b, d, wi, ro, up) in enumerate(row): front(k0 + i, sd, y, w, h, c, b, d, dp[(i + k0 // 7) % 4], wi, ro, 3.75 + .25 * ((i * 7) % 3) / 2, up)
    dr = []   # drain slabs along both sides, none quite level
    for sd in (-1, 1):
        y = -2
        while y < 45: l = R.uniform(.55, .95); dr.append(((.42, l, .07), (sd * 3.0 + R.uniform(-.02, .02), y + l / 2, .035 + R.uniform(-.012, .015)), R.uniform(-2, 2), R.uniform(-1.5, 1.5), R.uniform(-2, 2))) if R.random() > .06 else None; y += l + R.uniform(.01, .05)
    blocks('drain', dr, grey('slab', (.30, .27, .23), 4), .012); litter(high, 900, -2.9, 2.9, -.4, 26)
    weeds('weeds', [(sd * R.uniform(2.6, 2.82), 1.5 + 22 * R.random() ** 1.4, R.uniform(.06, .24)) for sd in (-1, 1) for _ in range(34)], high)
    pc = grey('polecement', (.30, .29, .27), 7); blk = plain('pole', (.05, .05, .05)); ce = plain('insul', (.5, .47, .42), .3)
    for i in range(6):
        y = 3 + i * 9.4; lean = R.uniform(-1.5, 1.5); o = F.box(f'pole{i}', (.17, .14, 6.8), (2.78, y, 3.2), pc, .02); o.rotation_euler.y = rad(lean); F.box(f'arm{i}', (1.3, .07, .07), (2.78 + lean * .045, y, 6.1), iron('grille'))
        for x in (-.55, 0, .55): blocks(f'ins{i}{x}', [((.06, .06, .13), (2.78 + x, y, 6.2))], ce, .015); wire((2.78 + x, y, 6.26), (2.78 + x, y + 9.4, 6.26), .42 + .1 * x, blk, .011)
        if i: wire((2.78, y, 6.1), (-3.8, y + R.uniform(-3, 3), 4 + R.uniform(-.9, .8)), .45, blk, .008); wire((2.78, y, 5.9), (3.9, y + 2.4, 3.3), .15, blk, .008)
    for i, (sd, X, y, z, w, h) in enumerate(((-1, 3.75, 8.35, 1.5, .5, .72), (-1, 3.75, 8.95, 1.58, .5, .7), (-1, 3.75, 12.95, 1.55, .5, .7), (1, 3.75, 5.75, 1.6, .5, .7), (1, 3.75, 18.9, 1.5, .5, .7))): poster(sd, X + .12 * (sd < 0 and y > 8), y, z, w, h, 40 + i)
    F.box('teaboard', (.05, 2.3, .55), (3.72, 3.9, 3.25), iron('teapaint', (.05, .13, .2)), .008); decal('tea', 's02_tea.png', (3.69, 3.9, 3.25), (1.9, .47), (-1, 0, 0), (.62, .55, .38))
    decal('kolam', 's02_kolam.png', (-2.05, 4.0, high(-2.05, 4.0) + .03), (1.0, 1.0), (0, 0, 1), (.75, .72, .68), .85, wear=.5, up=(0, 1, 0))
    line = wire((-3.6, 7.75, 2.75), (-2.7, 12.6, 2.6), .12, blk, .005)   # a dhoti left on the line, moving a little
    n = 26; V = [(-3.42 + .16 * j / n + .05 * math.sin(j * 1.1) * (i / n + .2), 8.7 + 1.15 * j / n, 2.58 - 1.05 * i / n - .02 * math.sin(j * .5)) for i in range(n + 1) for j in range(n + 1)]; k = Nodes('dhoti'); k.done(k.mix(k.math('GREATER_THAN', k.z, 1.63), (.35, .05, .04), k.mix(k.noise(3), (.42, .39, .33), (.6, .57, .5))), .95, k.noise(300, detail=1), .2, .003); o = shape('dhoti', V, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)], k.m, True); g = o.vertex_groups.new(name='loose'); [g.add([i], min(1, (i // (n + 1)) / n), 'REPLACE') for i in range(len(V))]; q = o.modifiers.new('wind', 'WAVE'); q.use_normal = True; q.height = .07; q.width = .8; q.narrowness = 1.6; q.speed = .022; q.vertex_group = 'loose'; q.time_offset = -200
    for x, y, rz in ((-1.35, 4.6, 25), (-1.02, 5.2, 80)):
        so = F.box(f'slipper{x}', (.095, .25, .022), (x, y, high(x, y) + .016), plain('slipper', (.05, .10, .2)), .01); so.rotation_euler.z = rad(rz); D = Matrix.Rotation(rad(rz), 3, 'Z'); O = Vector((x, y, high(x, y) + .02))
        for sx in (-1, 1): pipe('strap', [O + D @ Vector(v) for v in ((0, .075, .01), (sx * .02, .05, .035), (sx * .044, -.01, .012))], .006, plain('strap', (.03, .05, .1)))
    n = 8; V = [(.21 * (i / n - .5), .30 * (j / n - .5), .03 * math.sin(i / n * 3) + .025 * noise.noise((i * .4, j * .5, 0))) for i in range(n + 1) for j in range(n + 1)]; p = shape('paper', V, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)], plain('paper', (.55, .52, .44)), True)
    for f in range(1, N + 1, 4): t = f / N; x, y = 1.7 - 2.4 * t, 6.0 - 1.1 * t; p.location = (x, y, high(x, y) + .07 + .17 * abs(math.sin(t * 7)) * (1 - .4 * t)); p.rotation_euler = (t * 5.2, t * 3.4, t * 4); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
    st = prop('store_one', (4.75, 9.2, 0), 180); span(st)
    for m in {m for o in st.children for m in o.data.materials}:   # a sign without anybody's name or number
        for q in m.node_tree.nodes:
            if q.type == 'TEX_IMAGE' and any(l.to_node.type != 'NORMAL_MAP' and l.to_socket.name in ('Base Color', 'A', 'B', 'Color') for l in q.outputs[0].links): q.image = bpy.data.images.load(f'{HERE}/s02_store.png', check_existing=True)
        b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); [m.node_tree.links.remove(l) for n in ('Roughness', 'Metallic') for l in list(b.inputs[n].links)]; b.inputs['Roughness'].default_value = .8; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .2
    span(mend_auto(prop('autorikshaw_-_indian_tuk_tuk', (-1.75, 9.3, high(-1.75, 9.3)), 24, 2.7))); span(prop('hindustan_ambassador', (1.35, 17.5, 0), -78, 4.4)); span(prop('vintage_bicycle', (1.25, 5.0, high(1.25, 5) + .15), 28, 1.75, 86))
    for x, y, h, a in ((-7.6, 14.3, 9.5, 0), (7.6, 11.8, 10, 130), (-7.2, 27.5, 11, 70), (8.4, 25, 12, 200), (-8, 48, 12, 30), (7.5, 55, 11, 90)): prop('coconut_palm', (x, y, 0), a, h)
    tower(-1.5, 92, 21); F.light('SUN', SUN, (0, 0, 0), (1, .66, .38), 11, .02)
    shot((-.5, -1.5, .95), (.05, 20, 1.9), 30, 8, 5.6, (0, .9, 0))
