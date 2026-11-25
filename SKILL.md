---
name: blender-town-stories
description: Make "In This Town" blocky story Shorts in real 3D with Blender: Roblox-style starter rigs, HD faces, downloaded HDRIs and Poly Pizza models, Mixamo animations, ElevenLabs narration, captions and sound, rendered on CPU. Use for any In This Town / horror / zombie / blocky 3D Short.
---

# Blender Town Stories (next-level In This Town Shorts)

Real 3D version of the In This Town format: blocky Roblox-style characters (Roblox Starter Rigs + Roblox HD Faces) on real photographic or downloaded 3D sets, lit and graded like a film, with Mixamo motion for action. Replaces the three.js look of blocky-story-short when the user wants "high quality / Blender / cinematic". Story rules, title bank and channel identity still come from blocky-story-short (read its "In This Town" sections first and follow them).

The user talks Roman Urdu + English, wants finished videos, not questions. If he only says "zombie wali bana do / in this town bana do", pick the story yourself.

## 0. Hard rules (user's standing requirements)
- **ElevenLabs:** ONE generation only (generations_count 1), and only after the user okays the spend. Never retry by generating again. Show the script first only if he asked to see it; otherwise ask "voice bana dun?" in one line together with the script.
- **Characters and sets come from outside sources** (downloads), not hand-built meshes: Roblox Starter Rigs, Roblox HD Faces, Poly Haven HDRIs/textures, Poly Pizza / Quaternius GLBs, Mixamo FBX. Small accessories (goggles, headphones, keffiyeh, helmet, speakers) may be built in code.
- **Look:** for horror/zombie use the horror look (no kid colours): desaturated cold grade, rotten grey-green zombie skin with grime, torn dark clothes, wet asphalt, rim light + red accent light, film grain. Funny/kid stories use the day look.
- **Check the whole video before sending** (contact sheet at 1-2 fps + volumedetect). Look for floating heads, faces not visible, characters overlapping, empty frames, captions over faces, hits that miss.
- Always send with: title + emojis, hashtags, a thumbnail prompt (code block), a short honest list of weak spots, and "audio not listened to".
- Keep this skill improving: after every video add a "Lessons" line and propose the update.
- Files > 400 MB cannot be sent: final encode must use crf 21-24 (grain makes files huge).

