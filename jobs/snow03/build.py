"""snow03: Army Secret Missions ep.3 'The Second Snowman' (Dec 11 2026).
Frozen-lake snow base (south shore, lake to +Y). Two snowmen, we built one. Backwards boot prints (snow piled behind the heels)
lead from the new snowman out across the lake = somebody came IN backwards. The new snowman has boots and sneezes: a Viper spy.
Ten Vipers cross the lake; Brooks misses again; Hawk shoots the thin ice; they go for a swim. Voices: ElevenLabs
(hawk Little Dude II, brooks Quibble, viper Golubhai villain, reed Jacob L. military)."""
import json
G = 'gun:AssaultRifle_1'; GV = 'gun:AssaultRifle2_1'
def c(base, **k): d = dict(base); d.update(k); return d
L = dict(set='frozen_lake')
# ---------------- geography (south shore base, lake = +Y) ----------------
H = dict(id='hawk', cast='hawk', prop=G, propShow='always'); B = dict(id='brooks', cast='brooks', prop=G, propShow='always')
R = dict(id='reed', cast='reed'); S1 = dict(id='s1', cast='s1', prop=G, propShow='always')
HP = dict(x=0, y=-126.5); BP = dict(x=3.3, y=-126.5); RP = dict(x=-3.3, y=-126.5)
SM1 = [-6.2, -131.5]; SM2 = [6.2, -131.5]
SNOW1 = {"type": "snowman", "x": SM1[0], "y": SM1[1], "scarf": True, "hat": False, "still": True, "scenery": True}
SNOW2 = {"type": "snowman", "x": SM2[0], "y": SM2[1], "scarf": False, "hat": True, "still": True, "scenery": True}
BOOTS = [{"type": "boot", "x": SM2[0]-0.75, "y": SM2[1]-1.1, "rz": 0, "s": 0.75}, {"type": "boot", "x": SM2[0]+0.75, "y": SM2[1]-1.1, "rz": 0, "s": 0.75}]
TRAIL = {"type": "bprints", "p0": [6.4, -128.6], "p1": [9.6, -40], "step": 1.5}
import math as _m
_d = [TRAIL["p1"][0]-TRAIL["p0"][0], TRAIL["p1"][1]-TRAIL["p0"][1]]; _n = _m.hypot(*_d); _u = [_d[0]/_n, _d[1]/_n]
PR6 = [TRAIL["p0"][0]+_u[0]*4.5+(-_u[1])*-0.42, TRAIL["p0"][1]+_u[1]*4.5+_u[0]*-0.42]   # 7th print (left foot), its heel pile is behind it
DRESS = [{"type": "model", "path": "4k/models/sf/sandbag_wall_24mb_35f39f.glb", "x": -14.5, "y": -117, "rz": 0, "length": 12},
         {"type": "model", "path": "4k/models/sf/sandbag_wall_24mb_35f39f.glb", "x": 14.5, "y": -117, "rz": 0, "length": 12},
         {"type": "model", "path": "4k/models/sf/military_tent_d0d6d9.glb", "x": -27, "y": -138, "rz": 20, "height": 9},
         {"type": "model", "path": "4k/models/sf/watch_tower_042f32.glb", "x": 31, "y": -127, "rz": -15, "height": 26},
         {"type": "model", "path": "4k/models/ph/wooden_crate_01/wooden_crate_01.gltf", "x": -21, "y": -126, "rz": 10, "height": 2.8},
         {"type": "model", "path": "4k/models/ph/wooden_crate_02/wooden_crate_02.gltf", "x": -23.5, "y": -128.5, "rz": -25, "height": 2.6},
         {"type": "model", "path": "4k/models/ph/Barrel_01/Barrel_01.gltf", "x": 20, "y": -124, "rz": 0, "height": 3.0}]
BASE = DRESS + [SNOW1, SNOW2] + BOOTS + [TRAIL]
THIN = {"type": "thinice", "x": 0, "y": -84, "r": 12.5}
LAKE = DRESS + [TRAIL, THIN]
# heroes behind the sandbags for the fight (facing the lake, +Y)
HF = dict(x=-8, y=-121); BF = dict(x=-12.5, y=-121.5); RF = dict(x=8, y=-121); SF = dict(x=12, y=-121.5)
LOOKLAKE = [0, -80, 4]
VX = [-8, -4, 0, 4, 8]
def vipers(y0, y1=None, dur=2.2, face='evil', act=None, n=10, **k):
    out = []
    for i in range(n):
        row = i // 5; x = VX[i % 5] + (2.0 if row else 0); y = (y0 - 6*row)
        d = dict(id=f'v{i}' if i < 3 else f'crowdv{i}', cast='viper', x=x, y=y, face=face, prop=GV, propShow='always')
        if y1 is not None: d.update(to=[x, y1 - 6*row], toDur=dur)
        if act: d['act'] = act(i)
        d.update(k); out.append(d)
    return out
