---
name: stick-blender
description: Make 9:16 stick figure comedy Shorts (ball-head toon stick people, night-house look) in REAL 3D Blender, rendered on GitHub Actions (Town-modal-render). Smooth glide walks, soft camera, real repo SFX. Use for stick figures / stick wali video / stick short.
# DEPRECATED: user rejected this look, use stick-ink instead
---

# Stick Figures in Blender (v2, replaces the 2D canvas version in stick-couple-2d)

Style target: the user's reference (orange ball-head guy, purple shirt, house at night with moon, lit window -> inside room -> phone/prop gag -> back outside). Flat toon colours with thick ink outline, bright night palette (navy sky, lavender walls, warm lamp/window light). Never dark/gloomy.

## Engine: `stickrig.py` (import inside bpy, CPU only)
- `reset(res, samples)`: Cycles CPU + Freestyle ink lines + Standard colour. Every material = `toon(hex)` (2-tone cel + light rim, emission based, so 16 samples is clean). `toon(hex, flat=True)` for walls/sky. Objects without outline -> `noline(obj)` (stars, moon, water, shadows).
- Cast `Stick(id)`: 0 Zaid orange/purple (hero), 1 Bilal teal+goatee, 2 Ali red+glasses, 3 Sana yellow+pony, 4 Hina blue+bob. Same IDs every video.
- `ch.pose(f, x, y, yaw, bob, lean, head_yaw, head_tilt, head_nod, hands={'la'/'ra': world Vector}, feet={'ll'/'rl': (Vector, lift)}, gaze=(gx,gy), lid 0..1 (0.25-0.4 = signature sleepy look), blink, brow -1..1, mouth smirk|grin|flat|sad|o|gasp, squash)` keys one frame. Call it EVERY frame (python computes the motion, Blender just renders).
- Yaw: character front is local -Y. yaw=+1 faces +X, yaw=0 faces camera (camera sits at -Y).
- Walk = `glide(path_fn, u, stride, lift)` + `arm_swing()`: the cartoon slide walk the user wants: feet lift only ~3 cm, glide fore/aft smoothly, body covers big distance, tiny bob. NO robotic planted stepping. stride .4-.55.
- Limbs are NURBS tubes (smooth bends, no joints). Props in hand: put the prop at the hand Vector each frame (hand ledger: an occupied hand can't grab something else).
- Camera: `camera()` + `shot_cam(cam, tgt, f, pos, look, lens)` every frame; use `ease()` for slow pushes/follows, cut by jumping. Shake only on impacts (~0.05 decaying). Exteriors live at x=100, interiors at origin.

## Make a new episode
1. Original gag (not the glass, iron, cake or toast again): ordinary intention -> distraction/cause -> tiny pause -> visible consequence -> one aftermath picture. 12-16 s, no speech, readable on mute. Open and/or close on an exterior establishing shot.
2. Copy `examples/glass_of_water.py` to the job and rewrite sets, story and camera. Build sets from boxes/cylinders/spheres with toon colours, layered foreground/back, details (frames, lamp, curtains, plants).
3. Test stills locally: `RES=360 SAMPLES=6 OUT=pv FRAMES=10,80,... python3 episode.py` then a full 270p preview (`python3 episode.py 0 2` & `1 2` in parallel) and check every action, contacts, eyes, limbs, prop logic, framing (heads never cut).
4. Sound: copy `examples/glass_of_water_mix.py`. Only real SFX from Town-assets `sfx/` and `sfx/army/` (check CREDITS - file names can lie, e.g. record_scratch_1 is pencil, whistle_fall_g1 is drums falling). Steps are computed from the same glide maths so each foot landing gets a step. Peak <= -1 dBTP. Copy used files + credit lines into `sfx/`.
5. Render on GitHub: put `stickrig.py`, `episode.py`, `sound.m4a` in Town-modal-render `jobs/stick/` and push -> workflow `stick-render.yml` (10 CPU parts, bpy 5.3.1, 1080x1920, assembles with sound, artifact `stick-short-video`). Pushing jobs/stick triggers it. Do NOT poll it: tell the user, he says "done".
6. Deliver with title, description+tags and a thumbnail prompt (YouTube preference).
