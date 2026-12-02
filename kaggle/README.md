# Kaggle GPU rendering (no laptop needed)

```
Claude (chat, phone)  --git push jobs/<slug>/RENDER-->  GitHub Action kaggle-render
      ^                                                    | uploads job as dataset <user>/town-job
      |                                                    v kaggle kernels push <user>/town-render (GPU T4 x2)
      |   GitHub release render-<slug>-MMDD-HHMM  <--  kaggle-collect (every 2 h / on demand) downloads the output
```

## One-time setup (owner, from the phone browser, "Desktop site" on)
Repo -> Settings -> Secrets and variables -> Actions -> New repository secret:
- `KAGGLE_USERNAME`, `KAGGLE_KEY` - kaggle.com -> Settings -> API -> Create New Token (kaggle.json holds both)
- `SKETCHFAB_TOKEN` - sketchfab.com -> Settings -> Password & API (only for the 4K pack)
Kaggle account must be phone-verified (GPU + internet). Then run Actions -> assets-4k once.

## A job
`jobs/<slug>/`: `<slug>.json` (story), `durs.json`, `audio/sNN.wav` (from `bt_post.py --split`), `job.json`, then `RENDER` + `STATUS` (`queued <UTC time>`).
job.json: `{"slug":"rule06","story":"rule06.json","mode":"stills|final","size":"1080x1920","fps":24,"shots":"0,3"(optional test),"budget_h":10.8,"extra":[repo folders to ship when the 4K pack lacks them]}`
- `stills`: one frame per shot at full size -> sheet.jpg + stills/ (minutes)
- `final`: all frames (one Blender per GPU, `--part k/n`), bt_post -> `<slug>.mp4` + chk.jpg
- `shots` set: only those shots, plain test clip

STATUS flow: queued -> rendering -> done/failed (`release=<tag>`), or waiting when the kernel is busy.

## Kernel facts
- Kaggle's Python is older than bpy's: the kernel makes a uv Python 3.13 venv with `bpy==5.3.0`.
- Cycles + OptiX (T4 has RT cores), OptiX denoiser, adaptive sampling (`gpuSamples`, default 96), JPEG frames in /tmp, outputs in /kaggle/working.
- Quota ~30 GPU h/week, 12 h per session (budget_h 10.8 stops early). P100 is retired; T4 x2 only.
- Local test without GPU: `TOWN_ALLOW_CPU=1 TOWN_SIZE=216x384 python3 town_render.py` with a fake /kaggle/input.
