---
name: "pc-heads-shorts"
description: "Make funny 9:16 PC-Heads Shorts (Missing Charger cast: red villain monitor, blue cop monitor, printer witness) in a 3D room with multi-angle camera, including full-3D walking real-life stories. Use for any PC-heads episode."
---

# PC-Heads Shorts

Funny 30-40 sec vertical (720x1280, 30 fps) Shorts with the **fixed Missing Charger cast**, acted inside a **real 3D room built from downloaded CC0 models** (Kenney Furniture Kit), filmed from many camera angles. Approved episodes: "The Missing Charger" (cast origin) and "The Wi-Fi Thief" (this pipeline).

## New chat? Restore everything from GitHub first
All code + audio live in the private repo **horizon-academy-pk/town-assets**, folder `pcheads-shorts/` (with a copy of this skill as `pcheads-shorts/SKILL.md`). In a new chat: attach the repo (add_repo, access push), `git clone --depth 1 https://github.com/horizon-academy-pk/town-assets /home/claude/town-assets`, then:
```bash
P=/home/claude/town-assets/pcheads-shorts
mkdir -p ~/pcheads_ep ~/pcheads_assets/user && cp -r $P/code/* ~/pcheads_ep/ && cp -r $P/audio/* ~/pcheads_assets/user/
for f in ~/pcheads_assets/user/music/*.ogg; do ffmpeg -nostdin -v error -y -i "$f" "${f%.ogg}.wav"; done
```
then run the Setup block below (Kenney models, Meta SFX, npm three/puppeteer-core, Piper). After any code/asset/skill change, copy it back into `pcheads-shorts/` and push (`git -c push.negotiate=true push`). The Downloads zips on the user's PC are only a backup.

## LOOK + FRAMING - LOCKED (user feedback, Dec 16 2026: 'zoom or framing sahi nahi, color scheme minimalistic simple')
Overrides every older camera/colour note below where they conflict. Reference: repo `code/p3d_ginger_min/` + `code/framing.js` (before/after tested on Gingerbread House).
- **Minimal colour scheme:** flat colours only, no patterns or textures on walls/floor (no checker tiles, wallpaper, tile splash). Walls off-white `#f4f1ec` with side walls a pale tint (`#d7e6ea`), floor warm light grey `#e6e1d8`, furniture tinted near-white (`tint(o,0xf7f7f5)`), ONE soft accent per set (e.g. sage `#9fcbbb` on the main table/island). Colour comes only from the cast (red / blue faces) and the ONE story prop. Max 4-5 props in the whole room; no string lights, trees, presents or wall clutter unless the story needs them. Soft even light: Hemisphere(0xffffff,0xd8d2c8,1.7) + white sun 1.3 + exposure ~1.15, no coloured point lights. Bright and clean, never dark.
- **Framing guard on EVERY camera:** paste `code/framing.js` into body.js and render with `const c=frameGuard(camAt(tt,vs,cs),[headV,headC,...])` (head points = [x,1.27+hop,z]). It (1) pulls any character shot back so the frame shows at least 1.8 m vertical (whole monitor head + cap + chest, head ~50% of frame width, never the screen alone), (2) aims so the head sits at ~42% from the top (under the top captions, above the Shorts UI), (3) on wide/two-shots pulls back or widens the fov (up to 76 deg) until no head is half outside the frame, (4) caps dutch roll at 0.06. Prop/insert shots (no head near the target) are left alone.
- Crash zooms and fov punches stay, but the guard limits how tight they get; a punchline close-up is MCU (head + chest), never an extreme face crop. Peek every beat and check: cap and top of the monitor fully visible, nobody cut at the frame edge, a face never under the caption area.

