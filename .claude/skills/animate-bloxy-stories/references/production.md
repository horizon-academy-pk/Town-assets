# Production reference

## Recover the character pipeline

Use the user's Town-assets character collection on GitHub (horizon-academy-pk/Town-assets). Refer to the One Lie Up episode on branch one-lie-up-cpu-01, jobs/onelie/scene.py for the original casting and facial animation settings. Refer to the user's One_Lie_Up.mp4 for visual continuity when available.

- Only for the One Lie Up cast, Leo uses pov_kid, Mia uses pov_sister, Dad uses pov_dad and Grandpa uses pov_grandpa. Explore other real avatars for new roles. Keep each full avatar folder including OBJ, MTL and referenced PNGs. For motion use anims/acts.json and matching anims/raw files. Design a fresh Blender set and custom timeline.
- Resolve BT_ASSETS to the repository root before importing bt_avatar, bt_face and bt_perform. Follow scene.py's actor function, including bt_avatar.load, bt_face.FaceCache, FACESTYLES, bt_avatar.add_face, and bt_perform.Performer. Check the current method signatures. Keep actor IDs stable. Blender uses Z up and the default avatar faces negative Y. Apply world position and yaw before calling the performance update. Drive expressions and gestures per line with scene-relative seconds.
- Replace the old example's hardcoded 3-second shot duration, cast, lighting, environments and env.json. Derive a fresh envelope per speaker at 50 Hz from the new audio and actual speech intervals. Keep private speech and transcripts local. 

## Stage and shoot

For a 26 mm sensor try 18–24 mm for geography, 25–35 mm for medium action, 38–55 mm for a reaction when space permits. Check the portrait crop in the actual render. Move the camera back as focal length increases. Track the eyes or critical prop. Prefer a short focus pull only when the story changes attention. For dialogue, keep the camera on one side of the action axis until an establishing move shows the change. Keep top and bottom clear of app overlays. Ensure the environment extends beyond the highest, widest and lowest planned camera angles.

For a chase, start near the moving object, pull back to show the obstacle, track parallel with the runner, cut to the listener's reaction and settle on the reveal. For a mystery, plant a clue in a wide, return to it in an insert and hold the suspect's reaction. Vary this sequence with the premise.


## Frame continuity

Use scripts/plan_frames.py to calculate local frame ranges from duration, frame rate and the requested number of parts. A 60-second film at 30 fps has 1,800 frames, or 20 equal parts of 90. Treat the start as inclusive and stop as exclusive. Evaluate animation from the global frame and actual edit timeline. Preserve camera easing, simulation state, lighting and prop positions across part boundaries.

Check first and last frames and the peak action of each shot. Inspect motion and speech through cuts. Verify captions, audio duration, color and frame count before delivery.

## External project handoff and render isolation

Load this folder as the project skill from the Town-assets repository. The skill contains direction, production and Sidewalk camera references plus the three reusable Python helpers; the actual avatar and environment assets remain in the repository. Check the current main revision and the Sidewalk reference branch separately. Put each episode on a new branch and freeze its source revision. No render should start when merely installing or reading the skill. Use distinct preview and final triggers with the final trigger gated by the user's exact preview approval; do not use the same automatic push trigger for both. Verify each of 20 contiguous ranges and assemble in global frame order. Do not upload original private voice files to a public branch. For a short/fast artist, fit shot durations to measured audio rather than an arbitrary preset.
