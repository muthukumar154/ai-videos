"""Shared set, people and light for The Last Head Count. Every shot imports this file, so nothing can drift between shots."""
import bpy, math, os
from mathutils import Quaternion, Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.join(ROOT, 'assets')
CAST = {'father': ('Male_Adult_08', 'm014'), 'selvam': ('Male_Adult_14', 'm012'), 'meena': ('Female_Child_01', 'cf001'), 'wife': ('Female_Adult_15', 'f018'), 'arun': ('Male_Adult_02', None), 'amma': ('Female_Adult_15', 'f018'), 'akka': ('Female_Adult_15', 'f018'), 'anna': ('Male_Adult_14', 'm012')}
TINT = {}   # set by villager(): one person's own colours
def fresh(w=1280, h=720, fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y, s.render.fps = w, h, fps
    s.eevee.taa_render_samples = 48; s.eevee.use_raytracing = True; s.eevee.use_shadows = True; s.eevee.volumetric_tile_size = '4'; s.eevee.volumetric_samples = 96; s.eevee.volumetric_end = 40
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.world = bpy.data.worlds.new('Night'); return s
def tex(nt, path, data=False):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True)
    if data: n.image.colorspace_settings.name = 'Non-Color'
    return n
def surface(name, scale=1.0, tint=(1, 1, 1), metal=0.0, bump=1.0):
    """A Poly Haven surface laid on by world position, so blocks need no UV map."""
    key = f'{name}-{scale}-{tint}'
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeNewGeometry'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scale,) * 3; t.links.new(g.outputs['Position'], mp.inputs[0])
    def pic(k, d):
        n = tex(t, f'{A}/surfaces/{name}_{k}.jpg', d); n.projection = 'BOX'; n.projection_blend = .2; t.links.new(mp.outputs[0], n.inputs[0]); return n
    c = pic('col', False); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; t.links.new(c.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); t.links.new(mx.outputs[2], b.inputs['Base Color'])
    t.links.new(pic('rough', True).outputs[0], b.inputs['Roughness']); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35 * bump; bp.inputs['Distance'].default_value = .02; t.links.new(c.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); b.inputs['Metallic'].default_value = metal; return m
def box(name, size, at, mat, bevel=.008, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat)
    if bevel: q = o.modifiers.new('edge', 'BEVEL'); q.width = bevel; q.segments = 2
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o
def light(kind, at, to, colour, power, size=.1, cone=None, name='light'):
    d = bpy.data.lights.new(name, kind); d.color = colour; d.energy = power
    if kind == 'AREA': d.size = size
    elif kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    if cone: d.spot_size = math.radians(cone); d.spot_blend = .6
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o
def night(fog=.018, sky=.012):
    w = bpy.context.scene.world; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputWorld'); b = t.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.10, .19, .36, 1); b.inputs[1].default_value = sky * 10; t.links.new(b.outputs[0], o.inputs[0])
    v = t.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = fog; v.inputs['Color'].default_value = (.7, .8, 1, 1); v.inputs['Anisotropy'].default_value = .35; t.links.new(v.outputs[0], o.inputs['Volume'])
def camera(at, to, lens=40, focus=None, stop=2.0):
    c = bpy.data.cameras.new('cam'); c.lens = lens; o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o
    c.dof.use_dof = focus is not None; c.dof.focus_distance = focus or 5; c.dof.aperture_fstop = stop; return o
def bring(path):
    b = set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=path); return [o for o in bpy.data.objects if o not in b]