## 3D MODE - the cast walks in a real 3D room (user approved, Dec 2026: 'Midnight Fridge Raid' v2 = 'behtreen')
User direction: stories do NOT have to be about computers. Use the cast as general characters in REAL-LIFE stories, same simple look, but moving like a proper 3D animation: walking, camera behind them, head turns, looking back over the shoulder, fast springy movement, big funny expressions. Reference code: repo `pcheads-shorts/code/p3d_fridge_test/` (cast3d.js, scene2.html = v2 reference, render.js, post2.py, lines.py, vo.py, README.md).
- **Engine = three.js in headless Chrome (not Blender)**: ~0.5 s/frame; render in two parallel jobs (`SCENE=scene2.html node render.js all fr2 0 230` and `230 459`). Server `node server.js` on port 8770 (restart it if ERR_CONNECTION_REFUSED). Folder symlinks: node_modules -> ~/pcheads_ep/node_modules, qm -> ~/pcheads_assets/qm.
- **Cast = cast3d.js** (code-built because the cast design is fixed; rooms/props are downloaded): monitor head with the screen as a live canvas texture using the same face code (lip-sync from timeline.json amps, blink), back casing with vents, CPU body with front texture (villain drive bays + spinning red fan; cop badge + tie), 3D police cap, thin black stick limbs, white mittens + sneakers, inverted-hull black outlines, toon material, screen-glow PointLight (red/blue light spill on the room). Height ~1.5 m. Props: ch.prop (right hand), ch.propL (left hand), or a free object placed each frame from hand.getWorldPosition().
- `pose(ch, st, t)` fields: x, z, heading, gait (tiptoe / sneak / walk / zombie / run, procedural legs+arms, phase from distance walked), headYaw/headPitch/headRoll, twist, lean, hop, fall (backwards -1.52), squash (squash & stretch), neck (neck-stretch take), headScale, eyePop (eyes fly out of the screen), excl ('!' pop), fan, arms {L:[shx,shz,elx], R:[...]}, armStyle (sneak/zombie/panic/cross/idle), fx {hearts, sweat, zzz, smoke: [t0,t1]}, crumbs, screen (screen-gag callback).
- Faces: the old ones + `love` (heart eyes, big smile), `raise` (cop one eyebrow up), `chew` (wobbly mouth + crumbs), `sleep`, `dizzy`, `shock` (huge round eyes), `glitch`.
- Rooms: Quaternius house_interior_pack via `https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/HEAD/public/glb/house_interior_pack/<Name>.glb` (QM auto-fit), plus code-built props that must move (fridge with hinged door, interior light, shelves, cake). Rigged CC0 humans with Walk/Run/Jump/Punch clips are in the same repo (platformer_game_pack/Character.glb, cyberpunk_pack/Character.glb) for background extras.
- **Animation = fast and springy (user: tez movement, funny expressions)**: every reaction uses spring()/springs() with overshoot (w 30-40), never a slow smoothstep: snap head turns, door opens with a springy swing and slams with a bounce, hops with squash on landing (pulse()). Beats that work: startled hop + eye-pop + snap look-back over the shoulder at a floor creak; casual glance at the cop, look away, then DOUBLE TAKE (neck stretch, eyes fly out, '!' pop, fan smokes, sweat); heart eyes + floating hearts at food; panic = sweat drops + fan smoke + shaking arms; sleepwalking = Zzz + zombie arms; bonk -> headScale wobble -> falls backwards with a bounce, legs kicking, stars; a prop flies in an arc and lands in the other character's hand while he doesn't even look.
- **Camera (always moving)**: follow from behind over the shoulder with step bob; crash zoom (fov spring -8..-12, limited by frameGuard) on look-backs and reveals; low front tracking with slight dutch; POV from inside an object (fridge cam); wide reveal where a door hides a character, then crash zoom on him; 3/4 close-ups rotated ~0.85 rad off the facing line so the other character never blocks; slight dutch on panic (max 0.06); handheld noise hh(t, 0.004-0.01); whip pans across 2-3 cuts (yaw 0.9 over 0.1 s each side + ~110 px horizontal motion blur in post); shake on hits; worm's-eye low angle for the final gag. Never put the camera on the line between two characters facing each other (it ends up inside one), and avoid pure side views (the monitor is thin, the face disappears).
- Peek every beat before the full render (`SCENE=scene2.html node render.js peek t1 t2 ...` -> peek/p_t.png, tile with ffmpeg): face readable, nobody blocks the reveal, no door swinging into the lens, no camera inside a body.
- Post (post2.py): 1-2 word captions at the top, cut flashes, whip blur, speed lines on reveals, impact frame on the bonk, time stamp ('3:00 AM'), freeze card (comment bait 'WHO'S WORSE?'), fade. Mix: ducked music beds, real SFX (floor creak, car door = fridge, magic spell = fridge light, record scratch on the reveal, face stretch on eye-pop, metal thunk + ringing hit on the bonk), synth munch and snore.
- Real 3D episodes still follow the LENGTH rule (30-40 s), ElevenLabs voices after the user's okay, upload kit + thumbnail prompt. The fridge test was 15 s with Piper.
- 3D real-life premise bank: mom checks your phone, sneaking in late past a sleeping parent, gym day 1, exam cheating, online order vs what arrived, borrowed money 'next week', hide-and-seek, chase through the house, nature-documentary parody ('the wild villain at 3 AM'), CCTV/bodycam footage, mockumentary confessional cam, heist on the cop's donut, dance trend with a lag. Done: **Midnight Fridge Raid** ('When You Raid the Fridge at 3 AM', Dec 2026, 37 s, ElevenLabs Nib + Adam, repo `code/p3d_fridge_raid/` = newest 3D episode reference): tiptoe follow -> floor creak, eye-pop, look back '...nobody heard that.' -> fridge POV with TARGET: CAKE lock-on screen gag -> heart eyes 'Hello... gorgeous.' -> door slam reveals the cop (mug) -> casual 'Hey.' -> double take 'AAAH!' -> 'Midnight snack?' -> 'I was just checking if the light turns off!' (cake hidden behind his back) -> 'It does. I checked. Twice.' -> '...' screen + crickets -> 'I'm... SLEEPWALKING!' -> zombie walk into the cop, bonk, cake flies into the cop's hand -> '3 SECONDS LATER' card -> 'I'm a computer... downloading DESSERT' (download bar) -> 'Download failed.' + bite -> DOWNLOAD FAILED + sad trombone -> 'You said you checked TWICE!' -> 'Yeah. This is three.' (chewing) -> freeze 'WHO'S WORSE?'.
- **Christmas Lights (Dec 10 2026, 38 s, Golubhai + Adam, repo `code/p3d_xmas_lights/` = newest 3D reference, BRIGHT daytime living room):** reusable light-string kit (makeString/setString: tube + bulbs + additive glow sprites, modes off/on/RGB-cycle/flicker, drawRange grows a wrap), burrito-wrapped villain hops, floor cord rebuilt per frame to a plug, star popping on the head, bare tree + falling bauble on crickets, sepia 'LAST YEAR' flashback in post (cairo HSL_SATURATION + MULTIPLY), BSOD screen gag on the final glitch. Two-shot of both characters in 9:16 = camera in a front corner (e.g. (0.35,1.25,-0.3)) so they sit 20 deg apart. Cop close-ups: camera on the cop->villain side (copCam angle) and cop headYaw x0.6 toward the villain, or the monitor goes edge-on.
- **Gingerbread House (Dec 15 2026, 36 s, Golubhai + Adam, repo `code/p3d_ginger/` = newest 3D reference, bright Christmas kitchen):** gingerbread house kit (ExtrudeGeometry gables, scalloped bite shapes, slab prop in the villain's hand then dropped), gingerbread-man witness, icing running gag on the screen, callback ending ('It's open-plan.'). 9:16 two-shot lesson: keep the pair ~1.1 m apart, camera ~2.3 m back, fov 60. Cost: villain 364 + cop 185 credits.
- ElevenLabs credits (Dec 10): ~215 left on the free plan after this episode, reset around Dec 22. One more 3D episode needs ~550: check account_get_usage first and offer Piper or a top-up if short.
- **3D episode workflow (works):** write the script -> ElevenLabs okay -> one take per character (villain ~380 credits, cop ~130) -> download the mp3s from creative_get_flow_run_status media[].url, split with `split.py` using spans from media[].words (first tag start -> last word end) + `squeeze.py` -> `lines3.py` builds timeline3.json with NAMED beat times (T.creak, T.D, T.bonk...) from the real line lengths (TEMPO 1.1) -> scene3_body.js references only those names, so new voices re-time everything automatically -> peek every beat -> 3 parallel render jobs (~7 min for 37 s) -> post3.py. Start `node server.js` inside the same command as the render (background servers die between turns). Twinkling stars/sprites with depthTest false cover screen gags: hide them while a screen gag shows.

## Fixed cast (never redesign, never swap for stick figures/blocky people)
- **Villain (`vil`)**: black monitor head with a cracked top-right corner, RED glowing line face, black CPU-tower body with 2 drive bays + red-bladed fan (spins fast when nervous), thin black stick arms with white mitten hands. Sneaky, overconfident, panics and glitches ("AGH-") when caught.
- **Cop (`cop`)**: monitor head with BLUE glowing face + glowing blue moustache, navy police cap with gold badge, navy CPU body with gold badge and blue tie. Deadpan, sarcastic, always wins.
- **Printer (witness)**: white printer with a tiny green line face; never speaks, only beeps and prints evidence.
- Expressions: `stern, sus, smug, smirk, deadpan, shock, angry, panic, glitch`. Mouths open with the voice amplitude (lip-sync). Blinks every ~3 s. Villain sweats in `panic`.
- The villain's whole screen can show a gag instead of a face (`extra['screen']`, e.g. "POLICE_WIFI_5G", battery 100%).

## Episode formula (fast, loud, funny - never normal conversation)
1. Hook in the first second: cop slams the table and accuses (camera shake + punch SFX).
2. Villain denies with an absurd excuse.
3. Cop exposes it -> full-screen INSERT of the evidence (villain's screen / a meter / battery) with a ding.
4. Escalating ping-pong of 2-4 short lines; each line its own shot. Keywords in captions yellow + bigger.
5. Printer witness prints EVIDENCE (insert: paper slides out of printer, red "EVIDENCE" stamp).
6. Twist line from the cop ("That's OUR password.").
7. Villain glitches "AGH-": screen glitch, lights flicker, shake, zap + error SFX. Optional extra twist/loop at the end.
- Lines are short and punchy, written in CAPS where they shout. Original jokes only; tech/office/everyday-life themes (Wi-Fi, charger, updates, printer jams, passwords, low battery, RAM, cookies, captcha...).

## LENGTH RULE - LOCKED (user decision, Dec 2026; overrides every older timing rule)
**Every Cop-vs-Villain Short is 30-40 s. Never longer** (the user: longer Shorts don't get watched; earlier 24 s was too short and 59 s too long). Pack the jokes tight instead of adding more: a laugh or new gag every ~3 s, no dead air, no long holds. Write ~13-17 short lines (each <= 2.5 s, each a new shot) plus 2-3 inserts and 3-4 silent reaction beats. Run `python3 episode.py tl` before rendering and cut lines until TOTAL is 30-40 s (ElevenLabs v3 at TEMPO 1.2 runs ~10% shorter than Piper).
How to stay funny in 30-40 s:
1. **Running visual gag** that contradicts the villain's words the whole time (e.g. RAM sticks taped on his head as 'antennas', donut sprinkles on his face), drawn with `extra['overlay']` (pcheads_lib calls it right after the face).
2. **Exactly 3 escalating excuses** (rule of three), each a quick full-screen insert (1.5-2.0 s) with its own fake-UI punchline (keycaps pressed by a mitten -> OS popup / error / Task Manager / loading bar). The third one is the absurd punchline.
3. **One callback**: set something up early and pay it off in the last line (e.g. 'Sounds like a YOU problem.' flipped back on the villain).
4. **Printer**: one beat only (lie-beep OR jam), then it prints the EVIDENCE.
5. **Ending**: evidence -> villain 'AGH-' glitch -> ONE button line -> freeze-frame meme card + stinger + fade. A mid-video twist only if it fits in ~3 s.
- Cop-vs-Villain episodes use the ElevenLabs voices in 'COMEDY ENGINE' (Adam/Callum retired). Ask for the ElevenLabs okay BEFORE rendering. Delivering with Piper voices confused the user ('why did the sound change?').

## COMEDY ENGINE - MAXIMUM HUMOUR - LOCKED (user decision, Dec 2026) - applies to EVERY video, Cop-vs-Villain AND Podcast
The user sent a reference Short (flat 2D monitor-head cop interrogates a red-faced villain, 21 s: wordplay 'the Nunya bank' -> 'Nunya BUSINESS! HAHAHA', the villain's screen keeps turning into gags (settings menu, game loading screen, game screenshot), extreme face close-ups, 1-2 word captions, wild pitch swings, screaming ending). He judged Callum/Adam 'not at that level'. Every episode must be FUNNIER than that reference. This section overrides softer rules elsewhere.

### 1. Voices - LOCKED (user decision, Dec 9 2026). Never ask the user to pick voices again.
- **Villain / criminal = 'Golubhai - Desi Animated Villain' (IpjVUnWI9PeQvJQWFqup)**, model eleven_v3. The user sent his Leftover Pizza video and said: use THIS criminal voice from now on. Identified by a test line against the old pizza villain lines (audio/voice/ep_pizza/v*.wav): MFCC timbre distance 1.27 vs 1.82 for 'Golubhai - Fun Animated Cartoon Hero' (pe9sWdzrBDt7ta7LatPr, NOT this one). Panicky lines sit around F0 240-290 Hz. Use the comedy tags ([panicking], [screaming], [giggles], [maniacal laughter], [voice cracking], [whispering]). Always check the id with creative_list_voices before generating.
- Replaced villain voices: Nib - Mischievous Goblin (orASQhpwBqekbsFnmI9m, used for Midnight Fridge Raid), 'PC Heads Villain' (youluY9AfNg8ii5KjO9H, no longer resolves).
- **Cop = 'Adam - Dark and Tough' (IRHApOXLvnW57QJPQH2P)** with [deadpan] / [smug] / [sighs] tags and [shouting] only on the opening accusation.
- Podcast: Blaze (loud, loses) = **Quibble - Silly & Wacky** (8BzjalMgEzfm9kp80AYY; the old id Pc8v3DjQV7T6YEsmz5IE no longer resolves); Bloxy (deadpan, wins) = Adam (IRHApOXLvnW57QJPQH2P).
- Retired: Callum (N2lVS1w4EtoT3dr4eOWO); Axel (the Leftover Pizza cop).
- One generation per character per episode (all lines separated by blank lines). creative_get_flow_run_status returns media[].words with timings: cut each line from its first [tag] start to its last word end + 0.05 s (keep giggle/laugh/cough tags inside the line), squeeze silences > 0.25 s to 0.14 s, download the mp3 with curl from media[].url. Pick TEMPO 1.0-1.3 so the total lands at 30-40 s, lowest that fits.

### 2. Vocal comedy (v3 tags in EVERY episode, at least 5 per episode)
- Villain cackle [maniacal laughter] when he thinks he has won, breaking into [coughing] mid-laugh.
- Smug [giggles] after a lie; innocent whistling/humming to look casual.
- Whisper -> scream jump inside one line ([whispering] ... [screaming]); a scream that ends as a tiny squeak.
- [voice cracking] when caught; fake [crying] to get sympathy, then instantly normal.
- Panic gibberish ('wait-wait-wait-I-can-ex-'), mouth sound effects ('pew pew', 'beep boop'), a sung line for the absurd excuse.
- The deadpan side gets ONE dry [chuckles] 'heh.' or a long flat [sighs], never more.
- Tags: [shouting], [screaming], [whispering], [panicking], [deadpan], [smug], [giggles], [maniacal laughter], [laughs], [coughing], [sighs], [crying], [voice cracking], [gasps].

### 3. Writing rules (joke density beats everything)
- **Audience = ENGLISH (UK/USA), LOCKED (Dec 2026):** no desi foods, words or situations (no biryani, boti, chai...). Universal situations only.
- **Comment bait (user goal: people must comment):** build the ending around a debate the viewer takes a side on (e.g. the cop turns out guilty too -> freeze card 'WHO'S WORSE?' + 'comment: X or Y'); the title, description and pinned comment ask the same question ('Team MILK or Team JUICE?'). No emoji inside cairo text (Poppins has none).
- **Story = real life, twist = computer** (user decision, Dec 2026; Light vs Dark Mode got 6k TikTok views). Pick everyday situations everyone knows (food stolen from the fridge, empty carton put back, cheating in an exam, mom checks your phone, late again with a 'traffic' excuse, gym day 1, online order vs what arrived, borrowed money 'next week', fake sick leave, roommate fights) and land every joke through the computer bodies (screen shows the truth, browser history, battery, low storage, loading bars, error popups, printer evidence). Tech-only premises are now the exception.
- A laugh every 2-3 s. Every line is either a setup or a punchline; a line that is neither gets cut.
- Write 3 alternative punchlines for every beat and keep the funniest; the obvious first idea is never used.
- Tools in every script: **said vs shown** (villain says X, his screen shows Y), **rule of three** (normal -> bigger -> absurd), **wordplay/pun with a fast payoff** (like 'Nunya bank' -> 'Nunya BUSINESS'), **literal computer logic**, **escalation** (each excuse makes it worse), **callback** (early line flipped at the end), **fake-out double twist** (villain seems to win, then loses harder), **deadpan understatement** after chaos, **interruptions** (cut-off lines).
- The villain is confidently stupid; the cop is calm and always one step ahead. Contrast = comedy.

### 4. Visual comedy
- The villain's screen turns into a gag at least 3 times per episode (popup, loading bar, game screen, 'Low battery', browser history, a meme face).
- Punchline close-ups = MCU (whole head + cap + chest, head ~50% of frame width, see LOOK + FRAMING); snap zoom + speed lines on every reveal.
- Exaggerated expressions: eyes pop huge, mouth drops off the screen, fan spins until smoke comes out, sweat flood, steam from the cop when angry.
- One running visual gag that contradicts what the villain says, visible the whole time.
- One cutaway per episode ('MEANWHILE...', '3 HOURS LATER', sepia flashback), 1-1.5 s.
- Captions: 1-2 words at a time, top of frame (y 250), 74 px / keywords 92 px yellow, pop-in (caption() in code/ep_milk/episode.py).

### 5. Sound comedy
- Cartoon SFX on EVERY physical action and EVERY punchline: boing, bonk, slap, slide whistle, record scratch, zoom whoosh, rimshot.
- Silence gags: 1 s of crickets after a terrible excuse; a sad trombone 'wah-wah' on the villain's loss. Crickets and sad trombone are currently synthesized (audio/sfx/synth_crickets.wav, synth_sad_trombone.wav); replace them with real YouTube Audio Library downloads when the user provides them.
- Music cut dead on the biggest punchline (record scratch), then back in.

### 6. Humour check before rendering (mandatory, besides the quality check)
Count in the script: at least 10 punchlines/gags in 30-40 s, at least 5 vocal-comedy tags, 3 screen gags, 1 cutaway, 1 callback, 1 surprise ending the viewer does not see coming. Ask: 'Is this funnier than the reference Short?' If not, rewrite the weakest beats before spending any ElevenLabs credits.

## Top-creator standard (BlobbyClips-level) - applies to EVERY episode
Reference channel: @BlobbyClips (~2.9M subs, ~6B views, 30+ animators, ~40 uploads a month; animated objects with faces + limbs, relatable everyday comedy). Copy the CRAFT, never their jokes or characters.
1. **Relatable premise first.** Every episode = one everyday tech pain everyone has felt. Write the title BEFORE the script: relatable line + 2 emojis, <= 50 chars ("When You Steal the Police Wi-Fi 😭😭", "What Updating Your PC Is Like 🤣🤣"). If the title isn't instantly relatable, change the idea.
2. **Frame 0 is already action.** No establishing shot, no silence, no intro. First frame = mid-slam / mid-scream / screen gag, first word by 0.3 s, and the first line states the conflict (curiosity gap: "WHERE is my Wi-Fi?!").
3. **Rule of three.** Excuse 1 (normal) -> excuse 2 (bigger) -> excuse 3 (absurd) = punchline. After the punchline only ONE button line (<= 1.5 s), never an explanation.
4. **Reaction shots sell the joke.** After every punchline cut to the OTHER character's silent close-up for 0.4-0.7 s (deadpan stare, '...' dots, sweat drop, fan spinning up). Use a `dict(act='react', who=..., ex=..., icon=..., d=0.6)` beat.
5. **Re-hook every 3-5 s**: a new visual event (insert gag, zoom punch, reaction icon, speed lines, freeze-frame, prop) so the retention curve never goes flat.
6. **Clean punchline ending (user feedback, Nov 2026: a line cut mid-word at the end looks like a broken video, never do it).** Every line plays in full. End on the punchline, then a short payoff: a freeze-frame meme card + record scratch, or a silent reaction push-in on the loser ('...' dots, sweat), plus a comedy stinger (MUSCStngr_BanjoHumorous_OS_01/02) 0.3-0.5 s in. Hold 1.5-2 s, then a 0.25 s fade to black and a 0.3-0.4 s audio fade. No 'thanks for watching', no end card.
7. **Tight pace.** 30-40 s total (see the LENGTH rule), average shot 1.2-2.0 s, 0-0.06 s between lines; shouts may cut the other character off (start the next line 0.1 s over a cut-off "I can expl-").
8. **One meme beat per episode** (rotate): freeze-frame + record-scratch "YEP. THAT'S ME." (`freeze_label`); smash-cut card "3 HOURS LATER"; "MEANWHILE..." cut to the printer; gag on the villain's screen; fake loading bar; "ERROR 404: EXCUSE NOT FOUND".
9. **Faces read on a phone.** In close-ups the whole monitor head + cap is visible and fills ~45-55% of frame width (never cropped); the speaker's expression changes every line (never the same expression twice in a row).
10. **Brand = characters.** Recurring catchphrases (cop: "Nice try." / villain: "I can explain-"), the printer always holds the evidence, same caption style every episode. Viewers subscribe for the cast.

Premise bank (original, pick unused ones and add new): PC updating at 2 AM (stuck at 1% for 6 hours); villain fails the captcha ("You ARE a robot."); 'Low storage' with 40,000 screenshots; villain ate the website cookies; villain 'downloaded more RAM'; villain tries Ctrl+Z on the crime; incognito mode = 'invisible to police'; password is 'password123'; reply-all disaster; 9,999 unread notifications; villain pairs to the cop's Bluetooth headphones; autocorrect turns the alibi into a confession; villain stole Caps Lock (now everything he says is SHOUTING); 'Are you still watching?' at 4 AM; villain hides in the Recycle Bin. Keep a list of done premises in this skill and never repeat one.
**TikTok-sound episodes (user request, Nov 2026):** when the user wants people to make TikTok videos on the voice, make the first 8-12 s a reusable 'sound': 5-6 short generic lines that fit ANY 'caught' situation (not tech-specific), built on the cast catchphrases ('I can explain-' / 'Nice try.'), with NO music bed in that part (start music on the first act-2 beat with a `music=True` flag) and a stinger at the end. Then run the normal 30-40 s episode (the sound counts inside the 40 s) and pay the sound off with a flipped callback at the end. In the delivery, tell the user to upload the 0-9 s part as a separate original TikTok sound.
**Splitting ElevenLabs takes:** silence-gap splitting is unreliable for v3 (pauses inside lines). Run creative_transcribe_audio with connect_from = the speech node (0 credits) and cut each line from its first word start - 0.1 s to its last word end + 0.12 s.
**Christmas series (Dec 2026):** plan + status in `pcheads-shorts/CHRISTMAS_SLATE.md`. User rule: before Christmas make only PREPARATION topics (decorating, lights, shopping, advent calendar, naughty list, Secret Santa, wrapping); Christmas-DAY topics (opening presents, dinner, leftovers) only on Dec 24-26. Make 2 Shorts per request unless he asks for more. Set = `code/xmas.html` (police room + glowing tree, string lights, wreath, stockings, presents, snowy windows), render with `node drive2.js cams.json fr xmas.html`. Music bed = `audio/music/jingle_bells_bed.ogg` (synth Jingle Bells, public-domain melody, `code/xmas_music.py`). Reference code: `code/ep_xmas_naughty/` (BEATS with per-beat `lst` listener expression, generic `INSERTS` dict, running gag via `extra['overlay']` that screen gags also redraw). Split ElevenLabs takes with `split.py` (spans from media[].words) then `squeeze.py`. A running-gag prop that a punchline names (e.g. the halo's STICK) must be thick and high-contrast, check it in a close-up peek. Done: Opened Presents Early (ep_xmas_early, HOLD for Dec 24-25), Hacked Santa's Naughty List (ep_xmas_naughty, 39 s), Ate the Whole Advent Calendar (ep_xmas_advent, 40 s, chocolate-face running gag via choco(c, full) - screen gags use full=False so the smears never cover gag text), Real vs Fake Tree podcast (podcast_tree, 38 s).
**Christmas podcast studio:** `code/podcast_tree/scene.html` (decorated tree back-right, string lights, mini pine on the table, tree icon + 'THE XMAS DEBATE' screen). Serve it by symlinking it into the folder the server runs from (e.g. `tree.html`) and `node drive2.js cams.json fr tree.html`. Running gag `needles()` (pine needles stuck on Blaze + always shedding; a `shed=True` beat makes them all fall). Podcast BEATS accept `hold` (sec after the line) so an `ins=` insert under a short line has time to finish. Cop episodes accept `ex2=(sec, expr)` (expression switch mid-line).
**ElevenLabs account (Dec 7 2026): FREE tier, 10,000 credits/month.** Two episodes (4 takes) cost ~1,450 credits. Free plan = no commercial licence: tell the user, and keep 'Voices: ElevenLabs (elevenlabs.io)' in the description.
**Workflow that works (Dec 7):** write both scripts, ask the ElevenLabs okay ONCE with both scripts in one AskUserQuestion, generate all 4 takes in parallel, then build/render both episodes in parallel (two drive2.js runs at once are fine). If `tl` is over 40 s: raise TEMPO (up to 1.3), drop the weakest line, put inserts under lines (`ins=`), shorten react beats to 0.5-0.6 s.
**Done premises:** Leftover Pizza ('When Someone Eats Your Leftover Pizza', Dec 2026, code/ep_pizza: cheese on screen, 'the CAT ate it' / 'We don't have a cat', browser history GUILTY, pepperoni flies onto the cop's cap, CCTV head in pizza box, 'I saved you... the CRUST.' -> 'YEP. CRUST ISSUES.', 40 s), Empty Milk ('When Someone Puts the Empty Milk Back', Dec 2026, code/ep_milk = newest reference: milk moustache running gag, 'ONE drop left... for LATER', MILK_SCHEDULE.xlsx EXPIRES 2019, 'that's VINTAGE' cackle, fridge-cam EVIDENCE, PAGE 2 shows the cop drinking one sip of juice, 'that's different.' / 'HOW?!' / 'I'm the POLICE.' -> freeze 'WHO'S WORSE?', 33 s), Caps Lock (script + visuals only in code/ep_caps, never voiced), Missing Charger, Wi-Fi Thief, Download More RAM ('When You Download More RAM', Dec 2026, repo code/ep_ram/episode.py, 59 s Piper version = too long, the reason for the 30-40 s lock: cop LAGS (buffering spinner overlay mid-line via extra_cop + buf), RAM sticks taped on the villain's head as 'ANTENNAS'; excuses download (FREE_RAM.exe '47 viruses' SCAMMED) / 'Chrome GAVE it to me' (Task Manager 'ALL OF IT') / the CLOUD -> 'someone ELSE'S computer' -> 'Exactly. YOURS.' -> '...wait.'; cop freezes '(Not Responding)', villain tiptoes off (vdx) -> 'Nice try.'; printer lie-beep, PAPER JAM, SLAP!, transcript EVIDENCE; RAM flies back (ramfly), villain now lags, callback 'Sounds like a YOU problem.' -> freeze 'YEP. KARMA LOADED.'). ep_ram/episode.py is the newest reference code (extra_cop overlays, vdx sneaking, sfx_end, prnbeep/ramfly scene beats), Download More RAM ('When You Download More RAM', Dec 2026, repo code/ep_ram/episode.py: cop LAGS all episode (buffering spinner overlay mid-line via extra_cop + buf), RAM sticks taped on the villain's head as 'ANTENNAS' (running gag, 5th stick pops up mid-video); excuses download (FREE RAM site -> FREE_RAM.exe '47 viruses' SCAMMED) / 'Chrome GAVE it to me' (Task Manager 'ALL OF IT') / the CLOUD (cable to COP'S PC) -> 'someone ELSE'S computer' -> 'Exactly. YOURS.' -> '...wait.'; mid twist: cop freezes '(Not Responding)', villain tiptoes off (vdx anchor shift) -> 'Nice try.'; printer lie-beep, PAPER JAM, SLAP!, transcript EVIDENCE; RAM sticks fly back (ramfly), villain now lags, callback 'Sounds like a YOU problem.' -> freeze 'YEP. KARMA LOADED.'; 59 s). ep_ram/episode.py is the newest reference (extra_cop overlays, vdx sneaking, sfx_end, prnbeep/ramfly scene beats), Recycle Bin ('When You Get Caught & Say "I Can Explain"', Nov 2026, repo code/ep_bin/episode.py: TikTok-sound opening 'WHERE. WERE. YOU.' -> 'I can explain-' -> 'Nice try.' -> 'I didn't even SAY anything!' -> 'Your face did.' -> 'my face is a SCREEN.'; folders peeking out of his screen as the running gag; defrag / airplane mode / printer jam / incognito / Recycle Bin inserts; 'Nice try. I emptied the bin.' -> cop glitch -> 'I printed it ALREADY.' -> freeze 'YEP. PAPER BEATS DELETE.'), Recycle Bin ('When You Get Caught & Say "I Can Explain"', Nov 2026, repo code/ep_bin/episode.py: TikTok-sound opening 'WHERE. WERE. YOU.' -> 'I can explain-' -> 'Nice try.' -> 'I didn't even SAY anything!' -> 'Your face did.' -> 'my face is a SCREEN.'; folders peeking out of his screen as the running gag; defrag / airplane mode / printer jam / incognito / Recycle Bin inserts; 'Nice try. I emptied the bin.' -> cop glitch -> 'I printed it ALREADY.' -> freeze 'YEP. PAPER BEATS DELETE.'), Captcha ('When the Captcha Says You're a Robot', Nov 2026: 3 failed captchas -> printer 'RESULT: COMPUTER' -> 'You have a cooling FAN' -> '...so do YOU' -> freeze 'YEP. WE'RE BOTH COMPUTERS' + banjo stinger), Ctrl+Z ('When You Try to Ctrl+Z Your Mistakes', Nov 2026, repo code/ep_ctrlz/episode.py: villain ate the cop's donut -> Ctrl+Z insert 'ERROR: Donut digested' -> Ctrl+Alt+Delete Task Manager insert (Guilt.exe Not responding, ACCESS DENIED) -> 'Nice try.' -> Alt+F4 on himself ('Shutting down...' screen gag) -> printer AUTOSAVE evidence -> 'CTRL+S. Saved. FOREVER.' -> AGH- -> freeze 'YEP. AUTOSAVE SNITCHED.'; v2 = 38 s with ElevenLabs, sprinkles + frosting on the villain's face while he says 'What donut?' / 'That's... my SCREENSAVER.', and the callback 'I can see your POWER LIGHT.' -> from the shut-down screen: '...no you can't.'). Escalating keyboard-shortcut inserts (giant keycaps pressed by a mitten, then a fake OS window) work well as the rule-of-three beats. Piper test voices: use TEMPO 1.05 (not 1.18, Piper lines are already fast). Camera fixes found: COP_LOW from (3.25, 0.45, -0.85) at head y 0.92 (the old one cut the cap); for two-shots use fov 60 from z -0.3 (TWO = (3.0, 1.15, -0.3) -> (3.0, 1.1, -0.45) looking at (3.0, 0.72, -2.8)); at fov 50 the villain gets cut on the left. ElevenLabs v3 TEMPO 1.2. **Done podcast topics:** Snooze vs One Alarm ('When Your Friend Snoozes 14 Alarms', Dec 2026, repo code/podcast_snooze/ = newest podcast reference, 38.9 s, ElevenLabs Quibble + Adam, real-life topic + computer twist: Blaze wears a striped NIGHTCAP (podlib extra['nightcap']) with Zzz floating off him all episode (zzz()); 'SNOOZE is SELF-CARE!' -> 'You have FOURTEEN alarms.' -> 'It's ONE alarm... with FRIENDS!' -> 'Read their names.' -> alarm-list insert (Wake up :) / WAKE UP / please / I'm begging you / YOU'RE FIRED) -> Blaze's screen = SNOOZE button x15 -> 'Five more minutes is... SCIENCE!' (whisper->scream) -> 'It's two PM.' -> screen WAKING UP 3% + crickets -> 'I'm a COMPUTER! I need to BOOT!' -> 'You hit remind me later' (update popup clicked 847 times, insert under the line) -> cackle+cough 'I'll NEVER restart!' -> MEANWHILE, AT WORK (empty desk, cobweb, tumbleweed, music cut dead) -> boss text 'You can snooze FOREVER now.' FIRED -> AGH- -> 'How many alarms do YOU set?' 'One.' 'For WHAT time?!' 'Noon. Self-care.' (callback) -> Blaze SLEEP MODE -> freeze 'WHO'S WORSE?' / 'TEAM SNOOZE or TEAM NOON?'; alarm bell = audio/sfx/synth_alarm_bell.wav), Dark Mode vs Light Mode (Dec 2026, code/ep_dark), Cats vs Dogs (code/ep_pets), GTA 6 vs Roblox, iPhone vs Android (storage-full parking-spot photos, green bubble, 'It's the SAME charger now', SWITCHING SIDES loading bar on Blaze's screen, ends on Blaze's '...' push-in), Pineapple on Pizza ('When You Defend Pineapple on Pizza', Dec 2026, repo code/podcast_pizza/, 34.8 s, ElevenLabs: 'MASTERPIECE!' -> 'It's fruit. On bread. With cheese.' -> 'So is CHEESECAKE!'; sweet & salty BALANCE scale insert crashes -> 'ketchup on ice cream?' / '...don't tempt me.'; 'Italians are JEALOUS!' -> ITALY chat '1,000,000 nonnas are typing'; 'basically a SALAD!' -> nutrition label REGRET 100% / NOT A SALAD; 'My MOM!' -> 'who raised you like this??' + 'Mom left the chat.' -> AGH- -> 'Fine. One pepperoni... extra pineapple.' -> freeze 'YEP. NO CURE.').
**Podcast topics = real-life hit debates, not only tech (user request, Dec 2026):** food fights (chai vs coffee, biryani vs pulao), cats vs dogs, morning vs night person, etc. Per topic, change the back screen in scene.html (a drawn icon + 'THE FOOD DEBATE'; never big words there, they clash with the captions in wide shots) and put a code-built topic prop on the coffee table (pizza in podcast_pizza/scene.html). Inserts can run UNDER the other host's line (`ins='name', pre=0.3`) to save 1.5-2 s each and stay inside 30-40 s.
**ElevenLabs split (works best, Dec 2026):** creative_get_flow_run_status media[].words gives per-word times incl. the [tags]; cut each line at the middle of the longest quiet run (RMS < 0.01, 20 ms frames) between one line's last word and the next line's first tag, then trim + squeeze pauses > 0.25 s to 0.14 s. Cost per take: ~225 credits (Adam, 7 short lines) + ~341 (Quibble, 8 lines).
**Re-rendering a few shots:** render only the changed frames into a new folder (cams_fix.json) and os.replace them over fr/ instead of deleting frame folders.
**ElevenLabs split (older note):** scribe word times put the [tag] over the first sound; cut by the RMS envelope (0.05 s steps) and compress inner pauses > 0.38 s to 0.28 s. A v3 [panicking] tag can come out as a gasp before 'AGH-'.
**Code backup:** the user's PC holds `Downloads\pcheads_code.zip` (pcheads_lib.py, pcheads_fx.py, server.js, drive.js, drive2.js = drive.js with the page as 3rd arg, the police-room scene.html, `ep_captcha/episode.py` = reference Cop-vs-Villain episode with captcha/evidence/fan inserts, react beats, freeze ending, loudness-matched mix; `podcast/` = podcast scene.html + podlib.py + episode.py). Stage and unzip it into ~/pcheads_ep at session start, then copy an episode.py and change BEATS/inserts. Re-commit the zip after any code change.

## Format 2: Podcast Debate (approved: "GTA 6 vs Roblox", 20 s)
Two NEW hosts with LEGS, seated face-to-face in armchairs, debating any versus topic (GTA 6 vs Roblox, iPhone vs Android, PC vs console, tea vs coffee...). Project folder ~/podcast (scene.html, podlib.py, episode.py, drive.js, server.js on port 8767).
- **Blaze** (`gta`, pro side): orange glowing face with shades, backwards red cap, dark red body, gold chain. Loud, overconfident, loses.
- **Bloxy** (`rbx`, con side): green blocky pixel-square eyes, teal-blue body with square badge. Deadpan, sarcastic, wins.
- Both wear headphones and white sneakers. No real game logos anywhere, names only in captions.
- Seated pose: draw the upper body as a billboard at the projected hip (chair x -/+0.08, seat y 0.40, z -3.4), scaled `ppu*0.9/540`, with `bx=0.72` (narrow body) and `faceoff=38*dir` (3/4 turn toward the other host). Legs come from projected 3D points via `legs3d`: hip -> knee (x +0.27*dir, y 0.46) -> foot on the floor (x +0.33*dir, y 0), so they always sit properly in the chair.
- Set (user assets in ~/pcheads_assets/user): Office Pack `Couch Small/Couch_Small1.fbx` x2 at x 2.3 (ry +90deg) and 3.7 (ry -90deg), width 0.85; `Coffee Table/model.obj` in the middle, height 0.42; podcast mic = `TIME_HOTEL_3.09_by_S./model.obj` (Blue-Yeti style), height 0.26, on the table facing each host; `Rug Round` 2.4 wide; bookshelf, plants, floor lamp, dual monitors at the back; acoustic foam wall, pink/blue LED strips, an ON AIR neon and a 'VS / THE GAME DEBATE' screen built in code. scene.html loads .fbx/.obj/.glb with one helper (FBXLoader, OBJLoader+MTLLoader, GLTFLoader with MeshoptDecoder) plus QM auto-fit.
- Beat shape (~20 s): Blaze bold claim (slam) -> Bloxy deadpan counter -> Blaze doubles down (low angle) -> Bloxy killer question -> full-screen INSERT gag (e.g. 'GTA 6 REQUIREMENTS ... YOUR PC: POTATO', DENIED stamp) -> Blaze glitches 'AGH-' -> Bloxy jab -> Blaze quietly switches sides -> Bloxy closing line on a wide two-shot.
- Close-ups: camera ~2 units from the host (z around -1.4), never closer, or the head gets cut. Opening and ending are wide two-shots from z -0.5..+0.4.
- Voices for tests: Blaze = ryan-high pitch x0.95; Bloxy = libritts-high -s 40 pitch x1.2, atempo 0.9.
- **Final voices (updated Dec 2026, see 'COMEDY ENGINE'): Blaze = Quibble - Silly & Wacky (8BzjalMgEzfm9kp80AYY), Bloxy = Adam (IRHApOXLvnW57QJPQH2P); the Callum line below is retired. Podcasts get the same vocal comedy, real-life topics, screen gags and 1-2 word captions.** Blaze (loud, overconfident, loses) = "Callum - Husky Trickster" (N2lVS1w4EtoT3dr4eOWO); Bloxy (deadpan, sarcastic, wins) = "Adam - American, Dark and Tough" (IRHApOXLvnW57QJPQH2P); model eleven_v3, ONE generation per host with all his lines separated by blank lines, split by silence. Tags: Blaze [shouting]/[confident]/[panicking]/[whispering]; Bloxy [deadpan]/[smug].
- **Kenney fallback set (tested Nov 2026, used when the Office Pack couch/mic files are not available; they are NOT on the user's PC):** dark room in code (6x6, walls 0x23222b, foam wedges, pink/blue LED strips + point lights, canvas-texture 'VS / THE TECH DEBATE' screen, 'ON AIR' neon); Kenney `loungeChair` x2 at x 2.42 (ry +90deg, tint 0x8a3a2e) and 3.58 (ry -90deg, tint 0x2e6f7a), z -3.4, width 0.85; `sideTable` H 0.42 between them; code-built Yeti mics at x 2.9 / 3.1 on the table top; `rugRound` 2.4; bookcaseOpen, speakers, plants, floor lamp, desk + 2 screens (y 0.63). Hosts: HIP gta (2.37, 0.38, -3.4), rbx (3.63, 0.38, -3.4); knee = hip x +0.27*dir, y 0.44; foot = hip x +0.36*dir, y 0; upper body height 0.9, head centre y = 0.38 + 0.9*370/540. Shots that work: WIDE fov 60 from (3, 1.3, -0.3) -> (3, 1.18, -0.6) looking at (3, 0.8, -3.4); close-ups from (2.92/3.08, 1.15, -1.55) at the host's head; low angle (2.72, 0.5, -1.7) -> head y 1.15; high angle (2.92, 2.0, -1.8); over-the-shoulder from (1.6, 1.3, -1.7) / (4.4, 1.3, -1.7). Draw the far host, then the table fg layer only if the table is clearly nearer than him (depth difference > 0.15, otherwise it flickers in wide shots), then the near host.
- In `host()`, call `c.new_path()` after drawing a screen gag (text/rect callbacks leave a current point, and the next `arc` draws a stray line from it).

## User audio pack (downloaded, keep reusing)
The user's PC holds `Downloads\pcheads_user_assets.zip` (5 YouTube Audio Library music tracks as .ogg, loudness-normalised to -16 LUFS; 23 normalised cartoon one-shots split from YouTube Audio Library 'Cartoon' SFX; 2 record scratches made by turntable-scrubbing real music; LICENSES.txt). All YouTube Audio Library licence: no attribution, OK for monetised videos. At session start: `device_request_folder_access` for Downloads (if not connected) -> `device_stage_files` the zip -> `unzip -o <staged zip> -d ~/pcheads_assets/user` -> music in `~/pcheads_assets/user/music/*.ogg`, SFX in `~/pcheads_assets/user/sfx/*.wav` (convert .ogg to .wav with ffmpeg if soundfile can't read it). When new assets are needed, download them in the user's browser (YouTube Studio > Audio library is signed in; click ONE Download at a time and wait ~8 s, because a second click cancels the first), stage from Downloads, add them to the pack and re-commit the zip. Pixabay's download button does not respond to automated clicks; for a record scratch or similar 'DJ' effect, scrub real music with a varispeed curve instead.

## Asset sources (sandbox)
Poly Pizza, Sketchfab, Kenney.nl and Quaternius.com are blocked. GitHub works, and GitHub LFS files download from `https://media.githubusercontent.com/media/<owner>/<repo>/HEAD/<path>` (git lfs pull fails). Avoid the codepawl pixel-atlas GLBs (blobby). When a needed prop is missing, ask the user to download it from poly.pizza (they're happy to) and keep it in ~/pcheads_assets/user.

## Camera rules
Every line is a new shot and the camera is ALWAYS moving (slow dolly/push of 0.2-0.5 units over the line). Rotate through: corner swoop from high to the table (opening), front close-ups of the speaker, low angle looking UP at the cop for power lines (with FOV punch-in `punch`), high angle looking DOWN at the panicking villain, pan from cop to printer, front two-shot for the twist. Avoid pure side views (characters are 2D billboards facing the camera). Never cut a character's head off; if a close-up is too tight, move the camera back, not the character.
Comedy exception: on a punchline use a snap zoom (`pcheads_fx.snap_zoom`, 0.08 s in) or a hard jump cut instead of a slow dolly, and on silent reaction shots keep the camera almost still (drift <= 0.05 units) so the face reads. Give 3-4 frames of calm after a hard cut so the eye can find the face.

## Voices
- Tests: free **Piper** voices (no ElevenLabs). Cop = `en-us-ryan-high` (length-scale 0.9-1.1, pitch x0.97); Villain = `en-us-libritts-high -s 40` pitched up x1.15-1.25 (sneaky). One wav per line in `vo/NN.wav`.
- If ElevenLabs fails with 'exceeds your quota' (Dec 2026: 126 credits left, a full episode needs ~1,000 = cop ~550 + villain ~470), no credit is charged: tell the user right away, build and render the whole episode with Piper so it is ready, and offer (1) re-render once credits reset/top-up, (2) the user generates the 2 takes on his own account from ready prompts, (3) upload the Piper version.
- If ElevenLabs fails with 'exceeds your quota' (Dec 2026: 126 credits left; a 30-40 s episode needs ~600-700 credits for both voices), nothing is charged: tell the user at once, render the episode with Piper so it is ready, and offer (1) re-render after the credit reset/top-up, (2) the user generates the 2 takes on his own account from ready prompts, (3) upload the Piper version.
- If ElevenLabs answers 'Free generations are busy' (the user's account is on the free plan), make no second call in that turn: finish the episode with the Piper voice, schedule a retry with send_later, then swap the voice and re-render. Note in the delivery that the free plan does not allow commercial use (monetised channel -> Starter plan) and put 'Voices: ElevenLabs (elevenlabs.io)' in the description. ElevenLabs v3 takes are slow: speed every line up with atempo 1.12-1.18 and delete the `vo/_f_*` tempo cache when TEMPO changes.
- Final upload: ElevenLabs only after the user okays it, ONE generation per request (`generations_count: 1`). Voices: see 'COMEDY ENGINE' (villain = Golubhai - Desi Animated Villain IpjVUnWI9PeQvJQWFqup, cop = Adam IRHApOXLvnW57QJPQH2P), model eleven_v3 with the vocal-comedy tags listed there. Put all lines of one character in one generation separated by blank lines and split by silence.

## Setup (once per session)
```bash
A=~/pcheads_assets; mkdir -p $A && cd $A
# 3D models: Kenney Furniture Kit (CC0) from GitHub (poly.pizza is blocked from the sandbox)
git clone -q --depth 1 --filter=blob:none --sparse https://github.com/rzuf79/experiment-world kf && (cd kf && git sparse-checkout set godot/3d/kenney_furniture)
ln -sfn $A/kf/godot/3d/kenney_furniture $A/models
# real sound effects (CC0 Meta/Oculus pack) -> $A/sfx
git clone -q --depth 1 https://github.com/facebookincubator/Meta-open-sound meta && mkdir -p sfx && cp meta/corpora/oculus-audio-pack/ogg/*.ogg sfx/
# free voices
pip install --break-system-packages -q piper-tts pycairo soundfile numpy
for v in ryan-high libritts-high; do curl -sL https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-$v.tar.gz | tar xz; done
# renderer
mkdir -p ~/pcheads_ep && cd ~/pcheads_ep && npm init -y >/dev/null && npm i three puppeteer-core && ln -sfn $A/models models
export PCHEADS_SFX=$A/sfx
```
# MORE ENVIRONMENTS: Quaternius CC0 packs (1545 GLBs, higher detail than Kenney) mirrored on GitHub
git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/trebeljahr/quaternius-showcase q && cd q && git sparse-checkout init --no-cone && git sparse-checkout set /public/glb/house_interior_pack/ /public/glb/modular_sci_fi/ /public/glb/cyberpunk_pack/ /public/glb/street_pack/ /public/glb/buildings_pack_3/ && git checkout -q HEAD && cd .. && ln -sfn $A/q/public/glb $A/qm   # ~29 MB
# in ~/pcheads_ep: ln -sfn $A/qm qm
```
Only GitHub is reachable from the sandbox: poly.pizza, kenney.nl, quaternius.com, sketchfab, opengameart are ALL blocked. Search more packs with `gh api "search/repositories?q=<pack>+glb"` and sparse-clone them. Other packs in the same repo (add to sparse-checkout when needed): nature_pack, medieval_village_pack, modular_dungeon_pack, ultimate_space_pack, survival_pack, rpg_items_pack, platformer_pack.

### Quaternius room sets (pick per episode theme)
- **house_interior_pack** (living room / bedroom / kitchen / bathroom): Couch_Large1-3, Couch_L, Table_RoundSmall/Large, Chair_1-4, Bookshelf, Shelf_*, Drawer_1-5, Kitchen_Fridge/Oven/Sink/Cabinet*, Bed_King/Single/Bunk, Bathroom_*, Door_1-9, Carpet_1/2/Round, Curtains_*, Fireplace, Houseplant_1-8, Light_Floor1-4/Ceiling1-6/Desk/Chandelier, NightStand_1-3, Stool.
- **modular_sci_fi** (server room / tech lab - great for RAM, update, virus, cloud jokes): Wall_1-5, Window_Wall_SideA, DoorSingle_Wall_SideA, FloorTile_Basic, RoofTile_*, Column_1-3, Props_Computer, Props_ComputerSmall, Props_Shelf(_Tall), Props_Crate, Props_Pod, Props_Capsule, Pipes, Details_*.
- **cyberpunk_pack** (neon alley / hacker den): Computer, Computer_Large, TV_1-3, AC, AC_Stacked, Cable_*, Sign_*, Light_Street_1/2, Pipe_*, Fence, Platform_*.
- **street_pack** + **buildings_pack_3** (outdoor chase / street scenes): Street_Straight/4Way/Curve, Streetlight_*, TrafficLight, Sign_Stop.

Quaternius files carry their scale/rotation on inner nodes (FBX export), so raw sizes are meaningless - ALWAYS place them with this auto-fit helper in scene.html (tested):
```js
// QM('pack/Name', x, z, ry, H=target height | null, Wd=target width | null, y=0): auto-scales, sits on floor, centred at x,z
async function QM(n,x,z,ry=0,H=null,Wd=null,y=0){ if(!cache[n]) cache[n]=(await L.loadAsync('/qm/'+n+'.glb')).scene; const o=cache[n].clone(true);
 o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true;}});
 const s=new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()); o.scale.multiplyScalar(H?H/s.y:(Wd?Wd/Math.max(s.x,s.z):1));
 const g=new THREE.Group(); g.add(o); const b=new THREE.Box3().setFromObject(o), c=b.getCenter(new THREE.Vector3());
 o.position.set(-c.x,-b.min.y,-c.z); g.position.set(x,y,z); g.rotation.y=ry; scene.add(g); return g;}
```
Real-world target sizes (characters are 0.95 tall, so furniture must match): couch W 2.0, round table H 0.45-0.75, chair H 0.9, bookshelf H 1.8, fridge H 1.75, door H 2.0, floor lamp H 1.6, houseplant H 0.6-1.1, carpet W 2.6, computer H 0.5 on desk / 1.2 standing, sci-fi wall H 2.6. Kenney and Quaternius models can be mixed in one room. Use plain PlaneGeometry for floor/walls when a pack has no modular walls (house_interior_pack has none). For a table that sits in front of the cast, put a clone in fgScene too (occlusion layer).

Use the user's own downloaded assets too if they send them (Poly Pizza / Sketchfab GLB, Mixamo is not needed for 2D cast). Anything Claude can't make well in code (sounds) must be downloaded and kept in `$A` for reuse.

Model sizes (1 unit): wall 1 x 1.29 tall; floorFull 1x1; table 0.84 x 0.33 x 0.45; desk 0.72 x 0.38; computerScreen 0.39 x 0.29; bookcaseClosed 0.4 x 0.85. Furniture is scaled S=1.35. 140 models available (kitchen*, lounge*, bathroom*, bed*, desk, laptop, television*, plants, lamps, stairs, doorway...). New episodes should rotate rooms: police interrogation (Kenney, default), living room / kitchen / bedroom (Quaternius house_interior), server room (Quaternius modular_sci_fi), neon hacker alley (cyberpunk_pack), street (street_pack). Pick the room that fits the joke (Wi-Fi -> living room router, RAM/virus -> server room). Keep the moody palette and the same cast; after building a new room, render one still and check scale vs the 0.95-tall characters before rendering the episode. Record the new room's cast anchors and table position in this skill.

## Files to write into ~/pcheads_ep

### pcheads_lib.py (the cast - copy exactly)
```python
import cairo, math, os, random
import numpy as np, soundfile as sf
SFX = os.environ.get("PCHEADS_SFX", os.path.expanduser("~/pcheads_assets/sfx"))
INK = (0.07, 0.07, 0.08)
RED = (1, 0.15, 0.15); BLUE = (0.35, 0.65, 1.0); GREEN = (0.3, 1, 0.45)
SR = 44100
W, H = 720, 1280
_IDX = {f.lower(): f for f in os.listdir(SFX)} if os.path.isdir(SFX) else {}
def load(p):
    if p.startswith(SFX): p = f"{SFX}/" + _IDX[os.path.basename(p).lower()]
    a, sr = sf.read(p, always_2d=True); a = a.mean(1)
    if sr != SR: a = np.interp(np.arange(0, len(a), sr/SR), np.arange(len(a)), a)
    return a

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi)
    c.close_path()

def fs(c, col, lw=7):
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw); c.stroke()