HOLE_Y = -84
def swimmers(act=None, face='cold', sink=None, prop=True, **k):
    out = []
    for i in range(10):
        row = i // 5; x = VX[i % 5] + (2.0 if row else 0); y = HOLE_Y + 3 - 6*row
        d = dict(id=f'v{i}' if i < 3 else f'crowdv{i}', cast='viper', x=x, y=y, face=face)
        if prop: d.update(prop=GV, propShow='always')
        if sink: d['sink'] = sink
        else: d['z'] = -3.0
        if act: d['act'] = act(i)
        d.update(k); out.append(d)
    return out
HOLE = {"type": "hole", "x": 0, "y": HOLE_Y, "r": 12.5}
WIDE_BASE = {"p0": [0, -108.5, 7.0], "p1": [0, -110.5, 6.6], "l0": [0, -129, 5.4], "l1": [0, -129, 5.4], "lens": 20, "dist": 1.0}

S = [
 # ================= ACT 1: TWO SNOWMEN =================
 dict(line="This morning, our snow base had two snowmen.", **L, props=BASE, cam=WIDE_BASE, sfx=["wind_mountain:0.35@0"],
      overlays=[{"type": "title", "text": "2 SNOWMEN.|WE BUILT 1.", "t": 0, "dur": 1.6, "y": 0.15}],
      chars=[c(H, **HP, face='confused', act=[[0, 'ready', 'confused', {'look': SM2+[4.5]}], ['w:two', 'scratch', 'stare', {'look': SM2+[4.5]}]]),
             c(B, **BP, face='happy', act=[[0, 'hips', 'happy', {'look': 'cam'}], ['w:snowmen', 'wave', 'excited', {'look': 'cam'}]]),
             c(R, **RP, face='calm', act=[[0, 'cross', 'calm', {'look': SM1+[4.5]}], ['w:base', 'nod', 'proud', {'look': SM1+[4.5]}]])]),
 dict(line="We only built one.", **L, props=BASE, pad=0.3, cam={"preset": "INTRO_PUSH", "at": "hawk", "yaw": -15},
      chars=[c(H, **HP, face='deadpan', tag={"name": "HAWK", "role": "Scout", "until": 2.5},
               act=[[0, 'keep', 'deadpan', {'look': 'cam'}], ['w:one', 'think', 'cringe', {'look': SM2+[4.5]}]])]),
 dict(line="But nobody noticed. Because of the footprints.", **L, props=BASE, cam={"p0": [-2.5, -119, 4.0], "p1": [-2.0, -120.2, 3.9], "l0": [2.1, -126.5, 5.2], "l1": [2.1, -126.5, 5.2], "lens": 26, "dist": 1.0},
      chars=[c(B, **BP, face='happy', act=[[0, 'point', 'excited', {'look': [11, -60, 0]}], ['w:footprints', 'keep', 'proud', {'look': [11, -60, 0]}]]),
             c(R, x=0.2, y=-126.5, face='calm', act=[[0, 'cross', 'calm', {'look': [11, -60, 0]}], ['w:Because', 'nod', 'think', {'look': [11, -60, 0]}]])]),
 dict(line="A trail led out of the base, across the frozen lake.", **L, insert=True, props=BASE,
      overlays=[{"type": "arrow", "t": 0.6, "dur": 1.6, "on": [9.3, -62, 0.5], "dx": 0.2, "dy": -1}],
      cam={"p0": [10.8, -119, 2.2], "p1": [11.4, -112.5, 2.6], "l0": [7.6, -105, 0.2], "l1": [9.4, -60, 0.5], "lens": 24, "dist": 1.0}),
 dict(line="The spy ran away! Good riddance!", voice='brooks', **L, props=BASE, cam={"preset": "MEDIUM_PUSH", "at": "brooks"},
      chars=[c(B, **BP, face='excited', talk=True, tag={"name": "BROOKS", "role": "Sergeant", "until": 2.4},
               act=[[0, 'fistpump', 'excited', {'look': 'cam'}], ['w:riddance', 'wave', 'laugh', {'look': [11, -60, 3]}]])]),
 dict(line="Let him go. We have work to do.", voice='reed', **L, props=BASE, pad=0.3, cam={"preset": "INTRO_PUSH", "at": "reed", "yaw": 15},
      chars=[c(R, **RP, face='calm', talk=True, tag={"lines": ["Captain Reed", "Rank: Captain"], "until": 2.6},
               act=[[0, 'cross', 'calm', {'look': 'cam'}], ['w:work', 'nod', 'determined', {'look': 'cam'}]])]),
 # ================= ACT 2: BACKWARDS =================
 dict(line="Something was wrong with those prints.", **L, props=BASE, cam={"preset": "MEDIUM_PUSH", "at": "hawk", "yaw": -30},
      chars=[c(H, x=1.5, y=-124.5, face='think', act=[[0, 'think', 'think', {'look': [6.6, -123, 0]}], ['w:wrong', 'keep', 'curious', {'look': [6.6, -123, 0]}]])]),
 dict(line="The snow was piled up behind every heel.", **L, insert=True, props=BASE,
      overlays=[{"type": "ring", "t": 0.5, "dur": 1.6, "on": [PR6[0], PR6[1]-0.5, 0.15], "r": 0.11}],
      cam={"preset": "PROP_INSERT", "at": [PR6[0], PR6[1], 0.1], "yaw": -20, "scale": 1.6, "blur": False}),
 dict(line="That only happens when you walk backwards.", **L, props=BASE, cam={"preset": "INTRO_PUSH", "at": "hawk", "roll": [6, 9]},
      chars=[c(H, x=1.5, y=-124.5, face='curious', act=[[0, 'keep', 'curious', {'look': 'cam'}], ['w:backwards', 'point', 'gasp', {'look': [11, -60, 1]}]])]),
 dict(line="Who walks backwards in the snow?", voice='brooks', **L, props=BASE, cam={"preset": "MEDIUM_PUSH", "at": "brooks", "yaw": -15},
      chars=[c(B, x=9.5, y=-127.5, face='confused', talk=True, act=[[0, 'shrug', 'confused', {'look': 'cam'}], ['w:snow', 'scratch', 'deadpan', {'look': 'hawk'}]])],
      _off={'hawk': [1.5, -128, 4.4]}),
 dict(line="Someone who wants you to think he left.", **L, props=BASE, cam={"preset": "MEDIUM_PUSH", "at": "hawk", "yaw": -25},
      chars=[c(H, x=1.5, y=-124.5, face='smug', act=[[0, 'keep', 'determined', {'look': 'brooks'}], ['w:think', 'keep', 'smug', {'look': 'cam'}]])],
      _off={'brooks': [9.5, -127.5, 4.4]}),
 dict(line="Nobody left. Somebody came in.", **L, insert=True, props=BASE,
      overlays=[{"type": "arrow", "t": 0.9, "dur": 1.3, "on": [7.3, -116, 1.5], "dx": -0.1, "dy": 1}],
      cam={"p0": [13.5, -78, 3.2], "p1": [12.5, -88, 3.0], "l0": [7.6, -112, 0.8], "l1": [6.6, -127, 2.6], "lens": 26, "dist": 1.0}),
 dict(line="And he was still inside the base.", **L, props=BASE, sfx=["heartbeat@0.1"],
      cam={"p0": [13, -115, 9.5], "p1": [12.2, -116, 9.0], "l0": [-1, -128.5, 2.8], "l1": [-1, -128.5, 2.8], "lens": 22, "dist": 1.0, "roll": [-10, -12]},
      chars=[c(H, **HP, face='nervous', act=[[0, 'lookaround', 'nervous'], ['w:still', 'keep', 'worried']]),
             c(B, **BP, face='scared', act=[[0, 'keep', 'scared', {'look': [20, -140, 4]}], ['w:inside', 'tremble', 'panic', {'look': [-20, -125, 4]}]]),
             c(R, **RP, face='worried', act=[[0, 'keep', 'worried', {'look': [-27, -138, 4]}], ['w:base', 'ready', 'determined', {'look': 'hawk'}]])]),
 dict(line="Then where is he, Hawk?", voice='reed', **L, props=BASE, cam={"preset": "MEDIUM_PUSH", "at": "reed", "yaw": 20},
      chars=[c(R, **RP, face='worried', talk=True, act=[[0, 'hips', 'worried', {'look': 'hawk'}], ['w:Hawk', 'keep', 'curious', {'look': 'hawk'}]])],
      _off={'hawk': [0, -129.5, 4.4]}),
 dict(line="I looked at the snowmen.", **L, props=BASE, pad=0.4, cam={"p0": [-1.5, -110.5, 7.5], "p1": [-1.2, -111.5, 7.2], "l0": [0, -131.5, 3.6], "l1": [0, -131.5, 3.6], "lens": 22, "dist": 1.0},
      chars=[c(H, **HP, back=True, face='think', act=[[0, 'think', 'think', {'look': SM1+[4.8]}], ['w:snowmen', 'keep', 'curious', {'look': SM2+[4.8]}]])]),
 dict(line="Ours had a carrot nose.", **L, insert=True, props=BASE, overlays=[{"type": "ring", "t": 0.4, "dur": 1.0, "on": [SM1[0], SM1[1]-1.2, 5.25], "r": 0.12}],
      cam={"preset": "PROP_INSERT", "at": [SM1[0], SM1[1], 4.6], "scale": 4.2, "blur": False}),
 dict(line="The new one had boots.", **L, insert=True, props=BASE, pad=0.25, sfx=["record_scratch:0.5@0.55"],
      overlays=[{"type": "ring", "t": 0.5, "dur": 1.0, "on": [SM2[0], SM2[1]-1.3, 0.6], "r": 0.16}],
      cam={"preset": "PROP_INSERT", "at": [SM2[0], SM2[1]-1, 0.9], "scale": 3.0, "blur": False}),
 dict(line="Boots? On a snowman? Fancy.", voice='brooks', **L, props=BASE, pad=0.4,
      cam={"p0": [14.5, -113, 4.8], "p1": [14, -114, 4.7], "l0": [8.6, -129.5, 4.2], "l1": [8.6, -129.5, 4.2], "lens": 26, "dist": 1.0},
      chars=[c(B, x=11.5, y=-127, face='curious', talk=True, act=[[0, 'scratch', 'curious', {'look': SM2+[5]}], ['w:Fancy', 'clap', 'smugcat', {'look': 'cam'}]])]),
 dict(line="Then the snowman sneezed.", punch=True, **L, props=[dict(p, sneeze=[1.05]) if p is SNOW2 else p for p in BASE], sfx=["boing:0.6@1.05"],
      cam={"p0": [SM2[0], -120, 5.0], "p1": [SM2[0], -120.3, 5.0], "l0": [SM2[0], -131.5, 3.8], "l1": [SM2[0], -131.5, 3.8], "lens": 30, "dist": 1.0}),
 dict(line="Achoo! I mean... hello.", voice='viper', vpitch=0, **L, props=[dict(p, burst=[0.05, 0.45]) if p is SNOW2 else p for p in BASE],
      sfx=["pop:0.5@0.05", "slide_whistle:0.4@1.4"], overlays=[{"type": "alert", "t": 0.25, "dur": 0.9, "on": "spy", "s": 0.75}],
      cam={"preset": "INTRO_PUSH", "at": "spy", "scale": 1.1},
      chars=[dict(id='spy', cast='viper', x=SM2[0], y=SM2[1], face='embarrassed', talk=True, prop='radio', propShow='always',
                  tag={"lines": ["Viper Spy", "Hidden: snowman"], "at": 1.6, "until": 4.2},
                  act=[[0, 'keep', 'gasp', {'look': 'cam'}], ['w:mean', 'shrug', 'embarrassed', {'look': 'cam'}], ['w:hello', 'wave', 'troll', {'look': 'cam'}]])]),
 dict(line="In his hand, a radio. Still on.", **L, props=[p for p in BASE if p is not SNOW2], sfx=["radio_static:0.4@0.3", "radio_beep@1.4"],
      overlays=[{"type": "ring", "t": 0.5, "dur": 1.4, "on": "spy", "r": 0.13}],
      cam={"preset": "MEDIUM_PUSH", "at": "spy", "yaw": -5, "scale": 1.3},
      chars=[dict(id='spy', cast='viper', x=SM2[0], y=SM2[1], face='smug', prop='radio', propShow='always',
                  act=[[0, 'keep', 'smug', {'look': 'cam'}], ['w:radio', 'point', 'smug', {'look': [16, -118, 6]}], ['w:Still', 'point', 'evil', {'look': [16, -118, 6]}]])]),
 dict(line="Too late. My squad is already coming.", voice='viper', vpitch=0, **L, props=[p for p in BASE if p is not SNOW2],
      cam={"preset": "MEDIUM_PUSH", "at": "spy", "yaw": -25},
      chars=[dict(id='spy', cast='viper', x=SM2[0], y=SM2[1], face='evil', talk=True, prop='radio', propShow='always',
                  act=[[0, 'laugh', 'evil', {'look': 'cam'}], ['w:squad', 'point', 'troll', {'look': [8, -60, 3]}], ['w:coming', 'keep', 'evil', {'look': 'cam'}]])]),
 # ================= ACT 3: THE LAKE =================
 dict(line="Across the frozen lake. Ten Vipers.", **L, props=LAKE, sfx=["marching@0"],
      overlays=[{"type": "title", "text": "10 VIPERS", "t": 0.9, "dur": 1.4, "y": 0.16}],
      cam={"p0": [-3, -76, 2.8], "p1": [-2.5, -74, 2.8], "l0": [0, -48, 5.2], "l1": [0, -50, 5.2], "lens": 32, "dist": 1.0},
      chars=vipers(-38, -48, 3.0, act=lambda i: [[0, 'keep', 'evil', {'look': 'cam'}], [f'{30+i*5}%', 'keep', 'smug' if i % 2 else 'evil', {'look': 'cam'}]])),
 dict(line="Ten? We are only four!", voice='brooks', **L, props=LAKE, cam={"preset": "MEDIUM_PUSH", "at": "brooks"},
      chars=[c(B, **BF, face='panic', talk=True, act=[[0, 'handshead', 'panic', {'look': 'cam'}], ['w:four', 'shake', 'terrified', {'look': 'cam'}]])]),
 dict(line="They had more men. We had the ice.", **L, props=LAKE, cam={"preset": "MEDIUM_PUSH", "at": "hawk", "scale": 1.15},
      chars=[c(H, **HF, face='determined', act=[[0, 'ready', 'determined', {'look': LOOKLAKE}], ['w:ice', 'keep', 'smug', {'look': 'cam'}]])]),
 dict(line="The lake was thin in the middle.", **L, insert=True, props=LAKE, pad=0.35, overlays=[{"type": "ring", "t": 0.5, "dur": 1.2, "on": [0, -84, 0.2], "r": 0.2}],
      cam={"p0": [-6, -104, 4.5], "p1": [-5, -100, 3.8], "l0": [0, -84, 0], "l1": [0, -84, 0], "lens": 26, "dist": 1.0}),
 dict(line="Hold your fire. Let them come.", voice='reed', **L, props=LAKE, cam={"preset": "MEDIUM_PUSH", "at": "reed", "yaw": 15},
      chars=[c(R, **RF, face='determined', talk=True, act=[[0, 'stop', 'determined', {'look': 'cam'}], ['w:come', 'keep', 'calm', {'look': LOOKLAKE}]])]),
 dict(line="They stepped onto the thin ice.", **L, props=LAKE, sfx=["marching@0"],
      cam={"p0": [-17, -98, 3.6], "p1": [-16, -97, 3.5], "l0": [0, -80, 4.8], "l1": [0, -81, 4.8], "lens": 24, "dist": 1.0},
      chars=vipers(-74, -84, 2.0, act=lambda i: [[0, 'keep', 'smug', {'look': [0, -121, 4]}]])),
 dict(line="Then they opened fire.", **L, props=LAKE, sfx=["machinegun@0.3", "shell_casings@0.8"], cam={"preset": "MEDIUM_PUSH", "at": "v1", "scale": 1.15},
      chars=[c(v, face='rage', act=[[0, 'aim', 'evil', {'at': ['hawk', 'brooks', 'reed'][i]}], ['w:opened', 'fire', 'rage', {'at': ['hawk', 'brooks', 'reed'][i]}]]) for i, v in enumerate(vipers(-84, n=3))],
      _off={'hawk': [-8, -121, 4.4], 'brooks': [-12.5, -121.5, 4.4], 'reed': [8, -121, 4.4]}),
 dict(line="Bullets hit the sandbags around us.", **L, props=LAKE, sfx=["gunshot:0.6@0.05", "gunshot2:0.6@0.35", "pop:0.5@0.7", "gunshot:0.5@1.0"],
      fx=[{"type": "sparks", "t": 0.05, "pos": [-9, -117, 2.2]}, {"type": "sparks", "t": 0.35, "pos": [-13, -117, 2.6]}, {"type": "sparks", "t": 0.7, "pos": [-6.5, -117, 1.6]}, {"type": "sparks", "t": 1.0, "pos": [-11, -117, 2.9]}],
      cam={"p0": [-24, -116, 5.0], "p1": [-23, -117, 4.8], "l0": [-10, -120, 3.4], "l1": [-10, -120, 3.4], "lens": 26, "dist": 1.0},
      chars=[c(H, **HF, face='gasp', act=[[0, 'cower', 'gasp', {'look': LOOKLAKE}], ['w:around', 'keep', 'determined', {'look': LOOKLAKE}]]),
             c(B, **BF, face='panic', act=[[0, 'cower', 'panic', {'look': LOOKLAKE}], ['w:sandbags', 'tremble', 'scared', {'look': 'hawk'}]])]),
 dict(line="My turn!", voice='brooks', **L, props=LAKE, sfx=["machinegun@0.15", "shell_casings@0.5"], cam={"p0": [-20, -112.5, 4.0], "p1": [-19.6, -113, 4.0], "l0": [-12.5, -121.5, 4.3], "l1": [-12.5, -121.5, 4.3], "lens": 30, "dist": 1.0},
      chars=[c(B, **BF, face='rage', talk=True, act=[[0, 'aim', 'rage', {'at': 'v1'}], ['w:turn', 'fire', 'furious', {'at': 'v1'}]])],
      _off={'v1': [-4, -84, 4.4]}),
 dict(line="Brooks missed. Again.", **L, props=LAKE, pad=0.3, sfx=["pop:0.4@0.1", "pop:0.4@0.4", "whistle_fall:0.5@0.95", "cartoon_thunk:0.4@1.2"],
      fx=[{"type": "sparks", "t": 0.05, "pos": [-6, -80, 0.3]}, {"type": "sparks", "t": 0.3, "pos": [-2, -79, 0.3]}, {"type": "sparks", "t": 0.55, "pos": [3, -81, 0.3]}],
      cam={"p0": [-19, -92, 4.4], "p1": [-18.5, -91.5, 4.4], "l0": [-3, -84, 4.6], "l1": [-3, -84, 4.6], "lens": 26, "dist": 1.0},
      chars=[c(v, face='smugcat', act=[[0, 'flinch', 'gasp', {'look': [-12.5, -121.5, 4]}], ['w:Again', 'laugh' if i % 2 else 'shrug', 'troll' if i % 2 else 'deadpan', {'look': [-12.5, -121.5, 4]}]]) for i, v in enumerate(vipers(-84, n=3))]),
 dict(line="I aimed at the ice, right at their feet.", **L, props=LAKE, cam={"preset": "MEDIUM_PUSH", "at": "hawk", "scale": 1.05},
      chars=[c(H, **HF, face='determined', act=[[0, 'aim', 'determined', {'at': 'v1'}], ['w:ice', 'aim', 'determined', {'at': [0, -84, 0.1]}]])],
      _off={'v1': [-4, -84, 4.4]}),
 dict(line="One shot.", **L, props=LAKE, pad=0.25, sfx=["gunshot@0.45"], cam={"p0": [-14.5, -112.5, 4.1], "p1": [-14.2, -113, 4.1], "l0": [-8, -121, 4.4], "l1": [-8, -121, 4.4], "lens": 30, "dist": 1.0},
      chars=[c(H, **HF, face='determined', act=[[0, 'aim', 'determined', {'at': [0, -84, 0.1]}], ['w:shot', 'fire', 'determined', {'at': [0, -84, 0.1], 'hit': True}]])]),
 dict(line="The ice split wide open.", **L, props=LAKE+[dict(HOLE, at=0.25)], sfx=["glass:0.7@0.2", "water_splash@0.6"], overlays=[{"type": "redcard", "t": 0.18, "dur": 0.1}],
      fx=[{"type": "sparks", "t": 0.2, "pos": [0, -84, 0.4]}],
      cam={"p0": [-17, -98, 4.6], "p1": [-17, -98.3, 4.6], "l0": [0, -82, 3.4], "l1": [0, -82, 3.4], "lens": 24, "dist": 1.0, "shake": [0.25]},
      chars=swimmers(sink=[0.35, 0.5, 3.0], face='gasp', act=lambda i: [[0, 'keep', 'gasp', {'look': [0, -84, 0]}], [0.4, 'armsup', 'panic', {'look': 'cam'}]])),
 dict(line="Ten Vipers went for a swim.", **L, props=LAKE+[HOLE], sfx=["water_splash@0.1"], overlays=[{"type": "xmark", "t": 0.9, "dur": 0.8, "x": 0.5, "y": 0.5, "r": 0.18}],
      cam={"p0": [-16, -96, 6.5], "p1": [-15, -94.5, 6.0], "l0": [0, -84, 1.8], "l1": [0, -84, 1.8], "lens": 24, "dist": 1.0},
      chars=swimmers(face='cold', act=lambda i: [[0, 'shiver', 'cold', {'look': 'cam'}], [f'{30+i*5}%', 'keep', 'panic' if i % 2 else 'cold', {'look': 'cam'}]])),
 dict(line="Their rifles sank to the bottom.", **L, props=LAKE+[HOLE], pad=0.4, sfx=["water_splash:0.5@0.4", "cartoon_gulp@1.0"],
      cam={"p0": [-9, -93, 3.0], "p1": [-8.6, -92.6, 3.0], "l0": [-3, -82, 2.6], "l1": [-3, -82, 2.6], "lens": 26, "dist": 1.0},
      chars=swimmers(face='gasp', propUntil=0.5, act=lambda i: [[0, 'armsup', 'gasp', {'look': [-4, -82, -3]}], ['w:bottom', 'keep', 'cry' if i % 2 else 'teary', {'look': [-4, -82, -3]}]])[:3]),
 dict(line="Cold today, huh?", voice='brooks', punch=True, **L, props=LAKE+[HOLE], sfx=["rimshot@1.1"],
      cam={"p0": [-14, -106, 4.8], "p1": [-14, -106.3, 4.8], "l0": [-7, -94, 3.6], "l1": [-7, -94, 3.6], "lens": 26, "dist": 1.0},
      chars=[c(B, x=-8, y=-97.5, face='smugcat', talk=True, act=[[0, 'hips', 'smugcat', {'look': [-4, -84, 2]}], ['w:huh', 'keep', 'smug', {'look': 'cam'}]])]),
 dict(line="We pulled them out. Wet and shivering.", **L, props=LAKE+[HOLE], sfx=["crickets:0.5@0.2"],
      cam={"p0": [0, -113, 5.2], "p1": [0, -111.5, 5.0], "l0": [0, -97, 3.8], "l1": [0, -97, 3.8], "lens": 22, "dist": 1.0},
      chars=[dict(id=f'v{i}' if i < 3 else f'crowdv{i}', cast='viper', x=-6+i*4, y=-97, face='cold',
                  act=[[0, 'shiver', 'deadpan' if i == 1 else 'cold', {'look': 'cam'}], [f'{35+i*10}%', 'tremble', 'cold', {'look': 'cam'}]]) for i in range(4)]),
 # ================= ENDING =================
 dict(line="How did you know, Hawk?", voice='reed', **L, props=BASE[:7]+[SNOW1, TRAIL], cam={"preset": "MEDIUM_PUSH", "at": "reed", "yaw": 15},
      chars=[c(R, **RP, face='awe', talk=True, act=[[0, 'hips', 'curious', {'look': 'hawk'}], ['w:know', 'keep', 'awe', {'look': 'hawk'}]])],
      _off={'hawk': [0, -129.5, 4.4]}),
 dict(line="Snowmen don't wear boots, sir.", **L, props=BASE[:7]+[SNOW1, TRAIL], cam={"preset": "INTRO_PUSH", "at": "hawk", "yaw": -15},
      chars=[c(H, **HP, face='smug', act=[[0, 'keep', 'calm', {'look': 'reed'}], ['w:boots', 'tiphat', 'smug', {'look': 'cam'}]])],
      _off={'reed': [-9, -131.5, 4.4]}),
 dict(line="And they don't sneeze.", **L, props=BASE[:7]+[SNOW1, TRAIL], pad=0.45, cam={"preset": "INTRO_PUSH", "at": "hawk", "yaw": -15, "scale": 0.9},
      chars=[c(H, **HP, face='smugcat', act=[[0, 'keep', 'smugcat', {'look': 'cam'}], ['w:sneeze', 'nod', 'proud', {'look': 'cam'}]])]),
 dict(line="Achoo!", voice='viper', vpitch=0, punch=True, **L, props=BASE[:7]+[SNOW1, TRAIL], sfx=["boing:0.5@0.5"],
      cam={"p0": [8, -118.5, 4.8], "p1": [8, -118.8, 4.8], "l0": [8, -129.5, 4.0], "l1": [8, -129.5, 4.0], "lens": 26, "dist": 1.0},
      chars=[dict(id='spy', cast='viper', x=6, y=-129, face='cold', talk=True, act=[[0, 'shiver', 'cold', {'look': 'cam'}], [0.5, 'flinch', 'squeeze', {'look': 'cam'}], [0.9, 'keep', 'embarrassed', {'look': 'cam'}]]),
             c(B, x=10, y=-130, face='deadpan', act=[[0, 'keep', 'deadpan', {'look': 'spy'}], [0.7, 'facepalm', 'deadpan', {'look': 'spy'}]])]),
 dict(line="Would you have spotted the second snowman?", **L, props=BASE[:7]+[SNOW1, TRAIL], cam=WIDE_BASE,
      chars=[c(H, **HP, face='smug', act=[[0, 'point', 'smug', {'look': 'cam'}], ['w:second', 'keep', 'curious', {'look': 'cam'}]]),
             c(B, **BP, face='deadpan', act=[[0, 'cross', 'deadpan', {'look': 'spy'}]]),
             dict(id='spy', cast='viper', x=9.5, y=-128.5, face='embarrassed', act=[[0, 'shiver', 'embarrassed', {'look': 'cam'}], ['w:snowman', 'shrug', 'cold', {'look': 'cam'}]]),
             c(R, **RP, face='proud', act=[[0, 'cross', 'proud', {'look': 'hawk'}]])]),
]
for s in S:
    s.setdefault('look', 'army_golden'); s.setdefault('voice', 'hawk')
    off = s.pop('_off', None)
    if off: s['_offscreen'] = off
