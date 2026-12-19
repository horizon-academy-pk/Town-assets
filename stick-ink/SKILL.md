---
name: stick-ink
description: Make 9:16 flat ink-cartoon stick figure gag Shorts (ibumbatoons-like: orange ball-head Zaid, thick black outlines, flat colours) on layered 2.5D sets from code-drawn or ChatGPT/Gemini images. Use for stick figures / stick wali video / stick short.
---

# Stick Ink Shorts (v3 – current)

The user rejected the Blender stick version (characters lacked clarity). This 2D engine is the one to use.
Look = his reference (ibumbatoons): flat colours, NO shading, thick black outline (4.5-5.5 px at 720 logical), big round white eyes touching each other with tiny dot pupils, brows and mouth as plain lines, round skin-colour fists, thin black limbs, small black oval shoes. Bright daylight colours. Close-ups blur the background like the reference.

## Files
- `ink.cjs` engine (node + @napi-rs/canvas). Logical canvas 720x1280.
  - `S.char(castOrName, pose, face)` origin = feet. Head r=66, height ~312. pose `{hl,hr:[x,y] hand targets, fl,fr:[x,y,lift], lean, bob, squash, headDy, headTilt, props}`; face `{turn -1..1, gx,gy, lid 0..1 (0.45 = smug half lid), blink, brow -1 angry..1 surprised, mouth smile|smirk|flat|frown|o|gasp|grin|teeth, vein 0..1, eye size, pupil size, away}`.
  - Cast: zaid (orange #d4561a / purple, hero), bilal (teal, goatee), ali (red, glasses), sana (yellow, pony), hina (blue, bob). Same cast every video.
  - 2.5D camera: every element lives on a card at depth z (1000 = character plane; sky 9000, hills 4500, houses 2600, back wall 1100, foreground bush 700). `S.at(z, fn)` draws a card; `S.look(x,y,z,zoom)` builds a camera that centres point (x,y) of plane z at that zoom. Near cards scale and shift more -> real parallax on pushes/pans. Skip cards closer than the camera automatically.
  - `imageLayer(file, ox,oy,w,h, blur)` turns a ChatGPT/Gemini PNG into a card.
- `render.cjs ep.cjs out.mp4 1080` or `render.cjs ep.cjs sheet.jpg 360 f1,f2,...` (contact sheet). 15 s renders in ~30 s on CPU, so render here; no GitHub needed.
- `mix.py` mixes cues `[frame, sfxName, gain, start, dur, pan, 'loop']` from `sfx/` (copy needed files from Town-assets `sfx/army`, check CREDITS: names can lie). Normalised to -1 dB peak.
- `examples/fresh-paint.cjs`: full sample (yard, low fence, garden wall, cat, roller, bucket). Copy its structure: buildLayers (cached + blurred copies), props, character/animal state functions per shot, camera per shot, cues, time remap for pacing.

## Environments: two ways
A. **Code-drawn** (default when the user is away): flat shapes + outline + sparse hatch strokes, like fresh-paint's sky/hills/houses/wall/ground/front bush. Keep each depth on its own card.
B. **ChatGPT / Gemini images** (when he wants richer sets): give him one prompt per layer, all with: "flat 2D cartoon background, thick black outlines, flat bright colours, light sketchy hatching, no characters, no text, 9:16" and for mid/foreground layers "isolated on a transparent background (PNG)". Layers: 1 sky+far, 2 main set (buildings/fence/ground, empty space where characters stand), 3 foreground props (bush, tree trunk). Load with `imageLayer` at depths 6000 / 1000-1100 / 700. Props that characters touch (fence boards, door, car, bucket) stay code-drawn so they can animate.

## Directing rules (from feedback)
- Gag shape: happy routine -> antagonist/cause nobody notices -> discovery (gasp) -> close-up reaction pair (antagonist smug / hero angry with vein) -> hero acts -> payoff that hits him -> one aftermath beat. 12-15 s. Readable on mute.
- Something must happen by 1.5-2 s. Use a time remap to speed up any setup.
- Shots: wide establishing with slow push, medium for discovery, close-ups (zoom 3-4, blurred bg) for faces, back to wide/medium for action. Light handheld drift always; shake only on impacts.
- Characters always grounded (feet on GROUND line or hidden behind props), hands touch what they hold, eye lines point at what they look at.
- Check a contact sheet of every shot before the full render, then the final contact sheet and loudness.
- Deliver with catchy title, description+tags (credit CC BY music, e.g. Kevin MacLeod) and a thumbnail prompt.