def glow(c, paths, col, lw=8, close=False):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for width, al in ((lw*3.4, 0.14), (lw*2, 0.32), (lw, 1)):
        c.set_source_rgba(*col, al); c.set_line_width(width)
        for p in paths:
            c.move_to(*p[0])
            for q in p[1:]: c.line_to(*q)
            c.stroke()

def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)

def text(c, s, x, y, size, col=(1,1,1), outline=10, font="Poppins"):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = c.text_extents(s); c.move_to(x - e.width/2 - e.x_bearing, y); c.text_path(s)
    c.set_source_rgb(0,0,0); c.set_line_width(outline); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgb(*col); c.fill()

def face(c, who, ex, m, t, blink):
    col = RED if who == "vil" else BLUE
    P = []
    by = -40
    if ex == "angry":   P += [[(-90,by+2),(-30,by+18)], [(30,by+18),(90,by+2)]]
    elif ex == "sus":   P += [[(-90,by+10),(-30,by+10)], [(30,by-2),(90,by-14)]]
    elif ex == "smug":  P += [[(-90,by+4),(-30,by-6)], [(30,by-10),(90,by+2)]]
    elif ex == "panic": P += [[(-90,by-4),(-30,by-22)], [(30,by-22),(90,by-4)]]
    elif ex == "deadpan": P += [[(-90,by+4),(-30,by+4)], [(30,by+4),(90,by+4)]]
    if ex != "glitch":
        if blink: P += [[(-78,-6),(-42,-6)], [(42,-6),(78,-6)]]
        elif ex in ("smug", "deadpan", "sus"):
            P += [[(-80,-8),(-40,-8),(-44,2),(-76,2),(-80,-8)], [(40,-8),(80,-8),(76,2),(44,2),(40,-8)]] if ex!="sus" else [[(-80,-6),(-40,-6)], [(40,-12),(80,-12),(76,4),(44,4),(40,-12)]]
        elif ex == "panic":
            for sx in (-60, 60):
                P.append([(sx+18*math.cos(a), -6+18*math.sin(a)) for a in np.linspace(0, 2*math.pi, 14)])
        else:
            P += [[(-80,-12),(-40,-2),(-44,6),(-78,0),(-80,-12)], [(40,-2),(80,-12),(78,0),(44,6),(40,-2)]]
    o = 6 + 34*m
    if ex == "glitch":
        rnd = random.Random(int(t*24))
        for i in range(8):
            y = -70 + i*19 + rnd.uniform(-5,5); x0 = rnd.uniform(-120,-30)
            P.append([(x0,y),(x0+rnd.uniform(70,170), y-rnd.uniform(0,9))])
    elif ex == "smug":
        P.append([(-55,52),(45,40),(55,30)] if m < 0.15 else [(-55,48),(50,34),(46,34+o*0.8),(-46,48+o*0.5),(-55,48)])
    elif ex == "panic":
        P.append([(-40,40),(40,40),(46,40+o+10),(-46,40+o+10),(-40,40)])
        P.append([(-30,44),(-15,50),(0,44),(15,50),(30,44)])
    elif ex == "angry":
        P.append([(-55,46),(55,46),(48,46+o),(-48,46+o),(-55,46)])
    else:
        P.append([(-45,50),(45,50)] if m < 0.15 else [(-45,46),(45,46),(38,46+o),(-38,46+o),(-45,46)])
    glow(c, P, col)
    if who == "cop":
        glow(c, [[(-50,24),(-20,16),(0,22),(20,16),(50,24)]], BLUE, 5)

