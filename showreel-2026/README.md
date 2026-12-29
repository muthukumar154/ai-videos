# Showreel 2025 to 2026

60 s, 1080x1920, 30 fps, music and words, no voice. Two films: version 2 "One minute" (newest) and version 1.

## Version 3 (newest): "One minute" with real light
Same story and timing as version 2. New: soft shadows, wet reflections and lens blur (every frame is the mean of 64 moments, each with its own light direction), breaking phone glass, exploding letters in a rainy city, a hotel that builds itself, a name rebuilt from blocks.
- Picture: `film/v3*.js`. Build: `cd film && node build.mjs 64 v3.html v3main.js`. Film: as version 2 with `v3.html` and `work/picture3.mp4` (about 6 minutes).
- Sound: `audio/make_sound_v3.py` (needs the v1 and v2 scripts). Join: `work/join3.sh`. Words: `work/safe3.mjs`, `work/words3.mjs`.
- Exports: `one-minute-v3.mp4`, `one-minute-v3-effects-only.mp4`, `one-minute-v3-cover.jpg`.

## Version 2: "One minute"
The film is the minute: one guest message flies through every project while the clock runs 2:07:00 to 2:07:59.
- Picture: `film/v2core.js` (adds wet floor and glow), `v2scenes.js` (eight scenes), `v2chat.js`, `v2logos.js`, `v2main.js`. Build: `cd film && node build.mjs 40 v2.html v2main.js`.
- Quick stills (about 3 s): `node work/shoot.mjs film/v2.html work/a.jpg 1,2,3,4 [columns] [width]`
- Film: `node ../.claude/skills/video-studio/kit/render.mjs film/v2.html work/picture2.mp4 --fps 30 --no-audio --no-fit --workers 2`
- Sound: `audio/make_sound_v2.py` writes `mix-v2.wav`, `effects-only-v2.wav`, `cues-v2.csv`. Join: `work/join2.sh`. Words: `work/safe2.mjs`, `work/words2.mjs`.
- Scenes start at bar 0 phone, 2 road, 8 city, 12 app windows, 15 hotel, 21 pages, 24 dominoes, 28 answer and end card. Same song cut as version 1.
- Exports: `one-minute-reel.mp4`, `one-minute-reel-effects-only.mp4`, `one-minute-cover.jpg`.
- Never write over a film that is open in QuickTime: it stops playing. Use a new file name.

# Version 1

## Files
- `film/core.js` picture engine (motion blur, lens blur, text, word positions). `film/scenes.js` the nine scenes. `film/chat.js` phone chat. `film/logos.js` tools and logos.
- `film/build.mjs` makes `film/film.html`. `film/img/` screens of the three web apps with made-up data.
- `audio/` songs and `licences.csv`. Chosen: `deep-urban.mp3` (Mixkit; online use, not TV, radio or games; never pass the file on).
- `audio/make_sound.py` cuts the song, places the effects (`audio/cues.csv`) and writes `mix.wav` and `effects-only.wav`. `work/check_sound.py` measures them.
- `work/capture.mjs` takes the app screens. `work/sheet.sh` makes a contact sheet. `work/safe.mjs` checks word positions.

## Commands (run in this folder)
- Build: `cd film && node build.mjs 16` (moments per frame; the final film uses 40)
- Stills: `node ../.claude/skills/video-studio/kit/render.mjs film/film.html --stills 3.4,20.6 --outdir stills --no-fit`
- Sheet: `work/sheet.sh work/a.jpg 1,2,3,4`
- Film: `node ../.claude/skills/video-studio/kit/render.mjs film/film.html work/picture.mp4 --fps 30 --no-audio --no-fit` (about 2 minutes)
- Sound: `work/.venv/bin/python audio/make_sound.py`
- Join: `work/join.sh`
- Reading time: `node work/words.mjs`, then film-craft's `check_pace.py work/timeline.json`
- Words: `node work/safe.mjs`. "OUT" also appears for words that are flying in or out; look at a still before changing anything.

## Timing
124 BPM, 31 bars, one bar = 60/31 s. Scenes start at bar 0 hook, 2 name, 5 connectors, 8 automations, 12 web apps, 15 hotel agent, 21 answers from files, 24 tools, 28 end. Inside a scene, time is counted in beats.
Song bar i starts at i * 1.935484 s (measured drum attacks). Reel bars from song bars: 0-2 from 6-7, 2-21 from 8-26, 21-24 from 41-43, 24-29 from 119-123, 29-31 from 124-125 with a fade.

## Rules
- Made-up hotel, guests and prices only. No client names, phone number or email. The face in the photo is not altered.
- 40+ connectors, 11 AI agents and 5 booking engines: confirmed by the owner on 2026-12-29.
- Stops: stills, then a draft with sound, then the final film. Nothing is posted.

## Exports
`showreel-2026.mp4` (song and effects), `showreel-2026-effects-only.mp4`, `cover.jpg`, `post-text.md`.

## What the user decided (kept from the old showreel-maker agent)
- Work from 2025 to 2026, music and big words, no voice, a scene with the tools. StejasSYS and client work stays generic and redrawn.
- Facts only from LinkedIn, the resume and `Workspace/portfolio/src/App.jsx`. Nothing in `/Users/muthukumar/Workspace` is changed.
- Real app screens are captured with made-up data (`work/capture.mjs`). Colours and fonts are those of the portfolio.
