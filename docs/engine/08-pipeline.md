## 8. Pipeline
1. Write `<slug>.json` (schema below). Pick sets per beat (street + at least one interior for mafia stories).
2. Script -> ask user -> ElevenLabs once -> el.mp3 in the work folder (model eleven_v4; lines separated by blank lines).
   - **FINAL series voice (user, Dec 4, 2026: 'Midnight Mailbox voice 2 final'):** free Kokoro (kokoro-onnx, model files from github.com/thewh1teagle/kokoro-onnx releases model-files-v1.0, saved in /home/claude/kokoro), voice `am_liam`, speed 1.0 (Dec 10; was 1.1), one clip per line (no splitting). Turn every `...` into a comma (dots made long dead pauses), trim silence (silenceremove start/end, inner stop_duration 0.12), write audio/orig/sNN.wav, copy to audio/, then story keys `tempo` 1.02 (Dec 10; 1.12 was too fast) + `pitch` 4.5 + `pad` 0.2 and run `bt_post.py <json> --voicefx`. Script: /home/claude/bt/vo_any.py. No ElevenLabs needed. User rejected: pitch +6 (too thin), tempo 1.3, ElevenLabs Little Dude, the other Kokoro voices (puck, adam, bella, fenrir, nicole, echo) and the reference-matched variants. Never clone another creator's voice; if he wants a specific creator's voice, find which library voice it is.
   - Old default (Dec 3): "Little Dude II - Cartoon Character" `fBD19tfE58bkETeiwUoC` (ElevenLabs credits ran out Dec 4).
   - **Radio voice:** shot `"radio":true` = 300-3400 Hz band-pass + grit + a real squelch in and out (Echo, HQ, enemy radio).
   - **Real SFX library (Dec 9):** `sfx/army/<name>_<n>.mp3` from Wikimedia Commons (CC0/PD/CC-BY) + BigSoundBank, fetched by Actions sfx-commons from `assets/sfx_queries.txt` (add a line `name | search words | max s | count` and push). Use by name in `sfx`: `"radio_squelch@0.2"`, `"helicopter:0.5@0"` (`:gain`). Credits for CC-BY files: `sfx/army/CREDITS.txt` -> video description. First run got radio_static, radio_squelch, helicopter, helicopter_rotor, train_horn, steam_train, footsteps_gravel, river, explosion_distant, alarm_siren, camera_shutter, crowd_cheer, horse_gallop; the rest is being retried through BigSoundBank.
   - **Voice speed (user, Dec 3, 2026: 'thodi speed se, funny, log TikTok banayein'):** story `"voiceFx":"funny"` is the default (tempo 1.18, pitch +1 semitone). Other options: `natural`, `chipmunk`, or explicit `tempo`/`pitch`.
     - It is applied in --split.
     - For clips that were already split, run `bt_post.py <json> --voicefx` (originals kept in audio/orig/), then run bt_check again (durations change).
   - Write scripts with comedic beats and v4 tags ([sighs], [laughs], [whispering], [panicked]).
   - Old voices: VALF `unWb9iRIK7Xxf4A5Hfis` (old Max stories), Atlas `3YzGaTGef0x5PLEK9yGq` (epic).
   - The mp3 downloads straight from elevenlabsusercontent.com in the workspace; storage.googleapis.com voice previews are blocked.
3. `python3 $BT_ASSETS/code/bt_post.py <json> --split el.mp3` -> audio/sNN.wav + durs.json.
3b. `python3 -I $BT_ASSETS/code/bt_check.py <json> --map map.jpg` -> fix the json until it prints 0 ERROR; Read map.jpg.
4. `python3 -I $BT_ASSETS/code/bt_render.py <json> --still` -> stills/sheet.jpg + scan/scan.txt (bt_scan runs automatically). Read it; fix framing, overlaps, hidden faces before any full render.
4a. **Acting preview (CPU, ~15 min for a whole episode):** `OUT=<work>/prevw BT_ENGINE=WORKBENCH BT_NOSET=1 BT_STEP=2 BT_SCAN=0 BT_SIZE=270x480 python3 -I bt_render.py <json>`, then `python3 -I bt_preview.py <json> prevw --sheets` -> preview.mp4 (grey world, characters + props, with the voice) + acting/sNN.jpg (8 moments per shot labelled with time + spoken word). Read every sheet: hidden faces (letter/hands/heads in front), characters outside the frame, everyone doing the same thing, beats on the wrong word. EEVEE/Cycles with the full set is 60-160 s per frame on the workspace CPU: never use it for motion checks. Re-render only changed shots (delete their frames first; existing frames are skipped).
4b. **PRE-FLIGHT before ANY Kaggle push (user, Dec 4 2026: 'why more mistakes since Kaggle?'). Never skip.**
   - Smoke test EVERY shot locally: `BT_SCAN=0 BT_SIZE=180x320 python3 -I bt_render.py <json> --still` (no 4K pack needed). Any Traceback = fix first. Cause of the Dec 4 mailbox01 failure: untested new prop code (porch light) crashed on Kaggle after 20 min; the same local test found it in 7 min afterwards.
   - File check: every path the story/set uses (glb/lite pines, avatars, kenney, anims, faces, music) must be in the job bundle (`extra`). Dec 4: glb/lite was missing -> no pines.
   - New props/sets/avatars: send a 2-3 shot test (`shots`) first, never a whole episode with several new things at once.
   - Account 2 (amelia7041) is NOT phone-verified yet (Dec 4): never use or check it until the user says so; pin jobs `"account":"1"`.
