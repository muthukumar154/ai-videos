"""s13: the tank room door. He listens. Three small knocks from inside."""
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
def s13():
    F.night(fog=.012); terrace(); wall_with_hole(.9, 1.9, 13, 2.7, aged('tank-wall', 'painted_plaster_wall', 1.9, (.62, .6, .54))); h = metal_door(.9, 1.9); step(h, 0, KN, .006, decay=3); padlock()
    fr = F.surface('green_metal_rust', .9, (.4, .44, .42), .4)   # iron door frame, so the leaf is hung on something
    for x in (-.475, .475): F.box(f'jamb{x}', (.05, .1, 1.95), (x, .0, .975), fr, .006)
    F.box('lintel', (1.0, .1, .05), (0, 0, 1.94), fr, .006)
    for z in (.35, 1.45): bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.013, depth=.12, location=(-.45, -.045, z)); bpy.context.object.data.materials.append(fr)
    e, q, me = F.person('father', (.02, -.51, 0), 0, 'm_listen_door', 20); st = q.animation_data.nla_tracks[0].strips[0]; st.scale = 2.0; st.frame_start = -138; st.frame_end = -138 + 2 * (st.action_frame_end - st.action_frame_start)
    jolt = lambda f, k: 0 if f < k + 2 else min(1, (f - k - 2) / 3) * math.exp(-max(0, f - k - 5) / 9)   # he starts two frames after the sound, then comes slowly back
    ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1, max(0, u)))
    def body(f):
        j = sum(w * jolt(f, k) for k, w in zip(KN, (1, .7, 1.15))); br = math.sin(f / 24 * 2 * math.pi / 3.2) * (1 - .8 * ease((f - 48) / 4) * (1 - ease((f - 100) / 14))); away = ease((f - 104) / 40)   # he holds his breath while it knocks
        return [('Spine1', (1, 0, 0), 1.0 * br + 2.2 * j + 2.5 * away), ('Spine2', (1, 0, 0), .8 * br + 1.4 * j), ('Neck', (1, 0, 0), 1.5 * j + 3 * away), ('Neck', (0, 1, 0), 5), ('Head', (0, 0, 1), 5 + 5 * j), ('Head', (0, 1, 0), 5 - 3 * j), ('Head', (1, 0, 0), 2 * j), ('L Clavicle', (0, 1, 0), -11 + 1.1 * br + 2.5 * j), ('R Clavicle', (0, 1, 0), .9 * br + 2.5 * j)]
    LEAN.append((q, body))
    reach(q, 'L', (-.235, -.057, 1.27), (-.6, -.25, -1), (-.3, -.14, 1), (1, .0, .3)); grip(q, 'L', (-6, -1, 0), -6)
    reach(q, 'R', (.33, -.057, 1.33), (.7, -.3, -1), (-.12, -.14, 1), (-1, 0, -.1)); grip(q, 'R', (-6, -1, 0), -6)
    for f in (1, 60, 130):
        s.frame_set(f); hold(f); arms(); W = q.matrix_world; d = bpy.context.evaluated_depsgraph_get(); ev = me.evaluated_get(d); m = ev.to_mesh(); G = {g.index: g.name[6:] for g in me.vertex_groups}; out = {}
        for v, o in zip(m.vertices, me.data.vertices):
            if o.groups: n = G[max(o.groups, key=lambda x: x.weight).group]; n = n if 'Finger' not in n else n[:2] + 'Fingers'; y = (ev.matrix_world @ v.co).y; out[n] = max(out.get(n, -9), y)
        print('TOUCH', f, 'door front -0.020', {k: round(v, 3) for k, v in out.items() if k in ('Head', 'L Hand', 'L Fingers', 'R Hand', 'R Fingers', 'L Forearm', 'L UpperArm', 'R Forearm', 'R UpperArm', 'Spine2')}); ev.to_mesh_clear()
    F.box('dark-room', (3, .1, 3), (0, 2, 1.5), plain('hole', (.01, .01, .012)), 0)
    l = F.light('SPOT', (-2.0, -1.25, 1.62), (.05, -.2, 1.42), WARM, 125, .07, 62, 'lamp'); l.data.spot_blend = 1; l.data.volume_factor = .4; F.light('AREA', (-1.5, -2.4, .7), (.05, -.4, 1.4), WARM, 5, 1.0).data.volume_factor = 0
    rim((1.5, -.55, 2.3), (.05, -.5, 1.5), 16); F.light('SPOT', (4, -5, 6), (0, 0, 1), COLD, 850, .3, 62, 'moon'); shot((-1.8, -1.85, 1.52), (.02, -.15, 1.27), 38, 2.4, 3.2, (.35, .32, .02))
