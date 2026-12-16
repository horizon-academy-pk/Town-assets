## 3. Characters (v3 look, bt_style.py)
Cast entry keys: `skin shirt pants face acc[]` (old) + `outfit jacket jkind hair hairc shoes sole belt beltc tiec lapel pocket dressc brows cuffs hero`.
- **Winter look (bt_style, Dec 2026):** outfit `puffer` (quilted bands, collar only at the back so it never covers the face, zip, puffy sleeves); acc `beanie` (`beaniec`, `beanieb` band + pompom), `scarf` (`scarfc`, sits below the face), `mittens` (`mittc`), `earmuffs` (`muffc`); `faceScale` 1.15 = bigger face like the reference. Reference faces are hand-drawn cartoon faces: custom face PNGs (made in ChatGPT/Gemini) would be the next step up.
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
Rig facts: ~5.1 units tall, front = -Y (rz 0 faces a camera at -Y; rz 180 shows the back); Orientation is automatic (bt_orient.py, see section 0). Two characters talking: `"rz":"3q:<other id>"` plus `look` at each other.

**Sample-pack characters (bt_cast.py, Dec 3 2026, built from the user's two reference images).** Use them in a cast entry as `{"preset":"cyber"}`; the entry's own keys override the preset.
- Presets: `cyber` (neon-circuit hoodie, visor, robot arm, glowing katana), `street` (red/black puffer, backwards cap, bandana, gold chain, cat pet), `lavaknight` (lava-crack armour, horned helmet, cape, lava sword), `banana` (banana suit, rainbow pants, rubber chicken), `nerd` (cardigan, round glasses, halo, books), `zombie` (torn tee, exposed brain, brain pet), `mafia` (pinstripe suit, fedora, shades, tommy gun), `devil` (hood up, horns, TROUBLE chest text, imp pet).
- Pieces for any character:
  - outfits `cyber armor cardigan zombie`, plus `puffer` with a `yoke` colour
  - hair `mohawk` (+`hairc2`), `emo`, `messy`
  - acc `visor robotarm katana capback bandana goldchain watch backpack` (`packitems:"fireworks"`) `controller pet` (`petkind` cat|imp|brain) `hornhelm cape lavasword bananasuit chicken roundglasses halo books badge brain hoodup horns tommygun`
  - `chest:"TEXT"` prints text on the chest
  - legs `stripes:[colours]`, `ripped` (2 = thighs too), `cargo`, `pinstripe`
- A cast `pose` is the character's default pose (nerd `hold`, zombie `zstand`).
- New poses: `hold` (and `holdwalk` while moving), `carry`, `crossed`.
- Glow is capped in code: AgX turns strong emission pale pink/white, so keep emission around 2 or lower.
- Preset faces: Chill, Grr!, Red Glowing Eyes + angry brows, Xtreme Happy, Nervous, Angry Zombie, Smug, Troublemaker.

## 3d. Floating name tags (bt_label.py, Dec 9 2026)
Char key `"tag"` in a shot: `{"name":"Tom","role":"Farmer","level":"4","hidden":"Demon King. Waiting.","at":"w:farmer","hiddenAt":"w:secret","reveal":1.0,"color":"#cfe8ff","until":9}`.
- Lines: 'Tom. Farmer.' (small), 'Level 4.' (big), 'Hidden: ...' (small, own time). Army: `{"name":"HAWK","role":"Scout"}` or `"lines":["Captain Reed","Rank: Captain"]`.
- `"tag":"random"` = NPC with only 'Level N.'; shot `"crowdTags":true` tags every crowd member.
- Decode reveal: random glyphs settle left to right over `reveal` s. Billboarded to the camera, pale-blue emissive with a dark drop shadow, scaled by camera distance (small in close-ups, readable in wides).
- Tested Dec 9 (camtest): reads well in INTRO_PUSH and ECU_REVEAL. In a close-up keep the head in the lower half of the frame (ECU_REVEAL already looks at z 5.3).

## 3a. Real Roblox avatars (bt_avatar.py, Dec 3 2026) - the new default cast
User's bar: the studgang.tv-style Roblox Shorts (real avatars + real Roblox animations). Built ones replace the coded rig for named characters.
- **AVATAR RULE (user, Dec 9 2026: 'loose kapron wale nahi chahiyen, Max ki tarah kapre, premium Roblox avatar jaise'):** blocky body `"body":""` for EVERY character (no body bundles), clothes = body colours (torso/arms/legs, Max style) or a classic Shirt `@11` / Pants `@12` whose catalog name matches every keyword word, and only RIGID accessories for style: hair `@41`, hat `@8`, face acc `@42` (glasses, monocle), neck `@43` (chains, scarves), shoulder `@44`, front `@45` (vests, plate carriers), back `@46` (backpacks, capes), waist `@47`. NEVER layered clothing (64-72): it ballooned and stretched in dance01 (roblox_outfit.py now refuses it unless NO_LAYERED=0). Premium look = strong hair + 2-3 accessories + clean colours + HD drawn face.
- **Define** characters in `avatars/outfits.json`: catalog items as `keyword@assetType` (e.g. `spiky hair@41`, `gold chain@43`). Try On height must be >= 0.9.
- Roblox paints its DEFAULT teal shirt + grey pants into the body texture when an avatar has no classic shirt/pants. bt_avatar now ignores that texture and uses flat body colours whenever outfit.json has no type 2/11/12 item.
- Classic clothing search: plain keyword search with relevance first, then Clothing category variants; the item NAME must contain every keyword word (shirt/pants/top ignored). The bestselling sort returned Roblox's starter 'Denim Jacket with White Hoodie' / 'Black Jeans with White Shoes' for every keyword, so all characters wore the same clothes.
- Builds: batches of 3-5 names per run (comma separated), one run at a time (the concurrency group keeps only one pending). Each avatar has an 8-min cap; catalog 429s are the usual reason a name is skipped: just run that name again. A 20-name run hung for 2 h on Dec 9 before the cap existed.
- **Build** with Actions `roblox-avatar` (inputs `outfits`, `emotes`, `probe`). It uses the alt account cookie secret `ROBLOX_COOKIE` (account wattoo7041): never paste it in chat, never send it to the CDN. Output avatars/<name>/ (OBJ + MTL + textures). If MTLs were missing, run again with `probe=fixmtl:all` a few minutes later. Unchanged characters are skipped.
- **Use** in a cast: `{"avatar":"max"}`. Facing still comes from bt_orient. Poses map to Roblox animations via `anims/acts.json` (idle/talk -> stylish_idle, walk, run, cheer -> jumping_cheer, scared, point, shrug, laugh, applaud, wave, dance...). Per character: `"emote":"<slug>"` (whole shot on one Roblox emote, skips the acting layer), `"animSpeed"`. Everything else acts through section 3c (drawn face, act beats, look).
- **Emotes:** `kaggle/roblox_emotes.py` by keyword or `pack:<keyword>` (animation bundles) -> anims/raw/*.rbxm, read by rbxm.py and converted by bt_avatar.emote() (cache anims/<slug>.json, gitignored).
- Current avatars: snowman cast max, lily, twin_a, twin_b, danny (puffers/beanies on blocky bodies).
- Rebuilt Dec 9 under the avatar rule (blocky, colours + rigid accessories): streetboy (red cap, messy brown hair, gold chain, black backpack, red/denim colours = Jake), pinkgirl (pink long hair, pink cat-ear headphones, heart necklace = Mia), emo (black emo hair, black headphones, silver chain = Vex), police (police hat, short brown hair, navy), grandma (white hair buns + round glasses: reads young/stylish, not grandma: pick another hair for an old lady), squire (orange anime spiky hair, denim jacket + white hoodie classic shirt, black jeans). Still the OLD loose versions, rebuild before use: noob, buff, gentleman. Not built yet: the army_* and knight_* / princess / oldman entries (defined in outfits.json).
- Dec 9 (army + levels world, built by Actions roblox-avatar; check each outfit.json + a pose still before use): army_cap (multicam, NVG helmet, plate carrier, headset = Hawk), army_scout (woodland), army_radio (digital camo, boonie, backpack), army_sniper (ghillie), army_gen (officer = Captain Reed), army_rival (enemy), knight_green, knight_dark, squire. Enemies must read as the OTHER team at a glance: tan/desert camo + black helmets (B's colour coding). Our side = green camos.
- Kaggle jobs with avatars need `"extra":["avatars","anims"]` (+ `"glb"` for the lite pines of the winter sets).

## 3a2. Bikes, the toon monster, the teddy (bt_ride.py, Dec 5 2026, cycle01)
- Avatars and the acting layer work in every set, `toon_street` included (cast `{"avatar":...}` + act beats).
- **Riding:** char key `"ride":"#colour"` puts the avatar on a bike that is a child of its armature (scaled to the hip height). Legs pedal by distance travelled, wheels spin, hands stay on the bars except during a gesture beat. Moving riders face their travel direction (like glide). `"pedal":n` = extra pedalling in place, `"ease":"out"` = rolls to a stop.
- To see riders' faces they must ride TOWARD the camera (-Y) with the camera leading: tracking distance = `v*(D+0.3)*0.9` (cycle01 `mv()`); 0.62 let the riders overtake the camera (huge arms, backs).
- Props: `bike` {x,y,rz,s,c,fall,to}; `teddy` {x,y,z,rz,s,fall,at,until}; `monster` {x,y,z,rz(default faces -Y in cycle01 helper),s,to,toDur,stomp,roar:[t],mood:[[t,angry|calm|happy|sad|surprised|shy]],look,kneel:[t,dur],give:[t,dur],hold:'teddy',holdAt,dropAt,wave:[t],talk:[[t0,t1]],bike:true (giant bike, z 6.7)}. Monster ~22 units tall at s 1.
- Hand props: `prop:'teddy'` sits on the chest (UpperTorso bone) so hug/hold/armsup never cover the face; `propShow:'always'`, `propAt`, `propUntil`.
- Per-shot caption height: shot `capY` (bt_post + bt_check).
- Face `squeeze` = eyes squeezed shut in fear.
- A character looking at something BEHIND them shows the back of the head (head yaw clamps at 55): stage the camera so the target is roughly toward the camera (cycle01: Max stands beyond the teddy, camera front-left).
- Toon cameras must stay |x| < 18 (fences at 20.5, houses at 31); the ground is now 3000 wide (sky drops saw the edge).

## 3b. Dance Shorts (bt_dance.py)
- Story `"kind":"dance"`, `bpm`, `beatsPerShot`, `cast` list (avatar, emote, x, y, offset, speed, scale), `shots` with cameras group | orbit | solo | low | giant. Sunny plaza set (fountain, lamps, facades, trees).
- Local: `--still` (sheet), `--encode` (frames + music -> 1080x1920 30 fps). On Kaggle the job runs it automatically.
- dance01 (Dec 3): 9 avatars, a giant at scale 3.4, cartoon_chase_trap.mp3 at 143.6 bpm, 11 shots, v1 delivered.

## 3c. Acting (bt_act + bt_perform + bt_face, Dec 5 2026)
Why: mailbox01 v1 gave every avatar one looping Roblox animation per shot (`stylish_idle` = the same cocky stance for everyone) and the avatar's fixed face, so 0 expressions, 0 blinks, no lip movement. The old Remotion pipelines acted well because every action was timed to a word; this does the same in Blender.
- **HD faces (Dec 9 2026, default):** 768 px decal, anime-premium eyes: gradient iris (dark top to light bottom) with a ring, pupil, a big and a small catch light, bottom glow, soft lid shadow, thick upper lash line with a little wing, thin tapered brows, soft blurred blush always on. `facekit` keys still work (iris, brow, lashes, freckles, blush) plus `hd:false` for the old flat style. Heavy fringe hair (messy/emo) covers the eyes: give that character `facekit` `eyeY` 0.49 + `mouthY` 0.235. Glasses accessories cover the drawn eyes.
- **Face:** `bt_avatar.add_face` wipes the avatar's own face to plain skin and puts a drawn-face decal on the head front (bt_face: 31 expressions in `EXPR`: neutral calm happy joy excited laugh giggle proud love surprised shocked scared terrified nervous worried sad cry teary angry grumpy confused curious thinking smug sneaky determined sleepy cold awe shy bored). Every frame: expression + blinks (every 2-4 s and on every face change) + pupils toward the gaze target + lip flap from the voice while `talk`. Images are drawn with PIL (no assets) and cached in `<work>/facecache/` (opaque on skin, atomic writes for the 2 GPU processes).
  - Cast keys: `"facekit":{"iris","brow","lashes","freckles","blush"}`; `"facekit":false` keeps the Roblox face. `"eyewear":"forehead"` lifts goggles/shades that cover the eyes (Max).
- **Per character in a shot:** `face` (start expression), `look` ('cam' | char id | [x,y,z]), `talk` (true | "q" = only the quoted part of the line | [[t0,t1]]), `prop:"letter"` (letter in the hand while read/hold/post/reach), `act`: `[[when, action, face?, {look, amt}]]`. `when` = seconds | `"w:word"` | `"w:word#2"` | `"w:word-0.2"` | `"60%"`; beats land ~0.12 s before the word.
  - Word times: syllables spread over the voiced part of the clip, then anchored to the real pauses found in the wav (bt_act.words).
- **Actions** (procedural gestures, bt_perform.G): gasp handshead facepalm think shrug point wave fistpump hips cross nod shake shiver hold read present sneak slump cower jump flinch knock post reach lookaround clap tremble sigh beckon stop hug laugh cheer armsup tiphat float scratch peek proud cry hush; `keep` = change only face/look; `emote:<slug>` = a Roblox emote from anims/raw (agree, big_wave, celebrate, confused ... were added Dec 4).
  - One-shots (nod shake jump flinch fistpump post sigh tiphat) settle back by themselves. Holds last until the next beat; beats blend 0.28 s. Holds at t=0 start already in place (no group arm-raise on frame 0).
  - `point` aims at the gaze target; a target behind the character becomes an over-the-shoulder point.
  - While walking only arm/head gestures apply on top of the walk cycle.
- **Life layer (automatic):** neutral `toy_idle` base (never `stylish_idle` for acting), breathing, weight shifts, head + 25% torso turn toward the gaze target, a head 'take' on every face change, talk head-bobs, and a micro beat wherever 2 s pass with nothing new. Listeners automatically look at a character named in the line.
- Directing a whole episode: keep a `direct.py` next to the story (jobs/mailbox01/direct.py is the model). Different characters do different things on the same word; reactions go to the character the line is about.