5. **Render on Kaggle GPU (default, all from the phone; details in kaggle/README.md).**
   - Make `jobs/<slug>/`: the story json, durs.json, audio/ and `job.json` `{"slug":..,"story":"<slug>.json","mode":"stills","size":"1080x1920"}`. If the 4K pack is missing repo folders, add `"extra":["rigs","faces","sets","bk","sfx","music","hdr"]`.
   - Add `RENDER`, and `STATUS` containing `queued <UTC yyyy-mm-dd HH:MM>`. Commit, then `git -c push.negotiate=true push`.
   - The bot commits STATUS often, so always `git pull --rebase` before pushing, and only dispatch after the push really landed (HEAD == origin/main).
   - To re-run a job, don't edit STATUS: dispatch kaggle-render with inputs `{"job":"<slug>","force":"true"}` (curl POST needs `-H 'Content-Type: application/json'`).
   - Action kaggle-render uploads the job as dataset `<user>/town-job` and starts kernel `<user>/town-render` on T4 x2.
   - **Two Kaggle accounts (Dec 3, 2026):** 1 = aaamirwattoo (secrets KAGGLE_*), 2 = amelia7041, the wife's own account (secret KAGGLE_USERNAME2, which holds her KGAT token).
     - A job goes to the first account whose kernel is free. The user does NOT want one video split across both accounts.
     - kaggle-collect moves a job stuck 40+ min in one account's queue to the other, but only if that account has its 4K pack. The Kaggle API cannot cancel the old queued version: tell him to cancel it.
     - Dispatch input `account` (1|2) or job.json `"account"` pins an account. STATUS ends with `acct=N`.
     - The 4K pack for account 2: Actions assets-4k with input account=2 (first build Dec 3).
     - User rule: only use account 2 when account 1 is busy or queued. Never start runs on it just to test.
   - kaggle-collect runs every 2 h. It publishes the result as a pre-release `render-<slug>-MMDD-HHMM` (stills: sheet.jpg + stills/; final: `<slug>.mp4` + chk.jpg; always status.json + log.txt), sets STATUS to done/failed, and starts the next waiting job.
   - Once the user says it is done: `POST actions/workflows/kaggle-collect.yml/dispatches` with `{"ref":"main"}`, then read `releases?per_page=5` on `https://api.github.com/repos/horizon-academy-pk/town-assets/`.
   - kaggle-collect also adopts a COMPLETE kernel whose job is still 'rendering' (adopt_finished), so a job that moved accounts is not lost.
   - Download an asset: `curl -L -H 'Accept: application/octet-stream' <asset url> -o f`.
   - Order: GPU stills first (minutes), fix them, then `"mode":"final"` with a new RENDER commit and STATUS queued again. To test a few shots, add `"shots":"3,7"`.
   - **Never check Kaggle yourself (user, Dec 4, 2026: 'tm ne check nai krna kabhi bhi kaggle ko').**
     - No send_later or scheduled checks, and no polling or sleep loops on kernel status.
     - After pushing a job, tell him once that it is submitted and stop.
     - He watches Kaggle himself and tells you when it is done. Only then dispatch kaggle-collect once, download the release and check the result.
   - Only if Kaggle is down: render on the workspace CPU with bt_watch.py (450x800 EEVEE, old way).