def fit(act, slot, src, rig):
    """The people rest with their arms out, the recordings with their arms down. Turns each recorded bone into the person's own rest pose."""
    def rest(r, n): x = r.data.bones[n]; return (x.parent.matrix_local.inverted() @ x.matrix_local if x.parent else x.matrix_local).to_quaternion()
    sl = next(q for q in act.slots if q.identifier == slot)
    for l in act.layers:
        for st in l.strips:
            for bag in st.channelbags:
                if bag.slot != sl: continue
                rot = {}
                for c in list(bag.fcurves):
                    if not c.data_path.startswith('pose.bones["'): continue
                    n, ch = c.data_path[12:].split('"].')
                    if n not in rig.data.bones or ch == 'scale' or (ch == 'location' and n != 'Bip01 Pelvis'): bag.fcurves.remove(c)
                    elif ch == 'rotation_quaternion': rot.setdefault(n, {})[c.array_index] = c
                for n, q in rot.items():
                    fix = rest(rig, n).inverted() @ rest(src, n); K = [q[i].keyframe_points for i in range(4)]; last = None
                    if len({len(k) for k in K}) != 1: raise RuntimeError(f'{n}: uneven keys')
                    for i in range(len(K[0])):
                        v = fix @ Quaternion([k[i].co[1] for k in K])
                        if last and v.dot(last) < 0: v.negate()
                        last = v
                        for j in range(4): K[j][i].co[1] = v[j]
                    for c in q.values(): c.update()
    return act
LOOKS = {   # who: folder, then per material (saturation, brightness)
    'father': ('kurta', {'AvatarHead': (.96, .72), 'AvatarBody': (.96, .72), 'haircut': (1, 1.25), 'outfit': (.75, .82)}),
    'arun': ('arun', {'AvatarHead': (.96, .62), 'AvatarBody': (.96, .62), 'haircut': (.8, .6)}),
    'amma': ('saree', {'AvatarHead': (.95, .34), 'AvatarBody': (.95, .34), 'haircut': (0, 9), 'outfit': (.55, .6)}),
    'akka': ('saree', {'AvatarHead': (.95, .3), 'AvatarBody': (.95, .3), 'haircut': (.6, .7), 'outfit': (.75, .7)}),
    'anna': ('shirt', {'AvatarHead': (.96, .5), 'AvatarBody': (.96, .5), 'haircut': (.8, .7)}),
    'wife': ('saree', {'AvatarHead': (.95, .36), 'AvatarBody': (.95, .36), 'haircut': (.6, .8), 'outfit': (.6, .6)}),
    'meena': ('teen', {'AvatarHead': (.84, .66), 'AvatarBody': (.84, .66), 'haircut': (.8, .7)}),
    'selvam': ('shirt', {'AvatarHead': (.96, .6), 'AvatarBody': (.96, .6), 'haircut': (.8, .7)})}