## 0b. Backgrounds: real first (user's rule)
1. **Best: real downloaded backgrounds.** A Poly Haven HDRI (real photographic street, garage, roof, forest, desert, night city) as the world + a matching real ground plane (asphalt/sand/grass/concrete) under the characters. Pick the HDRI by the story's place, rotate it (`hdrRot`) so the interesting part is behind the action, and keep one HDRI family per town for continuity.
2. **Second: downloaded 3D sets** (Poly Pizza / Quaternius / Sketchfab GLB: houses, fortress, garage, palms, cars) placed around the characters when the camera needs to move through a place or look down from above (HDRIs can't be flown through).
3. **Only if nothing fits:** build the environment in code (boxes, procedural materials) — the last resort.
Characters are always our 3D blocky rigs rendered in Blender on top of these backgrounds, with real shadows on the ground plane.

## 0c. Standout signature (what makes this channel look different from every other blocky channel)
Use ALL of these in every episode so a viewer recognises the channel in one frame:
1. **Toys in the real world:** blocky 3D characters on REAL photo backgrounds (HDRI) with real shadows. Nobody else in the niche does this; it is the core look. Shallow depth of field (f/2.8, focus on the hero) so the background melts like a movie.
2. **One cinematic grade per look** (horror cold teal + grain, sunset amber, day clean). Never flat default colours.
3. **Light like a film:** a rim light behind every character (separates them from the photo background) and one coloured accent light (red for danger, gold for hope).
4. **The Rule Board + bell sting** in the first 3 s of every episode, same angle every time = series identity.
5. **The Watcher** hidden once per episode = the comment magnet.
6. **Freeze-frame callouts:** at the twist, freeze 0.6 s, slight zoom, a red circle/arrow and a 2-word label ("HEADPHONES?!"), then unfreeze. (Make it with post: repeat the frame and draw the label in the ASS file.)
7. **Low, heroic camera** (camera z 1-2, lens 24-28 looking up at the 5-unit rig) for Max; high camera for the crowd = scale and drama.
8. **Loop ending** on the opening frame.
If a frame could belong to any other blocky channel, change it until it couldn't.

## 1. Assets (every new session)
Workspace has no internet for these sites. Get files one of three ways:
1. User uploads them in chat (zip is fine).
2. Device bridge: if the Claude desktop app is linked, ask folder access to ~/Downloads (device_request_folder_access) and stage files (device_stage_files). Downloads made by the built-in browser may land as `<uuid>.tmp` — identify by size and rename.
3. Browser (Claude in Chrome or the desktop app's built-in browser) to download, then pick up via the bridge:
   - **Poly Pizza** (CC0, no login): model page → "Download" → "Download GLB". Bundles ("Ultimate Modular Men Pack", "Ultimate RPG Items Bundle", "Animated Animal Pack", "Castle Fortress", "Palm Trees") have "Download GLTF" buttons. If the menu download does nothing, run JS on the model page: fetch `/m/<id>`, find `static.poly.pizza/<uuid>.glb`, fetch `<uuid>.glb.br` and save it through an `<a download>` blob.
   - **Poly Haven** (no login): direct `https://dl.polyhaven.org/file/ph-assets/HDRIs/exr/2k/<name>_2k.exr` (1k is enough for backgrounds).
   - **Mixamo** (user must be logged in to Adobe himself; never type his password): search, select, Download → FBX Binary, Skin "Without Skin", 30 fps. Download whole packs when possible (Pro Sword and Shield Pack 51 anims, Scary Zombie Pack 12, Lite Longbow Pack 7). Bake each FBX once with bake.py.
Put them under `$BT_ASSETS` (default /home/claude/assets): `rigs/`, `faces/`, `hdr/`, `glb/`, `mixamo/`, `bk/`.
Asset facts: Starter Blocky Rig is ~5.1 units tall, faces -Y; Roblox HD Faces are PNGs named like "Angry Zombie", "Green Drool Angry Zombie", "Sad Zombie", "Monster Smile", "Cheerful Grin", "Crazy Happy", "Shocked", "Absolutely Shocked", "Classic Scared Noob", "Singing", "Happy Wink", "Know It All Grin", "Friendly Smile". HDRIs that worked: braustuble_alley (street), abandoned_garage (interior), homecoming_center_rooftop (roof), goegap (desert).

## 2. Story (In This Town format)
Follow blocky-story-short's DEFAULT MODE: hook rule in the first 2 s (narration + on-screen text), setup 2-3 examples, problem, twist that reads without sound, end question for comments. Western names, hero Max (goggles, orange/rust jacket). 18-24 lines, 40-55 s. One line per shot, 2-9 words. Energetic narration (no slow tags). Horror stays all-ages: no gore, no blood pools.
Shot grammar that worked in Blender:
- Opener: low camera on the hero, the strange rule happening behind him (zombies fleeing, lights dying).
- Show the rule with 2 quick cuts, then the problem shot with a close-up face change (`faceAt`).
- "Everywhere" beats: ring or grid crowd of 10-14 characters, top-down or high camera.
- Twist: change music (musicChanges), change faces of the crowd (e.g. Angry Zombie → Monster Smile), a prop that explains it (speakers, sign), confetti-free.
- End: hero close-up, slow push, text question.

## 2b. NEW FORMAT: "Rule Town" (the channel's own twist on In This Town, Nov 2026)
Not one-off videos: one persistent town with its own rules, characters and a slow mystery, so viewers binge and comment.
- **The town:** Hollowmere. Same hero Max (goggles, rust jacket), recurring side cast: Lily (best friend, bow), Mr. Collins (shopkeeper, knows too much), the Mayor (top hat, never explains), and **the Watcher** (a hooded figure with two yellow eyes, no face).
- **Rule number brand:** every episode is a numbered rule. "RULE #07: Never answer the door twice." The number goes in the title, the on-screen badge, and on the **Rule Board** (3D notice board prop with the rule nailed on, `{"type":"rule_board","text":"LINE1|LINE2","num":"RULE #07"}`). First shot or second shot always shows the board with a slow push and a bell sting.
- **Cold open (0-1.5 s):** start on the most shocking frame of the episode (the twist aftermath), freeze, text "3 HOURS EARLIER", then the hook line. Loop-friendly: the last shot ends on the same board/angle as the first so Shorts replays feel seamless.
- **POV shots:** 1-2 shots per episode from Max's eyes (camera at head height z≈4.4, lens 24, slight handheld shake) — viewers feel inside the town.
- **Hunt the Watcher:** the Watcher stands somewhere in the background of exactly ONE shot (`"watcher":[x,y,rz]`, far away, half hidden). Pinned comment: "Did you spot the Watcher? Which second?" — drives rewatches and comments. Never point at it.
- **Running mystery:** each episode ends with one small clue about who writes the rules (a torn page, the Mayor's seal, the Watcher's lantern). Episode 10 reveals it. Keep a clue log in this skill's Lessons.
- **Viewer rules:** end question asks for the next rule: "Comment the next rule. Best one becomes Rule #08." Then actually use the top suggestion the user brings back (credit "Rule by @name" on the board if he gives a name).
- **Look:** horror rules use the horror look; funny rules use day; emotional rules use sunset. Same town HDRI family for continuity (alley = Main Street, garage = the Old Garage, roof = the Clock Roof).
- Length 40-55 s, 18-24 shots, cut every 1.5-2.5 s.
Episode plan (first 5): #01 Never laugh after dark · #02 The lights listen (if you lie, your bulb dies) · #03 Zombies run from music (already made — re-cut as #03) · #04 Your shadow leaves at 6 pm · #05 Never answer the door twice. Mark used ones here.

## 3. Pipeline
Work folder `/home/claude/bt/<slug>/`. Files of this skill: `bt_lib.py`, `bt_render.py`, `bt_post.py`, `bake.py` (extract to /home/claude/bt/ with the snippet in "Install").
1. Write `<slug>.json` (schema below). Pick HDRIs per location; zombies via cast with `grime:1`.
2. Script → ask user → ElevenLabs once (voice VALF `unWb9iRIK7Xxf4A5Hfis` for Max stories, Atlas `3YzGaTGef0x5PLEK9yGq` for epic/war narration; model eleven_v4; lines separated by blank lines). Download the mp3 to the work folder as el.mp3.
3. `python3 bt_post.py <json> --split el.mp3` → audio/sNN.wav + durs.json.
4. `python3 -I bt_render.py <json> --still` → stills/sheet.jpg. Read it. Fix framing before any full render.
5. Full render in the background with nohup + setsid (a plain background job dies when the shell ends): `setsid nohup python3 -I bt_render.py <json> > render.log 2>&1 < /dev/null &`. Poll with `ls fr | wc -l` in ≤10 min sleeps. Frames resume if restarted.
6. `python3 bt_post.py <json> --final` → `<slug>.mp4` + chk.jpg. Read chk.jpg, run volumedetect, fix and re-run only what's needed (`--shots`).
7. Send with title, hashtags, thumbnail prompt, weak spots.

## 4. Speed (CPU, no GPU, software GL)
~5-8 s per frame at 504x896, 4 samples, 1-5 characters; 12-18 s with 15-30 characters. 45 s at 12 fps ≈ 545 frames ≈ 60-75 min. Two parallel processes only if RAM allows (7 GB box: ok with small casts, OOM with big crowds). Render at 12 fps, post upsamples to 30 fps and 1080x1920. On the user's own i7 8th-gen + Intel graphics EEVEE runs ~3-6x faster; Google AI Pro includes Colab GPU units for heavy jobs.

## 5. Lessons (keep adding)
- Zombie video "Zombies Hate Music" (Nov 2026): first cut used kid colours; user wanted horror. Horror recipe: zombie skin #9aa88a/#8a9a78, dark torn shirts with noise grime (scale 3.5, ramp 0.58-0.7, crust #170504), world 0.4-0.85, sun 1.6 cold blue, rim area light behind (1800 W, cyan), red point light, wet asphalt ground (roughness 0.3-0.6), ffmpeg grade `eq=saturation=0.72:contrast=1.18:gamma=0.93,colorbalance=bs=0.09:gs=0.03:rs=-0.06,vignette,noise=alls=7`.
- A projected-HDRI fake floor makes characters float; a real ground plane (asphalt/sand) is better even with a visible horizon.
- The base rig's head rendered as a floating grey head → move the base rig to z=-500.
- Accessories bone-parented must call view_layer.update() before copying matrix_world, else scale/position is lost. glTF objects use quaternion rotation: set rotation_mode='XYZ' before rotating.
- Captions at font 118 were too small on phones: use ~190 for single words.
- Close-ups: camera distance ×1.15; wide/medium ×1.8 (rig is 5 units tall). Zombies facing the hero: rz is around Z with front = -Y (rz 180 faces +Y).
- Mixamo on the blocky rig: bake joint positions per frame, drive DAMPED_TRACK empties placed at 1000 units along each limb direction; mixamo Left = rig ".R" side (+X). Ground the feet by computing the lowest foot each frame.
- Rule Board prop renders well (spot light + paper texture via PIL, Poppins Bold). Watcher = dark rig + hood + glowing eyes, face decal hidden.
- Low-poly variant (Quaternius King + Poly Pizza fortress/palms, sky texture, NLA strips) worked for "The Last Guard"; Blender 5 NLA strips need `strip.action_slot = action.slots[0]`.

## Install (every new session)
```
mkdir -p /home/claude/bt && cd /home/claude/bt
python3 - "$SKILL_DIR/SKILL.md" <<'PY'
import sys,re
s=open(sys.argv[1]).read()
for n,body in re.findall(r'<!-- FILE: (\S+) -->\n````[a-z]*\n(.*?)\n````',s,re.S):
    open('/home/claude/bt/'+n,'w').write(body+'\n');print('wrote',n)
PY
pip install -q --break-system-packages bpy soundfile scipy
```
`$SKILL_DIR` = this skill's base directory. Needs ffmpeg and the Poppins font. Blender is the `bpy` pip package (Blender 5.x): run scripts with `python3 -I`.

## story.json example (6-shot zombie test that renders correctly)
````json
{"title":"Zombie test","slug":"zombie_test","fps":12,"size":[540,960],"samples":4,"look":"horror",
 "cast":{"max":{"skin":"#e8b894","shirt":"#b8561a","pants":"#26324a","face":"Cheerful Grin","acc":["goggles","headphones"]},
         "z":{"skin":"#9aa88a","shirt":"#5a5048","pants":"#2a2a30","face":"Angry Zombie","grime":1,"variants":true,"faces":["Angry Zombie","Green Drool Angry Zombie"]}},
 "shots":[
  {"line":"In this town, zombies run away from music.","hdr":"alley","hdrRot":0,
   "cam":{"p0":[1.5,-9,2.2],"p1":[0.6,-6.5,3.4],"l0":[0,4,3.2],"l1":[0,4,3.4],"lens":30},
   "chars":[{"id":"max","cast":"max","x":0,"y":0,"pose":"idle"}],
   "crowd":{"cast":"z","n":3,"mode":"line","x0":-3,"x1":3,"y0":8,"rz":180,"pose":"run","to_dy":9}},
  {"line":"Every night, they crawl out of the old garage.","hdr":"garage",
   "cam":{"p0":[1,-6,1.0],"p1":[0.6,-5,1.2],"l0":[0,10,3],"l1":[0,10,3.3],"lens":24},
   "crowd":{"cast":"z","n":4,"mode":"grid","cols":2,"x0":-2,"x1":2,"y0":10,"y1":15,"anim":"zombie_walk","to_dy":-4}},
  {"line":"Twenty zombies. One me.","hdr":"garage","hdrRot":40,
   "cam":{"p0":[0,-3,17],"p1":[0,-6,13],"l0":[0,0,0],"l1":[0,0,0],"lens":30,"dist":1.6},
   "chars":[{"id":"max","cast":"max","x":0,"y":0,"pose":"scared","face":"Absolutely Shocked"}],
   "crowd":{"cast":"z","n":12,"mode":"ring","r":4.2,"pose":"zstand"}},
  {"line":"I sang. Really badly.","hdr":"roof",
   "cam":{"p0":[3,-8,3],"p1":[2.2,-7,3.2],"l0":[0,2,3],"l1":[0,2,3],"lens":28},
   "chars":[{"id":"max","cast":"max","x":0,"y":0,"pose":"sing","face":"Happy D Face"}],
   "crowd":{"cast":"z","n":3,"mode":"line","x0":-3,"x1":3,"y0":5,"rz":0,"pose":"zstand"}},
  {"line":"Then they started dancing?!","hdr":"roof","hdrRot":30,
   "cam":{"p0":[-3,-10,2],"p1":[2,-9,2.6],"l0":[0,3,3],"l1":[0,3,3],"lens":28},
   "props":[{"type":"speakers"}],
   "chars":[{"id":"max","cast":"max","x":0,"y":0,"pose":"cheer","face":"Crazy Happy"}],
   "crowd":{"cast":"z","n":5,"mode":"grid","cols":5,"x0":-5,"x1":5,"y0":4,"y1":4,"pose":"dance","face":"Monster Smile"}},
  {"line":"One zombie screamed.","hdr":"alley","hdrRot":300,
   "cam":{"p0":[0.6,-6,3.4],"p1":[0.3,-5,3.6],"l0":[0,0,3.4],"l1":[0,0,3.4],"lens":32},
   "chars":[{"id":"z1","cast":"z","x":0,"y":0,"anim":"zombie_scream","loop":false,"faceAt":[[0.8,"Green Drool Angry Zombie"]]}],
   "fx":[{"type":"sparks","t":1.0,"pos":[0,-1,3.5]}]}
 ]}
````
Fields: see SCHEMA below. Cameras are hand-set per shot: p0→p1 position, l0→l1 look target, lens, `dist` multiplier.

## SCHEMA
```
# story.json schema (shared contract for bt_render.py and bt_post.py)
Work folder: /home/claude/bt/<slug>/ containing <slug>.json, audio/ (sNN.wav per shot, from el_split), fr/ (frames), out mp4.
Assets root (env BT_ASSETS, default /home/claude/assets):
  rigs/Roblox Starter Rigs/Rigs/Starter_Blocky_Rig.blend, faces/Roblox HD Faces/<Name>.png, hdr/<name>.exr, glb/*.glb, mixamo/*.fbx, bk/*.json (baked mixamo)
Top level:
{ "title":"Zombies Hate Music", "slug":"zombie_music", "fps":12, "size":[540,960], "samples":4,
  "look":"horror|day|sunset|night",          # post grade + default lighting
  "music":"horror|beat|epic|musicbox|none",   # synth bed; "musicFile":"music.mp3" overrides
  "musicChanges":[{"shot":14,"music":"beat"}],
  "captions":"word", "header": null,
  "cast":{ "max":{"skin":"#e8b894","shirt":"#b8561a","pants":"#26324a","face":"Cheerful Grin","acc":["goggles","headphones"],"grime":0},
           "z":{"skin":"#9aa88a","shirt":"#5a5048","pants":"#2a2a30","face":"Angry Zombie","grime":1,"variants":true} },
  "shots":[ {
     "line":"In this town, zombies run away from music.",  # narration (one ElevenLabs take split per line)
     "hot":["zombies","music"], "pad":0.4, "dur":null,       # dur overrides clip+pad
     "hdr":"alley", "hdrRot":0, "hdrStrength":0.65, "ground":"asphalt|sand|grass|none",
     "cam":{"p0":[1.5,-9,2.2],"p1":[0.6,-6.5,3.4],"l0":[0,4,3.2],"l1":[0,4,3.4],"lens":30,"dist":1.8,"shake":[1.2]},
     "chars":[{"id":"max","cast":"max","x":0,"y":0,"rz":0,"pose":"idle","face":"Shocked","to":[0,-4],"turn":false,
               "anim":null,"animStart":0,"faceAt":[[1.0,"Shocked"]]}],
     "crowd":{"cast":"z","n":12,"mode":"ring|grid|line","r":4.2,"x0":-4,"x1":4,"y0":6,"y1":12,"pose":"zwalk","to_dy":-4,"rz":0},
     "props":[{"glb":"palm.glb","x":5,"y":10,"z":0,"s":1,"rz":0},{"type":"speakers"},{"type":"rule_board","text":"NEVER ANSWER|THE DOOR|TWICE","num":"RULE #07","x":3,"y":3,"rz":-15}],
     "watcher":[-6,14,0],                                 # hooded Watcher far in the background (one shot per episode)
     "fx":[{"type":"sparks","t":1.2,"pos":[0,0,3]},{"type":"flash","t":0.5}],
     "text":"ZOMBIES HATE MUSIC", "badge":"BATTERY 1%",
     "sfx":["groan@0.3","boom@0","steps"], "silence":false } ] }
Rig facts: Roblox starter rig is ~5.1 units tall, faces -Y, head centre z≈4.43, face decal plane at y=-0.605.
Poses (procedural, bone euler on Upperarm.L/R, Upperleg.L/R, Head, Uppertorso; X = forward swing):
 idle walk run zwalk zstand point cheer scared sing dance freeze sad.
"anim" = name of a baked Mixamo json in bk/ (retargeted by damped-track empties), overrides pose.
Camera "dist": multiplies p-l distance (1.8 for wide/medium shots, 1.15 close-ups) because the rig is 5 units tall.
Durations: shot dur = clip length (audio/sNN.wav after tighten) + pad; last shot +0.8. Written by bt_post.py --durs to durs.json which bt_render.py reads.

```

## Embedded files

<!-- FILE: bt_lib.py -->
````python
# bt_lib.py - Blocky Town Blender library (Blender 5.x bpy). Roblox starter rig copies + HD faces,
# accessories, procedural poses, Mixamo retarget (damped-track), HDRI world, grounds, props, fx.
import bpy, math, os, json, random
from mathutils import Vector, Matrix
AS = os.environ.get('BT_ASSETS', '/home/claude/assets')
RIG = AS + '/rigs/Roblox Starter Rigs/Rigs/Starter_Blocky_Rig.blend'
FACES = AS + '/faces/Roblox HD Faces/'
S = 2.4  # mixamo metres -> rig units

def hexc(h):
    h = h.lstrip('#'); return tuple((int(h[i:i+2], 16)/255)**2.2 for i in (0, 2, 4))

def mat(name, color, rough=0.6, metal=0, emit=None, es=3):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*(hexc(color) if isinstance(color, str) else color), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*hexc(emit), 1); b.inputs['Emission Strength'].default_value = es
    return m

def dirty(m):  # grime blotches for zombies
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; base = b.inputs['Base Color'].default_value[:]
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.5; nz.inputs['Detail'].default_value = 8; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.58; e[1].position = 0.7; e[0].color = base; e[1].color = (0.09, 0.02, 0.015, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])