6. Check the result: chk.jpg, volumedetect, near-black or too-bright frames. Kaggle does not keep frames, so a fix means a `shots` test, then the final again.
7. Send with everything from the delivery rule.
Speed (measured Dec 2026):
- Workspace CPU (EEVEE, 450x800): ~7 frames/min. Fallback only.
- Kaggle T4 x2 (Cycles, 1080x1920, 96 samples, Hollowmere with 1-2 chars, fog box): ~15-21 s/frame per GPU, so ~9-10 s/frame with both GPUs.
- At that speed a 2-min video (24 fps = 2,880 frames) takes ~7.5 h, too slow for ~30 GPU h/week.
- Defaults for finals: `"gpuSamples":48` (OIDN cleans the noise) and job `"size":"864x1536"` (post upscales to 1080x1920). Together that should be ~2.5x faster, ~3 h per video. Drop the fog box in shots that don't need it.
- Fixed costs per run: 4K pack unpack 40 s, setup ~1 min.
- Measured Dec 2, new system (864x1536, 48 samples, snowfall made once per shot): ~2.9-3.0 s/frame with both T4s, so ~2 h for 2,500 frames. The first run (flakes re-created every frame) never finished in 7.7 h.
- Kernels can sit 'queued' for hours, even with 10+ h quota left. On Dec 2-3 every version stayed queued overnight. Job `"machine":""` lets Kaggle pick its default GPU. A fresh push in the morning started.
- The user cancels stuck versions himself and asks to resubmit (dispatch with force). Never push a new version over a RUNNING render.
- Each check is one collect dispatch; don't sit in long sleeps while the user is chatting.
- Anim crowds max 8. Final post outputs 30 fps 1080x1920.

## 9. story.json schema
```
{ "title":"Never Answer The Door Twice","slug":"rule05","fps":24,"size":[450,800],"samples":3,"gpuSamples":96,"capStyle":"clean",
  "look":"mafia","set":"hollowmere","music":"horror","musicChanges":[{"shot":30,"music":"file:music/neon_heist_groove.mp3"}],
  "capY":1300,"voiceFx":"funny","pad":0.4,"rim":true,"dust":false,
  "cast":{ "max":{...see section 3...}, "don":{...} },
  "shots":[ {
     "line":"In Hollowmere, you never answer the door twice.","hot":["never","twice"],"pad":0.4,"dur":null,"insert":false,"noFix":false,
     "set":"office","look":null,"fog":null,"maxLamps":6,"slow":1.0,"rim":true,
     "cam":{"p0":[6,-12,5.5],"p1":[4,-9,5],"l0":[0,7,4],"l1":[0,7,4],"lens":24,"dist":1.0,"fstop":5.6,"orbit":null,"r":10,"h":4,"hand":0.05,"shake":[1.2]},
     "chars":[{"id":"don","cast":"don","x":0,"y":10.6,"rz":"cam","pose":"stand","look":"max","face":"Sinister","faceAt":[[1.2,"Evil Skeptic"]],"talk":true,"mouth":["Serious Scar Face","Sinister"]},
              {"id":"max","cast":"max","x":-1.5,"y":2,"rz":"3q:don","pose":"idle","look":"don","to":[-1.5,4],"toDur":1.5,"toAt":0,"glide":false,"back":false,"poseEnd":"idle","anim":null,"animStart":0,"loop":true}],
     "crowd":{"cast":"soldier","n":6,"mode":"ring|grid|line","r":4.2,"cols":3,"x0":-6,"x1":6,"y0":6,"y1":12,"pose":"stand","to_dy":-3},
     "props":[{"type":"rule_board","text":"NEVER ANSWER|THE DOOR TWICE","num":"RULE #05","x":3,"y":3,"rz":-15},{"type":"car","x":-3,"y":-30,"rz":0,"lights":true},
              {"type":"envelope","x":1,"y":-2},{"type":"box","sx":2,"sy":2,"sz":2,"x":5,"y":4},{"type":"redlight","x":-4,"y":3},{"glb":"palm.glb","x":5,"y":10}],
     "watcher":[-6,14,0],
     "fx":[{"type":"muzzle","times":[0.8,1.1]},{"type":"impact","times":[0.85],"pos":[0,6,3],"glass":true},{"type":"flash","t":0.5}],
     "freeze":{"t":1.2,"dur":0.6,"label":"THE RING?!","cx":540,"cy":900,"r":160},
     "text":"RULE #05","badge":"KNOCK 2","sfx":["bell@0","gunshot@0.8","steps"],"silence":false,"caption":true } ] }
```
Durations come from durs.json (clip + pad; last shot +0.8).