CLOTH = {'outfit_top': (.60, .54, .42), 'outfit_bottom': (.035, .05, .085), 'outfit_shoes': (.35, .33, .30)}   # Meena: plain cream cotton, dull blue trousers
SELVAM = {'outfit_top': (.20, .17, .11), 'outfit_bottom': (.05, .045, .04), 'outfit_shoes': (.05, .035, .025)}   # worn khaki shirt, dark trousers
def dress(who, old, rig):
    """Puts the fitted body (made by fit_person.py) on the skeleton. Father: browner skin, faded kurta. Wife: dull skin, dusty saree."""
    d, look = LOOKS[who]; src = {'amma': 'wife', 'akka': 'wife', 'anna': 'selvam'}.get(who, who)
    with bpy.data.libraries.load(f'{A}/people/{d}/{src}.blend') as (a, b): b.objects = [f'{d}-{src}']
    o = b.objects[0]; bpy.context.collection.objects.link(o); w = rig.matrix_world.copy(); o.parent = rig; o.matrix_parent_inverse = w.inverted(); o.modifiers.new('rig', 'ARMATURE').object = rig; bpy.data.objects.remove(old)
    for m in o.data.materials:
        n = m.name.split('.')[0]; t = m.node_tree; p = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); c = p.inputs['Base Color']
        if n in look and c.links:
            h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = look[n]; h.inputs['Hue'].default_value = TINT.get('hue', .5) if n == 'outfit' else .5; f = c.links[0].from_socket; t.links.new(f, h.inputs['Color']); t.links.new(h.outputs[0], c)
        if n in CLOTH:
            for l in list(c.links): t.links.remove(l)
            c.default_value = (*(TINT.get(n) or (SELVAM if who in ('selvam', 'anna', 'arun') else CLOTH)[n]), 1)
        if n == 'haircut' and who == 'father':   # grey strands
            z = t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 90; z.inputs['Detail'].default_value = 3; q = t.nodes.new('ShaderNodeMapRange'); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[4].default_value = .52, .75, .3; g = t.nodes.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.inputs[7].default_value = (.3, .29, .28, 1); t.links.new(z.outputs[0], q.inputs[0]); t.links.new(q.outputs[0], g.inputs[0]); t.links.new(c.links[0].from_socket, g.inputs[6]); t.links.new(g.outputs[2], c)
        if n == 'haircut': [t.links.remove(l) for l in list(p.inputs['Roughness'].links)]; p.inputs['Roughness'].default_value = .7; p.inputs['Specular IOR Level'].default_value = .2
        if n.startswith('outfit'):
            for k in ('Roughness', 'Metallic'): [t.links.remove(l) for l in list(p.inputs[k].links)]
            p.inputs['Roughness'].default_value = .9; p.inputs['Metallic'].default_value = 0; p.inputs['Specular IOR Level'].default_value = .2
        if n in ('AvatarHead', 'AvatarBody'):
            for l in list(p.inputs['Roughness'].links): t.links.remove(l)
            p.inputs['Roughness'].default_value = .56; p.inputs['Specular IOR Level'].default_value = .3; p.inputs['Subsurface Weight'].default_value = .1; p.inputs['Subsurface Radius'].default_value = (.01, .004, .002)
    if who in ('father', 'selvam', 'anna', 'arun'):   # calms the cloth at the shoulders when his arms come down
        g = o.vertex_groups.new(name='shoulders'); ids = {q.index for q in o.vertex_groups if q.name in ('Bip01 L Clavicle', 'Bip01 R Clavicle', 'Bip01 L UpperArm', 'Bip01 R UpperArm')}; cl = {i for f in o.data.polygons if o.data.materials[f.material_index].name.startswith('outfit') for i in f.vertices}
        for i in cl: w = sum(x.weight for x in o.data.vertices[i].groups if x.group in ids); w and g.add([i], min(1, w), 'REPLACE')
        q = o.modifiers.new('calm', 'SMOOTH'); q.factor = .5; q.iterations = 14; q.vertex_group = 'shoulders'
    if who == 'wife':   # untidy hair
        from mathutils import noise
        for i in {i for f in o.data.polygons if o.data.materials[f.material_index].name.startswith('haircut') for i in f.vertices}: v = o.data.vertices[i]; k = min(1, max(0, (1.62 - v.co.z) / .25)); v.co += noise.noise_vector(v.co * 22) * (.006 + .016 * k)
    return o