def character(c, who, x, y, ex, m, t, side, extra):
    """Drawn with feet/body-bottom at (x,y); total height ~540 units. side=+1 faces right, -1 left."""
    rnd_b = math.sin(t*2.3 + (0 if who=="vil" else 2))*5
    squash = 1 + 0.05*m
    c.save(); c.translate(x, y + rnd_b)
    body = (0.14,0.14,0.16) if who=="vil" else (0.16,0.18,0.25)
    rrect(c, -95, -260, 190, 260, 24); fs(c, body, 8)
    if who == "vil":
        for i in range(2):
            rrect(c, -62, -235+i*40, 124, 28, 7); fs(c, (0.22,0.22,0.24), 5)
            c.set_source_rgb(*RED); c.arc(40, -221+i*40, 5, 0, 7); c.fill()
        fan_speed = extra.get("fan", 1.0)
        c.save(); c.translate(0, -140); c.arc(0,0,30,0,7); fs(c,(0.2,0.2,0.22),6)
        for k in range(5):
            a = t*fan_speed*8 + k*2*math.pi/5
            c.set_source_rgba(*RED, 0.9); c.set_line_width(7); c.move_to(0,0); c.line_to(26*math.cos(a), 26*math.sin(a)); c.stroke()
        c.restore()
    else:
        c.move_to(-28,-205); c.line_to(28,-205); c.line_to(28,-172); c.curve_to(28,-150,0,-142,0,-142); c.curve_to(0,-142,-28,-150,-28,-172); c.close_path(); fs(c,(0.95,0.78,0.2),5)
        c.move_to(-12,-250); c.line_to(12,-250); c.line_to(18,-120); c.line_to(0,-100); c.line_to(-18,-120); c.close_path(); fs(c,(0.12,0.2,0.45),5)
    if who == "vil" and extra.get("cord"):
        c.set_source_rgb(*INK); c.set_line_width(8); c.move_to(-95,-40); c.curve_to(-220,10,-330,40,-395,-80); c.stroke()
    hand_y = -150
    for s in (-1, 1):
        if extra.get("hide_hands"):
            hx, hy = s*70, -40
        else:
            gest = math.sin(t*7 + s) * 26 * m * (1.6 if s == side else 0.5)
            hx, hy = s*(150 + gest*0.4), hand_y - gest - (extra.get("slam_up",0) if s==side else 0)
        c.set_source_rgb(*INK); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(s*88, -215); c.curve_to(s*170, -205, hx+s*20, hy-60, hx, hy); c.stroke()
        if not extra.get("hide_hands"):
            c.save(); c.translate(hx, hy); c.scale(s, 1)
            c.move_to(-16,-14); c.curve_to(-22,18,18,24,22,4); c.curve_to(26,-14,8,-26,-16,-14); fs(c,(0.93,0.93,0.95),6)
            c.restore()
    rrect(c, -20, -300, 40, 44, 7); fs(c, (0.16,0.16,0.18), 6)
    tilt = 0.05*side + (0.05*math.sin(t*40) if ex=="glitch" else 0) + (0.04*math.sin(t*3) if ex=="smug" else 0)
    c.save(); c.translate(0, -420); c.rotate(tilt); c.scale(1/squash**0.5, squash)
    rrect(c, -170, -120, 340, 230, 22); fs(c, (0.1,0.1,0.11), 10)
    rrect(c, -148, -100, 296, 190, 10); c.set_source_rgb(0.19,0.19,0.21); c.fill()
    c.set_source_rgba(1,1,1,0.05); c.move_to(60,-100); c.line_to(120,-100); c.line_to(20,90); c.line_to(-40,90); c.close_path(); c.fill()
    c.set_source_rgb(0.35,0.35,0.38); c.arc(0, -110, 4, 0, 7); c.fill()
    if who == "vil":
        c.set_source_rgba(1,1,1,0.35); c.set_line_width(2)
        c.move_to(148,-100); c.line_to(118,-72); c.line_to(126,-52); c.move_to(118,-72); c.line_to(96,-80); c.stroke()
        if ex == "panic":
            for k, (sx, sy) in enumerate([(-175,-60),(178,-30),(-170,10)]):
                yy = sy + ((t*120 + k*40) % 70)
                c.move_to(sx, yy-18); c.curve_to(sx+12, yy, sx+10, yy+12, sx, yy+12); c.curve_to(sx-10, yy+12, sx-12, yy, sx, yy-18)
                fs(c, (0.55,0.85,1), 4)
    if who == "cop":
        c.move_to(-130,-120); c.line_to(-112,-190); c.curve_to(-50,-215,50,-215,112,-190); c.line_to(130,-120); c.close_path(); fs(c,(0.12,0.15,0.28),9)
        rrect(c, -150, -132, 300, 22, 8); fs(c,(0.08,0.09,0.15),7)
        c.save(); c.translate(0,-165); c.move_to(0,-18); c.line_to(16,-4); c.line_to(10,16); c.line_to(-10,16); c.line_to(-16,-4); c.close_path(); fs(c,(0.95,0.78,0.2),4); c.restore()
        if extra.get("charger_out", 0) > 0:
            k = extra["charger_out"]
            c.save(); c.translate(150 + 40*k, -130 + 20*k); rrect(c,-28,-20,56,40,8); fs(c,(0.92,0.92,0.92),5)
            c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(28,0); c.curve_to(70,10,60,80,110,120); c.stroke(); c.restore()
    if extra.get("screen"):
        extra["screen"](c)
    else:
        face(c, who, ex, m, t, extra.get("blink", False))
        if extra.get("overlay"): extra["overlay"](c)
    c.restore(); c.restore()

