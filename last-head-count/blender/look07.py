import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film as F, bpy
S = '/private/tmp/claude-501/s/573866158777/scratchpad/'; s = F.fresh(); F.gate(gap=.2); F.night(fog=.012)
_, rig, _ = F.person('selvam', (.18, -.6, 0), 0, 'm_idle_nervous_01', start=60); F.person('wife', (-.12, 1.35, 0), 180, 'f_idle_breathe_02', dead=True)
F.light('SPOT', (1.6, 6.5, 4.6), (-.1, .8, 1.2), (.5, .7, 1), 1500, .2, 60, 'moon'); F.light('AREA', (-1.6, 2.6, 2.6), (-.1, 1.3, 1.4), (.45, .62, 1), 22, .8, name='rim'); F.light('SPOT', (-.75, -1.0, .85), (.2, -.45, 1.62), (1, .6, .28), 26, .05, 50, 'torch'); F.light('AREA', (-3, -3, 3), (0, 0, 1.3), (.3, .45, .8), 14, 2, name='fill')
A = F.camera((.62, -1.75, 1.66), (-.1, 1.2, 1.42), 45, focus=2.9, stop=4); B = F.camera((-.8, -.12, 1.56), (.18, -.5, 1.58), 50, focus=.98, stop=2.8)
for f in (30, 200): s.frame_set(f); print(f, [round(v, 2) for v in rig.matrix_world @ rig.pose.bones['Bip01 L Hand'].head])
s.frame_set(30)
for n, c in (('a', A), ('b', B)): s.camera = c; s.render.filepath = f'{S}look07{n}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print(n, 'SECONDS', round(time.time() - t, 1))
