# Town production

## Load verified sources

Use horizon-academy-pk/Town-assets. At each production check the latest main revision and record it with the episode. Verify SKILL.md, docs/engine/README.md, 00-hard-rules.md, 03-characters.md, 04-sets.md, 05-camera.md, 30-pov-songs.md and 31-town-story-episodes.md under docs/engine as relevant. Read actual code and assets before making promises. Keep the current brief and the selected story format ahead of generic defaults. Use the first-person format for these mysteries even where the generic episode guide assumes third person.

Study jobs/lunch01/direct.py, jobs/repcard01/direct.py and jobs/wifi02/direct.py. Follow the staging, camera easing, character poses and framing from those Town episodes. The similarly named pov3d-shorts/ is a different stick-figure series. Verify the current camera schema in code/bt_cam.py. If a particular user reference is supplied, inspect the real video before claiming a match.

## Cast for each story

Leo defaults to pov_kid, with messy blond hair, white headphones, denim jacket and his established face. Family options are pov_mom, pov_dad, pov_sister and pov_grandpa. Use pov_sam for Sam and pov_newgirl for Zoe. Keep identity and the face kit from the relevant direct.py across shots. Select only the roles the premise needs. Inventory the entire current collection for supporting roles. Add distinct original, properly rigged Town characters independently if the story needs new classmates, neighbors, guardians or creatures. Give them a readable silhouette, original outfit, posture, gaze and gestures. Preserve the established leads. Never recolor one model as the whole cast.

Set BT_ASSETS to the verified repo root. Load complete OBJ, MTL, PNG and metadata through bt_avatar.load. Use bt_face.FaceCache, FACESTYLES, bt_avatar.add_face, bt_perform.Performer, anims/acts.json and matching motion files. Check current signatures and use bt_check where compatible. For new actors use authorized assets and compatible body and face controls. Test expressions, walk, run, sitting, reaching and hand contact. Record sources and keep new characters reusable. No publishing private media.

## POV song camera is the primary reference

- Stage naturally around a shared activity. Open with an 18–20 mm moving wide that shows the contradiction, or a clear clue followed immediately by its room. Drift in with a small lateral component. Aim at the face or evidence. Return to a changed wide roughly every three or four shots when it clarifies geography.
- Follow a gaze with a 24–30 mm descending insert. Use a low near-face push at 24–28 mm for the reaction, maintaining three-quarter eyelines and space for headphones. At the flip move closer, optionally transitioning from 30 to 36 mm over the push. Hold the realization without cutting to filler.
- Carry motion across objects and doorways with side tracking or an over-shoulder reveal. Change physical camera position and target smoothly using eased p0, p1, l0, l1, dist 1.0. Check the actual world scale. Use a single gentle arc at the emotional peak when justified, then settle. Avoid whip cuts, beat shakes, constant roll, front-facing lineups and arbitrary orbit loops. The change in the actors' relationship should be visible in the final wide.
- Re-time song beats to important words, glances, contact and sound cues. Do not copy a fixed song shot list. Use scripts/pov_camera.py for relative examples and verify the final prepared camera at start, middle, peak and end. Check for walls, framing, focus and clipping. Inspect the moving cut before approval.

## Motion, sets and sound

Match real Town set assets first. Build missing locations from licensed models and detailed original set dressing. Include working entrances, landmarks, grounded props, background activity, local lighting, contact shadows and texture variation. Make the opening routine easy to recognize at the end. Let time and mood motivate changes in color. Keep night and interiors legible. Stage actions with anticipation, weight transfer, actual contact, release and recovery. Let eyes lead heads and gestures. Stagger listeners. Keep mouths closed during narration. Use isolated direct speech for lip sync. Give the clue its own sound, drop the score under the reveal and restore the theme after the choice. Keep an audible original or licensed score around 10–13 dB below speech as a starting point. Check on phone speakers. Use short high-contrast timed captions clear of evidence and eyes.

## Approval and export

Keep private frozen creative inputs and asset revisions together. Keep generated renders and receipts outside that folder. Before delivering the full preview, run scripts/check_cut.py from the skill directory with actual filenames and duration. The script needs ffmpeg and ffprobe. Use a new receipt per revision.

    python3 scripts/check_cut.py preview story-v1.mp4 120 inputs preview-v1.json

Check the entire cut for broken actions, repeated shots, missing clues, silent comprehension, sound timing and legibility. Show the actual preview in chat and stop. Only when the user approves precisely this version, run the matching check. Never auto-approve. A receipt verifies file identity, not consent.

    python3 scripts/check_cut.py final story-v1.mp4 120 inputs preview-v1.json --approved
    python3 scripts/plan_frames.py 120 --fps 30 --jobs 20

Replace 120 with the actual duration. After approval use Blender Cycles, 720×1280 at 30 fps, 32–64 samples and 6–8 maximum light bounces. Use detailed 2K–4K textures where available. Preserve stronger native assets. Prefer 20 GitHub CPU jobs on a separate episode branch when authorized. Keep preview and final triggers separate. Use global time, check every frame range and merge in order. Keep private voice local. Upscale once with Lanczos and mild sharpening, then composite clean captions at 1080×1920. Honor explicit quality overrides. Check duration, audio sync, join points, complete decode and mobile legibility. End with a single verified MP4 and its publishing materials.
