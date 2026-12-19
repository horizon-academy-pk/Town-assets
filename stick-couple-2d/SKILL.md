---
name: animate-stick-shorts
description: Make and render new vertical stick figure comedy shorts with the five tall, brown-skinned cartoon characters, 2.5D staging, dimensional phone actions, walking and synchronized sound. Use for stick figures, stick couple, stick wali funny video, stick figures ka short banao, new stick story, or Town-assets stick-couple-2d requests. Keep song POV, block avatars, cowboys and monitor heads separate.
---

# Stick Figure Shorts

Turn a short request into an original finished MP4. Default to a 12–16 second visual comedy, no speech, 9:16 at 1080 × 1920, 30 fps, stereo sound. Honor explicit topic, supplied audio, length or format. For a normal request, choose the gag and render through completion without waiting for a storyboard review. For a request limited to a script, prompt or preview, deliver only that scope.

Read [direction.md](references/direction.md) for the shot and sound analysis. Use [cake-call.cjs](scripts/cake-call.cjs) as a working example. Only rerender that plot if the user asks for it. A new episode needs an original action, setting, payoff, camera choices and cue sheet. Write new scene code in a work copy, keeping the installed files unchanged.

## Run in chat

Resolve ROOT to the directory containing this SKILL.md. Copy scripts and assets together into a temporary production folder. Keep outputs in the current workspace. Use Node 18+, @napi-rs/canvas (tested with 0.1.100), FFmpeg with libx264 and ffprobe. The renderer needs no GPU, network service or API keys once dependencies are available.

```bash
work=$(mktemp -d)
cp -R "$ROOT/scripts" "$ROOT/assets" "$work/"
cd "$work"
node -e 'require("@napi-rs/canvas")' || npm install --no-audit --no-fund @napi-rs/canvas@0.1.100
node scripts/cast.cjs cast.png
cp scripts/cake-call.cjs scripts/episode.cjs
```

Redesign episode.cjs before running it. Export an integer frames, a cues array and draw(S,f,options). Draw each frame independently on 720 × 1280 design coordinates using stage.cjs. Scale time and cue frames together. Keep episodes beside the modules. Render proof frames and then the master, changing the example indices to match the action.

```bash
node scripts/render.cjs scripts/episode.cjs proof.png '{}' 360 0,60,107,139,154,171,235,295,301,369
node scripts/render.cjs scripts/episode.cjs final.mp4 '{}' 1080
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames final.mp4
ffmpeg -hide_banner -i final.mp4 -af ebur128=peak=true -f null -
```

## Animate

- Use the five built-in rigs from stage.cjs. ID 0 has a teal shirt and goatee, 1 wears rust and glasses, 2 has curls and olive, 3 has side-swept hair and blue, 4 has a ponytail, gold hoops and yellow. Keep the same IDs across shots and caller portraits. Check proportions with cast.cjs. Never substitute generic white heads.
- Use S.group(x,y,scale,rotationRadians,fn) for local coordinates. In head space draw S.shirt(id), S.head(id,{gx,gy,lid,blink,brow,turn,tilt,mouth}) with gaze from −1 to 1, eyelids 0 open to .55 sleepy and blink 1 closed. Mouth choices include smirk, grin, flat, o, gasp and sad. Draw limbs with S.limb(shoulder,elbow,wrist,width) and attach S.hand. Reuse S.walk(id,progress,{cx,cy,z0,z1,steps,face}) for a projected walk in depth. Keep progress in [0,1]. Align steps to foot plants.
- Use phone.cjs pickup(S,progress,{x,y,targetX,targetY,caller,name,awake}) to move from the tabletop into the hand. Compute the arm from mobile.grip, draw palm then mobile.draw(held). Use insert(S,progress,{name,caller,press}) for the screen. Set press as a fraction and place the pop at the same frame. For new props, project local points with S.camera(cx,cy,focalLength)([x,y,z]) and attach the grip to the same transform. The engine combines flat vector characters with 3D coordinates and perspective for action. Describe it as 2.5D.
- Use kitchen.cjs for kitchen scenes. Draw fresh environments for other locations with paths, lighting, foreground, midground and distant landmarks. Match the same cast art direction. Never animate a flattened reference screenshot.
- Set each sound cue to [frame,id,gain,rate,durationSeconds,pan]. Last three fields are optional. Built-ins are night, pluck, step, buzz, snap, pop, drop, swish, splat and spring. The mixer also reads local MP3 basenames under assets/foley. Use the six downloaded sounds listed in [CREDITS.txt](assets/foley/CREDITS.txt) when appropriate. If a synthesized cue sounds weak, use a fitting recorded effect. Check repository sfx/army credits before caching more, save provenance and only redistribute licensed material. Never publish user uploads or copied soundtracks as part of the toolkit.
- Inspect all cuts and contact frames, check for sliding, missing pupils, duplicate hands and clipping. Listen to the mix, keep peaks near or below −1 dBTP, confirm H.264/AAC, full frame count and matching duration. Fix and rerender. Deliver one direct downloadable MP4 link with the exact filename. Do not give a ZIP, extra versions or a plan in place of the film.
