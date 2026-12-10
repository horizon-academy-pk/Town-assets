"""ep40: Army Secret Missions ep.2 '40 In. 0 Out.' (Dec 10 2026). Director playbook 0b/0c/0d.
Station (army_golden): empty train out of Tunnel Nine, fake 'help' radio, 40 pairs of boots + wet bare prints.
Main tunnel: wire -> dark side tunnel. Service tunnel: 12 tied soldiers + bomb, Vipers close the trap behind the heroes.
The radio voice was the Viper boss. Firefight (who shoots whom), Hawk shoots the detonator out of his hand. Swimming callback."""
import json
T = json.load(open('../tunnel9/tunnel9.json'))
G = 'gun:AssaultRifle_1'; GV = 'gun:AssaultRifle2_1'
def c(base, **k): d = dict(base); d.update(k); return d
ST = dict(set='rail_station'); TU = dict(set='rail_tunnel'); SV = dict(set='rail_tunnel', service=True)
# ---------- station geography ----------
HP = dict(x=12, y=150); BP = dict(x=16.5, y=152)
H = dict(id='hawk', cast='hawk', prop=G, propShow='always'); B = dict(id='brooks', cast='brooks', prop=G, propShow='always')
TRAIN = {"type": "train", "y": 110, "rz": 180, "wagons": 2, "lights": False}
CRATE = {"type": "crates", "x": 8.5, "y": 146, "n": 1}
RADIO = {"type": "radio", "x": 8.5, "y": 145.6, "z": 3.15, "screen": "CH 9", "ledEvery": 0.5}
RAD = [8.5, 145.6, 3.4]
BOOTS = {"type": "boots", "x": 8.4, "y": 176, "n": 20, "dy": 1.3, "s": 0.6}
BOOTS2 = {"type": "boots", "x": 10.0, "y": 176.6, "n": 20, "dy": 1.3, "s": 0.6}
PRINTS = {"type": "prints", "p0": [9.2, 203.5], "p1": [5.2, 239], "tracks": 5, "gap": 0.75}
STP = [TRAIN, CRATE, RADIO, BOOTS, BOOTS2, PRINTS]
# ---------- service tunnel geography ----------
SOLP = [(-5.2, 148), (-1.75, 148.6), (1.75, 148), (5.2, 148.6), (-3.5, 153), (0, 153.6), (3.5, 153), (-5.2, 158), (-1.75, 158.6), (1.75, 158), (5.2, 158.6)]
SCAST = ['s1', 's2', 'reed', 's1', 's2', 's1', 's2', 's1', 's2', 's1', 's2']
SFACE = ['panic', 'scared', 'worried', 'cringe', 'scared', 'panic', 'worried', 'scared', 'cringe', 'panic', 'worried']
BOMB = {"type": "bomb", "x": -3.6, "y": 142.5, "s": 1.5, "rz": 0}
WIRE2 = {"type": "wire", "pts": [[1.2, 88], [0.6, 110], [-1.5, 132], [-3.6, 140.6]]}
ROPE = {"type": "rope", "pts": [list(p) for p in SOLP[:4]], "r": 1.45}
ROPE2 = {"type": "rope", "pts": [list(p) for p in SOLP[4:7]], "r": 1.45}
ROPE3 = {"type": "rope", "pts": [list(p) for p in SOLP[7:]], "r": 1.45}
SVP = [BOMB, WIRE2, ROPE, ROPE2, ROPE3]
def soldiers(n=11, act=None, faces=None, tied=True):
    out = []
    for i, ((x, y), cs) in enumerate(zip(SOLP[:n], SCAST)):
        f = (faces or SFACE)[i]
        a = act(i, f) if act else [[0, 'tremble' if i % 2 else 'shiver', f, {'look': 'hawk'}], [f'{30+i*5}%', 'keep', 'scared' if f != 'scared' else 'panic', {'look': 'hawk'}]]
        out.append(dict(id=f'sol{i}' if i < 4 else f'crowd{i}', cast=cs, x=x, y=y, face=f, act=a))
    return out
HV = dict(x=1.8, y=127); BV = dict(x=-2.6, y=126)          # heroes after the trap closes (facing -Y)
BOSS = dict(id='boss', cast='viper', x=1.6, y=110.5)
VR = [dict(id='v1', cast='viper', x=-4.6, y=115, prop=GV, propShow='always'), dict(id='v2', cast='viper', x=-1.5, y=116, prop=GV, propShow='always'),
      dict(id='v3', cast='viper', x=4.6, y=115, prop=GV, propShow='always')]
