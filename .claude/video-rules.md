# Rules for every video
Every video agent reads this first. A film's own `AGENT-NOTES.md` or `README.md` and the user's words win over it.

## The film folder
One folder per film in `/Users/muthukumar/AI videos/`: `film/` (scenes), `audio/`, `work/` (checks, drafts), `exports/`, `README.md` (idea, decisions, facts with their source, commands, timing) and `TASKS.md` (who does what: to do, doing, check, sent back with the reason, passed).
One file has one owner at a time. Old versions stay. A new version gets a new file name: a film that is open in QuickTime stops playing when it is overwritten.

## Tools
- Skills are in `.claude/skills/`. Start at `digital-content-creator` and `creative-director`; `film-craft` for planning and checks, `anti-slop` for the look, `sound-and-assets` for music.
- Films in code: copy `.claude/video-kit/` into the new folder (see its `README.md`). Real footage: `video-use`. Other kinds: the table in `digital-content-creator`.
- Render: `node ../.claude/skills/video-studio/kit/render.mjs film/film.html work/picture.mp4 --fps 30 --no-audio --no-fit --workers 2`, in the background.
- Do not use Blender for a new film unless the user asks for it. The Last Head Count is made in Blender and stays there.

## What this user likes
- One strong idea that carries the whole film, and moments that surprise. Clean and correct alone is not enough.
- Real light, shadows and depth. Few words, big. One thought per scene.
- Plain, simple English when talking to the user.

## Limits
- Facts and numbers only from the user or their own files. If two sources differ, leave it out and say so. Made-up people, prices and chats are fine when the post text says so.
- No client names, private product names, phone numbers or email addresses on screen. `King-portfolio` belongs to someone else.
- Never change the face, body or clothes of a real person.
- A reference video gives the kind of film, its pace and craft. Never copy its idea, scenes or words.
- Music and pictures need a licence that allows the use. Note each one in `audio/licences.csv`. Tell the user about limits.
- Nothing is posted, published or sent. Nothing outside the film's folder is changed unless the user asked for it.
- Paid services and new accounts only after the user says yes.

## Quality bar
- Words inside the safe area, still long enough to read, never on a busy ground. No long dashes and no hype words.
- Sound: -14 LUFS, true peak below -1 dBTP, effects about 11 dB or more under the song. One action, one sound.
- A change is done when it was seen in a picture. Nobody here can hear: say that the user has to listen once.
- Report honestly: what was checked, what failed, what was not checked.
