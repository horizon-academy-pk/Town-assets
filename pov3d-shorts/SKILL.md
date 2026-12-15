---
name: pov-3d-shorts
description: Make 3D POV meme Shorts (ball-head stick guy with hard hat lip-syncing a song, POV caption, multi-angle shots, prop actions like a phone) in three.js + Remotion on CPU. Use for any POV meme Short in 3D.
---

# pov-3d-shorts: 3D POV meme Shorts

The user's POV meme format (reference: "Pov: me hyping myself to go to work everyday" — ball-head stick figure in a car, singing a song, white caption box on top) made in real 3D: several camera angles, prop actions (pick up a phone, show its screen over the shoulder, throw it), bright toon look. Any scene works (car, office, classroom, kitchen…), but always at this level.

Everything lives in the private repo **horizon-academy-pk/town-assets**, folder `pov3d-shorts/` (code in `src/`, tools in `tools/`, this SKILL.md). It runs on top of the inkbeat engine (`inkbeat-shorts/project`). Renders here on CPU, so the user's laptop is never needed. No Mixamo: all animation is our own code (IK arms, procedural acting).

## Restore in a new chat
```bash
git clone --depth 1 https://github.com/horizon-academy-pk/town-assets /home/claude/town-assets   # add_repo first (access push)
T=/home/claude/town-assets
cp -r $T/inkbeat-shorts/project ~/work_pov && cd ~/work_pov && npm install
mkdir -p src/pov public/pov/kenney && cp $T/pov3d-shorts/src/* src/pov/
cp -r $T/kenney/suburban/{Textures,*.glb} public/pov/kenney/
# register in src/Root.tsx:  import { PovWork, POV_FRAMES } from "./pov/PovWork";
#   <Composition id="PovWork" component={PovWork} durationInFrames={POV_FRAMES} fps={30} width={1080} height={1920} />
```
Chrome: `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --gl=angle --timeout=240000`.

## Pieces (src/)
- `BallGuy.tsx` — the character. White ball head (r 0.19) + drawn cartoon face decal: eyes `sad | open | wide | cry | hype | laugh | scream | happy`, mouth `sing | o | grin | laugh | scream | wail | smile` with open 0–1 (8 cached levels; laugh/scream/wail open HUGE like a cartoon), `blush`. RUBBER-HOSE body: spine, arms, legs are smooth bezier tubes (`Hose`) — never visible elbow/knee joints. Stretchy IK (`ik()`, up to 1.3x reach) with elbow pole hints `poleL/poleR` (out-and-up while dancing). Head `squash` (+ squash on hits, − stretch on screams/loud notes), `hatOff`/`hatTilt` (hat pops off on a scream, lags behind dance hits). Orange hard hat. Sticks are MeshBasic pure black.
- `Car.tsx` — cartoon convertible (extruded side profiles, rounded seats, dash, steering wheel, wheels that spin, lights). Driver at x +0.42, faces +z. `DASH_PHONE`, `WHEEL_C` exported.
- `Phone.tsx` — phone prop with a readable lock screen (day, big time, one notification card). Use scale 1.5.
- `glb.tsx` — downloaded models: `usePreload(urls)` OUTSIDE the canvas (Remotion's ThreeCanvas only redraws on frame change, so models that load late never show), then `<Glb url p r s>`; materials turned into toon.
- `PovWork.tsx` — the episode: custom `POP` mood (no black lift, saturation 1.38 — the default "day" mood washed everything pastel), Kenney suburb set (scale 6.5), `act(t)` = all acting as pure functions of t, `SHOTS` + `CUTS` (hard cuts on song beats, slow push + handheld breathing inside each shot), `Caption` (white rounded box, Poppins 800, emoji line under it).
- `tools/song_curve.py song.wav src/pov/song.json` — per-frame mouth curve from the vocal band + bass-onset beats. Cut on the printed beats.

## Episode workflow
1. Song (user's Flow Music song or his sound) + POV line. Run `song_curve.py`; video length = song length.
2. Story beats on the beats: 6–8 shots of 1.2–2.2 s. Pattern that worked: wide establishing → face CU → prop event (phone buzzes) → hand grabs it → over-the-shoulder screen (hold ≥ 2 s so the text is readable) → reaction CU (lower the prop so the face reads) → payoff action (throw, hype fist pumps on beats) → high wide ending with movement (car rolls off).
3. Story must read from visuals + POV text alone; the song is only mood.
4. Stills at every shot (`--scale=0.3`), contact sheet, fix, then full render in 60-frame chunks in the background (~5.5 min per 60 frames at 1080x1920), concat, mix.
5. Mix: song + real SFX from `sfx/army/` (phone_buzz_1 at the buzz, whoosh_2 on a throw, cartoon_thunk_g1 trimmed 0.7 s on landing, jeep_engine_1 low at the drive-off), loudnorm -14 LUFS.
6. Deliver MP4 + thumbnail prompt + description with tags.

## Acting bar (user feedback, Dec 15 2026)
- Limbs bend smoothly (rubber hose), no joints showing. Smooth eased moves everywhere.
- Many expressions, pushed far: laughing = giant open D-mouth with teeth and tongue, ^ ^ eyes, tears of joy, blush; scream = huge eyes, tiny pupils, tall mouth, hat pops; cry = waterfall tears + wailing mouth.
- Dance = WILD, a vibe: seat bounce on every beat, head-bang, side sway, raise-the-roof → windmill arm + punches at the lens → both arms waving overhead; car bounces, lowrider hop (nose up around the rear axle `PIV`), camera punch-in + shake + roll on every hit (`kick`). Dance gets 3 shots.
- SFX on every comic beat: boing on the hat pop, boings on the car hops.

## Gotchas found (Dec 15 2026)
- No windshield or side mirrors on the convertible: posts and mirrors block the face in side/low shots.
- The dash phone sits RIGHT of the wheel (x 0.72) so the right hand never crosses the wheel.
- The shock reaction starts on the cut after the phone-screen shot, never inside it.
- Camera vs. head: over-the-shoulder cameras sit at x ≈ +1.0, behind and above, with the phone held at x 0.5 low (chest-face height) and the phone turned halfway between the head and the camera; otherwise the hat blocks the screen.
- A windshield top bar crosses the face in front shots: no top bar, no glass.
- Two boxes with a shared top face give jagged black stair artifacts in the ink pass: never stack coplanar boxes.
- A side mirror right in the lens line looks like a blue cube on the face: check every low angle.
- Bright yellow clips to cream under the key light: use deeper base colors (hat #d88a00).

## Done
- "Hyping myself to go to work" car test v1 (12 s) and v2 (hose limbs, big expressions, wild dance) (Dec 15 2026).
