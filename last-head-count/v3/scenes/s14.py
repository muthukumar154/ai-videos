"""s14: the key turns. Same door, frame and wall as s13."""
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
def s14():
    """The key turns."""
    F.night(fog=.01); wall_with_hole(.9, 1.9, 13, 2.7, aged('tank-wall', 'painted_plaster_wall', 1.9, (.62, .6, .54))); fr = F.surface('green_metal_rust', .9, (.4, .44, .42), .4); [F.box(f'jamb{x}', (.05, .1, 1.95), (x, .0, .975), fr, .006) for x in (-.475, .475)]; F.box('lintel', (1.0, .1, .05), (0, 0, 1.94), fr, .006); metal_door(.9, 1.9); steel = padlock(); k = bpy.data.objects.new('key', None); bpy.context.collection.objects.link(k); k.location = (.27, -.1, 1.026); bpy.context.view_layer.update()
    F.box('hole', (.004, .002, .014), (.27, -.0985, 1.026), plain('hole', (.01, .01, .012)), 0); F.box('shaft', (.005, .045, .008), (.27, -.118, 1.026), steel, .001, k); bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=.014, depth=.003, location=(.27, -.152, 1.026), rotation=(0, rad(90), 0)); o = bpy.context.object; o.data.materials.append(steel); o.parent = k; o.matrix_parent_inverse = k.matrix_world.inverted()
    e, rig, _ = F.person('father', (.46, -.5, 0), 8, 'm_idle_breathe_02', 20); g = reach(rig, 'R', (.045, -.2, -.03), (.8, -.3, -1), (.04, 1, -.1), (-1, .04, .12)); g.parent = k; th, fi = (bpy.data.objects.new(n, None) for n in ('thumb', 'first'))
    for o_, at in ((th, (-.0085, -.056, .002)), (fi, (.0015, -.053, -.001))): bpy.context.collection.objects.link(o_); o_.parent = k; o_.location = at
    pinch(rig, 'R', th, fi)
    ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))   # the key, and the hand that holds it, move as one
    for f in range(1, N + 1, 2):
        shake = (1 - .75 * ease((f - 70) / 12)); inn = ease((f - 4) / 26); out = 1 - inn; turn = 6 * ease((f - 60) / 8) + 66 * ease((f - 82) / 17) - 3 * ease((f - 99) / 6)
        k.location = (.27 + out * .006 + .0007 * shake * out * math.sin(f * 1.1), -.1 - .042 * out, 1.026 + out * .004 + .0012 * shake * out * math.sin(f * 1.7 + 1)); k.rotation_euler = (rad(1.1 * shake * out * math.sin(f * 1.3)), rad(turn + 1.5 * shake * math.sin(f * 1.45) * (f < 80)), rad(1.2 * shake * out * math.cos(f * 1.2)))
        k.keyframe_insert('rotation_euler', frame=f); k.keyframe_insert('location', frame=f)
    F.light('SPOT', (-.35, -.75, .8), (.27, -.1, 1.04), WARM, 20, .03, 45, 'lamp'); F.light('AREA', (1.4, -1.6, 2.2), (.27, -.1, 1.04), COLD, 30, .5); rim((.9, -.05, 1.5), (.3, -.18, 1.03), 5, .3); shot((-.02, -.44, 1.13), (.275, -.12, 1.03), 60, .45, 4, (.03, .03, 0))
