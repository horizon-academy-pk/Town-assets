---
name: "blender-town-stories"
description: "Make 'In This Town' / Rule Town blocky Shorts in real 3D with Blender: Roblox-style rigs + HD faces on real HDRI backgrounds, Mixamo motion, ElevenLabs voice, captions, sound. Use for any In This Town, horror, zombie or blocky 3D Short."
---

# Blender Town Stories (Rule Town / Hollowmere, v3 "top-creator" look)

Real 3D blocky story Shorts: Roblox-style characters (Roblox Starter Rig + Roblox HD Faces) dressed in layered outfits and hair, inside the coded Hollowmere town or its interiors, lit and graded like a film, Mixamo motion for action. Story rules, title bank and channel identity come from blocky-story-short (read its "In This Town" sections first).

The user writes Roman Urdu + English and wants finished videos, not questions. If he only says "in this town bana do / mafia wali bana do", pick the story yourself.

## 0. Hard rules (user's standing requirements)
- **ElevenLabs:** ONE generation (generations_count 1), only after the user okays the spend; never regenerate. Show the script and ask "voice bana dun?" in one line. Check credits with account_get_usage before saying they ran out (free account 10k chars/month; a 46-line script ~1,530). If credits are short or the MCP says 'free generations busy', give him the script with v4 tags ([whispering], [panicked]) to make on the website and upload the mp3.
- **Assets from outside sources** (Roblox rigs/faces, Poly Haven, Poly Pizza/Quaternius, Mixamo, Pixabay SFX). Clothes, hair and small props may be built in code (bt_style). **Backgrounds real first (user's rule):** for any NEW place use a Poly Haven HDRI + matching real ground plane, or downloaded GLB sets when the camera must fly through; coded environments are the last resort. Hollowmere and its interiors (bt_city / bt_rooms) are the series' established coded sets - reuse and extend them rather than building new coded places.
- **Real SFX:** gunshots, glass, engines, ricochets = downloaded files in `$BT_ASSETS/sfx/`, never synthesized. Anything code can't make well: download it, keep it in the repo.
- **Genre default = MAFIA / crime** in Hollowmere (mob families, envelopes, debts, betrayals, the Don, safehouses, car chases, shootouts), told in the Rule Town format, ~1:45-2:15. Horror/zombie only when asked. Emotional/love stories belong to a separate channel, not this one.
- **No body parts mixing:** character centres >= 2.8 apart, 3.2+ when a pose spreads the arms (cheer, scared, holdbreath, cower, shrug, point, dance). Lily at x +-3.0 next to Max. Crowds: grid/line spacing >= 3, ring r >= 0.55*n. Walk targets never cross another character. Check every multi-character still.
- **Check the whole video before sending:** still sheet before rendering, chk.jpg (1 fps) + volumedetect after. Look for floating heads, hidden faces, overlaps, black/beige/green frames (camera inside a building, car or tree), captions over faces, hits that miss.
- **Deliver with:** title + emojis; DESCRIPTION in a code block (2-line hook, teaser without the twist, "Did you spot the Watcher? Which second?", "Comment the next rule - best one becomes Rule #NN", hashtags line, then "Tags:" with 12-16 comma-separated tags); thumbnail prompt (code block); honest weak-spot list; "audio not listened to".
- Files > 400 MB can't be sent: final crf 21-24.
- Keep this skill improving: after every video add a Lessons line and propose the update; push code/asset changes to the repo.
- **Mobile only (Dec 2026):** the user works from his phone. Never ask him to open the laptop, Kaggle or Colab. Final renders go GitHub -> Kaggle GPU (section 8, step 5). His part: okay the script/voice; one-time repo secrets (KAGGLE_USERNAME, KAGGLE_KEY, SKETCHFAB_TOKEN).

## 1. Top-creator standard (research, Nov 2026) - check every episode against this
What the big Roblox/blocky story channels do (Laylaa-style clean vibrant look, KadenFumbleDown-style serialized story episodes, NROnimation-style Blender/C4D shorts with compositing, the Fiverr "viral Roblox shorts" formula):
1. **Hook in the first 1-2 s** (shocking line + on-screen text), fast pacing, short punchy lines, word-pop captions. Never a quiet/whisper opening.
2. **Characters with identity:** layered clothes (jacket, suit, coat, hoodie), hair, shoes, accessories; each main character recognisable from the silhouette alone. Never plain shirt-colour blocks for named characters.
3. **Body language + expression synced to the voice:** face swaps on every emotional beat (`faceAt`), lip-sync on speakers (`talk`), heads that LOOK at whoever speaks (`look`), reaction shots.
4. **Dramatic lighting and atmosphere:** rim light on every character, coloured practical lights (neon, lamps, candles), fog, bloom. Smooth movie camera (see 5).
5. **VFX on impacts:** muzzle flashes, sparks, glass, freeze-frame callouts, camera shake, flash.
6. **Detail in every frame:** signs, neon, clutter, posters, fire escapes, string lights; interiors for indoor beats (office, bar, warehouse) instead of everything happening on the street.
7. **Serialized world:** same town, same cast, numbered rules, recurring mystery and the Watcher, so viewers binge and comment.
8. **Clean edit:** cut every 1.5-2.5 s, sound effects on every action, music changes at the twist, loop ending.
If a frame could belong to any other blocky channel, change it until it couldn't.

**Quality target (user's 3:39 reference, Dec 2026) - this is the bar now:**
- Photoreal 3D worlds: real school, suburban houses with porches, frozen lake + pine forest, autumn streets, kitchen/hallway/bus interiors. Build them from downloaded models + 4K PBR textures + a 4K HDRI sky (the 4K pack, see section 2). Coded boxes (Hollowmere) do not reach this: use them only as filler, and move every new place to real assets.
- Characters: classic blocky Roblox bodies with textured clothes (hoodie, puffer jacket, beanie), big hand-drawn cartoon faces (huge eyes, wide mouths) swapped on every beat.
- Light: Cycles GI, soft sun shadows, moonlit nights with warm windows and string lights, glowing ghosts/props, underwater blue.
- Particles in most shots: falling leaves, snow, sparks, bubbles, dust.
- Camera: drone aerials, low angles, moving close-ups. Cut about every 3.5 s, with movement inside every shot.
- Captions: ONE word at a time, white with a black outline, centred (`capStyle:"clean"`, capY ~1320).

## 2. Setup (every new session)
1. Attach the private repo `horizon-academy-pk/town-assets` (add_repo) and clone only what's needed (assets are big):
   `git clone --depth 1 --filter=blob:none --sparse https://github.com/horizon-academy-pk/town-assets /home/claude/town-assets` (timeout 10 min), then `git sparse-checkout set code rigs faces sets bk sfx music kaggle jobs fonts assets` (+ `hdr glb mixamo` only if the story needs them). Never run `git ls-tree -l` on the blobless clone (it downloads every blob).
   **4K pack:** HDRIs, PBR textures, Poly Haven props and Sketchfab buildings/cars live only in the private Kaggle dataset `<user>/town-assets-4k` (too big for git). What is in it: `assets/catalog/catalog.json` + contact sheets `assets/catalog/{hdri,textures,models,sketchfab}.jpg` + `credits.txt` (CC-BY credits go in the video description). To add assets, edit `assets/manifest.json` (pin good Sketchfab uids in `sketchfab.uids`) and push; Actions -> assets-4k rebuilds the pack. In stories: `"hdr":"4k/hdri/<name>.hdr"`, `{"glb":"/abs or 4k/models/sf/<file>.glb"}`; on GPU a plain hdr name picks its 4K version automatically.
   The workspace reaches only GitHub (git + api.github.com through the proxy, no token needed). Poly Haven, Sketchfab and Kaggle are reached from GitHub Actions and the Kaggle kernel.
2. `export BT_ASSETS=/home/claude/town-assets`; `pip install -q --break-system-packages bpy soundfile scipy pillow`. Blender = bpy 5.x, run with `python3 -I`. Needs ffmpeg + Poppins (/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf).
3. Work folder `/home/claude/bt/<slug>/`; scripts run straight from `$BT_ASSETS/code/`.
Code (repo `code/`): `bt_lib.py` (rig copies, poses, Mixamo retarget, world, props, FX), `bt_style.py` (v3 outfits, hair, shoes, look-at, rim light; overrides make_char), `bt_render.py`, `bt_post.py` (split voice, mix, captions, grade, freeze callouts), `bt_watch.py` (keeps a render alive), `bt_city.py` (builds sets/hollowmere.blend), `bt_rooms.py` (builds sets/office|bar|warehouse.blend), `bake.py` (Mixamo FBX -> bk/*.json).
If the repo can't be attached, ask the user to reconnect GitHub (the old embedded v1 code is retired; the repo is the only source of the code and sets).
New downloads: if the workspace can't reach the site, download in the user's Chrome, then he uploads a zip or grants ~/Downloads via the desktop bridge (device_request_folder_access + device_stage_files; built-in browser files may land as `<uuid>.tmp` - identify by size and rename).
- **Poly Pizza** (CC0, no login): model page -> Download -> Download GLB; bundles (Ultimate Modular Men Pack, Ultimate RPG Items Bundle, Animated Animal Pack) have Download GLTF. If the menu does nothing, run JS on the model page: fetch `/m/<id>`, find `static.poly.pizza/<uuid>.glb`, fetch `<uuid>.glb.br` and save it through an `<a download>` blob.
- **Poly Haven:** `https://dl.polyhaven.org/file/ph-assets/HDRIs/exr/2k/<name>_2k.exr` (1k is enough). In repo hdr/: alley (braustuble_alley), garage (abandoned_garage), roof (homecoming_center_rooftop), goegap (desert). Use absolute symlinks for hdr.
- **Mixamo:** user logs in himself (never type his password); FBX Binary, Without Skin, 30 fps; whole packs when possible (Pro Sword and Shield 51, Scary Zombie 12, Lite Longbow 7, Acting Pack); bake once with bake.py.
Commit new assets to the matching repo folder and push (`git -c push.negotiate=true push`); keep the repo private.

## 3. Characters (v3 look, bt_style.py)
Cast entry keys: `skin shirt pants face acc[]` (old) + `outfit jacket jkind hair hairc shoes sole belt beltc tiec lapel pocket dressc brows cuffs hero`.
- **outfit:** `tee` | `jacket` (open jacket over the shirt, collar, zips, pockets, cuffs) | `suit` / `tux` (lapels, white shirt, tie `tiec`, pocket square, buttons) | `coat` (trench/long coat, flaps over the legs, belt) | `hoodie` (hood, pocket, strings) | `vest` (vest over long sleeves) | `police` (badge, pockets) | `dress` (flared skirt, `dressc`) | `chef`. Belt added automatically for tee/vest/police/jacket/suit.
- **hair:** `short spiky slick bob ponytail bun curly long buzz bald`, colour `hairc` (slick/bun are glossy). Front edge sits above the eyes; hats (fedora/cap/tophat) go on top of hair fine.
- **shoes** on by default (`shoes` colour, `sole`); `brows: angry|sad|up` only for faces without painted brows.
- All pieces have bevelled edges; clothes use fabric materials (cotton/denim/wool/knit/leather/silk sheen), bodies a soft toy-plastic clearcoat. Zombies (`grime:1`) keep the grime.
- Crowds (> 6 entries) are light: only hair + shoes; give a crowd member `"hero":true` in its cast to get the full outfit.
- **look:** per char `"look":"cam"` | `"<other char id>"` | `[x,y,z]` (+ `lookAmt` 0-1). Head yaw = Head bone rotation **Y** (Z only tilts); +Y turns the face to the character's left. Not applied to Mixamo-driven chars.
- **Rim light** (camera-relative, behind the first 1-3 chars) is automatic; `"rim":false` per shot or story to turn it off.

Recurring cast (copy into story.json `cast`):
```
"max":{"skin":"#e8b894","shirt":"#d8d2c4","pants":"#26324a","jacket":"#a8501c","outfit":"jacket","hair":"spiky","hairc":"#4a2a14","face":"Cheerful Grin","acc":["goggles"],"hero":true},
"lily":{"skin":"#f0c8a0","shirt":"#e0306a","pants":"#2a2a3a","outfit":"dress","dressc":"#3a6ad0","hair":"bob","hairc":"#c8842a","face":"Smiling Girl","acc":["bow"]},
"collins":{"skin":"#e0b090","shirt":"#d8d0c0","pants":"#3a3028","jacket":"#4a3a2a","outfit":"vest","hair":"short","hairc":"#9a9a96","face":"Know It All Grin"},
"mayor":{"skin":"#e8c0a0","shirt":"#e8e4dc","pants":"#1a1a20","jacket":"#2a2a34","outfit":"tux","hair":"short","hairc":"#c8c8c0","face":"Know It All Grin","acc":["tophat"]},
"don":{"skin":"#d8a880","shirt":"#e8e4dc","pants":"#18181c","jacket":"#24242c","outfit":"suit","tiec":"#7a0e12","hair":"slick","hairc":"#1a1612","face":"Serious Scar Face","acc":["fedora","ring"]},
"soldier":{"skin":"#c89070","shirt":"#2a2e34","pants":"#1e1e24","jacket":"#3a2e26","outfit":"coat","hair":"buzz","hairc":"#1a1410","face":"Sinister","acc":["shades","gun"]}
```
Black suits disappear at night: keep mob jackets charcoal (#24242c-#3a2e26), not pure black. Mob faces: Serious Scar Face, Sinister, Red Serious Scar Face, Evil Skeptic, Crimson Evil Eye. Acting faces: Hold It In, Laughing Fun Face, Not Again!, Smiling Girl, Joyous Surprise, Shocked, Absolutely Shocked, Classic Scared Noob, Happy Wink, Friendly Smile. Watcher = built-in `watcher` cast (hood + yellow eyes, no face).
Accessories: goggles headphones cap keffiyeh helmet beard sword shield phone hood bow tophat apron eyeglow torn fedora shades tie ring gun (gun tip -> fx muzzle).
Poses: idle walk run zwalk zstand zstand2 point cheer scared sing dance freeze sad laugh talk lookaround cower holdbreath shrug zlaugh aim shoot stand knock hatoff clean (breathing on all). Baked Mixamo (bk/): laughing talking terrified looking_around pointing happy_idle cheer zombie_* sword_and_shield_* arrow.
Rig facts: ~5.1 units tall, front = -Y (rz 0 faces a camera at -Y; rz 180 shows the back); character facing camera rz = atan of camera direction. Two characters talking: rz +-40 (three-quarter) plus `look` at each other, not +-90.

## 4. Sets
`"set"` per story or shot: `hollowmere` (default street) | `office` | `bar` | `warehouse`; `"set":null` = HDRI world + ground plane (desert, roof, forest stories).
- **Hollowmere (v3):** Main Street along +Y, road x -7..7, sidewalks to x 10.5, facades at |x| 10.5. Collins General Store x +10.5 y -2..14, cross street y 44-58 (traffic lights at (-8,42.5) and (8,59.5)), Old Garage left y 58-80, clock tower y 150. New detail: neon blade signs (LUCKY'S, BAR, HOTEL, PAWN, JAZZ, CLUB 7, DINER, POOL), fire escapes on 3+ floor brick buildings, sagging cables + string bulbs (y -12 and 76), posters (WANTED, MISSING, VOTE MAYOR GRAVES, NO TALKING AFTER 9...), trash bags + crates, newspaper boxes, phone booth (-9.4,36), parking meters at the curb (x +-7.6), planters, A-frame signs, manholes, cracks, window blinds, AC units, 28 lamps (LAMP_E 1400 at night). Parked cars at (-5.2,-40),(5.2,-20),(-5.2,24),(5.2,32),(-5.2,80),(5.2,96),(-5.2,120): keep cameras 2+ units away. Never put cameras at |x| > 9 (inside facades = beige frames) or inside trees (green frames).
- **office** (the Don's office): room x -16..16, y -26..16, h 15. Desk at y 8 (Don behind it at y 10.6, rz 0), leather chair, bookshelves on the back wall, "THE FAMILY" portrait, banker lamp, whisky, rug, moonlit window with blinds on the left wall (striped light), door + globe on the right. Visitors stand near the origin facing the desk (rz 180) or three-quarter.
- **bar** (Lucky's): counter y 9.5 (bartender at y 12.6), stools y 6.2, back bar with lit bottles and pink LUCKY'S neon, pool table with hanging lamp at (-9,-8), red booths with candles on the right (x 11-15), jukebox left.
- **warehouse** (DOCK 7): x -22..22, y -30..24, h 22. Interrogation chair at (0,4) under the main hanging lamp, crate stacks, barrels, roller door with DOCK 7 sign at the back.
Interior cameras: stay inside (|x| < 14, y > -24, z < 13), lens 22-28, `dist` 1.0 with explicit p0/p1. Rebuild sets after editing the builders: `python3 -I bt_city.py`, `python3 -I bt_rooms.py [office bar warehouse]`, then commit the .blend files (not *.blend1, not __pycache__).

## 5. Camera (every shot moves)
- Every shot travels 4-6 units (p0 -> p1) or orbits 30+ degrees; handheld drift automatic (`cam.hand`).
- 4-6 signature moves per episode: **sky drop** (p0 [0,-60,70] -> street level near the hero; at the start and each new location), **car follow** (car prop `{"type":"car","lights":true,"x":-3,"y":-80,"rz":180,"to":[-3,-14],"toDur":3}` drives in and stops (rz 180 = driving up the street, +Y; rz 0 = coming toward the camera); camera from p0 [-3,-90,3] lands with it), **crane down** (roof height z 14-18 -> eye level), **fly-through** down the street, **orbit reveal** (90-180 degrees around two characters). Long moves get 2.5-4 s.
- Default framing MEDIUM-WIDE (lens 24-28, distance 14-20) with buildings, signs and lamps visible; close-ups only for reactions (max ~25%) and they still push/orbit. Face close-up: orbit r 10-10.5, h 4.0, look z 3.9. Two-shot orbit r 15-16. High/top cams z 10-14 (higher shows only fog). Ring crowd + hero: camera above (h 16-20).
- `dist` multiplies the camera distance from the look point (WIDE 1.8 default pushes cameras back - into cars/buildings); use `dist` 1.0 with explicit positions in tight places.
- POV shots: camera z ~4.4, lens 24, slight shake. Low heroic camera for Max (z 1-2, lens 24-28), high camera for crowds.

## 6. Look, light, grade
- Story `look`: `mafia` (night set + warm noir grade: default for mafia episodes) | `horror` | `night` | `day` | `sunset`. Grades (bt_post GRADE) all include bloom glow except day; horror/night gamma ~1.02-1.03.
- **Brightness rule (user: too dark):** faces and the street always readable. `dark` fx for 1-2 short beats only. Night lamps 1400, camera fill spot (narrow cone, no ground blob), rim light on the group. If chk.jpg shows several mostly-black tiles, brighten and re-post.
- Signature in every episode: Rule Board + bell sting in the first 3 s (same angle), the Watcher hidden once, freeze-frame callout at the twist (`freeze` {t,dur,label,cx,cy,r}), low heroic camera for Max, loop ending on the opening frame, DOF f/5.6 in sets (`cam.fstop`).
- FX: `sparks` `impact` (glass:true) `muzzle` {times} `flash` `lightsout` {t,dur} `lightson` `flicker` {t0,t1} `dark` `dust`:true; shot `slow` = slow-mo; `shake` [t].
- Music: `music` horror|beat|epic|musicbox|none, `musicChanges` [{shot, music}] incl. `"file:music/cartoon_chase_trap.mp3"` / `neon_heist_groove.mp3`. SFX names: groan boom whoosh steps thud clang scratch rumble wind sparks pop heartbeat riser bell laugh zlaugh buzz powerdown phonedie sob hum + real files in sfx/ (gunshot gunshot2 machinegun glass engine).

## 7. Story: Rule Town format
- Town Hollowmere; hero Max (goggles, rust jacket, spiky hair), Lily (best friend, bow, blue dress), Mr. Collins (shopkeeper, vest, knows too much), the Mayor (top hat, never explains, name on posters: Mayor Graves), the Don + soldiers (mafia arc), **the Watcher** (hooded, yellow eyes).
- Every episode = one numbered rule: "RULE #07: Never answer the door twice." Number in title, badge and Rule Board prop (`{"type":"rule_board","text":"LINE1|LINE2","num":"RULE #07"}`).
- Structure (~1:45-2:15, 40-55 lines, one line per shot, 2-9 words, cut every 1.5-2.5 s): cold open on the most shocking frame + "3 HOURS EARLIER" -> hook rule (shocking line, never a whisper) -> Rule Board -> 2-3 examples -> problem -> escalation (at least one interior scene) -> twist that reads without sound -> message -> clue about who writes the rules -> "Comment the next rule. Best one becomes Rule #NN" -> loop to the opening frame.
- Western names only; all-ages (no gore). Hunt the Watcher: exactly one background shot (`"watcher":[x,y,rz]`), never pointed at. Episode 10 reveals who writes the rules; keep the clue log below.
- Numbering: always the lowest unused number, never skip. Viewer rules: use the top suggestion the user brings back and credit "Rule by @name" on the board if he gives a name.
- Looks per rule: mafia = `mafia`, horror rules = `horror`, funny = `day`, emotional = `sunset`.
- USED: #01 Never Laugh After Dark (clue: board said "Rule #01... approved"). #02 The Lights Listen (clue: the lamp outside the Mayor's house didn't answer). #03 Zombies Hate Music remake (twist: zombies cry at Grandpa's song, one is his brother; clue: board signed "M."). #04 Never Open The Envelope (mafia; numbered #04 by mistake, leave it). #05 Never Answer The Door Twice (mafia; Max + Lily hidden in Lucky's, fake-Lily voice at the door, twist: the Mayor knocks with the Family; clue: board stamped "APPROVED - M.G."). **NEXT = #06** (the old "your shadow leaves at 6 pm" idea or a viewer rule).

## 8. Pipeline
1. Write `<slug>.json` (schema below). Pick sets per beat (street + at least one interior for mafia stories).
2. Script -> ask user -> ElevenLabs once (voice VALF `unWb9iRIK7Xxf4A5Hfis` for Max stories, Atlas `3YzGaTGef0x5PLEK9yGq` for epic; model eleven_v4; lines separated by blank lines) -> el.mp3 in the work folder.
3. `python3 $BT_ASSETS/code/bt_post.py <json> --split el.mp3` -> audio/sNN.wav + durs.json.
4. `python3 -I $BT_ASSETS/code/bt_render.py <json> --still` -> stills/sheet.jpg. Read it; fix framing, overlaps, hidden faces before any full render.
5. **Render on Kaggle GPU (default, all from the phone; details in kaggle/README.md).**
   - Make `jobs/<slug>/`: the story json, durs.json, audio/ and `job.json` `{"slug":..,"story":"<slug>.json","mode":"stills","size":"1080x1920"}`. If the 4K pack is missing repo folders, add `"extra":["rigs","faces","sets","bk","sfx","music","hdr"]`.
   - Add `RENDER`, and `STATUS` containing `queued <UTC yyyy-mm-dd HH:MM>`. Commit, then `git -c push.negotiate=true push`.
   - Action kaggle-render uploads the job as dataset `<user>/town-job` and starts kernel `<user>/town-render` on T4 x2.
   - kaggle-collect runs every 2 h. It publishes the result as a pre-release `render-<slug>-MMDD-HHMM` (stills: sheet.jpg + stills/; final: `<slug>.mp4` + chk.jpg; always status.json + log.txt), sets STATUS to done/failed, and starts the next waiting job.
   - Watch with curl on `https://api.github.com/repos/horizon-academy-pk/town-assets/`: `actions/runs?per_page=5`, `contents/jobs/<slug>/STATUS`, `releases?per_page=5`.
   - To collect right away: `POST actions/workflows/kaggle-collect.yml/dispatches` with `{"ref":"main"}`.
   - Download an asset: `curl -L -H 'Accept: application/octet-stream' <asset url> -o f`.
   - Order: GPU stills first (minutes), fix them, then `"mode":"final"` with a new RENDER commit and STATUS queued again. To test a few shots, add `"shots":"3,7"`.
   - Don't hold the turn for hours. Tell the user it is rendering, and use send_later to come back.
   - Only if Kaggle is down: render on the workspace CPU with bt_watch.py (450x800 EEVEE, old way).
6. Check the result: chk.jpg, volumedetect, near-black or too-bright frames. Kaggle does not keep frames, so a fix means a `shots` test, then the final again.
7. Send with everything from the delivery rule.
Speed: workspace CPU (EEVEE, 450x800) ~7 frames/min, fallback only. Kaggle T4 x2 (Cycles, 1080x1920): write the measured s/frame here after the first run (status.json has s_per_frame). Budget: ~30 GPU h/week and 12 h per session, so keep a 2-min video (24 fps = 2,880 frames) under ~4 h: gpuSamples 64-96 with adaptive sampling + OptiX denoise, few volume boxes. Anim crowds max 8. Final post outputs 30 fps 1080x1920.

## 9. story.json schema
```
{ "title":"Never Answer The Door Twice","slug":"rule05","fps":24,"size":[450,800],"samples":3,"gpuSamples":96,"capStyle":"clean",
  "look":"mafia","set":"hollowmere","music":"horror","musicChanges":[{"shot":30,"music":"file:music/neon_heist_groove.mp3"}],
  "capY":1300,"tempo":1.06,"pad":0.4,"rim":true,"dust":false,
  "cast":{ "max":{...see section 3...}, "don":{...} },
  "shots":[ {
     "line":"In Hollowmere, you never answer the door twice.","hot":["never","twice"],"pad":0.4,"dur":null,
     "set":"office","look":null,"fog":null,"maxLamps":6,"slow":1.0,"rim":true,
     "cam":{"p0":[6,-12,5.5],"p1":[4,-9,5],"l0":[0,7,4],"l1":[0,7,4],"lens":24,"dist":1.0,"fstop":5.6,"orbit":null,"r":10,"h":4,"hand":0.05,"shake":[1.2]},
     "chars":[{"id":"don","cast":"don","x":0,"y":10.6,"rz":0,"pose":"stand","look":"max","face":"Sinister","faceAt":[[1.2,"Evil Skeptic"]],"talk":true,"mouth":["Serious Scar Face","Sinister"]},
              {"id":"max","cast":"max","x":-1.5,"y":2,"rz":160,"pose":"idle","look":"don","to":[-1.5,4],"toDur":1.5,"anim":null,"animStart":0,"loop":true}],
     "crowd":{"cast":"soldier","n":6,"mode":"ring|grid|line","r":4.2,"cols":3,"x0":-6,"x1":6,"y0":6,"y1":12,"pose":"stand","to_dy":-3},
     "props":[{"type":"rule_board","text":"NEVER ANSWER|THE DOOR TWICE","num":"RULE #05","x":3,"y":3,"rz":-15},{"type":"car","x":-3,"y":-30,"rz":0,"lights":true},
              {"type":"envelope","x":1,"y":-2},{"type":"box","sx":2,"sy":2,"sz":2,"x":5,"y":4},{"type":"redlight","x":-4,"y":3},{"glb":"palm.glb","x":5,"y":10}],
     "watcher":[-6,14,0],
     "fx":[{"type":"muzzle","times":[0.8,1.1]},{"type":"impact","times":[0.85],"pos":[0,6,3],"glass":true},{"type":"flash","t":0.5}],
     "freeze":{"t":1.2,"dur":0.6,"label":"THE RING?!","cx":540,"cy":900,"r":160},
     "text":"RULE #05","badge":"KNOCK 2","sfx":["bell@0","gunshot@0.8","steps"],"silence":false,"caption":true } ] }
```
Durations come from durs.json (clip + pad; last shot +0.8).

## 10. Lessons (keep adding, newest last)
- Horror recipe (Zombies Hate Music): zombie skin #9aa88a/#8a9a78 with grime, dark torn clothes, cold rim + red accent light, wet asphalt, film grain. A projected-HDRI floor makes characters float: always a real ground plane. Base rig hidden at z -500.
- Bone-parented pieces: view_layer.update() before copying matrix_world; glTF objects need rotation_mode 'XYZ'. NLA in Blender 5: `strip.action_slot = action.slots[0]`. A world volume blacks out the sun in Blender 5: fog is a volume box.
- Captions ~190 px for single words. Mixamo retarget: damped-track empties 1000 units along each limb; mixamo Left = rig ".R"; ground feet by the lowest foot each frame.
- Rule #01: close-ups at dist 1.15 cut heads (use 1.45-1.7), board 2.0, a small prop (cap) ~1.3; the 'roof' HDRI looks like day: force ground concrete + horror look. A long render can die: check pgrep, resume with --shots.
- Rule #04 (mafia, 1:45): ~1:50 long versions with 40-50 lines work; cameras inside parked cars/trees come out black/green.
- Rule #02 (1:47): hook must be the shocking line, not a whisper. Character facing camera: rz = atan of camera direction.
- Rule #03 (1:47): orbits away from |x| > 9; two-shot orbit r 15-16; two characters facing each other rz +-40; crane starting inside a ring must start above z 7.
- Rule #05 (1:35, 44 lines, 1,457 credits): `export BT_ASSETS` in EVERY bash call (env doesn't persist; without it stills silently fail and old stills fool you). Lens 24 on this rig is tight: medium-wide needs 13-18 units distance (8-10 = chest-up). Orbit = `orbit:[a0,a1]` degrees around l0, `h` is ADDED to the look z (use h 0.6-1.2 for eye level) and orbit shots still need p0/p1 (set = l0). a=180 puts the camera at +Y of the target. `shake` lives inside `cam`. Camera looking -Y: screen-right = -X. Lucky's door scene: door box on the front wall (0,-25.7), chars at y -21..-23, cams at y -8..-14 (bar's left/back corners too cramped). Sidewalk props need z 0.45. `freeze` cx/cy/r are in RAW frame pixels (450x800), not 1080x1920; label lands at cy+r+50. `sunset` look in interiors/streets came out heavy magenta: use `day` for morning beats. Old Garage area (y 58-80) and the phone booth (-9.4,36) render black/close: point 'empty shop' shots at the left facades around y -30..-15. Render speed: ~7 frames/min on 2 cores (951 frames = 2h10).
- v3 upgrade (Nov 2026, top-creator research): outfits/hair/shoes/bevels/fabric + plastic materials (bt_style), look-at heads, camera-relative rim light, narrow fill spot (the old area fill and rim lit white blobs into the wet puddles), neon/fire escapes/cables/clutter/posters in Hollowmere, office/bar/warehouse interiors, `mafia` grade + bloom. Found and fixed: the old `lookaround` pose only tilted the head (yaw is bone Y). Material caches must be revalidated per shot (setup() opens a new .blend each shot).
- GPU/Kaggle setup (Dec 2026):
  - Kaggle's Python is older than bpy 5.3's (3.13), so the kernel builds a uv venv.
  - GPU switches: Cycles via env BT_GPU=1 (bt_lib.cycles_gpu: OptiX > CUDA, one process per GPU via BT_GPU_ID + `--part k/n`), BT_SIZE=1080x1920, BT_EXT=jpg.
  - `size` stays the 450x800 authoring/preview size: freeze cx/cy/r are written in it, and post scales them.
  - Hollowmere was lit for EEVEE, so in Cycles it renders darker with dim faces. Raise the fill/rim and check the first GPU stills.
  - P100 retired on Kaggle (Sep 2026).
  - The repo was renamed horizon-academy-pk/Town-assets; the old URL redirects.