def printer(c, x, y, t, printing=0):
    """Bottom-centre at (x,y); 190 wide x 140 tall."""
    c.save(); c.translate(x, y)
    rrect(c, -95, -110, 190, 110, 14); fs(c,(0.85,0.86,0.86),7)
    rrect(c, -70, -140, 140, 36, 6); fs(c,(0.95,0.95,0.95),5)
    rrect(c, -60, -90, 70, 36, 5); c.set_source_rgb(0.15,0.2,0.18); c.fill()
    glow(c, [[(-44,-74),(-36,-74)], [(-14,-74),(-6,-74)], [(-38,-62),(-12,-62)]], GREEN, 3)
    c.set_source_rgb(0.2,0.9,0.4 if int(t*2)%2 else 0.2); c.arc(60,-70,6,0,7); c.fill()
    c.restore()

def insert_bg(c, col):
    c.set_source_rgb(0.1,0.1,0.11); c.paint()
    rrect(c, 30, 230, W-60, 820, 30); fs(c,(0.19,0.19,0.21),14)
    c.set_source_rgba(1,1,1,0.05); c.move_to(450,230); c.line_to(560,230); c.line_to(250,1050); c.line_to(140,1050); c.close_path(); c.fill()

def battery(c, cx, cy, frac, col, scale=1):
    c.save(); c.translate(cx, cy); c.scale(scale, scale)
    glow(c, [[(-120,-60),(120,-60),(120,60),(-120,60),(-120,-60)], [(120,-25),(145,-25),(145,25),(120,25)]], col, 10)
    c.set_source_rgba(*col, 0.9); c.rectangle(-104,-44, 208*frac, 88); c.fill()
    c.restore()
