# Behind the button
Portfolio film for Muthu Kumar, 16:9, 1920x1080, 30 fps, 37 bars, no voice. Idea: you see a button, Muthu builds everything behind it. The front is white, the back is dark, lime leads the way. The last frame matches the first, so it can loop on the site.
Reference for the kind of film (not copied): youtube.com/watch?v=i-L_YwxgkCU

- `film/core.js` picture engine (from showreel-2026 v3), `film/scenes.js` all eight scenes, `film/main.js`. `node_modules` and `img` are links to `../showreel-2026/film`: keep that folder.
- Tempo: `BAR` in `film/core.js` is the bar length in seconds from `audio/bar.txt`.
- Build: `cd film && node build.mjs 64 film.html main.js`. Stills: `node work/shoot.mjs film/film.html work/a.jpg 1,2,3 3 640`. Words: `node work/safe.mjs`.
- Film: `node ../.claude/skills/video-studio/kit/render.mjs film/film.html work/picture.mp4 --fps 30 --no-audio --no-fit --workers 2`
- Scenes start at bar 0 button and hall, 7 connectors, 11 workflow, 16 answers from files, 20 phone in layers, 26 web apps, 29 keyboard, 32 button and name.
- Facts are the ones on the portfolio site and in showreel-2026. Hotel, prices and people are made up. No client names, phone or email.

## Files, version 1 (2026-12-29, 95.5 s, -14.1 LUFS, peak -1.3 dB)
- `exports/behind-the-button.mp4` the film, `behind-the-button-effects-only.mp4` without music, `cover.jpg`
- `exports/website-silent-720p.mp4` and `website-poster.jpg` for the portfolio site
- Song: "Just Breath" by Arulo, Mixkit licence, online use. See `audio/licences.csv`.
- Known small faults: thin vertical line in the hall at about 7.5 s; "Not sure? A person takes over." (about 50 s) rests only 1.4 s; "Now you know who is behind it." sits about 50 px right of the middle.

## Version 2 (2026-12-29, 59.4 s, 23 bars, -14.0 LUFS, peak -1.3 dB): "Follow one press"
The user was not satisfied with version 1. An independent review said: too slow, one repeated layout, the idea disappears after 18 s.
- Picture: `film/v2.js` (scenes), `film/parts.js` (shared parts), `film/main2.js`. Build: `node build.mjs 64 v2.html main2.js`. Words: `node work/safe2.mjs`.
- Sound: `audio/make_sound_v2.py`, `cues-v2.csv`, `licences-v2.csv`. The song may be cut but not layered with drums (licence).
- Files: `exports/behind-the-button-v2.mp4`, `-effects-only.mp4`, `cover-v2.jpg`, `website-silent-720p-v2.mp4`, `website-poster-v2.jpg`.
- Bars: 0 press, 2 hall and name, 5 chat and four rooms, 10 nodes become 274, 13 connectors, 15 web apps, 17 keyboard, 19 flight out, 20 Booked and name.
- The step names on the workflow nodes are examples, not the real names.
- It ends on a still end card, so it does not loop without a cut.
