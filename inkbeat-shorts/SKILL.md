---
name: inkbeat-shorts
description: Make toon-shaded 3D cartoon Shorts in Remotion + three.js (inkbeat style) with the family cast, Kokoro voice and PC-Heads music/SFX. Use for inkbeat, 3D cartoon story Shorts like The Last Cookie.
---

# inkbeat-shorts: 3D toon Shorts (our setup)

Toon-shaded 3D cartoon Shorts in Remotion + three.js / React Three Fiber, from the inkbeat-shorts skill (original public repo: k4878337-lang/inkbeat-shorts). Everything we need lives in the private repo **horizon-academy-pk/town-assets**, folder `inkbeat-shorts/`:
- `skill_src/`: the original skill (SKILL.md, `references/*.md`, `scripts/flicker.py`, `analyze_pacing.py`, `templates/` starter).
- `project/`: our working Remotion project (starter + our episodes in `src/demo/`: `LostKey.tsx` = 7 s sample, `Cookie.tsx` = "The Last Cookie", the reference episode).
- `tools/gen_tts2.py` (Kokoro voice-over + word timings), `tools/mix.py` (music + SFX mix).
- `SKILL.md` = a copy of this skill. After any change to code, assets or this skill, copy it back there and push (`git -c push.negotiate=true push`).

## Restore in a new chat
```bash
# 1. repo (add_repo horizon-academy-pk/town-assets, access push)
git clone --depth 1 https://github.com/horizon-academy-pk/town-assets /home/claude/town-assets
I=/home/claude/town-assets/inkbeat-shorts
mkdir -p ~/work && cp -r $I/project ~/work/sample && cd ~/work/sample && npm install
# 2. Kokoro voice (free, from GitHub releases)
pip install --break-system-packages -q kokoro-onnx soundfile numpy
mkdir -p ~/work/tts && cd ~/work/tts
curl -sSLo kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
curl -sSLo voices.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
# 3. music + SFX: reuse the PC-Heads packs
P=/home/claude/town-assets/pcheads-shorts; mkdir -p ~/pcheads_assets/user && cp -r $P/audio/* ~/pcheads_assets/user/
for f in ~/pcheads_assets/user/music/*.ogg; do ffmpeg -nostdin -v error -y -i "$f" "${f%.ogg}.wav"; done
cd ~/pcheads_assets && git clone -q --depth 1 https://github.com/facebookincubator/Meta-open-sound meta && mkdir -p sfx && cp meta/corpora/oculus-audio-pack/ogg/*.ogg sfx/
```

## Sandbox gotchas (found Nov 2026)
- Remotion cannot download its Chrome (remotion.media is blocked). Always pass `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell` (find another with `find / -name chrome-headless-shell`), plus `--gl=angle --timeout=240000`.
- CPU only, 2 cores: ~2.6 s per 1080x1920 frame. A foreground command stops at 10 min, so render in chunks of ~160 frames (`--frames=0-159`, `160-319`, ...; `--muted`), then join them with ffmpeg concat (`-c copy`). 16 s takes ~21 min. Motion blur (4x sub-frames) is too slow here: skip it unless the user asks.
- Bundle once (`npx remotion bundle src/index.ts --out-dir=/tmp/bundleX`) and render stills and videos from the bundle. Check stills at `--scale=0.3` first.
- `npx tsc --noEmit` before every bundle.

