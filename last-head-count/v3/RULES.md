# Rules for everyone working on version 3
Film: 88 s Tamil horror trailer, 1920x1080, 24 fps, Blender 5.3.1 (EEVEE). A tired father, his daughter Meena (17), a school full of survivors, and the dead who speak softly. Goal: **as real as possible, like a film, not a game**.

## Files
- `v3/film.py` shared sets, people, light. `v3/movie.py` tools and the scenes s01-s14. `v3/knock.py` the gate scene. **Do not edit film.py or movie.py.** Need a shared change? Say so in your report.
- To change a scene, copy its function from `v3/movie.py` into `v3/scenes/sXX.py` (same name, `def sXX():`) and edit it there. It replaces the original automatically and can use everything in movie.py (F, R, rad, N, plain, shot, key, step, aim, rim, reach, grip, pinch, bend, settle, low, prop, cloth, villager, F_move, climb...). You may define more helpers and materials in your file.
- `villager(i, at, face, move, start)` gives a Tamil person with their own clothes (i%4: young man, grey-haired woman in saree, man, younger woman in saree). Use it instead of `extra()` wherever people can be seen. Each is heavy (30,000-90,000 points): at most about 10 in one scene; far or dark crowds keep `extra()`.
- Movements in `assets/moves/`: f_idle_breathe_02, f_knock_door, f_run_neutral, f_walk_fast_01, m_idle_breathe_02, m_idle_drunk_01, m_idle_nervous_01, m_knock_door, m_listen_door, m_run_neutral, m_sit_chair_breathe_01, m_try_door_inwards, m_walk_fast_01.
- Surfaces in `assets/surfaces/` (Poly Haven), models in `assets/sketchfab/`, `assets/props/`, `full-film/assets/`. No downloads and no internet.
- Never touch `render/final`, `render/knock`, `render/*.mp4`, `blender/`, `audio/`, `shots/`, `story/`. No final renders: the lead does those.

## Testing
- `./v3/try.sh s10:20,100,190` small stills -> `v3/looks/s10-020.png` (look with Read). `FULL=1 ./v3/try.sh ...` for a full-size one. `./v3/try.sh s10 preview` for movement. `./v3/try.sh knock 7a 7b`.
- **One test runs at a time on this Mac; the script queues you.** Never call Blender directly, never run tests in the background, ask for a few frames, use `timeout` 600000 on the call. Free memory is low (16 GB Mac).
- Poses from `reach`, `grip`, `pinch`, `bend` are worked out per frame, not keyframed. The left side of a person facing +Y is at -X. Distances in metres. `F.person(..., face)` 0 looks along +Y.

## Look
- Cold blue night, warm torch or lantern; dawn only in s02-s03, dusk in s04. Keep it dark but readable on a phone: faces and hands must read.
- Real surfaces are uneven: add dirt, stains near the ground, slight colour change, roughness change, small dents. No plain flat colour on anything large. Cloth needs a weave and folds. Avoid big repeating patterns.
- Nothing perfectly straight, clean or evenly spaced. Real sizes.
- Same clothes for each character in every scene. **Meena: no wound, no blood, normal modest clothes.** No gore anywhere. No real people's faces.
- Keep every scene's length, and keep the picture ready for the subtitle in the lower part.
- Time budget: a full-size picture should take under 8 seconds.