```

### pcheads_fx.py (comedy FX layer - tested; import after pcheads_lib)
```python
import cairo, math, random
W, H = 720, 1280
INK = (0.07, 0.07, 0.08)

def _pop(t, t0, dur=0.6):
    k = t - t0
    if k < 0 or k > dur: return None
    s = 1.35 * math.sin(min(k / 0.12, 1) * math.pi / 2) if k < 0.12 else 1 + 0.35 * math.exp(-(k - 0.12) * 14) * math.cos((k - 0.12) * 30)
    a = 1 if k < dur - 0.15 else max(0, (dur - k) / 0.15)
    return s, a

def react(c, kind, x, y, t, t0, size=1.0, dur=0.7):
    """Cartoon reaction icon popping beside a head at screen (x,y). kind: sweat|excl|quest|anger|shock|dots|skull"""
    p = _pop(t, t0, dur)
    if not p: return
    s, a = p; s = max(s, 0.05)   # never scale by 0 (cairo: invalid matrix on the pop's first frame)
    c.save(); c.translate(x, y); c.scale(s * size, s * size); c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == 'sweat':
        yy = (t - t0) * 40
        c.move_to(0, -40 + yy); c.curve_to(26, -2 + yy, 22, 30 + yy, 0, 30 + yy); c.curve_to(-22, 30 + yy, -26, -2 + yy, 0, -40 + yy)
        c.set_source_rgb(0.55, 0.85, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.set_source_rgba(1, 1, 1, 0.8); c.arc(-7, 12 + yy, 6, 0, 7); c.fill()
    elif kind in ('excl', 'quest'):
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(120)
        ch = '!' if kind == 'excl' else '?'
        e = c.text_extents(ch); c.move_to(-e.width / 2 - e.x_bearing, e.height / 2); c.text_path(ch)
        c.set_source_rgb(*INK); c.set_line_width(14); c.stroke_preserve()
        c.set_source_rgb(1, 0.85, 0.1) if kind == 'excl' else c.set_source_rgb(1, 1, 1); c.fill()
    elif kind == 'anger':
        for ang in (0, 90, 180, 270):
            c.save(); c.rotate(math.radians(ang + 45)); c.move_to(10, -10); c.curve_to(14, -30, 34, -30, 38, -12)
            c.set_source_rgb(*INK); c.set_line_width(20); c.stroke_preserve(); c.set_source_rgb(1, 0.18, 0.18); c.set_line_width(11); c.stroke(); c.restore()
    elif kind == 'shock':
        for i in range(8):
            ang = i * math.pi / 4 + 0.2
            c.move_to(50 * math.cos(ang), 50 * math.sin(ang)); c.line_to(95 * math.cos(ang), 95 * math.sin(ang))
        c.set_source_rgb(*INK); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.stroke()
    elif kind == 'dots':
        for i in range(min(3, int((t - t0) / 0.15) + 1)):
            c.arc(-50 + i * 50, 0, 13, 0, 7); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    elif kind == 'skull':
        c.arc(0, -10, 40, 0, 7); c.set_source_rgb(0.95, 0.95, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        c.rectangle(-22, 20, 44, 26); c.set_source_rgb(0.95, 0.95, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
        for sx in (-15, 15): c.arc(sx, -10, 10, 0, 7); c.set_source_rgb(*INK); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def speed_lines(c, t, strength=1.0, seed=0, cx=W / 2, cy=H / 2 - 100):
    """Anime focus lines converging on (cx,cy) for 0.3-0.5 s on realisations."""
    rnd = random.Random(seed * 1000 + int(t * 24)); c.save(); c.set_source_rgba(1, 1, 1, 0.55 * strength)
    for i in range(46):
        ang = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(330, 430); w = rnd.uniform(0.006, 0.018)
        c.move_to(cx + 1200 * math.cos(ang - w), cy + 1200 * math.sin(ang - w)); c.line_to(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang))
        c.line_to(cx + 1200 * math.cos(ang + w), cy + 1200 * math.sin(ang + w)); c.close_path()
    c.fill(); c.restore()

def impact_frame(surf, kind='invert'):
    """1-2 frame impact frame on the exact hit frame of a slam/punch/zap (max 3 per episode)."""
    c = cairo.Context(surf)
    if kind == 'invert': c.set_operator(cairo.OPERATOR_DIFFERENCE); c.set_source_rgb(1, 1, 1); c.paint()
    else: c.set_source_rgba(1, 1, 1, 0.85); c.paint()

def snap_zoom(t, t0, amount=0.14, attack=0.08, hold=0.5, release=0.25):
    """Editor 'zoom punch' on the punchline word -> scale factor >= 1."""
    k = t - t0
    if k < 0: return 1.0
    if k < attack: return 1 + amount * (k / attack)
    if k < attack + hold: return 1 + amount
    if k < attack + hold + release:
        x = (k - attack - hold) / release; return 1 + amount * (1 - x * x * (3 - 2 * x))
    return 1.0

def apply_zoom(surf, z, fx=W / 2, fy=H / 2 - 120):
    """Scale the finished frame around the speaker's head (fx,fy)."""
    if z <= 1.0001: return surf
    out = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(out)
    c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy); c.set_source_surface(surf, 0, 0); c.paint()
    return out

def squash(t, t0, amt=0.18, dur=0.35):
    """Squash & stretch spring after a slam/landing -> (sx, sy); wrap the character draw with c.scale(sx, sy) at its feet."""
    k = t - t0
    if k < 0 or k > dur: return 1.0, 1.0
    v = amt * math.exp(-k * 12) * math.cos(k * 38)
    return 1 + v, 1 - v

def freeze_label(c, t, t0, title, sub, dur=1.4):
    """Freeze-frame meme card (repeat the same frame for dur, record-scratch SFX)."""
    k = t - t0
    if k < 0 or k > dur: return
    c.set_source_rgba(0.15, 0.1, 0.05, 0.35); c.paint(); a = min(1, k / 0.1)
    c.save(); c.translate(W / 2, 880); c.rotate(-0.04)
    c.rectangle(-300, -70, 600, 140); c.set_source_rgba(0.05, 0.05, 0.06, 0.88 * a); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for txt, sz, yy, col in ((title, 60, -6, (1, 0.85, 0.1)), (sub, 34, 46, (1, 1, 1))):
        c.set_font_size(sz); e = c.text_extents(txt)
        if e.width > 560: sz = sz * 560 / e.width; c.set_font_size(sz); e = c.text_extents(txt)   # auto-fit inside the card
        c.move_to(-e.width / 2 - e.x_bearing, yy); c.set_source_rgba(*col, a); c.show_text(txt)
    c.restore()

def safe_zone_check(boxes):
    """Shorts UI covers the bottom ~260 px and right ~110 px. boxes=[(x0,y0,x1,y1,label)] -> labels that intrude."""
    return [b[4] for b in boxes if b[3] > H - 260 or b[2] > W - 110]
```
Icon placement: head screen pos + (0.55*head_w, -0.45*head_h), `size = ppu/700`. Sweat = villain panic, anger = cop shouting, '!' = reveal, '?' = absurd excuse, 'dots' = silent reaction, 'skull' = villain 'dies' of embarrassment.

### server.js
```js
const http=require('http'),fs=require('fs'),path=require('path');
const types={'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.json':'application/json','.png':'image/png'};
http.createServer((q,r)=>{let p=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));
 fs.readFile(p,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'Content-Type':types[path.extname(p)]||'application/octet-stream'});r.end(d)})}).listen(8765);