FC = {}
def facemat(face):
    if face in FC: return FC[face]
    p = FACES + face + '.png'
    if not os.path.exists(p): print('missing face', face); p = FACES + 'Angry Zombie.png' if 'ombie' in face else FACES + 'Cheerful Grin.png'
    m = bpy.data.materials.new('f_' + face); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(p); b = nt.nodes['Principled BSDF']
    nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 0.8
    FC[face] = m; return m

def setup():
    FC.clear(); bpy.ops.wm.open_mainfile(filepath=RIG)
    for o in list(bpy.data.objects):
        if o.hide_render: bpy.data.objects.remove(o)
    base = bpy.data.objects['Blocky Rig']; base.hide_render = True
    for c in base.children: c.hide_render = True
    base.location = (0, 0, -500)
    return base

def attach(ch, obj, part='Head'):
    """Bone-parent obj to the bone a body part follows, keeping its world transform (update first!)."""
    bpy.context.view_layer.update(); mw = obj.matrix_world.copy(); arm = ch['arm']; p = ch['parts'][part]
    if p.parent_type == 'BONE': obj.parent = arm; obj.parent_type = 'BONE'; obj.parent_bone = p.parent_bone
    else: obj.parent = p
    bpy.context.view_layer.update(); obj.matrix_world = mw

def bone_attach(ch, obj, bone):
    bpy.context.view_layer.update(); mw = obj.matrix_world.copy(); arm = ch['arm']
    obj.parent = arm; obj.parent_type = 'BONE'; obj.parent_bone = bone; bpy.context.view_layer.update(); obj.matrix_world = mw

def _cube(sz, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(m); return o
def _cyl(r, d, loc, m, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v); o = bpy.context.object; o.data.materials.append(m); return o

# ---------------- accessories (all built at rest pose with the char at origin) ----------------
def acc_goggles(ch, a):
    objs = []; bpy.ops.mesh.primitive_torus_add(major_radius=0.64, minor_radius=0.05, location=(0, 0, 4.92)); s = bpy.context.object
    s.data.materials.append(mat('strap', '#4a2c1a')); objs.append(s)
    for x in (-0.25, 0.25):
        objs.append(_cyl(0.17, 0.16, (x, -0.64, 4.95), mat('brass', '#c8963a', 0.3, 1), (math.pi/2, 0, 0)))
        objs.append(_cyl(0.13, 0.17, (x, -0.65, 4.95), mat('lens', '#7ff0ff', 0.05, 0, '#40d0ff', 1.2), (math.pi/2, 0, 0)))
    for o in objs: attach(ch, o)
def acc_headphones(ch, a):
    m = mat('hp', a.get('hp', '#e8384f'), 0.35); objs = []
    bpy.ops.mesh.primitive_torus_add(major_radius=0.7, minor_radius=0.06, location=(0, 0, 4.45), rotation=(math.pi/2, 0, 0)); objs.append(bpy.context.object)
    for x in (-0.66, 0.66): objs.append(_cyl(0.27, 0.2, (x, 0, 4.4), m, (0, math.pi/2, 0)))
    bpy.context.view_layer.update()
    objs[0].data.materials.append(m)
    for o in objs: attach(ch, o)
def acc_cap(ch, a):
    m = mat('cap', a.get('cap', '#2a4a8a'), 0.6)
    for o in (_cube((1.3, 1.25, 0.35), (0, 0, 5.0), m), _cube((1.0, 0.6, 0.08), (0, -0.85, 4.85), m)): attach(ch, o)
def acc_keffiyeh(ch, a):
    m = mat('kf', a.get('kf', '#f2efe6'), 0.9); band = mat('agal', '#111111', 0.6)
    for o in (_cube((1.32, 1.28, 0.42), (0, 0.02, 5.02), m), _cube((1.34, 0.3, 1.25), (0, 0.55, 4.35), m)): attach(ch, o)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.06, location=(0, 0, 5.1)); o = bpy.context.object; o.data.materials.append(band); attach(ch, o)
def acc_helmet(ch, a):
    m = mat('helm', '#8a8e96', 0.25, 1); attach(ch, _cyl(0.66, 0.35, (0, 0, 4.9), m))
    bpy.ops.mesh.primitive_cone_add(radius1=0.64, depth=0.75, location=(0, 0, 5.42), vertices=16); o = bpy.context.object; o.data.materials.append(m); attach(ch, o)
def acc_beard(ch, a):
    attach(ch, _cube((0.86, 0.1, 0.2), (0, -0.62, 3.93), mat('beard', a.get('beard', '#1a1410'), 0.9)))
def acc_sword(ch, a):  # in right hand (rig Hand.L, x=-1.5)
    met = mat('blade', '#c8c8d0', 0.25, 1); gold = mat('guard', '#c8963a', 0.3, 1); piv = Vector((-1.5, -0.45, 1.8))
    parts = [_cube((0.12, 0.26, 3.2), (-1.5, -0.45, 3.55), met), _cube((0.12, 0.7, 0.12), (-1.5, -0.45, 1.95), gold), _cyl(0.07, 0.5, (-1.5, -0.45, 1.65), mat('grip', '#3a2414'))]
    R = Matrix.Rotation(math.radians(-80), 3, 'X')
    for o in parts: o.location = piv + R @ (o.location - piv); o.rotation_euler = (math.radians(-80), 0, 0); bone_attach(ch, o, 'Hand.L')
def acc_shield(ch, a):
    c = a.get('shield', '#6a3a20'); gold = mat('boss', '#c8963a', 0.3, 1); R = (0, math.radians(90), 0)
    for o in (_cyl(0.95, 0.12, (1.95, -0.1, 2.8), mat('shield', c, 0.6), R, 24), _cyl(0.25, 0.16, (2.03, -0.1, 2.8), gold, R), _cyl(0.98, 0.08, (1.97, -0.1, 2.8), gold, R, 24)):
        bone_attach(ch, o, 'Lowerarm.R')
def acc_phone(ch, a):
    o = _cube((0.36, 0.06, 0.66), (-1.6, -0.5, 2.0), mat('phone', '#111111', 0.3, 0, '#3aa0ff', 0.6)); bone_attach(ch, o, 'Hand.L')
