# While the city sleeps (new portfolio film, look test)
Started 2026-12-29 after the user rejected both versions of "Behind the button" (look, speed, story and music). Their choice: cinematic and dark, strong energetic music, nothing kept from the old film.
Idea: 2:07 at night, a dark city, one lit window. One message arrives, a light races through the streets, windows switch on because the systems Muthu built work while people sleep. At dawn the lit windows write MUTHU KUMAR.
Shape 1920x804 (wide cinema), about 60 s. Four look pictures: `work/look0.jpg` to `look3.jpg`, made with `film/scenes.js`.
Order: the user approves look, story and song BEFORE any scene is animated. Then a short moving test, then the whole film.
Songs to choose from: `audio/choices/`.

## Finished version 1 (2026-12-29, 58.2 s, 1920x804, 30 fps, -14.1 LUFS, peak -1.0 dB)
- Picture: `film/city.js` (seven scenes), `film/core.js` (`cuts` keeps blur inside one shot). Build: `cd film && node build.mjs 64 film.html main.js`. Render: `node ../.claude/skills/video-studio/kit/render.mjs film/film.html work/picture.mp4 --fps 30 --no-audio --no-fit --workers 3` (about 6 minutes).
- Quick draft: `node work/draft.mjs 0 1`. Words: `node work/safe.mjs`.
- Song: "Future Gladiator", Kevin MacLeod, CC BY 4.0, 132 BPM. THE CREDIT IS REQUIRED: `exports/MUSIC-CREDIT.txt`. Sound: `audio/make_sound.py`.
- The user agreed: if this cut does not satisfy, try a different idea, not another repair.

## Version 2, polished and in 4K (2026-12-29, 58.2 s, 3840x1608, -14.4 LUFS, peak -1.4 dB)
- Asked for: "like this but polish it better" and "improve the video quality". Same story, song and timing. Version 1 code: `film/version-1/`.
- FINAL files: `exports/while-the-city-sleeps-v2-final-4k.mp4`, `-final-hd.mp4`, `-v2-effects-only.mp4`, `website-silent-v2.mp4`, `cover-v2.jpg`. The files `-v2-4k` and `-v2-hd` without "final" are the cut before the last two fixes.
- Render: `node work/render.mjs 2 22 2 out.mp4 [from to]` (about 20 minutes for the whole film; it resumes). Picture = `work/picture-v2-4k.mp4` with frames 1088-1311 replaced by `work/scene5-4k.mp4`. Sound = `audio/mix.wav` at -0.35 dB.
- Checked by video-orchestrator: picture passed. Fixed afterwards: far ground grid (36-44 s) and sound peak.
- Left as they are: dark opening, billboards black before their turn, uneven light dots behind the phone.
