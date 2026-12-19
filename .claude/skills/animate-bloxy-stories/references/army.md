# Bloxy Army Secret Missions

## Resolve the sources for each episode

1. Follow the current request for story, duration, voice and delivery. For army stories aim for about two minutes by default. Fit supplied narration to its actual duration. Use shorter timing only for a short brief. For real events, omit the fictional team formula, invented dialogue and mandatory comedic twist. Let the performance breathe in either format. Cut a subplot before speeding up dialogue.
2. Read the latest verified main branch of horizon-academy-pk/Town-assets. Record the commit. Start with SKILL.md, docs/engine/README.md, docs/engine/00-hard-rules.md and docs/engine/20-army.md. Consult the relevant direction, character, camera and look pages and check actual APIs and files. Fetch original avatars, motion, props, sets and sound as described in production.md. A catalog entry alone does not establish that a model is present. If offline, identify the last verified copy and any missing dependencies. Never claim a live refresh without one.
3. This route defines army acting, lighting and camera preferences within Bloxy. Use SKILL.md for final quality, music, render and delivery. Keep older episode render settings out of new finals. The repository and this skill are maintained separately. An episode does not require editing either guide.

## Build the mystery for fictional Falcon episodes only

For a new series, a historical reconstruction or additional roles, cast independently using direction.md. Keep established leads only where applicable. Do not fill multiple roles with repeated copies of the leads.

- Task Force Falcon is fictional. Use the real Town folders for Hawk (army_cap, NVG helmet and headset), Captain Reed (army_gen, grey beret), Sgt Brooks (army_brooks). Echo is a radio voice. Use Rex to spot a physical clue when appropriate. Check the actual mascot asset first. For Viper Squad check army_rival. Keep identity, patch, height, hair, helmet and wardrobe consistent.
- Choose a new setting, clear deadline and surprising numbered image. Give Hawk calm first-person narration. Start on the strange event. Fit a two-to-five word yellow and white outlined title in the first 1.2 seconds without hiding eyes. Establish the exit, the team and the threat in one picture.
- For a minute, aim for a hook by 3s, urgent goal and misleading all-clear by 12s, Brooks doubting and two distinct clues by 30s, a visible decision from Reed by 38s, high reveal and clever resolution by 51s, then a short joke, reaction and a visual or sound loop. Change timing to fit speech. Show evidence before Hawk explains it. Use three to six purposeful graphic cues including the title. Leave a beat to let the viewer solve it.
- Give every shot its own time, speaker, narration or direct speech, blocking, first and last face state, gaze, listener response, prop and hand continuity, camera path, focus, sound, caption and reason to cut. Keep action readable and non-graphic. Maintain separate dialogue, original music and effects tracks. Lower music slightly before a quiet clue, then bring it back. Let radio static end before the reply.

## Direct the actors

- Work from the actual supported face styles in code/bt_face.py. Select an expression change for each shift of thought. Example transitions are Hawk calm → curious → thinking → calm, Reed worried → glance at evidence → decisive nod, Brooks smug → confused → stare → brief gasp → embarrassed recovery. Reserve the widest face for the payoff. Vary which character reacts first.
- Lead a head turn with the gaze where rig controls allow. At 30 fps try a 2–4 frame lead, a 5–9 frame change of posture and a 10–16 frame readable hold. Rehearse fast reactions at normal speed. Keep the listener active through a blink, delayed look or stopped hand. Keep both faces readable in a two-shot. Do not synchronize their blinks.
- Narration and Echo's radio track never drive a visible mouth. Derive each visible speaker's envelope from their isolated direct lines. Close the mouth in pauses. Separate emotion, mouth and gesture timing. Check that a helmet shadow, visor, captions or moving arm never hide the important expression.
- Use real performer actions and transitions, planted feet, braced hands, believable mass and no sliding. Mark contact and release frames. Check the prop in world space on both sides of each cut and render split.

## Sidewalk camera

Reference The_Sidewalk_Shortcut_3D.mp4 and Town-assets branch bloxy-sidewalk-cycles-02, jobs/sidewalk02/episode.py, especially frame() and shot(). Inspect the reference video when available. The camera code covers about 24.75 seconds of the 27-second edit. Translate the action into new world coordinates and new shot lengths. Keep the reference's way of revealing information.

- Start within a face or detail shot. Pull back with the moving subject to reveal what blocks the way. Drop low beside the motion, let a foreground object pass, then rise diagonally until both the danger and the route are legible. Continue briefly from the side or rear while preserving travel direction.
- Cut on a look to the second character. Tilt from a hand to their face or insert the clue. Push past a shoulder into the reaction. Settle level for the punchline. An overhead reveal must show both clues in relation to the team. Use an oblique high angle to avoid a vertical flip.
- The reference opens with moves of about 0.86, 0.72, 1.40, 1.62, 1.49 and 1.79 seconds. Use a similar burst for action, allow 1.8–2.5 seconds for spoken ideas and hold the important reaction. Avoid repeating one sequence on a timer.
- Use scripts/sidewalk_camera.py on an unparented Blender camera with no conflicting constraints. Supply world-space start/end eye and target positions after evaluating the actor. For tracking, add the same current actor displacement to all four points. Use global time in seconds and the actual shot interval. Reset neither easing nor focus at job boundaries.
- For this camera use the reference 32 mm sensor width in place of the generic 26 mm preset, AUTO fit and roughly 16–24 mm lenses, adjusting distance for portrait framing. Start at 22–24 mm for faces and move back if features stretch. Track a real target. Reserve gentle roll for brief tension, around 0.035–0.067 radians at each end, crossing level halfway. Use zero on calm shots. Check motion and occlusion through every frame of fast moves. Keep exposure and facial fill stable during dolly moves.

## Art and acceptance

Favor golden sunlight, cool shadows, warm skin, readable eyes and rim separation. Motivate background movement with wind, vehicles or a turning beacon. Keep a clear silhouette and recognizable landmark through the highest and widest angles. Ground highlights with surface wear, contact shadows and texture scale. Avoid clipping bright skies or crushing skin under helmets.

Review the actual Cycles still sheet, then watch motion and audio at phone size. With sound off, verify the clue, Reed's change of mind, the solution and Brooks's reaction are understandable. With audio on, check timing, clean dialogue, audible music, distinct clue effects and a smooth loop. Follow the full moving preview and user approval sequence in references/direction.md. The approved default is 720×1280 at 30 fps, 32–64 samples and 6–8 bounces, upscaled to 1080×1920. A reference camera never authorizes a lower render preset.