J = dict(title="Army Secret Missions: The Second Snowman", slug="snow03", fps=24, size=[450, 800], samples=3, gpuSamples=32,
         voice='ElevenLabs v4: hawk Little Dude II, brooks Quibble, viper Golubhai villain, reed Jacob L.',
         tempo=0.93, pitch=0, pad=0.2, look='army_golden', set='frozen_lake', hdr='4k/hdri/kloofendal_48d_partly_cloudy_puresky.hdr', hdrStrength=0.9, hdrRot=140,
         rim=True, capStyle='ref', capY=1290, lufs=-14, music="file:music/neon_heist_groove.mp3", musicVol=0.2,
         musicChanges=[{"shot": 22, "music": "file:music/cartoon_chase_trap.mp3"}],
         cast={'hawk': {'avatar': 'army_cap', 'facekit': {'iris': '#3a6a3a', 'brow': '#3a2a1a'}},
               'reed': {'avatar': 'army_gen', 'facekit': {'iris': '#4a5a6a', 'brow': '#a0a0a0'}},
               'brooks': {'avatar': 'army_brooks', 'facekit': {'iris': '#4a3020', 'brow': '#2a1a10'}},
               's1': {'avatar': 'army_scout', 'facekit': {'iris': '#3a3a2a', 'brow': '#3a2a1a'}},
               'viper': {'avatar': 'army_rival', 'facekit': {'iris': '#5a3a1a', 'brow': '#1a1a1a'}}},
         shots=S)
lines = open('lines.txt').read().strip().split('\n')
assert len(S) == len(lines), (len(S), len(lines))
for s, ln in zip(S, lines):
    v, t = ln.split('|', 1); assert s['line'] == t, (s['line'], t); assert s['voice'] == v, (s['line'], v)
json.dump(J, open('snow03.json', 'w'), indent=1)
json.dump({"slug": "snow03", "story": "snow03.json", "mode": "final", "size": "864x1536", "fps": 24,
           "extra": ["anims", "avatars", "rigs", "faces", "sets", "bk", "sfx", "music", "glb"]}, open('job.json', 'w'))
print(len(S), 'shots')