def person(who, at=(0, 0, 0), face=0.0, move=None, start=0, dead=False):
    """face is in degrees: 0 looks along +Y, positive turns left."""
    n, c = CAST[who]; got = bring(f'{A}/people/{n}/{n}.fbx'); rig = next(o for o in got if o.type == 'ARMATURE'); mesh = next(o for o in got if o.type == 'MESH')
    for m in (mesh.data.materials if who not in LOOKS else ()):
        part = 'head' if 'head' in m.name else 'body' if 'body' in m.name else 'opacity'; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0], o.inputs[0])
        if part == 'opacity':
            x = tex(t, f'{A}/people/{n}/{c}_opacity_color.png'); t.links.new(x.outputs[1], b.inputs['Alpha']); b.inputs['Base Color'].default_value = (.012, .01, .009, 1); b.inputs['Roughness'].default_value = .6; continue
        t.links.new(tex(t, f'{A}/people/{n}/film/{part}.png').outputs[0], b.inputs['Base Color']); nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(tex(t, f'{A}/people/{n}/{c}_{part}_normal.png', True).outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal'])
        b.inputs['Roughness'].default_value = .58 if part == 'head' else .85; b.inputs['Specular IOR Level'].default_value = .3 if part == 'head' else .5
        if part == 'head' and not dead: b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.01, .004, .002)
    for p in mesh.data.polygons: p.use_smooth = True
    for b in rig.data.bones: b.name = b.name.replace('Bip02', 'Bip01')
    if who in LOOKS: mesh = dress(who, mesh, rig)
    rig.animation_data_clear()
    if move:
        g = bring(f'{A}/moves/{move}.max.fbx'); src = next(o for o in g if o.type == 'ARMATURE'); act = src.animation_data.action; rig.animation_data_create().action = act; rig.animation_data.action_slot = act.slots[0] if not src.animation_data.action_slot else src.animation_data.action_slot
        slot = rig.animation_data.action_slot; act = fit(act.copy(), slot.identifier, src, rig); slot = next(q for q in act.slots if q.identifier == slot.identifier); rig.animation_data.action = None
        for o in g: bpy.data.objects.remove(o)
        k = rig.animation_data.nla_tracks.new().strips.new(move, 1, act); k.action_slot = slot; k.action_frame_start, k.action_frame_end = act.frame_range; k.scale = 24 / 30; k.frame_start = 1 - start; k.frame_end = k.frame_start + (act.frame_range[1] - act.frame_range[0]) * 24 / 30
    e = bpy.data.objects.new(who, None); bpy.context.collection.objects.link(e); rig.parent = e; e.location = at; e.rotation_euler.z = math.radians(face + 180); e.scale = (1.07,) * 3 if who == 'meena' else (1,) * 3; return e, rig, mesh
def bars(mat, x0, x1, y, z0, z1, parent, tag):
    """One gate leaf: iron frame, sheet below, upright bars above."""
    w = x1 - x0; c = (x0 + x1) / 2; o = []
    for nm, s, p in (('l', (.05, .05, z1 - z0), (x0 + .025, y, (z0 + z1) / 2)), ('r', (.05, .05, z1 - z0), (x1 - .025, y, (z0 + z1) / 2)), ('t', (w, .05, .05), (c, y, z1)), ('b', (w, .05, .05), (c, y, z0)), ('m', (w, .05, .06), (c, y, 1.18)), ('sheet', (w - .06, .008, 1.18 - z0), (c, y, (1.18 + z0) / 2))): o.append(box(f'{tag}-{nm}', s, p, mat, .004, parent))
    n = int(w / .13)
    for i in range(1, n): bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.011, depth=z1 - 1.18, location=(x0 + w * i / n, y, (z1 + 1.18) / 2)); q = bpy.context.object; q.name = f'{tag}-bar{i}'; q.data.materials.append(mat); q.parent = parent; q.matrix_parent_inverse = parent.matrix_world.inverted()
def gate(gap=.05):
    """The school gate on the line y = 0. Inside is -Y, outside is +Y. Returns the two hinges."""
    iron = surface('green_metal_rust', .9, (.55, .62, .6), .5); wall = surface('worn_plaster_wall', 2.2, (.62, .58, .5)); box('ground', (60, 60, .2), (0, 0, -.1), surface('dirt_floor', 2.4, (.5, .42, .36)), 0)
    for s in (-1, 1): box(f'pillar{s}', (.5, .5, 2.9), (s * 1.8, 0, 1.45), wall, .02); box(f'cap{s}', (.62, .62, .1), (s * 1.8, 0, 2.95), wall, .02); box(f'wall{s}', (12, .24, 2.5), (s * 8.05, 0, 1.25), wall, .02)
    H = []
    for s in (-1, 1):
        e = bpy.data.objects.new(f'hinge{s}', None); bpy.context.collection.objects.link(e); e.location = (s * 1.55, 0, 0); bpy.context.view_layer.update(); bars(iron, *((-1.55, -gap / 2) if s < 0 else (gap / 2, 1.55)), 0, .06, 2.45, e, f'leaf{s}'); H.append(e)
    box('bolt', (.5, .03, .03), (0, -.05, 1.24), surface('rusty_metal_02', .6, (.8, .8, .8), .8), .006); return H