ACC = dict(goggles=acc_goggles, headphones=acc_headphones, cap=acc_cap, keffiyeh=acc_keffiyeh, helmet=acc_helmet, beard=acc_beard, sword=acc_sword, shield=acc_shield, phone=acc_phone)

def make_char(base, name, spec, face=None, light=False):
    """spec: cast entry {skin,shirt,pants,face,acc[],grime,hp,...}. light=True drops subsurf (crowds)."""
    arm = base.copy(); arm.data = base.data.copy(); arm.name = name; arm.hide_render = False; arm.location = (0, 0, 0)
    bpy.context.scene.collection.objects.link(arm)
    cols = {'Head': spec.get('skin', '#e8b894'), 'Left Arm': spec.get('skin', '#e8b894'), 'Right Arm': spec.get('skin', '#e8b894'),
            'Torso': spec.get('shirt', '#888888'), 'Left Leg': spec.get('pants', '#333333'), 'Right Leg': spec.get('pants', '#333333')}
    parts = {}
    for c in base.children:
        n = c.copy(); n.data = c.data.copy(); n.hide_render = False; bpy.context.scene.collection.objects.link(n)
        n.parent = arm; n.parent_type = c.parent_type; n.parent_bone = c.parent_bone; n.matrix_parent_inverse = c.matrix_parent_inverse.copy()
        for md in n.modifiers:
            if md.type == 'ARMATURE': md.object = arm
            if md.type == 'SUBSURF' and light: md.show_render = False
        n.data.materials.clear(); mm = mat(name + c.name, cols.get(c.name, '#cccccc'), 0.8)
        if spec.get('grime'): dirty(mm)
        n.data.materials.append(mm); parts[c.name] = n
    ch = {'arm': arm, 'parts': parts, 'name': name}
    bpy.context.view_layer.update()
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, -0.605, 4.43), rotation=(math.pi/2, 0, 0)); d = bpy.context.object
    d.name = name + '_face'; d.data.materials.append(facemat(face or spec.get('face', 'Cheerful Grin'))); attach(ch, d); ch['face'] = d
    for a in spec.get('acc', []):
        if a in ACC: ACC[a](ch, spec)
    return ch

def set_face(ch, face): ch['face'].data.materials[0] = facemat(face)

# ---------------- procedural poses (X = forward swing; Head X<0 nods down) ----------------
BONES = ['Upperarm.L', 'Upperarm.R', 'Upperleg.L', 'Upperleg.R', 'Head', 'Uppertorso']
def pose(kind, t, ph=0):
    s_ = math.sin; P = {}
    if kind == 'idle': P = {'Upperarm.L': (0, 0, s_(t*2+ph)*0.05), 'Upperarm.R': (0, 0, -s_(t*2+ph)*0.05), 'Head': (0, 0, s_(t*1.1+ph)*0.15)}
    elif kind in ('walk', 'run', 'zwalk'):
        f = {'walk': 7, 'run': 12, 'zwalk': 4.5}[kind]; a = {'walk': 0.6, 'run': 1.0, 'zwalk': 0.45}[kind]; s = s_(t*f+ph)
        P = {'Upperleg.L': (s*a, 0, 0), 'Upperleg.R': (-s*a, 0, 0)}
        if kind == 'zwalk': P.update({'Upperarm.L': (-1.45+s_(t*3+ph)*0.08, 0, 0.05), 'Upperarm.R': (-1.5+s_(t*3+ph+1)*0.08, 0, -0.05),
                                      'Head': (-0.15, 0.3+s_(t*1.5+ph)*0.12, 0), 'Uppertorso': (0.12, s*0.08, 0)})
        else: P.update({'Upperarm.L': (-s*a, 0, 0), 'Upperarm.R': (s*a, 0, 0), 'Uppertorso': (0.15 if kind == 'run' else 0, s*0.1, 0)})
    elif kind == 'zstand': P = {'Upperarm.L': (-1.45+s_(t*3+ph)*0.06, 0, 0), 'Upperarm.R': (-1.5+s_(t*3+ph+1)*0.06, 0, 0), 'Head': (-0.15, 0.3+s_(t*1.4+ph)*0.15, 0)}
    elif kind == 'point': P = {'Upperarm.R': (-1.55, 0, 0)}
    elif kind == 'cheer': P = {'Upperarm.L': (-2.9+s_(t*12)*0.15, 0, 0), 'Upperarm.R': (-2.9+s_(t*12+1)*0.15, 0, 0)}
    elif kind == 'scared': P = {'Upperarm.L': (-2.3, 0, -0.5), 'Upperarm.R': (-2.3, 0, 0.5), 'Uppertorso': (-0.1, 0, 0), 'Head': (0.1, 0, s_(t*25)*0.05)}
    elif kind == 'sing': P = {'Upperarm.R': (-1.2, 0, 0.4), 'Upperarm.L': (-2.6+s_(t*6)*0.2, 0, -0.4), 'Head': (0.25+s_(t*5)*0.08, 0, s_(t*3)*0.1)}
    elif kind == 'dance':
        s = s_(t*9+ph); P = {'Upperarm.L': (-1.6+s*1.2, 0, 0), 'Upperarm.R': (-1.6-s*1.2, 0, 0), 'Uppertorso': (0, s*0.25, 0), 'Head': (0, 0, s*0.3),
                              'Upperleg.L': (max(0, s)*-0.6, 0, 0), 'Upperleg.R': (max(0, -s)*-0.6, 0, 0)}
    elif kind == 'freeze': P = {'Upperarm.L': (-1.45, 0, 0), 'Upperarm.R': (-1.5, 0, 0), 'Head': (0.15, 0, 0)}
    elif kind == 'sad': P = {'Head': (-0.45, 0, 0), 'Uppertorso': (0.15, 0, 0)}
    return P
def bounce(kind, t, ph=0):
    return {'walk': abs(math.cos(t*7+ph))*0.12, 'run': abs(math.cos(t*12+ph))*0.25, 'dance': abs(math.sin(t*9+ph))*0.2,
            'cheer': abs(math.sin(t*6))*0.4, 'zwalk': abs(math.cos(t*4.5+ph))*0.06}.get(kind, 0)
def apply_pose(ch, kind, t, ph=0):
    pb = ch['arm'].pose.bones; P = pose(kind, t, ph)
    for b in BONES: pb[b].rotation_mode = 'XYZ'; pb[b].rotation_euler = P.get(b, (0, 0, 0))

# ---------------- Mixamo retarget (baked joint json -> damped-track empties) ----------------
ANIM = {}
def anim(n):
    if n not in ANIM: ANIM[n] = json.load(open(f'{AS}/bk/{n}.json'))['frames']
    return ANIM[n]
def sample(n, t, loop=False):
    F = anim(n); x = t*30
    if loop: x %= len(F)-1
    x = max(0, min(len(F)-1.001, x)); i = int(x); a = x-i; A, B = F[i], F[min(i+1, len(F)-1)]
    return {k: [A[k][q]*(1-a)+B[k][q]*a for q in range(3)] for k in A if k in B}
MAP = [('Upperarm.R', 'LeftArm', 'LeftForeArm'), ('Lowerarm.R', 'LeftForeArm', 'LeftHand'), ('Hand.R', 'LeftHand', 'LeftHandMiddle1'),
       ('Upperarm.L', 'RightArm', 'RightForeArm'), ('Lowerarm.L', 'RightForeArm', 'RightHand'), ('Hand.L', 'RightHand', 'RightHandMiddle1'),
       ('Upperleg.R', 'LeftUpLeg', 'LeftLeg'), ('Lowerleg.R', 'LeftLeg', 'LeftFoot'), ('Upperleg.L', 'RightUpLeg', 'RightLeg'),
       ('Lowerleg.L', 'RightLeg', 'RightFoot'), ('Uppertorso', 'Spine2', 'Neck'), ('Head', 'Head', 'HeadTop_End')]
def rig(ch):
    if 'em' in ch: return
    em = {}
    for b, _, _ in MAP:
        e = bpy.data.objects.new(ch['name']+'_t_'+b, None); bpy.context.scene.collection.objects.link(e)
        c = ch['arm'].pose.bones[b].constraints.new('DAMPED_TRACK'); c.target = e; c.track_axis = 'TRACK_Y'; em[b] = e
    ch['em'] = em
def mute(ch, on):
    for b, _, _ in MAP:
        for c in ch['arm'].pose.bones[b].constraints: c.mute = on
def drive(ch, j, base, rz, root=True):
    """Pose the rig from mixamo joints j at world pos base, facing rz degrees (0 = -Y)."""
    rig(ch); mute(ch, False); R = Matrix.Rotation(math.radians(rz), 3, 'Z')
    for b in BONES: ch['arm'].pose.bones[b].rotation_euler = (0, 0, 0)
    d = {b: (R @ (Vector(j[q])-Vector(j[p]))).normalized() for b, p, q in MAP if p in j and q in j}
    v = Vector(j['LeftUpLeg'])-Vector(j['RightUpLeg']); yaw = math.atan2(v.y, v.x)
    fz = [1.99+d[u].z*1.0+d[l].z*0.8-0.2 for u, l in (('Upperleg.R', 'Lowerleg.R'), ('Upperleg.L', 'Lowerleg.L')) if u in d and l in d]
    off = R @ Vector((j['Hips'][0], j['Hips'][1], 0))*S if root else Vector((0, 0, 0))
    loc = Vector(base)+off; loc.z = -min(fz) if fz else 0
    ch['arm'].location = loc; ch['arm'].rotation_euler = (0, 0, math.radians(rz)+yaw)
    for b, e in ch['em'].items():
        if b in d: e.location = loc+d[b]*1000

