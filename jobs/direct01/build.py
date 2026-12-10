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
 dict(line="Two Vipers on the far platform. Ninety seconds left.", voice='hawk',
      cam={"p0": [20, 46, 7.5], "p1": [19.5, 48, 7.0], "l0": [-1, 84, 2.8], "l1": [-2, 86, 2.8], "lens": 22, "dist": 1.0},
      chars=[c(H, x=10, y=60, back=True, rz='v1', face='determined', act=[[0, 'ready', 'determined', {'look': 'v1'}], ['w:Ninety', 'ready', 'worried', {'look': 'v1'}]]),
             c(B, x=14.5, y=62, back=True, rz='v1', face='bored', act=[[0, 'ready', 'bored', {'look': 'v1'}], ['w:left', 'keep', 'smug', {'look': 'hawk'}]]),
             c(V1, face='evil', act=[[0, 'aim', 'evil', {'at': 'hawk'}], ['w:platform', 'keep', 'smug', {'look': 'hawk'}]]),
             c(V2, face='smug', act=[[0, 'ready', 'smug', {'look': 'brooks'}], ['w:seconds', 'aim', 'evil', {'at': 'brooks'}]])]),
 dict(line="Relax. I never miss.", voice='brooks',
      cam={"preset": "MEDIUM_PUSH", "at": "brooks"},
      chars=[c(B, x=14.5, y=62, face='smug', talk=True, act=[[0, 'hips', 'smugcat', {'look': 'cam'}], ['w:never', 'nod', 'proud', {'look': 'cam'}]])]),
 dict(line="He fired the whole magazine.", voice='hawk', sfx=["machinegun@0.15", "ricochet@0.7", "ricochet@1.3"],
      cam={"preset": "MEDIUM_PUSH", "at": "brooks", "yaw": -55},
      chars=[c(B, x=14.5, y=62, face='excited', act=[[0, 'fire', 'excited', {'at': 'v1'}], ['w:magazine', 'fire', 'laugh', {'at': 'v1'}]]),
             c(V1, face='evil', act=[[0, 'ready', 'evil', {'look': 'brooks'}], ['w:whole', 'keep', 'smug', {'look': 'brooks'}]])]),
 dict(line="Not one bullet hit.", voice='hawk', sfx=["ricochet@0.2", "gunshot@0.9"],
      cam={"preset": "TWO_SHOT_ORBIT", "at": [-15, 99.4], "scale": 1.25},
      chars=[c(V1, face='smug', act=[[0, 'shrug', 'smugcat', {'look': 'brooks'}], ['w:hit', 'laugh', 'evil', {'look': 'brooks'}]]),
             c(V2, face='evil', act=[[0, 'cross', 'smug', {'look': 'brooks'}], ['w:bullet', 'keep', 'deadpan', {'look': 'brooks'}]])]),
 dict(line="Hawk took one slow breath.", voice='hawk',
      cam={"preset": "INTRO_PUSH", "at": "hawk", "yaw": -50},
      chars=[c(H, x=10, y=60, face='calm', act=[[0, 'ready', 'calm', {'look': 'v1'}], ['w:slow', 'aim', 'determined', {'at': 'v1'}]])]),
 dict(line="One shot.", voice='hawk', sfx=["gunshot@0.35"], pad=0.25,
      cam={"preset": "INTRO_PUSH", "at": "hawk", "yaw": -65, "scale": 0.85},
      chars=[c(H, x=10, y=60, face='determined', act=[[0, 'aim', 'determined', {'at': 'v1'}], ['w:shot', 'fire', 'determined', {'at': 'v1', 'hit': True}]])]),
 dict(line="The Viper went down like a sack of potatoes.", voice='hawk', sfx=["body_fall@0.55", "boing:0.6@0.75"], pad=0.5,
      cam={"preset": "TWO_SHOT_ORBIT", "at": [-15, 99.4], "scale": 1.25},
      chars=[c(V1, face='shocked', act=[[0, 'hit', 'hurt'], [0.35, 'fall', 'ko']]),
             c(V2, face='shocked', act=[[0, 'keep', 'gasp', {'look': 'v1'}], ['w:sack', 'handshead', 'panic', {'look': 'v1'}]])]),
 dict(line="See? I softened him up.", voice='brooks', punch=True, sfx=["rimshot:0.5@1.2", "snare_roll:0.4@1.2"],
      cam={"preset": "MEDIUM_PUSH", "at": "brooks", "scale": 1.1},
      chars=[c(B, x=14.5, y=62, face='smugcat', talk=True, act=[[0, 'hips', 'smugcat', {'look': 'cam'}], ['w:softened', 'nod', 'proud', {'look': 'cam'}]])]),
 dict(line="Hawk said nothing.", voice='hawk', pad=1.2, sfx=["crickets:0.7@0.1"],
      cam={"preset": "INTRO_PUSH", "at": "hawk", "scale": 1.15},
      chars=[c(H, x=10, y=60, face='deadpan', act=[[0, 'keep', 'deadpan', {'look': 'brooks'}], ['50%', 'keep', 'deadpan', {'look': 'cam'}], ['85%', 'sigh', 'bored', {'look': 'cam'}]])]),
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
