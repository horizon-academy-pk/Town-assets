# 3D test: Midnight Fridge Raid (Dec 2026)
Full-3D PC-Heads cast (cast3d.js: monitor head with live canvas face, CPU body, stick limbs, walk/tiptoe/sneak/zombie gaits, head turn / look-back, fall).
Kitchen = Quaternius house_interior_pack (raw.githubusercontent.com/trebeljahr/quaternius-showcase/HEAD/public/glb/house_interior_pack/<Name>.glb) + code-built fridge with opening door.
Folder layout: ln -s ~/pcheads_ep/node_modules node_modules; ln -s ~/pcheads_assets/qm qm
Run: python3 vo.py; python3 lines.py; node server.js & ; node render.js peek 2.6 8.4; node render.js all fr; python3 post.py

## v2 (approved direction, Dec 2026)
scene2.html + cast3d.js (springs, squash/stretch, eye-pop, neck stretch, '!' pop, hearts/sweat/Zzz/fan-smoke particles, love/raise/chew faces), post2.py (whip blur, speed lines, WHO'S WORSE freeze, new SFX).
Run: python3 lines.py; node server.js & ; SCENE=scene2.html node render.js peek 2.1 7.8; SCENE=scene2.html node render.js all fr2 0 230 & SCENE=scene2.html node render.js all fr2 230 459; python3 post2.py