```

### drive.js (renders bg + fg layers for every camera in cams.json; skips frames already on disk)
```js
const p=require('puppeteer-core'),fs=require('fs');
(async()=>{const cams=JSON.parse(fs.readFileSync(process.argv[2])); const out=process.argv[3]; fs.mkdirSync(out,{recursive:true});
const b=await p.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--window-size=720,1280']});
const pg=await b.newPage(); await pg.setViewport({width:720,height:1280}); pg.on('pageerror',e=>console.log('E:',e.message));
await pg.goto('http://localhost:8765/scene.html'); await pg.waitForFunction('window.READY',{timeout:120000});
for(let i=0;i<cams.length;i++){ const f=`${out}/${String(i).padStart(4,'0')}`; if(fs.existsSync(f+'_fg.png')) continue;
 const r=await pg.evaluate(c=>window.renderShot(c),cams[i]);
 fs.writeFileSync(f+'_bg.png',Buffer.from(r.bg.split(',')[1],'base64')); fs.writeFileSync(f+'_fg.png',Buffer.from(r.fg.split(',')[1],'base64'));
 if(i%50==0) console.log('frame',i);}
await b.close()})();
```
When a camera changes, delete that beat's `fr/NNNN_*.png` before re-running.

### scene.html (police interrogation room - the default set)
```html
<!doctype html><html><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const W=720,H=1280;
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true});
renderer.setSize(W,H); renderer.setPixelRatio(1);
renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.outputColorSpace=THREE.SRGBColorSpace; renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.05;
document.body.appendChild(renderer.domElement);
const scene=new THREE.Scene(); scene.background=new THREE.Color(0x20232a);
const fgScene=new THREE.Scene();
const cam=new THREE.PerspectiveCamera(50,W/H,0.05,100);
const L=new GLTFLoader(); const cache={};
async function M(name){ if(!cache[name]) cache[name]=(await L.loadAsync('/models/'+name+'.glb')).scene; const o=cache[name].clone(true);
  o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;}}); return o;}
async function put(name,x,y,z,ry=0,s=1,target=scene,tint=null){const o=await M(name);o.position.set(x,y,z);o.rotation.y=ry;o.scale.setScalar(s);
 if(tint!==null) o.traverse(m=>{if(m.isMesh){m.material=m.material.clone();m.material.color=new THREE.Color(tint);}});target.add(o);return o;}
