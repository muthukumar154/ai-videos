# Video kit
Start of a new film made in code (three.js, soft shadows, lens blur, motion blur).
1. `cp -R .claude/video-kit/. NEW-FILM/` and in `NEW-FILM/film`: `npm install`
2. Set size, song tempo and length in `film/config.js`. 1080x1920 for reels, 1920x1080 for wide.
3. Write the scenes in `film/scenes.js` (an example is in it). Bigger examples: `showreel-2026/film/v3scenes.js` and `portfolio-film/film/scenes.js`.
4. In `film/`: `node build.mjs 16` for stills, `node build.mjs 64` for the final film (number = moments per frame).
5. In the film folder: `node work/shoot.mjs film/film.html work/a.jpg 0,1,2 3 640` makes a sheet of stills. `node work/safe.mjs` lists words outside the safe area. `bash work/join.sh NAME` joins picture and sound.

A scene: `{ from, to, scene, hud, world, floor, bg, vig, bloom, shutter, update(b), cam(b) }`. `world` plus `floor` gives reflections; the ground has to be at y = 0. `sun()` lights a scene. `finish(S)` is always the last step.
