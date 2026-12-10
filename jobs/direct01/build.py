"""direct01: director-pass test scene (Dec 10 2026). Geography wide -> brag -> miss spray -> reverse -> hero aim -> one shot
-> target falls -> punchline -> deadpan reaction. Tests: aim at target, tracers, hit/fall, stress-synced acting, new faces,
pace limiter, key light, 180 rule, punch timing."""
import json
T = json.load(open('../tunnel9/tunnel9.json'))
G = 'gun:AssaultRifle_1'; GV = 'gun:AssaultRifle2_1'
H = dict(id='hawk', cast='hawk', prop=G, propShow='always'); B = dict(id='brooks', cast='brooks', prop=G, propShow='always')
V1 = dict(id='v1', cast='viper', x=-13, y=100, prop=GV, propShow='always'); V2 = dict(id='v2', cast='viper', x=-17, y=98.8, prop=GV, propShow='always')
def c(base, **k): d = dict(base); d.update(k); return d
S = [
 dict(line="Two Vipers on the far platform. Ninety seconds left.", voice='hawk', overlays=[{"type": "title", "text": "HE NEVER MISSES?", "t": 0, "dur": 1.4, "y": 0.15}, {"type": "alert", "t": 1.0, "dur": 1.2, "on": "v1", "s": 0.7}],
      cam={"p0": [21.3, 70.4, 6.4], "p1": [20.6, 71.2, 6.2], "l0": [-15, 99.4, 3.0], "l1": [-15, 99.4, 3.0], "lens": 30, "dist": 1.0}, allowFloor=True,
      chars=[c(H, x=12, y=75, back=True, rz='v1', face='determined', act=[[0, 'ready', 'determined', {'look': 'v1'}], ['w:Ninety', 'ready', 'worried', {'look': 'v1'}]]),
             c(B, x=16.5, y=77, back=True, rz='v1', face='bored', act=[[0, 'ready', 'bored', {'look': 'v1'}], ['w:left', 'keep', 'smug', {'look': 'hawk'}]]),
             c(V1, face='evil', act=[[0, 'aim', 'evil', {'at': 'hawk'}], ['w:platform', 'keep', 'smug', {'look': 'hawk'}]]),
             c(V2, face='smug', act=[[0, 'ready', 'smug', {'look': 'brooks'}], ['w:seconds', 'aim', 'evil', {'at': 'brooks'}]])]),
 dict(line="Relax. I never miss.", voice='brooks',
      cam={"preset": "MEDIUM_PUSH", "at": "brooks"},
      chars=[c(B, x=16.5, y=77, face='smug', talk=True, act=[[0, 'hips', 'smugcat', {'look': 'cam'}], ['w:never', 'nod', 'proud', {'look': 'cam'}]])]),
 dict(line="He fired the whole magazine.", voice='hawk', sfx=["machinegun@0.15", "shell_casings@0.7", "cartoon_thunk:0.4@1.3"],
      cam={"preset": "MEDIUM_PUSH", "at": "brooks"},
      chars=[c(B, x=16.5, y=77, face='excited', act=[[0, 'fire', 'excited', {'at': 'v1'}], ['w:magazine', 'fire', 'laugh', {'at': 'v1'}]])]),
 dict(line="Not one bullet hit.", voice='hawk', fx=[{"type": "sparks", "t": 0.1, "pos": [-11.0, 98.5, 0.3]}, {"type": "sparks", "t": 0.35, "pos": [-15.5, 97.0, 0.2]}, {"type": "sparks", "t": 0.6, "pos": [-19.5, 99.5, 0.3]}, {"type": "sparks", "t": 0.9, "pos": [-14.0, 102.5, 0.4]}], sfx=["gunshot:0.5@0.05", "gunshot2:0.5@0.3", "shell_casings@0.2", "pop:0.5@0.9"],
      cam={"preset": "TWO_SHOT_ORBIT", "at": [-15, 99.4], "scale": 1.25},
      chars=[c(V1, face='nervous', act=[[0, 'flinch', 'nervous', {'look': 'brooks'}], ['w:bullet', 'shrug', 'smugcat', {'look': 'brooks'}], ['w:hit', 'laugh', 'evil', {'look': 'brooks'}]]),
             c(V2, face='evil', act=[[0, 'cross', 'smug', {'look': 'brooks'}], ['w:bullet', 'keep', 'deadpan', {'look': 'brooks'}]])]),
 dict(line="Hawk took one slow breath.", voice='hawk',
      cam={"preset": "INTRO_PUSH", "at": "hawk", "yaw": -110},
      chars=[c(H, x=12, y=75, face='calm', act=[[0, 'ready', 'calm', {'look': 'v1'}], ['w:slow', 'ready', 'determined', {'look': 'v1'}], ['w:breath', 'keep', 'determined', {'look': 'v1'}]])]),
 dict(line="One shot.", voice='hawk', sfx=["gunshot@0.35"], pad=0.25,
      cam={"preset": "INTRO_PUSH", "at": "hawk", "scale": 0.85},
      chars=[c(H, x=12, y=75, face='determined', act=[[0, 'aim', 'determined', {'at': 'v1'}], ['w:shot', 'fire', 'determined', {'at': 'v1', 'hit': True}]])]),
 dict(line="The Viper went down like a sack of potatoes.", voice='hawk', overlays=[{"type": "redcard", "t": 0.0, "dur": 0.12}, {"type": "alert", "t": 1.3, "dur": 1.2, "on": "v2", "s": 0.8}], sfx=["body_fall@0.55", "boing:0.6@0.75"], pad=0.5,
      cam={"preset": "TWO_SHOT_ORBIT", "at": [-15, 99.4], "scale": 1.25},
      chars=[c(V1, face='shocked', act=[[0, 'hit', 'hurt'], [0.35, 'fall', 'ko']]),
             c(V2, face='shocked', act=[[0, 'keep', 'gasp', {'look': 'v1'}], ['w:sack', 'handshead', 'panic', {'look': 'v1'}]])]),
 dict(line="See? I softened him up.", voice='brooks', punch=True, sfx=["snare_roll:0.5@1.1"],
      cam={"preset": "MEDIUM_PUSH", "at": "brooks", "scale": 1.1},
      chars=[c(B, x=16.5, y=77, face='smugcat', talk=True, act=[[0, 'hips', 'smugcat', {'look': 'cam'}], ['w:softened', 'nod', 'proud', {'look': 'cam'}]])]),
 dict(line="Hawk said nothing.", voice='hawk', pad=1.2, sfx=["crickets:0.7@0.1"],
      cam={"preset": "INTRO_PUSH", "at": "hawk", "scale": 1.15},
      chars=[c(H, x=12, y=75, face='deadpan', act=[[0, 'keep', 'deadpan', {'look': 'brooks'}], ['50%', 'keep', 'deadpan', {'look': 'cam'}], ['85%', 'sigh', 'bored', {'look': 'cam'}]])]),
]
for s in S: s.update(set='rail_station', look='army_golden')
J = {k: v for k, v in T.items() if k not in ('shots',)}
J.update(title="Director test: one shot", slug="direct01", shots=S, tempo=1.02, pitch=4.5, pad=0.2, music="file:music/neon_heist_groove.mp3", look='army_golden', hdr='4k/hdri/spruit_sunrise.hdr', hdrStrength=1.0, hdrRot=140)
J['musicChanges'] = []
json.dump(J, open('direct01.json', 'w'), indent=1)
open('lines.txt', 'w').write('\n'.join(f"{s['voice']}|{s['line']}" for s in S)+'\n')
json.dump({"slug": "direct01", "story": "direct01.json", "mode": "final", "size": "864x1536", "fps": 24,
           "extra": ["anims", "avatars", "rigs", "faces", "sets", "bk", "sfx", "music", "glb"]}, open('job.json', 'w'))
print(len(S), 'shots')
