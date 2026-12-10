"""direct01: director-pass test scene (Dec 10 2026). Geography wide -> brag -> miss spray -> reverse -> hero aim -> one shot
-> target falls -> punchline -> deadpan reaction. Tests: aim at target, tracers, hit/fall, stress-synced acting, new faces,
pace limiter, key light, 180 rule, punch timing."""
import json
T = json.load(open('../tunnel9/tunnel9.json'))
G = 'gun:AssaultRifle_1'; GV = 'gun:AssaultRifle2_1'
H = dict(id='hawk', cast='hawk', prop=G, propShow='always'); B = dict(id='brooks', cast='brooks', prop=G, propShow='always')
V1 = dict(id='v1', cast='viper', x=-12, y=100, prop=GV, propShow='always'); V2 = dict(id='v2', cast='viper', x=-17.5, y=104, prop=GV, propShow='always')
def c(base, **k): d = dict(base); d.update(k); return d
S = [
 dict(line="Two Vipers on the far platform. Ninety seconds left.", voice='hawk',
      cam={"p0": [24, 38, 10], "p1": [22, 42, 9], "l0": [-3, 88, 2.5], "l1": [-4, 90, 2.5], "lens": 22, "dist": 1.0},
      chars=[c(H, x=10, y=60, face='determined', act=[[0, 'ready', 'determined', {'look': 'v1'}], ['w:Ninety', 'keep', 'worried', {'look': 'v1'}]]),
             c(B, x=14.5, y=62, face='bored', act=[[0, 'ready', 'bored', {'look': 'v1'}], ['w:left', 'keep', 'smug', {'look': 'hawk'}]]),
             c(V1, face='evil', act=[[0, 'aim', 'evil', {'at': 'hawk'}], ['w:platform', 'keep', 'smug', {'look': 'hawk'}]]),
             c(V2, face='smug', act=[[0, 'ready', 'smug', {'look': 'brooks'}], ['w:seconds', 'aim', 'evil', {'at': 'brooks'}]])]),
 dict(line="Relax. I never miss.", voice='brooks',
      cam={"preset": "MEDIUM_PUSH", "at": "brooks"},
      chars=[c(B, x=14.5, y=62, face='smug', talk=True, act=[[0, 'hips', 'smugcat', {'look': 'cam'}], ['w:never', 'point', 'proud', {'at': 'v1'}]])]),
 dict(line="He fired the whole magazine.", voice='hawk', sfx=["machinegun@0.15", "bullet_ricochet_1@0.7", "bullet_ricochet_2@1.3"],
      cam={"p0": [19.5, 55.5, 5.0], "p1": [19, 57, 4.9], "l0": [-12, 100, 4.2], "l1": [-12, 100, 4.2], "lens": 30, "dist": 1.0}, noFix=True,
      chars=[c(B, x=14.5, y=62, face='excited', back=True, act=[[0, 'fire', 'excited', {'at': 'v1'}], ['w:magazine', 'fire', 'laugh', {'at': 'v1'}]]),
             c(V1, face='evil', act=[[0, 'ready', 'evil', {'look': 'brooks'}], ['w:whole', 'keep', 'smug', {'look': 'brooks'}]])]),
 dict(line="Not one bullet hit.", voice='hawk', sfx=["bullet_ricochet_3@0.2", "gunshot@0.9"],
      cam={"preset": "TWO_SHOT_ORBIT", "at": [-14.5, 102], "yaw": -40, "scale": 0.9},
      chars=[c(V1, face='smug', act=[[0, 'shrug', 'smugcat', {'look': 'brooks'}], ['w:hit', 'laugh', 'evil', {'look': 'brooks'}]]),
             c(V2, face='evil', act=[[0, 'cross', 'smug', {'look': 'brooks'}], ['w:bullet', 'keep', 'deadpan', {'look': 'brooks'}]])]),
 dict(line="Hawk took one slow breath.", voice='hawk',
      cam={"preset": "INTRO_PUSH", "at": "hawk", "yaw": 25},
      chars=[c(H, x=10, y=60, face='calm', act=[[0, 'ready', 'calm', {'look': 'v1'}], ['w:slow', 'aim', 'determined', {'at': 'v1'}]])]),
 dict(line="One shot.", voice='hawk', sfx=["gunshot@0.35"], pad=0.25,
      cam={"p0": [12.6, 56.4, 4.6], "p1": [12.4, 56.8, 4.6], "l0": [-12, 100, 3.8], "l1": [-12, 100, 3.8], "lens": 28, "dist": 1.0}, noFix=True,
      chars=[c(H, x=10, y=60, face='determined', act=[[0, 'aim', 'determined', {'at': 'v1'}], ['w:shot', 'fire', 'determined', {'at': 'v1', 'hit': True}]])]),
 dict(line="The Viper went down like a sack of potatoes.", voice='hawk', sfx=["thud@0.55", "boing_1:0.6@0.6"], pad=0.5,
      cam={"preset": "TWO_SHOT_ORBIT", "at": [-14.5, 102], "yaw": -40, "scale": 0.9},
      chars=[c(V1, face='shocked', act=[[0, 'hit', 'hurt'], [0.35, 'fall', 'ko']]),
             c(V2, face='shocked', act=[[0, 'keep', 'gasp', {'look': 'v1'}], ['w:sack', 'handshead', 'panic', {'look': 'v1'}]])]),
 dict(line="See? I softened him up.", voice='brooks', punch=True, sfx=["rimshot_1:0.5@1.2"],
      cam={"preset": "MEDIUM_PUSH", "at": "brooks", "scale": 1.1},
      chars=[c(B, x=14.5, y=62, face='smugcat', talk=True, act=[[0, 'hips', 'smugcat', {'look': 'cam'}], ['w:softened', 'nod', 'proud', {'look': 'cam'}]])]),
 dict(line="Hawk said nothing.", voice='hawk', pad=1.2, sfx=["crickets_1:0.7@0.1"],
      cam={"preset": "INTRO_PUSH", "at": "hawk", "scale": 1.15},
      chars=[c(H, x=10, y=60, face='deadpan', act=[[0, 'keep', 'deadpan', {'look': 'brooks'}], ['50%', 'keep', 'deadpan', {'look': 'cam'}], ['85%', 'sigh', 'bored', {'look': 'cam'}]])]),
]
for s in S: s.update(set='rail_station', look='rail_night')
J = {k: v for k, v in T.items() if k not in ('shots',)}
J.update(title="Director test: one shot", slug="direct01", shots=S, tempo=1.02, pitch=4.5, pad=0.2, music="file:music/neon_heist_groove.mp3")
J['musicChanges'] = []
json.dump(J, open('direct01.json', 'w'), indent=1)
open('lines.txt', 'w').write('\n'.join(f"{s['voice']}|{s['line']}" for s in S)+'\n')
json.dump({"slug": "direct01", "story": "direct01.json", "mode": "final", "size": "864x1536", "fps": 24,
           "extra": ["anims", "avatars", "rigs", "faces", "sets", "bk", "sfx", "music", "glb"]}, open('job.json', 'w'))
print(len(S), 'shots')
