# Stick Figure Shorts

Use [SKILL.md](SKILL.md) to make a new episode with the five original vector rigs. The walking joints and phone move through 3D coordinates under a perspective camera. Characters and scenery use 2.5D vector art.

Run from this folder with Node 18+, npm and FFmpeg installed.

```sh
npm install --no-audit --no-fund
npm run cast
npm run sample
```

The commands produce cast.png and Midnight_Call.mp4. For a new story copy scripts/cake-call.cjs to another file in scripts, author a different set, draw function and cue sheet, then pass the new file to scripts/render.cjs. See [direction.md](references/direction.md) for the reference timing and [effect credits](assets/foley/CREDITS.txt) for the audio sources.

The original white-head project remains intact in legacy/. Its old options and imports work from there. The top-level Python entry points now call the five-character renderer.