# ---------------- world, grounds, props, fx ----------------
def world(hdr, rot=0, strength=1.0):
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    p = f'{AS}/hdr/{hdr}.exr' if hdr and not hdr.endswith(('.exr', '.hdr')) else hdr
    if p and os.path.exists(p):
        e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(p)
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
        nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], bg.inputs[0])
    else: bg.inputs[0].default_value = (0.4, 0.55, 0.8, 1)
    bg.inputs[1].default_value = strength

def ground(kind='asphalt'):
    if kind == 'none': return
    bpy.ops.mesh.primitive_plane_add(size=400); g = bpy.context.object; m = bpy.data.materials.new('gr'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    col = {'asphalt': ('#050506', '#121110', 0.3, 0.6), 'sand': ('#b88a58', '#e0bc86', 0.85, 0.98), 'grass': ('#2a4a1a', '#4a6a2a', 0.8, 0.95), 'concrete': ('#3a3a3c', '#6a6a6a', 0.6, 0.9)}[kind]
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 10
    L.new(tc.outputs['Object'], nz.inputs['Vector']); cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*hexc(col[0]), 1); cr.color_ramp.elements[1].color = (*hexc(col[1]), 1)
    L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = col[2]; rr.inputs['To Max'].default_value = col[3]
    L.new(nz.outputs['Fac'], rr.inputs[0]); L.new(rr.outputs[0], b.inputs['Roughness']); g.data.materials.append(m)

def lights(look):
    """look: horror (cold sun + blue rim + red accent) | day | sunset | night"""
    cfg = {'horror': (1.6, (0.6, 0.75, 1.0)), 'day': (4.0, (1, 0.95, 0.88)), 'sunset': (2.5, (1, 0.5, 0.25)), 'night': (0.6, (0.5, 0.6, 1))}.get(look, (3, (1, 1, 1)))
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(40), 0, math.radians(30))); sun = bpy.context.object
    sun.data.energy = cfg[0]; sun.data.color = cfg[1]; sun.data.angle = 0.05
    if look in ('horror', 'night'):
        bpy.ops.object.light_add(type='AREA', location=(0, 9, 7)); r = bpy.context.object; r.data.energy = 1800; r.data.size = 6
        r.data.color = (0.5, 0.8, 1.0); r.rotation_euler = (math.radians(-60), 0, 0); r.data.use_shadow = False
        bpy.ops.object.light_add(type='POINT', location=(-5, 2, 3)); p = bpy.context.object; p.data.energy = 500; p.data.color = (1, 0.15, 0.1); p.data.use_shadow = False

def glb(path, loc, s=1, rz=0, recolor=None):
    if not os.path.isabs(path): path = f'{AS}/glb/{path}'
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = list(set(bpy.data.objects)-before)
    for r in [o for o in new if o.parent is None]:
        r.rotation_mode = 'XYZ'; r.location = loc; r.scale = (s, s, s); r.rotation_euler = (0, 0, math.radians(rz))
    if recolor:
        for o in new:
            if o.type == 'MESH':
                for ms in o.material_slots:
                    k = ms.material.name.split('.')[0]
                    if k in recolor: m = ms.material.copy(); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*hexc(recolor[k]), 1); ms.material = m
    return new

def speakers(y=3, x=4.5):
    for sx in (-x, x):
        _cube((1.6, 1.4, 2.6), (sx, y, 1.3), mat('spk', '#1a1a20', 0.4))
        for z, r in ((0.8, 0.5), (1.9, 0.32)): _cyl(r, 0.1, (sx, y-0.72, z), mat('cone', '#30ff9a', 0.3, 0, '#20ff80', 3), (math.pi/2, 0, 0))
    for px, c in ((-3, (1, 0.2, 0.6)), (3, (0.2, 0.6, 1)), (0, (1, 0.8, 0.2))):
        bpy.ops.object.light_add(type='POINT', location=(px, 1, 5)); l = bpy.context.object; l.data.energy = 900; l.data.color = c; l.data.use_shadow = False

def sparks(t0, pos, t, life=0.35):
    """call every frame; spawns temporary spark objects named 'fx_' (delete with clear_fx)."""
    k = t-t0
    if k < 0 or k > life: return
    rnd = random.Random(int(t0*1000)); m = mat('fx_spk', '#ffd070', 0.3, 0, '#ffb030', 8)
    for i in range(14):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1.2))).normalized()*rnd.uniform(3, 7)
        p = Vector(pos)+d*k+Vector((0, 0, -4.9*k*k))
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.07*(1-k/life)+0.02, location=p, subdivisions=1); o = bpy.context.object; o.name = 'fx_s'; o.data.materials.append(m)
    bpy.ops.object.light_add(type='POINT', location=pos); l = bpy.context.object; l.name = 'fx_l'; l.data.energy = 4000*(1-k/life); l.data.color = (1, 0.7, 0.3)
def clear_fx():
    for o in [o for o in bpy.data.objects if o.name.startswith('fx_')]: bpy.data.objects.remove(o)

def render_setup(js):
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = js.get('samples', 4)
    s.render.resolution_x, s.render.resolution_y = js.get('size', [540, 960])
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    for k, v in (('shadow_ray_count', 1), ('shadow_step_count', 2), ('use_raytracing', False)):
        try: setattr(s.eevee, k, v)
        except Exception: pass
    bpy.ops.object.camera_add(); C = bpy.context.object; s.camera = C; C.data.sensor_width = 24
    C.data.dof.use_dof = True; C.data.dof.aperture_fstop = 2.8
    bpy.ops.object.light_add(type='AREA', location=(0, 0, 0)); f = bpy.context.object; f.data.energy = js.get('fill', 250); f.data.size = 3
    f.data.color = (1, 0.95, 0.9); f.data.use_shadow = False; f.parent = C; f.location = (0.6, 0.8, 0)  # camera fill keeps faces readable
    return C
def aim(C, p, l): C.location = p; C.rotation_euler = (Vector(l)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()

# ---------------- signature props for the "Rule Town" format ----------------
def _text_png(lines, path, w=1024, h=768, bg=(236, 222, 190), fg=(40, 24, 16), num=None):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); F = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    for i in range(0, h, 9): d.line([(0, i), (w, i+ (i % 3))], fill=(bg[0]-12, bg[1]-12, bg[2]-14))  # paper grain
    y = 40
    if num: f = ImageFont.truetype(F, 120); d.text((w/2, y), num, font=f, fill=(150, 20, 20), anchor='mt'); y += 170
    for ln in lines:
        size = 92 if len(ln) < 16 else 70; f = ImageFont.truetype(F, size)
        d.text((w/2, y), ln, font=f, fill=fg, anchor='mt'); y += size*1.25
    im.save(path); return path
def rule_board(text, num='RULE #01', loc=(3, 2, 0), rz=-20, s=1.0):
    """Wooden town notice board with the episode's rule nailed on it (hero object of every episode)."""
    wood = mat('rb_wood', '#5a3a22', 0.85); dark = mat('rb_dark', '#2e1d12', 0.9); iron = mat('rb_iron', '#3a3a3e', 0.4, 1)
    objs = [_cyl(0.18, 6.5, (-2.2, 0, 3.25), wood, v=8), _cyl(0.18, 6.5, (2.2, 0, 3.25), wood, v=8), _cube((5.2, 0.35, 3.6), (0, 0, 4.2), dark),
            _cube((5.6, 0.5, 0.35), (0, 0, 6.15), wood), _cube((5.6, 0.5, 0.25), (0, 0, 2.3), wood)]
    p = _text_png([w for w in text.split('|')], f'/tmp/rule_{abs(hash(text))}.png', num=num)
    m = bpy.data.materials.new('rb_paper'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p)
    nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.2, 4.2), rotation=(math.pi/2, 0, 0)); pp = bpy.context.object; pp.scale = (4.4, 3.2, 1); pp.data.materials.append(m)
    bpy.ops.object.mode_set(mode='OBJECT'); objs.append(pp)
    for x in (-2.0, 2.0):
        for z in (2.75, 5.65): objs.append(_cyl(0.07, 0.1, (x, -0.24, z), iron, (math.pi/2, 0, 0), 8))
    bpy.ops.object.light_add(type='SPOT', location=(0, -3, 8)); L = bpy.context.object; L.data.energy = 900; L.data.spot_size = 0.9; L.data.color = (1, 0.85, 0.6)
    L.rotation_euler = (math.radians(35), 0, 0); objs.append(L)
    root = bpy.data.objects.new('rule_board', None); bpy.context.scene.collection.objects.link(root)
    for o in objs: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (s, s, s); return root
WATCHER = {'skin': '#0c0c10', 'shirt': '#141418', 'pants': '#0e0e12', 'face': 'Classic Scared Noob', 'acc': ['hood']}
def acc_hood(ch, a):
    m = mat('hood', '#121216', 0.95)
    for o in (_cube((1.4, 1.3, 1.4), (0, 0.12, 4.6), m), _cube((1.5, 0.4, 2.0), (0, 0.55, 3.8), m)): attach(ch, o)
    e = mat('eyes', '#000000', 0.5, 0, '#ffd23a', 6)
    for x in (-0.22, 0.22): attach(ch, _cube((0.16, 0.05, 0.07), (x, -0.62, 4.5), e))
    ch['face'].hide_render = True
ACC['hood'] = acc_hood
````

<!-- FILE: bt_render.py -->
````python
# bt_render.py - render a Blocky Town story.json with Blender (bpy).
# usage: python3 -I bt_render.py <story.json> [--shots 0,3] [--still]
#   frames -> <work>/fr/sNN_FFFF.png (resumes: existing frames are skipped)
#   --still -> one frame per shot (60%) in <work>/stills/ + sheet.jpg
# Needs durs.json next to the story (list of shot durations in s); falls back to 2.5 s per shot.
import sys, os, json, math, time, subprocess, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bt_lib import *

argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
SP = os.path.abspath(argv[0]); WORK = os.path.dirname(SP); JS = json.load(open(SP))
STILL = '--still' in argv or os.environ.get('MID')
ONLY = [int(x) for x in argv[argv.index('--shots')+1].split(',')] if '--shots' in argv else None
FPS = JS.get('fps', 12); OUT = os.environ.get('OUT') or os.path.join(WORK, 'stills' if STILL else 'fr'); os.makedirs(OUT, exist_ok=True)
DP = os.path.join(WORK, 'durs.json'); DURS = json.load(open(DP)) if os.path.exists(DP) else [2.5]*len(JS['shots'])
CLOSE = 1.15; WIDE = 1.8

def lerp(a, b, u): return Vector(a).lerp(Vector(b), max(0, min(1, u)))

def crowd_list(cr):
    n = cr.get('n', 8); mode = cr.get('mode', 'grid'); out = []
    for k in range(n):
        if mode == 'ring':
            a = k/n*2*math.pi; r = cr.get('r', 4.2); out.append(dict(x=math.cos(a)*r, y=math.sin(a)*r, rz=math.degrees(a)-90))
        elif mode == 'line':
            out.append(dict(x=cr.get('x0', -6)+(cr.get('x1', 6)-cr.get('x0', -6))*k/max(1, n-1), y=cr.get('y0', 6), rz=cr.get('rz', 0)))
        else:
            cols = cr.get('cols', 4); r, c = divmod(k, cols); x0, x1 = cr.get('x0', -5), cr.get('x1', 5); y0, y1 = cr.get('y0', 6), cr.get('y1', 14)
            rows = max(1, math.ceil(n/cols)); out.append(dict(x=x0+(x1-x0)*c/max(1, cols-1)+(r % 2)*0.8, y=y0+(y1-y0)*r/max(1, rows-1), rz=cr.get('rz', 0)))
        o = out[-1]; o.update(pose=cr.get('pose', 'zstand'), cast=cr.get('cast', 'z'), anim=cr.get('anim'))
        if 'to_dy' in cr or 'to_dx' in cr: o['to'] = [o['x']+cr.get('to_dx', 0), o['y']+cr.get('to_dy', 0)]
        if 'face' in cr: o['face'] = cr['face']
    return out

def shot(idx):
    sh = JS['shots'][idx]; base = setup(); s = bpy.context.scene; random.seed(idx)
    look = sh.get('look', JS.get('look', 'day'))
    world(sh.get('hdr'), sh.get('hdrRot', 0), sh.get('hdrStrength', {'horror': 0.65, 'night': 0.4}.get(look, 1.0)))
    ground(sh.get('ground', 'asphalt' if look in ('horror', 'night') else 'sand')); lights(look)
    for p in sh.get('props', []):
        if p.get('type') == 'speakers': speakers(p.get('y', 3), p.get('x', 4.5))
        elif p.get('type') == 'rule_board': rule_board(p.get('text', 'NEW RULE'), p.get('num', 'RULE #01'), (p.get('x', 3), p.get('y', 2), 0), p.get('rz', -20), p.get('s', 1))
        elif p.get('glb'): glb(p['glb'], (p.get('x', 0), p.get('y', 0), p.get('z', 0)), p.get('s', 1), p.get('rz', 0), p.get('recolor'))
    cast = dict(JS.get('cast', {})); cast.setdefault('watcher', WATCHER); actors = []
    entries = [dict(c) for c in sh.get('chars', [])]
    if sh.get('crowd'): entries += crowd_list(sh['crowd'])
    many = len(entries) > 6
    for k, e in enumerate(entries):
        cid = e.get('cast', e.get('id', 'max')); spec = dict(cast.get(cid, {}))
        if spec.get('variants') and k:  # vary zombie colours a little
            rnd = random.Random(k); f = lambda h, d: '#%02x%02x%02x' % tuple(max(0, min(255, int(h[i:i+2], 16)+rnd.randint(-d, d))) for i in (1, 3, 5))
            spec['skin'] = f(spec.get('skin', '#9aa88a'), 14); spec['shirt'] = f(spec.get('shirt', '#5a5048'), 30)
            if spec.get('faces'): spec['face'] = spec['faces'][k % len(spec['faces'])]
        ch = make_char(base, f'{cid}{k}', spec, e.get('face'), light=many and k > 1); ch['e'] = e; ch['ph'] = k*0.7; actors.append(ch)
    if sh.get('watcher'):
        w = sh['watcher']; ch = make_char(base, 'watcher', cast['watcher'], light=True); ch['e'] = dict(x=w[0], y=w[1], rz=w[2] if len(w) > 2 else 0, pose='idle'); ch['ph'] = 0; actors.append(ch)
    cam = sh['cam']; C = render_setup(JS); C.data.lens = cam.get('lens', 30)
    K = cam.get('dist', CLOSE if cam.get('lens', 30) >= 34 else WIDE)
    P = []
    for j in (0, 1):
        L = Vector(cam['l%d' % j]); p = L+(Vector(cam['p%d' % j])-L)*K; p.z = max(0.7, p.z); P.append(p)
    D = DURS[idx]; n = max(1, round(D*FPS))
    frames = [int(n*0.6)] if STILL else range(n); T0 = time.time(); done = 0
    for f in frames:
        fn = f'{OUT}/s{idx:02d}_{f:04d}.png'
        if os.path.exists(fn) and not STILL: continue
        t = f/FPS; u = f/max(1, n-1); e_ = u*u*(3-2*u); clear_fx()
        for ch in actors:
            e = ch['e']; x, y = e.get('x', 0), e.get('y', 0)
            if e.get('to'): k = min(1, t/max(0.5, e.get('toDur', D))); x, y = x+(e['to'][0]-x)*k, y+(e['to'][1]-y)*k
            rz = e.get('rz', 0)
            if e.get('turn'): rz = rz+180-180*min(1, max(0, (t-e.get('turnAt', 0.6))/0.5))
            face = None
            for at, fc in e.get('faceAt', []):
                if t >= at: face = fc
            if face: set_face(ch, face)
            a = e.get('anim')
            if a:
                ta = t-e.get('animStart', 0)+ch['ph']*0.3*bool(e.get('loop', True))
                drive(ch, sample(a, max(0, ta), loop=e.get('loop', True)), (x, y, 0), rz, root=not e.get('loop', True))
            else:
                if 'em' in ch: mute(ch, True)
                pz = e.get('pose', 'idle'); ch['arm'].location = (x, y, bounce(pz, t, ch['ph'])); ch['arm'].rotation_euler = (0, 0, math.radians(rz)); apply_pose(ch, pz, t, ch['ph'])
        for fx in sh.get('fx', []):
            if fx['type'] == 'sparks': sparks(fx['t'], fx['pos'], t)
        p = lerp(P[0], P[1], e_); l = lerp(cam['l0'], cam['l1'], e_)
        for ts in cam.get('shake', []):
            k = t-ts
            if 0 < k < 0.3: p = p+Vector((math.sin(k*80)*0.15, 0, math.cos(k*90)*0.12))*(1-k/0.3)
        aim(C, p, l)
        if actors: C.data.dof.focus_distance = max(1, (actors[0]['arm'].location+Vector((0, 0, 3))-p).length)
        bpy.context.view_layer.update(); s.render.filepath = fn; bpy.ops.render.render(write_still=True); done += 1
    if done: print(f'shot {idx}: {done} frames, {(time.time()-T0)/done:.1f}s/frame', flush=True)

for i in (ONLY if ONLY is not None else range(len(JS['shots']))): shot(i)
if STILL:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', f'{OUT}/s*.png', '-vf',
                    f"scale=216:-1,drawtext=text='%{{n}}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=5x{-(-len(JS['shots'])//5)}", f'{OUT}/sheet.jpg'])
    print('sheet', f'{OUT}/sheet.jpg')
````

<!-- FILE: bt_post.py -->
````python
#!/usr/bin/env python3
"""bt_post.py - audio + post for In This Town blocky (Blender) videos. story.json driven.
  python3 bt_post.py story.json --split el.mp3     # split one ElevenLabs take into audio/sNN.wav, tighten, write durs.json
  python3 bt_post.py story.json --final            # frames fr/sNN_FFFF.png -> graded, captioned, mixed <slug>.mp4 + chk.jpg
  python3 bt_post.py story.json --music-only       # mix.wav preview only
Options: --frames DIR (default fr), --pattern 's%02d_%04d.png'
"""
import sys,os,json,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,lfilter
A=sys.argv[1:];SP=os.path.abspath(A[0]);W=os.path.dirname(SP);S=json.load(open(SP));SH=S['shots']
AUD=os.path.join(W,'audio');os.makedirs(AUD,exist_ok=True)
def opt(k,d=None):return A[A.index(k)+1] if k in A else d
def run(c,**k):subprocess.run(c,check=True,**k)