## Cinematic look upgrade (Nov 29 2026, user asked "full 3D cinematic", better colors, better hands)
- **Hands**: `handGeo(side, curl)` in `char/geometry.ts` = merged palm + 4 curled fat fingers + thumb (one inked silhouette), `HAND_R` 0.034. A hand holding a prop curls to 0.9. Old mitten balls are gone.
- **Hand props**: `"ball"` (white ball with dark patches) and `"duster"` (feather duster) added to `handProps.tsx` beside mug/key/book/phone.
- **Moods**: `mk()` now has split toning 0.18 by default (option `split`), vignette 0.34 (`vig`, `vigColor`), bloom 0.62, ink 3.0 px (`inkPx`), and `lift` (the old plum lift made blacks milky). New moods: **`home`** = cinematic teal-and-orange interior (warm window sun key, teal ambient and shadows, contrast 1.24) and **`rewind`** = sepia flashback (sat 0.62, heavy vignette). Use `home` for every interior; use `rewind` for flashbacks.
- **DOF**: `View` focusRange is now fd x 1.4 (shallower); pass `blur={2.4}` for the cinematic look. Interiors: `sky={false}`.
- **Set `LivingRoom.tsx`**: a dressed room with a window on the left wall (the wall casts no shadow so the sun gets in), light shafts + dust motes, a floor lamp, a sofa, a rug, a coffee table, a bookshelf, plants, frames, a clock, a radio, and a console table with `Vase` (`fall` 0..1 tips it over, then shatters it). Reuse it for any home story.
- **Flashback grammar**: a white flash (0.12 s) on the mood switch both ways, a "◀◀ REWIND" corner tag blinking at 2 Hz, and an inset dark-brown border.
- Framing lessons: 9:16 is narrow, so a 3-person lineup needs the camera ~4.5 m back at fov 54-56 (people stand ~0.9 m apart); a face CU at 34 fov from 1 m crops the head, so use 40 fov from ~1.4 m; for an object hit, frame from the side the object flies to, never from behind the actor.

## Episode workflow (what worked for "The Last Cookie")
1. **Story**: 8-10 short narrator lines, rule-of-three plans + twist + one-word ending ("Plan A / Plan B / Plan C... Uncle Joe ate the cookie. ... Revenge."). Use the 3 family characters (`CAST.kid`, `CAST.elder`, `CAST.adult`) on the `Street` set; build small props in code (`M`, `cylG`, `boxG`) and put sound-off tags on key objects with `Label` on a stick (never floating).
2. **Voice**: `tools/gen_tts3.py kokoro.onnx voices.bin script.json vo.wav words.json` (lines + gaps in a JSON; see `project/src/demo/broke_script.json`). Older: `tools/gen_tts2.py` (Kokoro voice `am_puck`, speed 1.12). Edit `lines` and the comedy pauses `gap = {line_index: seconds}` (0.6 s after a fail, 1.0 s before the punchline), then copy the `words` to `src/demo/<name>.json`. Word timings are estimated by character length (good enough for captions).
3. **Composition**: copy `Cookie.tsx`. Everything comes from word onsets with `W("word", occurrence)`. Character blocking = positions lerped between marks with `sm()`; walks use `pose.walk = t*2*PI*1.6-1.9`, and turn `faceCamera` off while walking. The camera = one `poseAt` chain: a `{move:"TO"}` beat with `{to: aim(...)}` moves to the next setup ~0.25 s before its line (no hard cuts), then PUSH / PUNCH / ORBIT / DOLLY / CRANE beats on keywords, SHAKE on the final punch. Switch the mood (golden -> dusk, lamp on) on the final word. Captions: `accent` with both the bare and the punctuated word ("cookie", "cookie.") in yellow `#ffd84a`.
4. **Check before the full render**: stills at every line. Fixes found: a character outside a wide frame (move the start mark closer or the look point toward it); a walking character entering half-cut is fine; a sign cut at the top (lower the sign or pull the lens back); a close-up of a kid behind a crate needs the lens ~1.7 m away.
5. **Render** in chunks (a background script that renders 140-frame chunks one after another, `--concurrency=2`, ~2.6 s per frame, then poll), concat, and **mix** with `tools/mix2.py mix.json out.wav` (spec: music beds with start/end and SFX list, see `project/src/demo/broke_mix.json`; build the times from word onsets in Python). Older: `tools/mix.py <duration> <vo.wav>`: PC-Heads music `sneaky_business` (start at 8 s, ducked under the voice, `mus*1.6`), cut dead by `record_scratch_stop.wav` on the punchline, cartoon SFX on actions (tiptoe xylophone on a sneaky walk, slide whistle on a fail, boing, metal thunk on a punch-in, drum roll before the twist), `DSGNImpt_ImpactCreepyReverb_OS_01` on the dramatic last word, `MUSCStngr_BanjoHumorous_OS_01` 0.7 s after it. Then ffmpeg: 0.25 s video fade, loudnorm -14 LUFS, aac 192k.
6. **QA**: `python3 -I skill_src/scripts/flicker.py video.mp4` (spikes only during fast TO moves are fine), `analyze_pacing.py` (target 56 +/- 4 beats/min; 68 was OK but on the fast side), 1.2 fps contact sheet eye-checked.
7. **Deliver** the MP4 + title (relatable + 2 emojis), description with the hashtags and the tags line inside one code block, pinned comment, and thumbnail prompt.