const S=1.35;
for(let x=0;x<6;x++)for(let z=0;z<6;z++) await put('floorFull',x,0,-z,0,1,scene,((x+z)%2)?0x5b6168:0x4d535a);
const backTypes=['wall','wallWindow','wall','wall','wallWindow','wall'];
for(let x=0;x<6;x++) await put(backTypes[x],x,0,-6+0.05,0,1,scene,0x7f8b66);
for(let x=0;x<6;x++) await put('wall',x,1.29,-6+0.05,0,1,scene,0x6f7a58);
const leftTypes=['wall','wallDoorway','wall','wall','wall','wall'];
for(let z=0;z<6;z++){ await put(leftTypes[z],0.05,0,-z,Math.PI/2,1,scene,0x7f8b66); await put('wall',0.05,1.29,-z,Math.PI/2,1,scene,0x6f7a58);}
for(let z=0;z<6;z++){ await put(z==2?'wallWindow':'wall',6-0.05,0,-z-1,-Math.PI/2,1,scene,0x7f8b66); await put('wall',6-0.05,1.29,-z-1,-Math.PI/2,1,scene,0x6f7a58);}
const ceil=new THREE.Mesh(new THREE.PlaneGeometry(6,6),new THREE.MeshStandardMaterial({color:0x3b3f38,side:THREE.DoubleSide})); ceil.rotation.x=Math.PI/2; ceil.position.set(3,2.58,-3); scene.add(ceil);
for(let x=0;x<6;x++){ await put('wall',x+1,0,0,Math.PI,1,scene,0x7f8b66); await put('wall',x+1,1.29,0,Math.PI,1,scene,0x6f7a58);}
const tbl=await put('table',3-0.84*S/2,0,-2.2+0.447*S/2,0,S,scene,0x9a8064);
await put('computerKeyboard',2.62,0.327*S,-2.2,0.2,1);
await put('desk',0.25,0,-5.4,0,S); await put('computerScreen',0.55,0.384*S,-5.55,0,S); await put('chairDesk',0.75,0,-4.75,Math.PI,S);
await put('bookcaseClosed',2.2,0,-5.7,0,S); await put('bookcaseClosedDoors',2.8,0,-5.7,0,S);
await put('pottedPlant',5.5,0,-5.5,0,S); await put('pottedPlant',0.45,0,-0.6,0,S*0.9);
await put('lampSquareFloor',5.55,0,-3.6,0,S); await put('trashcan',3.7,0,-5.6,0,S);
await put('sideTableDrawers',5.2,0,-1.6,-Math.PI/2,S); await put('coatRackStanding',0.4,0,-3.3,0,S);
await put('televisionModern',3.6,1.4,-5.9,0,S); await put('lampSquareCeiling',2.92,2.35,-2.4,0,S*1.2);
scene.add(new THREE.HemisphereLight(0xdfe8ff,0x3a3328,0.55));
const sun=new THREE.DirectionalLight(0xfff1dc,1.2); sun.position.set(6,8,3); sun.castShadow=true; sun.shadow.mapSize.set(1024,1024);
Object.assign(sun.shadow.camera,{left:-6,right:6,top:6,bottom:-6}); scene.add(sun); sun.target.position.set(3,0,-3); scene.add(sun.target);
const spot=new THREE.SpotLight(0xffe2a8,9,8,0.6,0.5,1.2); spot.position.set(3,2.35,-2.4); spot.target.position.set(3,0,-2.4); spot.castShadow=true;
scene.add(spot); scene.add(spot.target);
const cone=new THREE.Mesh(new THREE.ConeGeometry(1.25,2.3,32,1,true),new THREE.MeshBasicMaterial({color:0xfff2c0,transparent:true,opacity:0.07,depthWrite:false,side:THREE.DoubleSide}));
cone.position.set(3,1.2,-2.4); scene.add(cone);
const tblFg=tbl.clone(true); fgScene.add(tblFg); fgScene.add(new THREE.HemisphereLight(0xdfe8ff,0x3a3328,0.55));
fgScene.add(sun.clone()); const sp2=spot.clone(); sp2.target=spot.target; fgScene.add(sp2);
window.renderShot=(c)=>{
  cam.fov=c.fov; cam.position.set(...c.pos); cam.up.set(0,1,0); cam.lookAt(...c.target); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  scene.background=new THREE.Color(0x20232a); renderer.setClearColor(0x000000,1);
  renderer.render(scene,cam); const bg=renderer.domElement.toDataURL('image/png');
  fgScene.background=null; renderer.setClearColor(0x000000,0); renderer.render(fgScene,cam); const fg=renderer.domElement.toDataURL('image/png');
  return {bg,fg};
};
window.READY=true;
</script></body></html>
```
Cast anchors in this room (world units): villain body-bottom (2.55, 0, -2.8), cop (3.45, 0, -2.8) - both BEHIND the table facing the front; head centre = anchor + 0.75 y; character height CHAR_H = 0.95. Printer billboard on the back desk at (1.05, 0.52, -5.42), width 0.36. Table centre for the occlusion test (3.0, 0.4, -2.2). Keep cameras inside the room (z between -5.6 and -0.3, x 0.3..5.7, y 0.35..2.4).

### episode.py (write per episode)
Structure (the Wi-Fi Thief file is the reference implementation):
- `BEATS` list. Speech beat: `dict(sp='cop'|'vil', a=wav, txt=caption, ex=expression, key=[caption words to highlight], cam=shot(p0,p1,target0,target1,fov), punch/slam/glitch flags, sfx=[(offset,name,gain)], sfx_after=(name,gain), hold=sec)`. Insert beat: `dict(act='name', d=sec, sfx=[...])` drawn full-screen by `draw_insert`.
- Timing: beats back-to-back, 0.06 s gap after speech, durations from the wav lengths; `amp[who][frame]` = RMS x8 per frame for lip-sync.
- `cam_for(n)`: ease between p0->p1 and target0->target1 over the beat; `punch` = FOV -12 deg in 0.18 s; `slam` = 0.03 shake for 0.35 s; shouting adds amp^2 x 0.006 shake.
- `project(P, cam)` must match three.js exactly:
```python
def project(P, c):
    pos = np.array(c['pos']); f = np.array(c['target']) - pos; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = np.asarray(P, float) - pos; z = v @ f
    if z < 0.05: return None
    th = math.tan(math.radians(c['fov'])/2)
    sx = (v @ r)/(z*th*W/H); sy = (v @ u)/(z*th)
    return (sx+1)/2*W, (1-sy)/2*H, z, H/2/(z*th)   # px, py, depth, pixels-per-unit
```
- Per frame: paint `fr/NNNN_bg.png`; draw both characters far-to-near (`s = ppu*CHAR_H/540`, translate to projected anchor, `character(c, who, 0, 0, ex, amp, t, side, extra)`; vil side=+1, cop side=-1); draw printer billboard (`s = ppu*0.36/190`); paint `fg.png` on top only when the table is nearer to the camera than the characters; glitch beat = 75% black flicker every other 1/14 s; vignette; 0.04 s white flash on each cut; word-by-word caption at y=235 (58 px, key words 70 px yellow, pop-in max x1.12 so words never overlap, max line width 590 px, centre each word on its OWN width not width+space or the spaces vanish, and move the previous word down so no single orphan word sits on the last line); last 0.25 s fades to black (see rule 6). FX layer order per frame: scene + cast (wrap the slammer in `squash()` for 0.35 s from the slam frame) -> `react()` icons -> `speed_lines` (realisations) -> `apply_zoom(surf, snap_zoom(t, t_punch))` on each punchline word -> `impact_frame(surf)` on the single hit frame of slams/zaps -> captions (drawn after the zoom so they stay sharp and fixed) -> `freeze_label` for the meme beat. BEATS fields for this: `react=[(offset, who, kind)]`, `zoom=offset`, `impact=offset`, `freeze=(title, sub)`, plus silent reaction beats `dict(act='react', who, ex, icon, d)`. Keep captions/icons out of the Shorts UI zones (`safe_zone_check`).
- Commands: `python3 episode.py cams` -> `cams.json`; `node server.js &`; `node drive.js cams.json fr`; `python3 episode.py peek 1.0 5.2 ...` (check stills); `python3 episode.py final` (mix + encode with ffmpeg libx264 crf 19, aac 192k).
- Mix: room tone (AMBInd_RoomToneMachineRoom_LOOP_01) x0.1 bed, voices at full level, punch on the opening slam (FGHTImpt_PunchHardest_OS_01), swoosh (SWSH_Swoosh_OS_01) at every cut x0.16, beat SFX x0.6, normalise to 0.95. Comedy timing: impact SFX on the exact hit frame; stingers 0.3-0.4 s AFTER the punchline, under the reaction shot: MUSCStngr_BanjoHumorous_OS_01/02 (awkward), MUSCStngr_LossMallet_OS_01 / LossPiano_OS_01 (fail), MUSCStngr_SnareCrash_OS_01 (rimshot button), TOONBoing_BounceCartoony_OS_01-04 (squash and icon pop-ins), MUSCStngr_VictoryMallet_OS_01 (cop wins). No laugh track. Music bed: a light sneaky/pizzicato comedy loop at about -24 dB, ducked to -30 dB while anyone speaks, cut dead on the last frame; use the user's comedy pack (see 'User audio pack' below): `sneaky_business` (default for interrogations), `tiptoes` / `got_him_from_behind` (sneaky villain plans), `nutty_comedy` (chaotic chases/glitch), `curious_kitten` (light, innocent setups). Rotate tracks between episodes; start at a random point 5-40 s into the track. On the freeze-frame meme beat, cut the music dead with `record_scratch_stop.wav`; use `record_scratch_baby.wav` for interruptions. Cartoon one-shots: `yt_cartoon_boing` (pop-ins/squash), `yt_slapping_three_faces` (slap/slam), `yt_cartoon_metal_thunk_01-03` (head bonk, table hit), `yt_cartoon_ringing_hit_01-03` (dizzy hit), `yt_slide_whistle_rise_and_fall_01` / `crazy_series_01` (fall/fail, trim to 1-2 s), `yt_siren_whistle` (cop alert), `yt_drum_roll_02` (build-up before a reveal), `yt_face_stretch_01` (stretchy shock), `yt_xylophone_tiptoe_scale` (villain sneaking, trim to 1.5 s). Voices: Piper length-scale 0.85-0.95 (fast), loudness-match all lines. Good SFX names: UIClick_CasualMusicalConfirm_OS_01 (reveal ding), MUSCStngr_BanjoHumorous_OS_01 (awkward), MUSCStngr_ElectricGuitarNegative_OS_01 (busted), MACHFan_Fan_LOOP_01 (fan), MACHMisc_MachineGeneric_LOOP_01 (printing), DSGNImpt_ImpactCreepyReverb_OS_01 (twist), METLHndl_ElectricBoxOpen_OS_01 + UIAlert_SciFiHighTechError_OS_01 + FGHTImpt_PunchHarder_OS_02 (glitch).
- Render speed: ~0.2 s per frame in headless Chrome (a 20 s short = ~2 min).

## Quality check before delivering (mandatory)
Make a contact sheet (`ffmpeg -vf fps=1.2,scale=150:-1,tile=8x3`) and peek every beat. Fix and re-render if: a head is cut off or a close-up is so tight only the face shows; a character or the printer floats above/inside furniture; the table hides a face; a prop sits in mid-air; the camera stands still; captions overlap faces; audio and mouth are out of sync. Then the retention checklist (all must pass): frame 0 already has motion and a voice by 0.3 s; never 2 s without a new visual event; every punchline has a reaction shot; at least one snap zoom, one reaction icon and one meme beat; every line is heard in full and the video ends on a punchline + stinger, never mid-word; nothing in the UI safe zones; total 30-40 s (never longer) with a joke every ~3 s; the title is relatable in one line. Only then send the MP4.

## Delivery
**THUMBNAIL PROMPT IS MANDATORY (user reminder, Nov 2026):** send it as its OWN separate message (one fenced code block, copy-paste ready) right after the upload kit, so it is never missed.
**Every delivered Short (both formats) ALWAYS comes with its upload kit in the same reply, sent with SendUserMessage right after the MP4. Never send a video without it, and resend the kit with every new version of the video.** The kit always has 4 parts: **Title, Description (with the TAGS INSIDE it), Pinned comment, Thumbnail prompt**.
**TAGS GO INSIDE THE DESCRIPTION (user rule, Nov 2026):** the user uploads Shorts where YouTube has NO separate tags field, so the tags go INSIDE the description, TOGETHER WITH THE HASHTAGS: the hashtags line, then the tags line DIRECTLY under it (no blank line, nothing in between), as the last lines of the same copy-paste code block. Any other line (e.g. the ElevenLabs credit) goes ABOVE the hashtags. Never put tags outside the description block.
Use exactly this layout (the description is ONE fenced code block so it copies in one tap):
**Upload kit – <episode name>**
**Title:** <relatable line + 2 emojis, <= 50 chars>
**Description (copy-paste, tags included):**
```
<2-line hook>
<comment question 👇>

Voices: ElevenLabs (elevenlabs.io)      <- only when ElevenLabs voices are used

#shorts #animation #funny
Tags: <12-15 comma-separated tags: topic words, the meme, funny animation, tech humor, relatable, funny shorts, pc heads>
```
**Pinned comment:** <one question that invites replies>
**Thumbnail prompt:** <9:16, the set (police room or neon podcast studio), the characters in the episode's key moment with their exact look, thick black cartoon outlines, big bold yellow text of max 3 words>
Channel: **PC Heads** (handle @PCHeadsTV suggested); keep titles, tags and thumbnails consistent with that brand.

Send the MP4 with one line of context, then: a thumbnail prompt (9:16, low-poly 3D police room, the two monitor-head characters with thick black outlines, big bold text; tight close-up of the villain mid-panic with sweat drops plus the cop's deadpan face, max 3 words of text), and a ready-to-paste YouTube description with the hashtags AND the tags inside it (no separate tags field on Shorts). Title = relatable line + 2 emojis (<= 50 chars). Use only 2-3 hashtags (#shorts #animation #funny); more stops helping. Add a pinned-comment question that invites replies ("What's YOUR worst Wi-Fi excuse? 👇"). Add the episode's premise to the done list in the premise bank. After each episode and each piece of user feedback, propose an update to this skill so the next episode keeps the improvement.