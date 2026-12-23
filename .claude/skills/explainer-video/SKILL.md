---
name: explainer-video
description: Makes a vertical 9:16 1080p 3D explainer video in Blender from a voiceover and script - realistic people, props and sets, moving cameras, word-timed captions, transitions, sound effects made in code, music mix and thumbnail. Use when the user gives a voiceover, script or topic and asks for an explainer, a short or reel, a "Zack D. Films style" video, or asks to add music or a thumbnail to one. Runs on a cloud machine or a normal computer.
---

# Explainer video

`$S` below is this skill's folder. `python3 $S/ev.py --help` lists every command. On Windows use `python`.

## 0. Machine
1. `python3 $S/ev.py doctor`. If it says NOT READY on Linux: `bash $S/setup.sh` **in the background** (about 1 GB of downloads), then doctor again.
2. First time on a machine: `python3 $S/ev.py bench` in the background. It prints seconds per frame and hours for an 80 s video. If the fast renderer (EEVEE) fails or is very slow without a graphics card, compare `bench --engines EEVEE,CYCLES` and pass the better one as `--engine` from then on.
3. Tell the user the expected render time in plain words **before** rendering. Over about 4 hours: offer fewer or simpler shots, `--quality draft`, or their own computer with `--quality high`. Never promise a time you did not measure.

Quality: `high` = every frame, full lighting (graphics card). `cloud` = 12 pictures a second and simple lighting, finished at 1080x1920. Captions and transitions always run at 24 a second.

## 1. Inputs
Voiceover (attached, or a file in the repo's `inbox/`), script, optional photos, music file. No scene list means you plan the shots. Topic only: write the script (about 2.5 words a second), get it approved, then ask for a voiceover. Ask only what blocks you.

`ev.py new videos/<name>` → write `script.json` (list of sentences) → `ev.py words videos/<name> <voiceover>` → read `audio/vo.words.json`. Copy images to `ref/`.

## 2. Plan
- A new shot every 2 to 4 s, cut on the spoken word; the picture shows what the word says at that moment. About 25 to 30 shots for 80 s, fewer on a slow machine.
- Strong first frame: the subject is on screen at 0.0 s.
- Mix: bright flat "pop" shots (`rays`), cinematic sets, face close-ups, prop macros, one big payoff. Alternate camera angle and direction.
- Check the facts. Word legends as legends ("the story goes").

## 3. Shots: `tools/shots*.py`
Start from `tools/shots.py`. `@shot('s01', start, end)` in global seconds; the function builds the scene once and returns `upd(t)` with shot-local `t`.
- `upd` depends only on `t`: rendering can start anywhere.
- The camera moves in **every** shot (`place` with `vlerp`, small `shake`, slight roll).
- Toolkit: `kit.py` (cast `lustig poisson wife capone dealer(i) actor(...)`, `expr`, `blinks`, `eyes`, `pose`, `sit`, `walk`, `salon`, `paris`, `eiffel`, `tag`, `stamp_text`, `text3d`, `image_card`, `bills`, `suitcase`, `telephone`, `paper_sheet`, `confetti`, `rays`, `cinema`), `chip.py` (lights, materials, simple solids, `lathe`, `curl`), `people.py` (`fk_arm`, `head_pt`, `bone_pt`), `uw.py` (glow), `lib.py` (maths, camera). Read the function before using it.
- Finished videos to copy from, reference only (some need files that are not in the repo): `examples/lustig` (people, sets), `chip` (macro, abstract), `plane` (vehicles, sky), `rain` (nature).
- Hands to a target: `PP.fk_arm(p, side, target, pole=(...), aim=(...))`. Without `pole` it can overshoot.
- 9:16 is narrow: people side by side do not fit; go over the shoulder.

## 4. Edit and sound
- `tools/edit.py`: end time, cuts with transition type, captions, caption height, impact kicks.
- Captions: 1 to 3 words, big, key words coloured, on the spoken word. Move them (`YPOS`) off faces, hands and the thing being shown.
- `tools/sfx.py`: place sounds from `sfx_lib.py`. `transitions()` covers the cuts. Every visible impact gets a sound at the same moment. No downloaded sound effects. Arrays added together must have equal length.

## 5. Check before the full render
`ev.py stills <project> "s01:0.2,1.1 s02:2.5" --captions`, then **look at `check.png`**: at least a start, middle and end of every shot. Fix, repeat. Look for:
- hands spinning, bending wrongly, or not touching what they hold; objects passing through hands
- things cut by the frame edge, floating, or half built (chains, straps)
- faces hidden by hats, hair, props or captions; washed-out white or pink
- a shot where nothing moves

## 6. Render and deliver
1. `ev.py render <project>` in the background. It resumes: to redo a shot, delete its frames. Check `logs/<shot>.log` on failure.
2. Look at sampled frames as shots finish, and fix bad ones while the rest render.
3. `ev.py finish <project> [--music <file>]` → `video.mp4`, `video_share.mp4` (under 30 MB) and the music versions. Music sits at 0.16 and dips under the voice.
4. Look at a contact sheet of the finished video, check length and size.
5. Hand over the share copy with the file-sending tool if there is one. Otherwise ask, then push it on a branch named `deliver/<name>` (`git add -f`, videos are ignored). A cloud machine's files can disappear after it goes idle, so deliver straight away.
6. Say what you checked and what you could not (you cannot hear the mix). Then offer music and a thumbnail if they were not asked for.

Progress question from the user: frames done, shots done, measured time left, in two or three sentences.

## Thumbnail
1080x1920. One clear subject (a face if there is one), one object that tells the story, 2 to 5 words at the top in heavy type, two colours, strong contrast. Look at it at 135 px wide. `examples/lustig/thumb_bg.py` and `thumb.py` show the method.

## House rules
- No permanent heading bar or title strip unless asked. Thumbnails look professional, not cluttered.
- Ask before downloading models or other assets; say what, from where, how big. `setup.sh` is already agreed.
- Never put the user's name, email or project details in requests to other services.
- Remind the user to have the rights to any music they add.
