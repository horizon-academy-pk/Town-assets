"""bt_dress.py - set dressing tables shared by bt_rail (Blender) and bt_check (no Blender)."""
# Dec 10 (direct01 review: 'set khaali hai'): a lived-in military platform from REAL downloaded models (4K pack).
# (path, x, y, rz, height or ('len', L)); keep them off the acting spots (near platform x 8-20 / y 62-88, far x -10..-20 / y 92-108)
DRESS = [
    ('4k/models/sf/sandbag_wall_24mb_35f39f.glb', 27, 92, 15, ('len', 13)), ('4k/models/sf/sandbag_wall_24mb_35f39f.glb', 24, 50, -20, ('len', 11)),
    ('4k/models/ph/wooden_crate_01/wooden_crate_01.gltf', 31, 72, 10, 2.8), ('4k/models/ph/wooden_crate_02/wooden_crate_02.gltf', 33.5, 69, -25, 2.6),
    ('4k/models/ph/wooden_crate_01/wooden_crate_01.gltf', 32, 70.5, 30, 2.8, 2.8), ('4k/models/ph/Barrel_01/Barrel_01.gltf', 28, 58, 0, 3.0),
    ('4k/models/ph/Barrel_02/Barrel_02.gltf', 29.8, 56.6, 40, 3.0), ('4k/models/ph/metal_jerrycan/metal_jerrycan.gltf', 30.5, 74.5, 15, 1.6),
    ('4k/models/sf/military_tent_d0d6d9.glb', 46, 102, -15, 9.0), ('4k/models/sf/watch_tower_042f32.glb', 38, 124, 20, 26.0),
    ('4k/models/ph/painted_wooden_bench/painted_wooden_bench.gltf', 22, 99, 90, 2.4),
    # far platform (enemy side)
    ('4k/models/sf/sandbag_wall_24mb_35f39f.glb', -21, 112, 80, ('len', 12)), ('4k/models/ph/wooden_crate_02/wooden_crate_02.gltf', -26, 92, 20, 2.6),
    ('4k/models/sf/old_ammo_crate_6a834e.glb', -12.5, 89, 10, 1.4), ('4k/models/ph/Barrel_01/Barrel_01.gltf', -27, 101, 0, 3.0),
    ('4k/models/ph/Barrel_02/Barrel_02.gltf', -28.5, 99.4, 0, 3.0), ('4k/models/sf/military_tent_d0d6d9.glb', -48, 112, 25, 9.0),
]