## Explainer format (Nov 29 2026, "How Dams Work", `Dam.tsx`)
- Engineering explainer in try-fail-REWIND format (like the user's dam reference): narrator lines ~27, ~50 s, Kokoro speed 1.0. Worker character `MAX` spec inside Dam.tsx (orange vest, `hat:"cap"` + `hatColor:"#e09a00"` reads as a hard hat).
- Set = cutaway river channel: water boxes with the near face open toward the lens (camera always on +z), dam spans z -3.2..3 so its end face is the cross-section. Dam geometry `cellGeo()` = rectangle clipped to the triangle profile + ExtrudeGeometry; pour = 8 layers, blocks = 4x5 cells with pipe dots.
- Camera: `poseAt` drift + PUSH/ORBIT compound inside a line, so wide setups (8-10 m) + a TO at every line start, and pair PUSHes with PULLs. Keep the character inside every wide (check stills at each line).
- `Smoke` spheres look like white balls outdoors: don't use for splashes. Things hidden behind far hills: put distant sets (city) in the open valley.
- Render ~9 min per 140-frame chunk outdoors (2 cores). Mix spec: `project/src/demo/dam_mix.json`.

Done episodes: "How Dams Work" (50 s, `Dam.tsx`), "The Lost Key" (7 s sample: grandma lost the key, it was in Sam's pocket), "The Last Cookie" (16 s), "Who Broke It?" (17.7 s, `WhoBroke.tsx` in `LivingRoom`: vase broken, 3 suspects, "comment now" + 3-2-1 CUs, sepia rewind shows Grandma's duster did it, Busted; the first episode with the cinematic look).

Viral formats to use next (English audience): guess-who / comment-bait mysteries, expectation vs reality, New Year resolution day 1 vs day 3, "POV: mom is 5 minutes away", Santa cookie trap (December), the last slice (rule of three + twist).

---

# Original skill guide (inkbeat-shorts)

# inkbeat-shorts: toon-shaded 3D Shorts and long-form videos in Remotion

A field guide distilled from building 3D cartoon Shorts and long-form films in Remotion + three.js / React Three Fiber
(R3F). Every rule below came from a render that was rejected. Deeper notes live in `references/`:

- [camera-and-editing.md](skill_src/references/camera-and-editing.md): the beat rig, transitions, long-form vs Short grammar,
  vertical reframing
- [look-and-ink.md](skill_src/references/look-and-ink.md): grade, lights, the post-process ink outline, materials, numbers that
  worked
- [flicker-and-determinism.md](skill_src/references/flicker-and-determinism.md): every flicker cause found, its fix, how to hunt
  the next one
- [render-and-qa.md](skill_src/references/render-and-qa.md): render recipe, motion blur, the GPU lock, QA tools and thresholds
- [shorts.md](skill_src/references/shorts.md): Shorts from scratch and Shorts cut from a long form, captions, sound-off
  readability
- [audio-and-voice.md](skill_src/references/audio-and-voice.md): voice-over workflow, music, SFX levels, loudness
- [production.md](skill_src/references/production.md): plan-first workflow, gates, contracts, working with sub-agents and
  budgets, privacy
- [characters.md](skill_src/references/characters.md): one character family, form shading, 3/4 heads, character ink, acting
- [sets-and-materials.md](skill_src/references/sets-and-materials.md): painted textures, per-material recipes, set dressing,
  real scale, sky, sea and weather

`scripts/` (Python 3 + numpy + ffmpeg, paths as arguments): `flicker.py` (one-frame spikes + broken-tab stride test),
`analyze_pacing.py` (beats/min, % still, % fast, hard cuts, mean L*), `gpu_lock.py` (one render on the GPU at a time).

## 0. Start every new project from `templates/`
`templates/` is a Remotion 4 starter with the whole look already wired. For a new project:
1. Copy the contents of `templates/` into the new project folder and run `npm install` (the one install this skill
   asks for; on the first render Remotion itself also downloads its Chrome Headless Shell, ~130 MB).
2. Render the demo still first: `npx remotion still src/index.ts Demo out/demo.jpg --scale=0.5 --gl=angle
   --timeout=240000`. Look at the `DemoHero`, `DemoWide` and `Demo-<mood>` compositions before building a set, so you
   know the baseline.
3. Build on it; don't rebuild what is there:
   - the post chain (ink, grade, bloom, DOF), toon and painted materials, moods (day, dusk, night, cold, lamp,
     golden), per-character cast lights and the shadow PCF patch;
   - the beat camera rig (`aim`, `poseAt`, shot presets in `core/shots.ts`);
   - IK (`solveArm`, `handWorld`, `holdInFront`) for props held in the hand;
   - all-white captions; a thick-liquid material (`core/liquid.tsx`);
   - motion blur (`DemoMoveSub` + ffmpeg `tmix`, render-and-qa.md); the word-anchored planner `plan/plan_src.py`;
   - a finished character system, `src/inkbeat/char/Character3D.tsx`, with one default family (`char/family.ts`: every
     proportion, palette and face-style number) and three example characters (`char/cast.ts`: an adult, a kid, an
     elder). Design your own cast by changing the overrides; keep every character of a film in one family
     (characters.md). `DemoCast` shows the three in one light.

For a target look, give the agent (Gemini / Claude) 5-10 frames from videos you like, for private analysis only: measure light, color and
pacing, but don't copy their characters, designs, sets or other distinctive elements. Keep the frames outside the
project and its git repo, and never ship or publish them.

## 1. Two grammars: pick the right one
**Shorts (vertical), the viral 3D cartoon cadence** (measured on a sample of popular 3D cartoon Shorts):
- **There are no cuts, there are camera beats.** About **56 beats/min** (range 45–66), a new framing every ~0.86 s,
  hard cuts ≈ 0 per video. The move *is* the transition: dolly, orbit, crane, whip, push-through, dissolve for time
  jumps.
- **The camera is never still:** ~5% still frames, ~34% fast-motion frames. Between moves the camera keeps drifting at
  about a third of peak speed. Moves last ~19 frames with a symmetric ease-in-out and start ~6 frames before their
  word.
- Pushes in outnumber pulls out about 2:1. Small rolls inside orbits. Shake only on a comic impact.
- The key object is on screen in the first 2 s. The pace is fastest in the first 40% and ~25% calmer for the payoff;
  the explanation gets the longest, calmest holds.
- **Sentence starts land on a beat** (~68%). Moves follow clauses, not every word.

**Long form (16:9), a calm film:** the Shorts cadence on a long film reads as cheap and tiring.
- **Hold each framing ~3–6 s** (inserts such as a clock, phone or calendar ≥ 2 s), cut with classic coverage (master →
  medium → close, reverses, keep the 180° line). No orbits, swings, whips, hand-held drift, decorative moves, or
  inserts that cut away and straight back.
- **A few zooms:** a slow eased push across a whole hold on about 1 framing in 3, 0.06–0.14 of the lens-to-subject
  distance.
- **No burned-in captions** in long form (ship an SRT). Held frames are perfectly still (drift 0): see section 5.

## 2. Plan first, never type a time
- Get word timings for the final voice-over (TTS alignment or forced alignment). Write a small `plan_src.py` that
  anchors every setup and beat to `(turn, "phrase", occurrence)` and generates `plan.json` + the TS module your
  composition imports (the starter `plan/plan_src.py` does this for shots, captions and tags; add beats and a readable
  `PLAN.md` as you grow it). To move a beat, edit the source and re-run.
- Print the stats every run: beats/min, longest holds and where, hard cuts, sentence starts on a beat, an estimate of
  fast-motion share. **Targets for Shorts: 56 ± 4 beats/min, ≤ 35% fast frames, ≈ 0 hard cuts.** Planning ~10% more
  beats than the target helps: small moves on flat frames don't register on the analyzer.
- Light follows the acts: give every act its own light and palette (dusk, night, a cold interior, or a golden payoff).
- Put sound-off tags in the plan (section 7). Work in gates: plan → STOP → look-dev stills → STOP → pilot/Short →
  STOP.

## 3. Look: crisp, not milky
Haze, wide bloom, heavy depth of field, grain and lifted blacks read as cheap. Target:
- a clear key light with definite shadows; heads with a lit and a shadow side (never flat white);
- a saturated clean palette per act; bloom only on practical light cores; mild DOF; **no grain**;
- bright day frames, **mean L\* ≈ 50–54**; slightly lifted, tinted blacks are fine for a Short, true black ink on top;
- **premium pass**: stronger key and rim, less ambient, a fresnel rim term in the toon material, soft halation on
  highlights; outdoors, aerial haze and sun rays **in the distance only** (haze on the subject washed the opening
  out). Eye-check the first second after every light change.
- Unlit colors > 1.0 burn to cream in the grade: keep emissive cores ≤ 1.0–1.2 and saturated.
- **Ink outlines in post**, not inverted hulls on everything: depth + normal + object-id edges; ink ≥ 2.5% of the
  frame, colored per mood, never neutral black. Characters get heavier ink than the set. Settings in look-and-ink.md.
- Warm against cool in every frame, no monochrome washes, no stacked shade tints; shadows colored, never gray; night
  is luminous ultramarine, not murky (numbers in look-and-ink.md).
- Painted textures (texture energy ≥ 0.45, but flat surfaces quiet so they don't read as dirt), ≥ 12 props in every
  framing, real scale, toy-like props (sets-and-materials.md).
- Characters: one written-down character family, lit and shadow side, 3/4 heads, always acting, never a real person's
  likeness (characters.md).

## 4. Physical plausibility (check every framing)
- Hands and arms vs blankets, tables, laptops, books, mugs; doors vs heads; bodies vs beds, walls, chairs; walks go
  through open doorways. If a pose can't avoid it, change the pose, blocking, prop size or framing.
- Props at real scale (a book ≈ 0.6 × head width), held IN the hand with two-bone IK to a world target, never
  floating.
- A floating UI panel is anchored to something (a desk, a wall, a prop); never alone in the air.
- Named actions are shown and readable: if the voice says someone lifts, opens or climbs something, show the whole
  action.
- The camera is never inside geometry (check the whole move, not only the keys), never above a missing ceiling, never
  beyond a set edge (an interior must never show sky). Nothing sits where a character's head overhangs its shoulders.
- Moves between distant framings must stay framed the whole way (no empty sky mid-move): pan from one position or
  route the move past something.

## 5. Flicker: the causes found, and the rule behind each fix
1. **Per-tab state.** Remotion renders with several browser tabs; any three.js state initialized once per tab differs
   between tabs. **Every frame must be a pure function of the frame number**: no `Math.random`, `Date`,
   `performance.now`, no one-time-initialized objects whose state changes later, no caches keyed by `Object3D.id`,
   nothing mutated only on some frames. Example: a shadow camera whose projection was computed once → recompute and
   call `updateProjectionMatrix()` every render.
2. **GPU overload.** Three renders in parallel × concurrency 8 lost GL state: every 8th frame went dark. **One render
   on the GPU at a time** (a lock, see render-and-qa.md); concurrency ≤ 8 for finals, ≤ 3 for tests.
3. **Camera drift** makes screen-space ink and bloom crawl on fine detail → long-form held frames are perfectly still;
   Shorts move but use motion blur.
4. **Dotted ink**: double-sided wavy planes (curtains) → one flat normal per double-sided mesh in the normal pass;
   object boundaries → object-id edges; sub-pixel sticks → skip ink below a projected thickness; grazing planes → turn
   off the one-sided depth-jump test; animated grain or ink wobble → 0.
5. **Z-fighting**: coplanar overlapping boxes (wall corners from two boxes sharing a face, ground slabs whose tops
   meet) → offset ≥ 1 cm, start the second wall behind the first; decals ≥ 3–4 mm proud; live mirrors off when unused.
   Bars and frames must only touch, never overlap (overlaps inked a flickering black blob).
6. **Shadow crawl**: snap the shadow box to whole shadow texels and quantize its size; patch three's screen-locked PCF
   dither (it crawls under any camera move).
7. **Memory**: a per-object material cache grew every shot → the browser ran out of memory. Bound every cache.
8. **Strobing**: fast periodic motion (anything cycling at ~4 Hz) and very fast lens moves read as flicker even with
   motion blur: cycles ≤ ~2 Hz, big moves ≥ ~0.85 s.
Hunt the next one with `scripts/flicker.py`, then crop the region over 3 frames (flicker-and-determinism.md).

## 6. Render and QA (summary; recipe in render-and-qa.md)
- WebGL in headless Chrome: `--gl=angle`, a long `--timeout` (240 s), one render process, one bundle per project
  (bundles copy `public/`: clean up old ones you created, watch the disk).
- **Motion blur on every Short:** render 4 sub-frames per frame across a 180° shutter at 4× fps, average with ffmpeg
  `tmix`, keep every 4th frame. Captions are keyed to the output frame, so they stay sharp.
- QA on every render: `flicker.py` (spikes from whips or lightning are fine; trace the rest), `analyze_pacing.py`
  (beats/min, % still, % fast, cuts, L\*), a 2 fps contact sheet eye-checked for interpenetration and empty frames,
  loudness, and a **muted** read of the sheet: does the story read without sound?

## 7. Shorts specifics (more in shorts.md)
- **Captions:** 1–2 lowercase words, swapped exactly on word onsets (2 frames early), no pop or scale, centered at
  **70% height**, a heavy geometric sans, **≥ 90 px at 1080 wide**, a heavy dark outline, every word white (an accent
  color is optional). Spoken punctuation kept.
- **Sound-off readability:** viewers scroll muted. Put the story in the picture with 1–3 word tags painted on the key
  objects (a year, a price, a label), bold, large, high contrast, **unlit** so the light can't wash them out.
- **Vertical framing:** subject in the upper part (faces at 30–45% height) so captions at 70% never cover faces.
- **Zoom levels:** the push inside a hold ~3%/s, on a set change ~12% (7% or 30% read as too busy).
- The picture ends ~0.7 s after the last word.

## 8. Audio (more in audio-and-voice.md)
- Music bed ~14 dB under the speech (long-form edits ~20+ dB), a −3 dB duck under the voice, faded at the end.
- Story SFX on the exact word, 6–8 per 20 s, **each leveled against the voice** (peak ~8 dB under the voice peak, the
  loudest 100 ms ≥ 6 dB under the speech RMS); one global SFX gain lets transients and sustained tones jump out.
- Two-pass loudnorm to −14 LUFS, −1 dBTP. Never overlap-crossfade cut VO segments (it shortens audio, captions drift).
- Check licenses of every music track you ship; a library track can still draw a content claim.

## 9. Production habits that saved the most time
- A contract file + plan JSON per sequence + one owner per area (core, sets, cast, sequences, UI, audio).
- A pilot (~80 s or the first 15 s of a Short) under the new rules, shown before rolling out.
- Shared sets change only additively: a new variant flag that defaults to the old behavior.
- A typecheck gate before every bundle (one syntax error in an auto-loaded module breaks everyone's bundle).
- Sub-agents burn budget fast (many in parallel can use up a usage window in well under an hour): default to none, at
  most 2–3; at most 3 images per step.
- If asked to work autonomously, don't stop for gates. Confirm a defect still exists before fixing it.
- Nothing from the maker's computer or identity in anything published (paths, user names, emails, dates); no real
  brands or logos (production.md).