# ---------------- split ----------------
def split(mp3):
    wav=f'{AUD}/_full.wav';run(['ffmpeg','-v','error','-y','-i',mp3,'-ar','24000','-ac','1',wav])
    x,sr=sf.read(wav);w=int(0.01*sr)
    e=np.array([np.sqrt(np.mean(x[i:i+w]**2)) for i in range(0,len(x)-w,w)]);sil=e<0.008
    idx=[i for i,s in enumerate(SH) if s.get('line')]
    first=int(np.argmax(~sil));last=len(sil)-1-int(np.argmax(~sil[::-1]))
    gaps=[];i=0
    while i<len(sil):
        if sil[i]:
            j=i
            while j<len(sil) and sil[j]:j+=1
            if j-i>=12 and i>first and j<last:gaps.append((i,j))
            i=j
        else:i+=1
    exp=np.array([max(3,len(SH[k]['line'])) for k in idx],float);exp=exp/exp.sum()*(last-first)/100*0.85
    N,G=len(idx),len(gaps);assert G>=N-1,f'only {G} pauses for {N} lines'
    INF=1e18;L=lambda a,b:(b-a)/100
    if N==1:ch=[]
    else:
        dp=[[INF]*G for _ in range(N-1)];bp=[[-1]*G for _ in range(N-1)]
        for k in range(G):dp[0][k]=(L(first,gaps[k][0])-exp[0])**2-0.002*(gaps[k][1]-gaps[k][0])
        for n in range(1,N-1):
            for k in range(G):
                for p in range(k):
                    if dp[n-1][p]>=INF:continue
                    c=dp[n-1][p]+(L(gaps[p][1],gaps[k][0])-exp[n])**2-0.002*(gaps[k][1]-gaps[k][0])
                    if c<dp[n][k]:dp[n][k]=c;bp[n][k]=p
        k=min(range(G),key=lambda k:dp[N-2][k]+(L(gaps[k][1],last)-exp[N-1])**2);ch=[k]
        for n in range(N-2,0,-1):ch.append(bp[n][ch[-1]])
        ch=ch[::-1]
    st=[first]+[gaps[k][1] for k in ch];en=[gaps[k][0] for k in ch]+[last+1]
    tempo=S.get('tempo',1.06)
    for n,(a,b) in enumerate(zip(st,en)):
        seg=x[max(0,a*w-int(0.03*sr)):min(len(x),b*w+int(0.08*sr))];raw=f'{AUD}/_r{idx[n]:02d}.wav';sf.write(raw,seg,sr)
        af='silenceremove=stop_periods=-1:stop_duration=0.22:stop_threshold=-38dB'+(f',atempo={tempo}' if tempo and tempo!=1 else '')
        run(['ffmpeg','-v','error','-y','-i',raw,'-af',af,f'{AUD}/s{idx[n]:02d}.wav']);os.remove(raw)
        print(f'{idx[n]:2d} {L(a,b):5.2f}s exp {exp[n]:5.2f}  {SH[idx[n]]["line"]}')
    os.remove(wav);durs()
def clip(i):
    p=f'{AUD}/s{i:02d}.wav'
    if not os.path.exists(p):return 0
    f=sf.info(p);return f.frames/f.samplerate
def durs():
    d=[]
    for i,s in enumerate(SH):
        v=s.get('dur') or (clip(i)+s.get('pad',S.get('pad',0.4)) if s.get('line') else 1.5)
        d.append(round(v,3))
    d[-1]=round(d[-1]+0.8,3);json.dump(d,open(f'{W}/durs.json','w'));print('durs',d,'total',round(sum(d),2));return d

# ---------------- audio ----------------
SR=48000;rng=np.random.default_rng(7)
def lp(x,f):b,a=butter(2,f/(SR/2));return lfilter(b,a,x)
def hp(x,f):b,a=butter(2,f/(SR/2),'high');return lfilter(b,a,x)
def env(n,a=0.01,r=0.2):
    e=np.ones(n);na=max(1,int(a*SR));nr=max(1,min(n-na,int(r*SR)));e[:na]=np.linspace(0,1,na);e[-nr:]=np.linspace(1,0,nr);return e
mid=lambda n:440*2**((n-69)/12)
def put(buf,x,t,g=1):
    i=int(t*SR)
    if i<0 or i>=len(buf):return
    x=x[:len(buf)-i];buf[i:i+len(x)]+=x*g
def tone(f,d,dec=6):n=int(d*SR);tt=np.arange(n)/SR;return np.sin(2*np.pi*f*tt)*np.exp(-tt*dec)*env(n,0.004,0.03)
# music beds
def m_horror(b,t0,t1):
    n=int((t1-t0)*SR);t=np.arange(n)/SR
    w=sum(np.sin(2*np.pi*f*t*(1+0.004*np.sin(2*np.pi*0.13*t))) for f in(mid(33),mid(40),mid(45.3)))
    put(b,lp(w+0.3*rng.standard_normal(n),300)*env(n,0.6,0.4),t0,0.35)
    for k in np.arange(t0,t1-0.5,0.85):
        m=int(0.14*SR);tt=np.arange(m)/SR;hb=np.sin(2*np.pi*np.linspace(70,40,m)*tt)*np.exp(-tt*25);put(b,hb,k,0.9);put(b,hb,k+0.22,0.6)
    for k in np.arange(t0+0.4,t1,1.7):
        m=int(1.4*SR);tt=np.arange(m)/SR;f=mid([81,80,76,77][int(k)%4])*0.995
        put(b,(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*6))*np.exp(-tt*2.5),k,0.12)
def m_beat(b,t0,t1,bpm=118):
    bt=60/bpm;k=0;t=t0
    while t<t1:
        m=int(0.25*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(120,45,m)*tt)*np.exp(-tt*14),t,1.0)
        if k%2:put(b,hp(rng.standard_normal(int(0.12*SR)),1500)*np.exp(-np.arange(int(0.12*SR))/SR*30),t,0.35)
        put(b,hp(rng.standard_normal(int(0.03*SR)),6000)*0.5,t+bt/2,0.3)
        ch=[45,41,48,43][(k//4)%4];m2=int(bt*0.9*SR);tt=np.arange(m2)/SR
        put(b,lp(np.sign(np.sin(2*np.pi*mid(ch)*tt)),900)*np.exp(-tt*4),t,0.22)
        if k%2==0:put(b,np.sin(2*np.pi*mid(ch+36)*tt)*np.exp(-tt*5),t+bt/2,0.08)
        t+=bt;k+=1
def drum(b,t,f=55,g=1,d=0.6):m=int(d*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(f*1.7,f,m)*tt)*np.exp(-tt*6)+lp(rng.standard_normal(m),300)*np.exp(-tt*14)*0.5,t,g)
def m_epic(b,t0,t1):
    bt=60/90;HJ=[62,63,66,67,69,70,72,74];k=0;t=t0
    while t<t1:
        drum(b,t,48,0.7 if k%4==0 else 0.35)
        if k%4==3:drum(b,t+bt/2,70,0.3)
        if k%2==0:m=int(0.9*SR);tt=np.arange(m)/SR;f=mid(HJ[(k*3)%8]);put(b,(np.sign(np.sin(2*np.pi*f*tt))*0.4+np.sin(2*np.pi*f*tt))*np.exp(-tt*5),t,0.12)
        if k%4==0:m=int(bt*4*SR);tt=np.arange(m)/SR;put(b,lp(np.sin(2*np.pi*mid(38)*tt)+0.5*np.sin(2*np.pi*mid(45)*tt),400)*np.minimum(1,tt*2)*np.exp(-tt*0.4)*0.25,t)
        t+=bt;k+=1
def m_musicbox(b,t0,t1):
    bt=60/117/2;ch=[57,53,52,57];mel=[69,0,72,71,0,68,0,64,69,0,72,74,0,75,74,0];t=t0;i=0
    while t<t1-0.02:
        c=ch[(i//8)%4]
        if i%8==0:n=int(min(bt*8.2,t1-t+0.3)*SR);tt=np.arange(n)/SR;put(b,lp(np.sin(2*np.pi*mid(c-24)*tt)+np.sin(2*np.pi*mid(c-12)*tt),700)/2*env(n,0.3,0.4),t,0.5)
        if mel[i%16]:m=int(1.2*SR);tt=np.arange(m)/SR;f=mid(mel[i%16]+12);put(b,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*6))*np.exp(-tt*2.8),t,0.3)
        t+=bt;i+=1
MUS={'horror':m_horror,'beat':m_beat,'epic':m_epic,'musicbox':m_musicbox}
# sfx
def X(b,k,t,d=1.0):
    if k=='groan':
        m=int(1.1*SR);tt=np.arange(m)/SR;f0=np.linspace(95,70,m)+6*np.sin(2*np.pi*5*tt)
        w=np.sign(np.sin(2*np.pi*np.cumsum(f0)/SR))*0.5+0.3*rng.standard_normal(m);put(b,lp(w,700)*env(m,0.15,0.4),t,0.45)
    elif k=='boom':m=int(1.2*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(80,28,m)*tt)*np.exp(-tt*3)+lp(rng.standard_normal(m),400)*np.exp(-tt*5),t,0.9)
    elif k=='whoosh':m=int(0.35*SR);put(b,lp(hp(rng.standard_normal(m),600),3000)*np.sin(np.linspace(0,np.pi,m))**2,t,0.3)
    elif k=='steps':
        for q in np.arange(t,t+d,0.2):m=int(0.05*SR);put(b,lp(rng.standard_normal(m),800)*env(m,0.002,0.04),q,0.5)
    elif k=='thud':m=int(0.5*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(110,40,m)*tt)*np.exp(-tt*9)+lp(rng.standard_normal(m),500)*np.exp(-tt*12)*0.7,t,0.9)
    elif k=='clang':
        m=int(1.1*SR);tt=np.arange(m)/SR;x=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*dd) for f,dd in((1870,5),(2960,7),(4310,9),(830,4)))/4
        put(b,x+hp(rng.standard_normal(m),3000)*np.exp(-tt*40),t,0.9)
    elif k=='scratch':m=int(0.4*SR);put(b,hp(rng.standard_normal(m),900)*np.sin(np.cumsum(np.linspace(900,60,m))/SR*6)*env(m,0.005,0.1),t,0.5)
    elif k=='rumble':m=int(d*SR);tt=np.arange(m)/SR;put(b,lp(rng.standard_normal(m),160)*(0.6+0.4*np.sin(2*np.pi*6*tt))*np.minimum(1,tt*2)*np.minimum(1,(d-tt)*2),t,0.6)
    elif k=='wind':m=int(d*SR);tt=np.arange(m)/SR;put(b,lp(hp(rng.standard_normal(m),200),900)*(0.6+0.4*np.sin(2*np.pi*0.25*tt)),t,0.25)
    elif k=='sparks':
        for q in range(6):put(b,tone(2400+q*500,0.15,25),t+q*0.03,0.15)
    elif k=='pop':put(b,tone(np.linspace(260,1100,int(0.09*SR)),0.09,8) if False else tone(700,0.09,20),t,0.5)
    elif k=='heartbeat':
        for q in(0,0.22):m=int(0.14*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(90,45,m)*tt)*np.exp(-tt*14),t+q,1.0)
    elif k=='riser':m=int(1.0*SR);put(b,hp(rng.standard_normal(m),1500)*np.linspace(0,1,m)**2,t,0.3)
