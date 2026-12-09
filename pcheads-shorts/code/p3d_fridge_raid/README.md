# Midnight Fridge Raid (Dec 2026, 37 s, full 3D, ElevenLabs Nib + Adam)
Episode built on p3d_fridge_test v2. All beats are timed from timeline3.json (lines3.py builds it from the split ElevenLabs lines, TEMPO 1.1), so new voice takes re-time the whole animation automatically.
Setup: copy this folder to ~/p3d, mkdir vo3 && cp vo/*.wav vo3/, symlink node_modules + qm (see p3d_fridge_test/README.md), download the kitchen GLBs.
Run: (node server.js &); SCENE=scene3.html TLF=timeline3.json node render.js peek <times>; 3 parallel `render.js all fr3 a b` jobs (~7 min for 1121 frames); python3 post3.py
Edit choreography in scene3_body.js, then `cat scene3_head.js scene3_body.js > scene3.html`.
