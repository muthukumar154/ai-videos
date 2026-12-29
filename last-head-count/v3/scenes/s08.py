"""s08: hundreds of the dead stand packed at the school gate. Real Tamil silhouettes, no lamps in the picture, one slow common sway."""
def pose08(i, move, f, **deg):
    """One villager in one pose, kept as a light shape with its own (darkened) hair cards and cloth."""
    e, rig, mesh = villager(i, (0, 0, 0), 180, move, 0); s.frame_set(f); BENDS.clear(); bend(rig, **deg); bends(); BENDS.clear(); d = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(mesh.evaluated_get(d)); m.transform(mesh.matrix_world); low_ = min(v.co.z for v in m.vertices); m.transform(Matrix.Translation((0, 0, -low_)))
    if i % 4 in (1, 3):   # wet hair hangs untidily
        for k in {k for p in m.polygons if 'haircut' in m.materials[p.material_index].name for k in p.vertices}: v = m.vertices[k]; v.co += noise.noise_vector(v.co * 20) * .005
    else:   # the men's hair is only painted on: raise it into short, rough, dark hair
        P = [v.co for v in m.vertices]; top = max(p.z for p in P); front = min(p.y for p in P if p.z > top - .1); mid = Vector((sum(p.x for p in P if p.z > top - .1) / max(1, sum(p.z > top - .1 for p in P)), front + .1, top - .11)); m.materials.append(plain('hair08', (.006, .006, .007), .95)); own = len(m.materials) - 1
        on = {v.index for v in m.vertices if v.co.z > top - .05 - (v.co.y - front) * .72 and v.co.z > top - .19}; F_ = [q for q in m.polygons if 'AvatarHead' in m.materials[q.material_index].name and all(k in on for k in q.vertices)]
        for q in F_: q.material_index = own
        for k in {k for q in F_ for k in q.vertices}: v = m.vertices[k]; v.co += (v.co - mid).normalized() * (.011 + .009 * noise.noise(v.co * 55))
    for o in (mesh, rig, e): bpy.data.objects.remove(o)
    return m
def thin(m, ratio):
    """The same shape with fewer points, for people far away in the mist."""
    o = bpy.data.objects.new('thin', m); bpy.context.collection.objects.link(o); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = ratio; r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return r
def matt(m):
    """No wet shine on hair cards in the dark."""
    for x in m.materials:
        if 'haircut' in x.name: b = next(q for q in x.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); [x.node_tree.links.remove(l) for k in ('Roughness', 'Specular IOR Level', 'Normal', 'Metallic') for l in list(b.inputs[k].links)]; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .05; b.inputs['Metallic'].default_value = 0
def few(m, i):
    """Far people need three plain colours, not ten textures: skin, hair, their own cloth."""
    c = [(.16, .17, .16), (.10, .035, .04), (.09, .11, .15), (.05, .09, .08), (.20, .19, .16), (.13, .08, .03), (.10, .045, .04), (.06, .06, .11)][i]; kind = [1 if 'hair' in x.name else 0 if 'Avatar' in x.name else 3 if 'bottom' in x.name or 'shoes' in x.name else 2 for x in m.materials]; own = [kind[q.material_index] for q in m.polygons]; m.materials.clear()
    for x in (plain('skin08', (.075, .045, .03), .7), plain('hair08', (.006, .006, .007), .95), plain(f'cloth08-{i}', c, .95), plain('low08', (.03, .03, .035), .95)): m.materials.append(x)
    for q, k in zip(m.polygons, own): q.material_index = k
    return m
def s08():
    """Hundreds of them stand at the wall, all still."""
    F.gate(gap=.06); F.night(fog=.02); bpy.data.objects['ground'].data.materials[0] = F.surface('dirt_floor', 2.4, (.26, .25, .25)); Q = random.Random(5); P8 = []
    for i, (move, f, deg) in enumerate((('m_idle_drunk_01', 14, dict(Neck=14, Head=12)), ('f_idle_breathe_02', 30, dict(Neck=10, Head=16)), ('m_idle_breathe_02', 22, dict(Spine1=7, Neck=8, Head=6)), ('f_idle_breathe_02', 61, dict(Spine1=5, Neck=16, Head=8)),
            ('m_idle_nervous_01', 40, dict(Neck=4, Head=4)), ('f_idle_breathe_02', 80, dict(Spine1=12, Neck=12, Head=10)), ('m_idle_drunk_01', 52, dict(Spine1=9, Head=14)), ('f_idle_breathe_02', 12, dict(Neck=3, Head=3)))): P8.append(pose08(i, move, f, **deg))
    N8 = [thin(m, 14000 / len(m.polygons)) if len(m.polygons) > 16000 else m for m in P8]; F8 = [few(thin(m, 3000 / len(m.polygons)), i) for i, m in enumerate(P8)]
    for m in N8: matt(m)
    spots = []; tries = 0   # packed at the gate, thinner far away; nobody stands inside another
    while len(spots) < 560 and tries < 90000:
        tries += 1; y = .55 + 23 * Q.random() ** 1.9; x = Q.gauss(0, 2.2 + y * .55) if Q.random() < .6 else Q.uniform(-14, 14); r = .40 + .016 * y + Q.random() * .12
        if abs(x) < 14 and all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b in spots): spots.append((x, y))
    ease = lambda f, x, y: math.sin(2 * math.pi * (f + 20) / 88 - y * .05 + x * .03)
    for n, (x, y) in enumerate(spots):
        k = Q.choices(range(8), (3, 4, 3, 4, 2, 3, 3, 3))[0]; o = bpy.data.objects.new(f'dead{n}', (N8 if y < 5 else F8)[k]); bpy.context.collection.objects.link(o); o.location = (x, y, 0); g = Q.gauss(1, .055) - (.1 if Q.random() < .14 else 0); g = max(.84, min(1.1, g)); o.scale = (g * Q.uniform(.94, 1.08), g * Q.uniform(.94, 1.08), g); turn = max(-.6, min(.6, math.atan2(x, y + 6) * -.35 + Q.gauss(0, .14))); own, late, lean = Q.uniform(.8, 1.35), Q.uniform(-5, 5), Q.gauss(0, 1.1)
        for f in range(1, N + 10, 6): a = ease(f + late, x, y); o.rotation_euler = (rad(lean * .6 + .35 * a), rad(lean + 1.55 * own * a), turn); o.keyframe_insert('rotation_euler', frame=f)
    print('CROWD', len(spots), 'shapes', [len(m.vertices) for m in N8 + F8])
    # the lamps stay above the picture; only their light is seen in the mist
    for x, y, z, w in ((-9.5, 21, 12.5, 12000), (3.5, 25, 14, 19000)): F.light('SPOT', (x, y, z), (x * .35, 5, 0), COLD, w, .4, 78, 'street')
    for x, y, h, t in ((-12, 27, 9.5, 40), (6.2, 27, 10.5, 200)):
        p = prop('coconut_palm', (x, y, 0), t, h)
    F.light('AREA', (-4, -6, 7), (0, 1, 1), COLD, 110, 3).data.volume_factor = 0; rim((3.5, -2.2, 3.6), (0, .6, 1.5), 26, 1.2); shot((-.6, -7.5, 4.3), (.2, 7, .9), 32, 9.5, 5.6, (.25, .9, .25))