def mix(D,T,DUR):
    N=int((DUR+1)*SR);mus=np.zeros(N);sfx=np.zeros(N);vo=np.zeros(N)
    modes=[S.get('music','horror')]*len(SH)
    for c in S.get('musicChanges',[]):
        for i in range(c['shot'],len(SH)):modes[i]=c['music']
    if S.get('musicFile'):
        mp=os.path.join(W,S['musicFile']);tw=f'{AUD}/_m.wav';run(['ffmpeg','-v','error','-y','-i',mp,'-ar',str(SR),'-ac','1',tw])
        m,_=sf.read(tw);m=m/(np.max(np.abs(m))+1e-9);mus[:]=np.tile(m,int(N/len(m))+1)[:N]*0.8
    else:
        i=0
        while i<len(SH):
            j=i
            while j<len(SH) and modes[j]==modes[i] and not SH[j].get('silence'):j+=1
            if j==i:i+=1;continue
            f=MUS.get(modes[i]);
            if f:f(mus,T[i],T[j])
            i=j
    for i,s in enumerate(SH):  # silence = cut music hard for that shot
        if s.get('silence'):mus[int(T[i]*SR):int(T[i+1]*SR)]=0
    # sfx: explicit + auto
    for i,s in enumerate(SH):
        for x in s.get('sfx',[]):
            k,_,o=x.partition('@');X(sfx,k,T[i]+(float(o) if o else 0.05),D[i])
        for c in s.get('chars',[]):
            p=c.get('pose','')
            if p=='run':X(sfx,'steps',T[i],min(D[i],2.5))
        for f in s.get('fx',[]):
            if f['type']=='sparks':X(sfx,'clang',T[i]+f.get('t',0));X(sfx,'sparks',T[i]+f.get('t',0))
            if f['type']=='flash':X(sfx,'boom',T[i]+f.get('t',0))
    if S.get('look')=='horror' or S.get('wind'):X(sfx,'wind',0,DUR)
    for i,s in enumerate(SH):
        p=f'{AUD}/s{i:02d}.wav'
        if s.get('line') and os.path.exists(p):
            x,sr=sf.read(p)
            if x.ndim>1:x=x.mean(1)
            x=resample_poly(x,SR,sr);x=x/(np.max(np.abs(x))+1e-9)*0.85;put(vo,x,T[i]+0.05)
    e=lp(np.abs(vo),6);duck=1-0.5*np.clip(e/0.12,0,1)
    out=vo+mus*S.get('musicVol',0.32)*duck+sfx*S.get('sfxVol',0.32);out=out[:int(DUR*SR)]
    out=np.tanh(out*1.2);out=out/(np.max(np.abs(out))+1e-9)*0.84   # peak ~ -1.5 dB
    f=np.ones(len(out));nf=int(0.4*SR);f[-nf:]=np.linspace(1,0,nf);out*=f
    sf.write(f'{W}/mix.wav',np.stack([out,out],1),SR)

# ---------------- captions ----------------
def ts(t):return f'0:{int(t//60):02d}:{t%60:05.2f}'
def ass(D,T,DUR):
    L=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','ScaledBorderAndShadow: yes','','[V4+ Styles]',
    'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
    'Style: W,Poppins,190,&H0000E1FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,10,4,5,40,40,0,1',
    'Style: T,Poppins,140,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,2,0,1,9,2,5,40,40,0,1',
    'Style: B,Poppins,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H000020D0,-1,0,0,0,100,100,0,0,3,18,0,7,40,40,0,1',
    'Style: H,Poppins,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,0,8,40,40,60,1','','[Events]',
    'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    cy=S.get('capY',1300);hc=S.get('hotColor','&H004A4AFF&')
    for i,s in enumerate(SH):
        if not s.get('line') or s.get('caption') is False:continue
        dd=clip(i) or D[i]*0.8;ws=s['line'].split();tot=sum(len(w)+2 for w in ws);t=T[i]+0.05
        hot={h.lower() for h in s.get('hot',[])}
        for j,w in enumerate(ws):
            d=dd*(len(w)+2)/tot;e=min(T[i+1],t+d+(0.3 if j==len(ws)-1 else 0));ww=w.strip('.,!?;:"').lower()
            c=hc if ww in hot else '&H0000E1FF&'
            txt=w.strip('.,;:"').upper()
            L.append(f'Dialogue: 1,{ts(t)},{ts(e)},W,,0,0,0,,{{\\pos(540,{cy})\\c{c}\\fscx70\\fscy70\\t(0,90,\\fscx100\\fscy100)}}{txt}');t+=d
    for i,s in enumerate(SH):
        if s.get('text'):L.append(f'Dialogue: 2,{ts(T[i]+0.1)},{ts(T[i+1]-0.05)},T,,0,0,0,,{{\\pos(540,330)\\c&H2A2AE8&\\fscx40\\fscy40\\t(0,180,\\fscx100\\fscy100)}}{s["text"]}')
        if s.get('badge'):L.append(f'Dialogue: 2,{ts(T[i]+0.4)},{ts(T[i+1])},B,,0,0,0,,{{\\pos(70,150)\\c&H3030FF&}}{s["badge"]}')
    if S.get('header'):L.append(f'Dialogue: 0,{ts(0)},{ts(DUR)},H,,0,0,0,,{S["header"]}')
    open(f'{W}/cap.ass','w').write('\n'.join(L))
GRADE={'horror':'eq=saturation=0.72:contrast=1.18:gamma=0.93,colorbalance=bs=0.09:gs=0.03:rs=-0.06:rh=0.03,vignette=PI/4.2,noise=alls=5:allf=t',
       'night':'eq=saturation=0.8:contrast=1.12:gamma=0.9,colorbalance=bs=0.12:rs=-0.05,vignette=PI/4.5',
       'sunset':'colorbalance=rs=0.12:gs=0.02:bs=-0.12:rm=0.1:bm=-0.08,eq=saturation=1.15:gamma=0.92,vignette=PI/5',
       'day':'eq=saturation=1.08:contrast=1.06,vignette=PI/5','none':'null'}
def final():
    D=json.load(open(f'{W}/durs.json')) if os.path.exists(f'{W}/durs.json') else durs()
    T=[0]
    for d in D:T.append(T[-1]+d)
    DUR=T[-1];fps=S.get('fps',12);FR=os.path.join(W,opt('--frames','fr'));pat=opt('--pattern','s%02d_%04d.png')
    mix(D,T,DUR)
    if '--music-only' in A:print('mix.wav',DUR);return
    ass(D,T,DUR);lst=open(f'{W}/vl.txt','w')
    for i,d in enumerate(D):
        n=round(d*fps);g=GRADE.get(SH[i].get('look',S.get('look','day')),'null')
        run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-start_number','0','-i',os.path.join(FR,pat.replace('%02d',f'{i:02d}').replace('%d',str(i))),
             '-vf',f'trim=end_frame={n},setpts=PTS-STARTPTS,{g},fps=30,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration=2','-t',f'{d:.3f}',
             '-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',f'{W}/v{i:02d}.mp4'])
        lst.write(f"file '{W}/v{i:02d}.mp4'\n")
    lst.close()
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{W}/vl.txt','-c','copy',f'{W}/raw.mp4'])
    out=f'{W}/{S.get("slug","out")}.mp4'
    def enc(crf):run(['ffmpeg','-v','error','-y','-i',f'{W}/raw.mp4','-i',f'{W}/mix.wav','-vf','subtitles=cap.ass','-map','0:v','-map','1:a','-c:v','libx264','-crf',str(crf),'-preset','medium','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],cwd=W)
    enc(21)
    if os.path.getsize(out)>200e6:enc(26)
    run(['ffmpeg','-v','error','-y','-i',out,'-vf',f'fps=1,scale=180:-1,tile=9x{-(-int(DUR)//9)}','-frames:v','1',f'{W}/chk.jpg'])
    r=subprocess.run(['ffmpeg','-i',out,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    print([l.split('] ')[-1] for l in r.splitlines() if 'max_volume' in l or 'mean_volume' in l]);print('OUT',out,round(DUR,2),'s',round(os.path.getsize(out)/1e6,1),'MB')
if '--split' in A:split(os.path.abspath(opt('--split')))
elif '--durs' in A:durs()
elif '--final' in A or '--music-only' in A:final()
else:print(__doc__)
````

<!-- FILE: bake.py -->
````python
# bake.py: Mixamo FBX -> joint-position json for bt retarget. usage: python3 -I bake.py -- in.fbx out.json
import bpy,sys,json,os,math
from mathutils import Vector
src=sys.argv[sys.argv.index('--')+1];out=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];act=a.animation_data.action
f0,f1=[int(x) for x in act.frame_range]
P='mixamorig:'
J=['Hips','Spine','Spine2','Neck','Head','HeadTop_End','LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot','LeftHandMiddle1','RightHandMiddle1']
fr=[]
for f in range(f0,f1+1):
    bpy.context.scene.frame_set(f);d={}
    for j in J:
        b=a.pose.bones.get(P+j)
        if b:d[j]=list(a.matrix_world@b.head)
    fr.append(d)
json.dump({'fps':30,'frames':fr},open(out,'w'))
print('baked',src,len(fr))
````