DET = [2.5, 111.9, 3.7]   # where the boss holds the detonator (measured with bt_probe)

S = [
 # ================= ACT 1: THE EMPTY TRAIN =================
 dict(line="Forty soldiers got on this train.", **ST, overlays=[{"type": "title", "text": "40 IN.|0 OUT.", "t": 0, "dur": 1.5, "y": 0.15}],
      cam={"p0": [20, 133, 4.4], "p1": [19.4, 135, 4.3], "l0": [4, 172, 6.0], "l1": [4, 172, 6.0], "lens": 22, "dist": 1.0}, props=STP, sfx=["train_horn:0.35@0.0"],
      chars=[c(H, **HP, face='worried', act=[[0, 'ready', 'worried', {'look': [-2, 150, 6]}], ['w:train', 'keep', 'stare', {'look': [-2, 150, 6]}]]),
             c(B, **BP, face='bored', act=[[0, 'cross', 'bored', {'look': [-2, 152, 6]}], ['w:soldiers', 'keep', 'confused', {'look': [-2, 152, 6]}]])]),
 dict(line="Not one of them got off.", **ST, cam={"preset": "INTRO_PUSH", "at": "hawk", "yaw": 25}, props=STP,
      chars=[c(H, **HP, face='stare', act=[[0, 'ready', 'stare', {'look': [-2, 152, 6]}], ['w:one', 'keep', 'gasp', {'look': [-2, 152, 6]}], ['w:off', 'keep', 'stare', {'look': 'cam'}]])]),
 dict(line="It came out of Tunnel Nine. Empty.", **ST, insert=True, props=STP,
      cam={"p0": [15, 172, 3.4], "p1": [14, 178, 4.0], "l0": [-2, 236, 8], "l1": [-2, 236, 9], "lens": 24, "dist": 1.0}),
 dict(line="Somewhere in there, forty men vanished.", **ST, insert=True, props=STP, pad=0.3, sfx=["cave_ambience:0.5@0"],
      cam={"p0": [7, 198, 3.4], "p1": [5, 210, 3.5], "l0": [-2, 252, 5], "l1": [-2, 252, 5], "lens": 32, "dist": 1.0}),
 dict(line="Relax. They probably got off early.", voice='brooks', **ST, props=STP, cam={"preset": "MEDIUM_PUSH", "at": "brooks"},
      chars=[c(B, **BP, face='smug', talk=True, act=[[0, 'hips', 'smug', {'look': 'cam'}], ['w:probably', 'shrug', 'smugcat', {'look': 'cam'}]])]),
 dict(line="Then the radio crackled.", **ST, props=STP, sfx=["radio_squelch@0.2", "radio_static:0.5@0.4"], cam={"preset": "PROP_INSERT", "at": RAD, "scale": 2.6}),
 dict(line="Help! We're trapped in the tunnel!", voice='viper', radio=True, vpitch=1.0, **ST, props=STP,
      overlays=[{"type": "alert", "t": 0.35, "dur": 1.1, "on": "hawk", "s": 0.75}],
      cam={"preset": "TWO_SHOT_ORBIT", "at": [14.2, 151]},
      chars=[c(H, **HP, face='gasp', act=[[0, 'flinch', 'gasp', {'look': RAD}], ['w:trapped', 'keep', 'worried', {'look': RAD}]]),
             c(B, **BP, face='shocked', act=[[0, 'keep', 'shocked', {'look': RAD}], ['w:tunnel', 'handshead', 'panic', {'look': 'hawk'}]])]),
 dict(line="Bring everyone you have!", voice='viper', radio=True, vpitch=1.0, **ST, props=STP, cam={"preset": "MEDIUM_PUSH", "at": "hawk", "scale": 0.85},
      chars=[c(H, **HP, face='worried', act=[[0, 'keep', 'worried', {'look': RAD}], ['w:everyone', 'think', 'think', {'look': RAD}]])]),
 dict(line="Bring everyone? That felt wrong.", **ST, props=STP, cam={"preset": "INTRO_PUSH", "at": "hawk", "roll": [9, 12]},
      chars=[c(H, **HP, face='think', act=[[0, 'think', 'think', {'look': 'cam'}], ['w:felt', 'keep', 'cringe', {'look': 'cam'}]])]),
 dict(line="Then I saw the boots.", **ST, props=STP, cam={"preset": "MEDIUM_PUSH", "at": "hawk", "yaw": 30},
      chars=[c(H, **HP, face='think', act=[[0, 'keep', 'think', {'look': 'cam'}], ['w:saw', 'flinch', 'gasp', {'look': [9.2, 186, 0.4]}]])]),
 dict(line="Forty pairs, lined up by the tunnel.", **ST, insert=True, props=STP, overlays=[{"type": "ring", "t": 0.3, "dur": 1.6, "on": [9.2, 181, 0.5], "r": 0.12}],
      cam={"p0": [13.2, 167, 1.9], "p1": [12.8, 169, 1.8], "l0": [9.2, 190, 0.3], "l1": [9.2, 191, 0.3], "lens": 26, "dist": 1.0}),
 dict(line="And wet, bare footprints, going in.", **ST, insert=True, props=STP, pad=0.45,
      cam={"p0": [11.5, 199, 1.6], "p1": [11.0, 202, 2.2], "l0": [9.0, 207, 0], "l1": [4, 240, 3.5], "lens": 24, "dist": 1.0}),
 dict(line="Maybe they went swimming.", voice='brooks', punch=True, **ST, props=STP, sfx=["boing:0.6@1.15"], cam={"preset": "MEDIUM_PUSH", "at": "brooks", "scale": 1.1},
      chars=[c(B, **BP, face='smugcat', talk=True, act=[[0, 'point', 'smugcat', {'look': [6, 230, 1]}], ['w:swimming', 'hips', 'proud', {'look': 'cam'}]])]),
 dict(line="In a tunnel. Sure.", pad=0.55, **ST, props=STP, cam={"preset": "INTRO_PUSH", "at": "hawk", "scale": 1.15},
      chars=[c(H, **HP, face='deadpan', act=[[0, 'keep', 'deadpan', {'look': 'brooks'}], ['w:Sure', 'sigh', 'bored', {'look': 'cam'}]])]),
 dict(line="They wanted everyone. They got two.", **ST, props=STP, cam={"p0": [15, 208, 3.6], "p1": [15, 206, 3.6], "l0": [14.6, 190, 4.8], "l1": [14.6, 191, 4.8], "lens": 26, "dist": 1.0},
      chars=[c(H, x=12.6, y=188, to=[12.6, 197], toDur=2.4, face='determined', act=[[0, 'keep', 'determined'], ['w:two', 'keep', 'smug']]),
             c(B, x=16.6, y=185, to=[16.6, 194], toDur=2.4, face='nervous', act=[[0, 'keep', 'nervous'], ['w:everyone', 'keep', 'worried']])]),
 # ================= ACT 2: THE TUNNEL =================
 dict(line="Inside, it was too quiet.", **TU, sfx=["cave_ambience:0.7@0"], props=[{"type": "wire", "pts": [[3, 56], [4, 64], [8, 71], [11.4, 74]]}, {"type": "box", "sx": 1.2, "sy": 6, "sz": 8, "x": 12.0, "y": 74, "z": 4, "c": "#050505"}],
      cam={"p0": [5, 62, 3.4], "p1": [5, 61, 3.3], "l0": [0, 42, 5.6], "l1": [0, 44, 5.6], "lens": 20, "dist": 1.0},
      chars=[c(H, x=2, y=38, to=[2, 47], toDur=1.9, face='worried', act=[[0, 'keep', 'worried'], ['w:quiet', 'keep', 'nervous']]),
             c(B, x=-2.6, y=35, to=[-2.6, 44], toDur=1.9, face='nervous', act=[[0, 'keep', 'nervous'], ['w:too', 'keep', 'scared']])]),
 dict(line="Then I saw a wire on the ground.", **TU, props=[{"type": "wire", "pts": [[3, 56], [4, 64], [8, 71], [11.4, 74]]}, {"type": "box", "sx": 1.2, "sy": 6, "sz": 8, "x": 12.0, "y": 74, "z": 4, "c": "#050505"}],
      cam={"preset": "MEDIUM_PUSH", "at": "hawk", "yaw": 180},
      chars=[c(H, x=2, y=48, face='think', act=[[0, 'ready', 'think', {'look': 'cam'}], ['w:wire', 'point', 'gasp', {'look': [3.5, 58, 0.2]}]])]),
 dict(line="It ran into a dark side tunnel.", **TU, insert=True, props=[{"type": "wire", "pts": [[3, 56], [4, 64], [8, 71], [11.4, 74]]}, {"type": "box", "sx": 1.2, "sy": 6, "sz": 8, "x": 12.0, "y": 74, "z": 4, "c": "#050505"}],
      overlays=[{"type": "arrow", "t": 0.9, "dur": 0.9, "on": [11.4, 74, 3.0], "dx": -1, "dy": 0.2}],
      cam={"p0": [0.5, 52, 2.4], "p1": [1.2, 56, 3.0], "l0": [5, 64, 0.4], "l1": [11, 74, 3.2], "lens": 24, "dist": 1.0}),
 dict(line="We followed it in.", **SV, props=SVP, cam={"p0": [3.8, 120, 3.4], "p1": [3.6, 119, 3.3], "l0": [0, 100, 5.6], "l1": [0, 103, 5.6], "lens": 20, "dist": 1.0},
      chars=[c(H, x=1.6, y=96, to=[1.6, 106], toDur=1.2, face='determined', act=[[0, 'keep', 'determined'], ['w:in', 'keep', 'worried']]),
             c(B, x=-2.6, y=93, to=[-2.6, 103], toDur=1.2, face='nervous', act=[[0, 'keep', 'nervous'], ['w:followed', 'keep', 'scared']])]),
 dict(line="And there they were.", **SV, props=SVP, overlays=[{"type": "alert", "t": 0.25, "dur": 1.0, "on": "sol1", "s": 0.7}],
      cam={"p0": [2.6, 127, 5.2], "p1": [2.3, 129, 5.0], "l0": [0, 152, 5.0], "l1": [0, 152, 5.1], "lens": 22, "dist": 1.0},
      chars=soldiers()),
 dict(line="The missing soldiers. Tied up.", **SV, props=SVP, cam={"p0": [2.4, 133, 7.6], "p1": [1.8, 134.5, 7.3], "l0": [0, 153, 3.4], "l1": [0, 153, 3.5], "lens": 24, "dist": 1.0}, chars=soldiers()),
 dict(line="Next to a giant bomb.", **SV, props=SVP, sfx=["alarm_beep:0.35@0.2"], overlays=[{"type": "ring", "t": 0.35, "dur": 1.2, "on": [-3.6, 142.5, 1.5], "r": 0.2}],
      cam={"preset": "PROP_INSERT", "at": [-3.6, 142.5, 1.6], "scale": 5.0, "blur": False}),
 dict(line="Hawk! It's a trap! Run!", voice='soldier', **SV, props=SVP, cam={"preset": "INTRO_PUSH", "at": "sol2", "scale": 1.05},
      chars=[dict(id='sol2', cast='s1', x=1.75, y=148, face='panic', talk=True, act=[[0, 'shake', 'panic', {'look': 'cam'}], ["w:trap", 'keep', 'scared', {'look': 'cam'}], ['w:Run', 'shake', 'panic', {'look': 'cam'}]])]),
 dict(line="Too late.", **SV, props=SVP, pad=0.35, sfx=["record_scratch:0.5@0.0"], overlays=[{"type": "alert", "t": 0.15, "dur": 0.9, "on": "hawk", "s": 0.7}],
      cam={"p0": [6.2, 141, 6.6], "p1": [6.2, 140, 6.5], "l0": [0, 119, 3.4], "l1": [0, 119, 3.4], "lens": 22, "dist": 1.0},
      chars=[c(H, x=1.8, y=127, face='gasp', rz=[1.8, 150], act=[[0, 'flinch', 'gasp', {'look': [0, 112, 4]}]]),
             c(B, x=-2.6, y=126, face='shocked', rz=[-2.6, 150], act=[[0, 'keep', 'panic', {'look': [0, 112, 4]}]]),
             c(BOSS, face='evil', act=[[0, 'keep', 'evil', {'look': 'hawk'}]]), *[c(v, face='evil', act=[[0, 'aim', 'evil', {'at': 'hawk' if i != 1 else 'brooks'}]]) for i, v in enumerate(VR)]]),
 dict(line="Thank you for coming, Hawk.", voice='viper', vpitch=1.0, **SV, props=SVP, cam={"preset": "INTRO_PUSH", "at": "boss", "yaw": 180},
      chars=[c(BOSS, face='evil', talk=True, act=[[0, 'hips', 'evil', {'look': 'cam'}], ['w:coming', 'keep', 'troll', {'look': 'cam'}]])]),
 dict(line="I knew that voice.", **SV, props=SVP, overlays=[{"type": "redcard", "t": 0.0, "dur": 0.1}], cam={"preset": "ECU_REVEAL", "at": "hawk"}, capY=1640,
      chars=[c(H, **HV, face='stare', act=[[0, 'keep', 'stare', {'look': 'cam'}], ['w:voice', 'keep', 'gasp', {'look': 'cam'}]])]),
 dict(line="It was the voice on the radio.", **ST, props=STP, sfx=["radio_squelch@0.1"], overlays=[{"type": "ring", "t": 0.4, "dur": 1.4, "on": [8.5, 145.6, 3.3], "r": 0.2}],
      cam={"preset": "PROP_INSERT", "at": RAD, "scale": 2.0}),
 dict(line="The boots. The footprints. All bait.", **ST, insert=True, props=STP, overlays=[{"type": "xmark", "t": 1.2, "dur": 0.8, "x": 0.5, "y": 0.55, "r": 0.2}],
      cam={"p0": [14.2, 188, 3.4], "p1": [14.0, 190, 3.2], "l0": [8.6, 205, 0.2], "l1": [8.4, 207, 0.2], "lens": 26, "dist": 1.0}),
 dict(line="One more call, and your whole base walks in.", voice='viper', vpitch=1.0, **SV, props=SVP, cam={"preset": "MEDIUM_PUSH", "at": "boss", "yaw": 180},
      chars=[c(BOSS, face='smug', talk=True, act=[[0, 'cross', 'smug', {'look': 'cam'}], ['w:base', 'point', 'evil', {'look': 'cam'}]])]),
 dict(line="And then, boom.", voice='viper', vpitch=1.0, **SV, props=SVP, pad=0.4, cam={"preset": "MEDIUM_PUSH", "at": "boss", "yaw": 170, "scale": 0.95},
      chars=[c(BOSS, face='troll', prop='detonator', propShow='always', act=[[0, 'hold', 'evil', {'look': 'cam'}], ['w:boom', 'hold', 'troll', {'look': 'cam'}]])]),
 # ================= ACT 3: WHO SHOOTS WHOM =================
 dict(line="Three Vipers raised their rifles.", **SV, props=SVP, overlays=[{"type": "alert", "t": 0.5, "dur": 1.0, "on": "v2", "s": 0.7}],
      cam={"p0": [5.6, 139, 6.0], "p1": [5.4, 138, 5.8], "l0": [0, 116, 3.4], "l1": [0, 117, 3.4], "lens": 20, "dist": 1.0},
      chars=[c(H, **HV, rz=[1.8, 110], back=True, face='determined', act=[[0, 'ready', 'determined', {'look': 'boss'}]]),
             c(B, **BV, rz=[-2.6, 110], back=True, face='nervous', act=[[0, 'ready', 'nervous', {'look': 'v1'}]]),
             c(BOSS, face='troll', prop='detonator', propShow='always', act=[[0, 'hold', 'troll', {'look': 'hawk'}]]),
             c(VR[0], face='evil', act=[[0, 'ready', 'smug', {'look': 'brooks'}], ['w:raised', 'aim', 'evil', {'at': 'brooks'}]]),
             c(VR[1], face='evil', act=[[0, 'ready', 'smug', {'look': 'hawk'}], ['w:Vipers', 'aim', 'evil', {'at': 'hawk'}]]),
             c(VR[2], face='evil', act=[[0, 'ready', 'smug', {'look': 'hawk'}], ['w:rifles', 'aim', 'rage', {'at': 'hawk'}]])]),
 dict(line="They fired first.", **SV, props=SVP, key=False, sfx=["machinegun@0.15", "shell_casings@0.6"], cam={"p0": [5.2, 125.5, 4.2], "p1": [5.0, 125.0, 4.2], "l0": [-2.6, 115.5, 3.9], "l1": [-2.6, 115.5, 3.9], "lens": 28, "dist": 1.0},
      chars=[c(VR[1], face='rage', act=[[0, 'aim', 'rage', {'at': 'hawk'}], ['w:fired', 'fire', 'furious', {'at': 'hawk'}]]),
             c(VR[0], face='evil', act=[[0, 'aim', 'evil', {'at': 'brooks'}], ['w:first', 'fire', 'rage', {'at': 'brooks'}]])]),
 dict(line="And missed. Barely.", **SV, props=SVP, sfx=["gunshot:0.6@0.05", "gunshot2:0.6@0.3", "pop:0.4@0.8"],
      fx=[{"type": "sparks", "t": 0.05, "pos": [3.2, 126.5, 4.6]}, {"type": "sparks", "t": 0.3, "pos": [-4.0, 125.2, 3.2]}, {"type": "sparks", "t": 0.55, "pos": [0.2, 128.4, 5.6]}, {"type": "sparks", "t": 0.8, "pos": [-1.2, 127.5, 0.3]}],
      cam={"preset": "TWO_SHOT_ORBIT", "at": [-0.4, 126.5], "scale": 0.95},
      chars=[c(H, **HV, face='gasp', act=[[0, 'cower', 'gasp', {'look': 'v2'}], ['w:Barely', 'ready', 'determined', {'look': 'v2'}]]),
             c(B, **BV, face='panic', act=[[0, 'cower', 'panic', {'look': 'v1'}], ['w:missed', 'tremble', 'scared', {'look': 'v1'}]])]),
 dict(line="My turn!", voice='brooks', **SV, props=SVP, sfx=["machinegun@0.2", "shell_casings@0.6"], cam={"p0": [2.4, 120.2, 3.8], "p1": [2.1, 120.8, 3.8], "l0": [-2.4, 125.6, 3.9], "l1": [-2.4, 125.6, 3.9], "lens": 26, "dist": 1.0},
      chars=[c(B, **BV, face='rage', talk=True, act=[[0, 'aim', 'rage', {'at': 'v1'}], ['w:turn', 'fire', 'furious', {'at': 'v1'}]])]),
 dict(line="Brooks missed too. Every single shot.", **SV, props=SVP, sfx=["gunshot:0.5@0.05", "gunshot2:0.5@0.35", "pop:0.5@1.1", "cartoon_thunk:0.4@1.6"],
      fx=[{"type": "sparks", "t": 0.05, "pos": [-6.4, 114, 5.5]}, {"type": "sparks", "t": 0.3, "pos": [-3.0, 113, 0.3]}, {"type": "sparks", "t": 0.55, "pos": [-5.5, 112, 7.8]}, {"type": "sparks", "t": 0.85, "pos": [-2.8, 114.5, 6.8]}],
      cam={"preset": "TWO_SHOT_ORBIT", "at": [-3.0, 115.5], "yaw": 180, "scale": 0.95},
      chars=[c(VR[0], face='nervous', act=[[0, 'flinch', 'nervous', {'look': 'brooks'}], ['w:too', 'keep', 'smugcat', {'look': 'brooks'}], ['w:single', 'laugh', 'troll', {'look': 'brooks'}]]),
             c(VR[1], face='evil', act=[[0, 'flinch', 'gasp', {'look': 'brooks'}], ['w:Every', 'shrug', 'deadpan', {'look': 'brooks'}]])]),
 dict(line="I needed one shot.", **SV, props=SVP, pad=0.3, cam={"preset": "INTRO_PUSH", "at": "hawk"},
      chars=[c(H, **HV, face='calm', act=[[0, 'ready', 'calm', {'look': 'boss'}], ['w:one', 'ready', 'determined', {'look': 'boss'}]])]),
 dict(line="Not at them. At the detonator.", **SV, props=SVP, sfx=["gunshot@1.2"], pad=0.25, cam={"p0": [5.9, 121.2, 3.8], "p1": [5.6, 121.8, 3.8], "l0": [1.6, 126.5, 3.9], "l1": [1.6, 126.5, 3.9], "lens": 26, "dist": 1.0},
      chars=[c(H, **HV, face='determined', act=[[0, 'aim', 'determined', {'at': 'v2'}], ['w:At#2', 'aim', 'determined', {'at': DET}], ['w:detonator', 'fire', 'determined', {'at': DET, 'hit': True}]])]),
 dict(line="It burst into sparks.", **SV, props=SVP, overlays=[{"type": "redcard", "t": 0.0, "dur": 0.12}], fx=[{"type": "sparks", "t": 0.05, "pos": DET}, {"type": "sparks", "t": 0.2, "pos": DET}],
      sfx=["clang_wobble:0.5@0.05", "pop:0.5@0.15"], cam={"preset": "MEDIUM_PUSH", "at": "boss", "yaw": 160, "scale": 1.1},
      chars=[c(BOSS, face='gasp', prop='detonator', propShow='always', propUntil=0.1, act=[[0, 'hit', 'hurt', {'look': 'cam'}], ['w:sparks', 'shake', 'panic', {'look': [2, 113, 0]}]])]),
 dict(line="Now it was just junk.", **SV, insert=True, props=SVP + [{"type": "detonator", "x": 2.6, "y": 114, "z": 0.18, "rz": 30, "tilt": 90, "off": 0, "s": 1.0}],
      overlays=[{"type": "xmark", "t": 0.4, "dur": 1.0, "on": [2.6, 114, 0.3], "r": 0.16}], sfx=["cartoon_thunk:0.5@0.4"], fx=[{"type": "sparks", "t": 0.05, "pos": [2.6, 114, 0.4]}],
      cam={"preset": "PROP_INSERT", "at": [2.6, 114, 0.2], "yaw": 150, "scale": 1.4, "blur": False}),
 dict(line="Brooks cut the ropes.", **SV, props=[dict(ROPE, z=0.15)], sfx=["crowd_cheer:0.35@0.6"], cam={"p0": [2.0, 128, 7.8], "p1": [1.6, 129.5, 7.5], "l0": [0, 151, 3.3], "l1": [0, 151, 3.4], "lens": 20, "dist": 1.0},
      chars=[c(B, x=-1.0, y=143.5, rz=[-1.75, 148.6], face='happy', act=[[0, 'reach', 'determined', {'look': 'sol1'}], ['w:ropes', 'fistpump', 'happy', {'look': 'cam'}]])] +
            soldiers(act=lambda i, f: [[0, 'keep', 'relieved', {'look': 'brooks'}], [f'{40+i*4}%', 'armsup' if i % 2 else 'cheer', 'happy', {'look': 'brooks'}]], faces=['relieved']*11)),
 dict(line="Forty very angry soldiers.", **SV, props=[], cam={"p0": [-2.0, 134, 7.0], "p1": [-1.6, 135.5, 6.8], "l0": [0, 153, 3.5], "l1": [0, 153, 3.6], "lens": 20, "dist": 1.0, "roll": [-8, -10]}, sfx=["punch:0.5@1.0"],
      chars=soldiers(act=lambda i, f: [[0, 'cross' if i % 3 else 'hips', 'rage', {'look': [0, 112, 4]}], [f'{35+i*5}%', 'fistpump' if i % 2 else 'keep', 'furious', {'look': [0, 112, 4]}]], faces=['rage']*11)),
 dict(line="The Vipers dropped their guns.", **SV, props=[BOMB], sfx=["clang_wobble:0.5@0.7", "slide_whistle:0.5@0.9"], cam={"preset": "TWO_SHOT_ORBIT", "at": [0, 113.5], "yaw": 180, "scale": 1.6},
      chars=[c(VR[0], face='panic', propUntil=0.8, act=[[0, 'keep', 'gasp', {'look': [0, 150, 4]}], ['w:dropped', 'armsup', 'panic', {'look': [0, 150, 4]}]]),
             c(VR[1], face='panic', propUntil=0.75, act=[[0, 'keep', 'panic', {'look': [0, 150, 4]}], ['w:dropped', 'armsup', 'cringe', {'look': [0, 150, 4]}]]),
             c(VR[2], face='panic', propUntil=0.85, act=[[0, 'keep', 'gasp', {'look': [0, 150, 4]}], ['w:guns', 'armsup', 'panic', {'look': [0, 150, 4]}]]),
             c(BOSS, face='embarrassed', act=[[0, 'keep', 'gasp', {'look': [0, 150, 4]}], ['w:guns', 'armsup', 'embarrassed', {'look': [0, 150, 4]}]])]),
 # ================= ENDING =================
 dict(line="We walked out into the sun.", **ST, props=STP, sfx=["crowd_cheer:0.3@0.4"], cam={"p0": [13.5, 192, 3.6], "p1": [13.5, 194, 3.6], "l0": [13.5, 214, 4.8], "l1": [13.5, 213, 4.8], "lens": 24, "dist": 1.0},
      chars=[c(H, x=12, y=212, to=[12, 204], toDur=1.6, face='happy', act=[[0, 'keep', 'relieved'], ['w:sun', 'keep', 'happy']]),
             c(B, x=16, y=214, to=[16, 206], toDur=1.6, face='happy', act=[[0, 'keep', 'happy'], ['w:walked', 'keep', 'proud']]),
             dict(id='sa', cast='reed', x=9.5, y=219, to=[9.5, 211], toDur=1.6, face='relieved', act=[[0, 'keep', 'relieved'], ['w:out', 'keep', 'happy']]),
             dict(id='sb', cast='s1', x=14, y=221, to=[14, 213], toDur=1.6, face='happy', act=[[0, 'keep', 'happy'], ['w:sun', 'keep', 'relieved']]),
             dict(id='sc', cast='s2', x=18.5, y=220, to=[18.5, 212], toDur=1.6, face='relieved', act=[[0, 'keep', 'relieved'], ['w:into', 'keep', 'happy']])]),
 dict(line="Forty in. Forty out.", **ST, props=STP, pad=0.45, overlays=[{"type": "title", "text": "40 IN.|40 OUT.", "t": 0.1, "dur": 1.6, "y": 0.15}],
      cam={"p0": [12.5, 187, 3.4], "p1": [12.8, 188, 3.4], "l0": [19, 200.5, 4.8], "l1": [19, 200.5, 4.8], "lens": 24, "dist": 1.0},
      chars=[dict(id=f'crowdw{i}', cast=['s1', 's2', 'reed', 's1', 's2'][i], x=12.5+i*3.2, y=199+(i % 2)*2.5, face='happy',
                  act=[[0, 'cheer' if i % 2 else 'armsup', 'happy', {'look': 'cam'}], [f'{40+i*8}%', 'fistpump', 'starstruck' if i == 2 else 'happy', {'look': 'cam'}]]) for i in range(5)]),
 dict(line="See? They went swimming.", voice='brooks', punch=True, **ST, props=STP, sfx=["slide_whistle:0.5@1.0"], cam={"preset": "MEDIUM_PUSH", "at": "brooks", "scale": 1.1},
      chars=[c(B, **BP, face='smugcat', talk=True, act=[[0, 'hips', 'smugcat', {'look': 'cam'}], ['w:swimming', 'nod', 'proud', {'look': 'cam'}]])]),
 dict(line="I said nothing.", pad=1.2, **ST, props=STP, sfx=["crickets:0.7@0.1"], cam={"preset": "INTRO_PUSH", "at": "hawk", "scale": 1.15},
      chars=[c(H, **HP, face='deadpan', act=[[0, 'keep', 'deadpan', {'look': 'brooks'}], ['50%', 'keep', 'deadpan', {'look': 'cam'}], ['85%', 'sigh', 'bored', {'look': 'cam'}]])]),
 dict(line="Would you have trusted that radio?", **ST, props=STP, cam={"preset": "MEDIUM_PUSH", "at": "hawk", "yaw": -20},
      chars=[c(H, **HP, face='smug', act=[[0, 'point', 'smug', {'look': RAD}], ['w:trusted', 'keep', 'think', {'look': 'cam'}]])]),
]
for i in (3, 4, 10, 34, 36): S[i]['vtempo'] = 0.93
S[42]['vtempo'] = 0.88
for s in S:
    s.setdefault('look', 'army_golden'); s.setdefault('voice', 'hawk')
    if s['voice'] != 'hawk' and s['voice'] not in ('brooks',): s.setdefault('vpitch', 1.0)
J = {k: v for k, v in T.items() if k not in ('shots',)}
J.update(title="Army Secret Missions: 40 In. 0 Out.", slug="ep40", shots=S, tempo=1.02, pitch=4.5, pad=0.2, music="file:music/neon_heist_groove.mp3",
         look='army_golden', gpuSamples=32, hdr='4k/hdri/spruit_sunrise.hdr', hdrStrength=1.0, hdrRot=140)
J['musicChanges'] = [{"shot": 30, "music": "file:music/cartoon_chase_trap.mp3"}]
assert len(S) == len(open('lines.txt').read().strip().split('\n')), (len(S))
for s, ln in zip(S, open('lines.txt').read().strip().split('\n')):
    assert s['line'] == ln.split('|', 1)[1], (s['line'], ln)
json.dump(J, open('ep40.json', 'w'), indent=1)
json.dump({"slug": "ep40", "story": "ep40.json", "mode": "final", "size": "864x1536", "fps": 24,
           "extra": ["anims", "avatars", "rigs", "faces", "sets", "bk", "sfx", "music", "glb"]}, open('job.json', 'w'))
print(len(S), 'shots')
