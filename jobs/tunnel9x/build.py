"""tunnel9x: intense Tunnel Nine (Dec 9 2026). Shots 0-36 from tunnel9 (fixed), new firefight + escape, tunnel9 ending."""
import json, copy
T = json.load(open('../tunnel9/tunnel9.json'))
G = 'gun:AssaultRifle_1'; GV = 'gun:AssaultRifle2_1'
ARMY = {'hawk', 'brooks', 's1', 's2'}
def gunify(sh):
    for c in sh.get('chars', []):
        cid = c.get('cast', c.get('id'))
        if cid in ARMY or cid == 'viper':
            c.setdefault('prop', GV if cid == 'viper' else G); c['propShow'] = 'always'
    return sh
base = [copy.deepcopy(s) for s in T['shots'][:37]]
# fixes from the Dec 9 GPU stills
for i in (1, 11):   # giant blank clock inserts -> Hawk push with the clock behind
    base[i]['cam'] = {"preset": "MEDIUM_PUSH", "at": "hawk"}; base[i].pop('insert', None)
    base[i]['chars'] = [{"id": "hawk", "cast": "hawk", "x": 12, "y": 58, "face": "calm", "act": [[0, "keep", "worried", {"look": [12, 30, 12]}], ["60%", "keep", "determined", {"look": "cam"}]]}]
base[10]['cam'] = {"p0": [13, 160, 4.0], "p1": [12, 166, 4.6], "l0": [-2, 236, 10], "l1": [-2, 236, 12], "lens": 24, "dist": 1.0}
base[9]['cam'] = {"p0": [14, 162, 3.6], "p1": [13, 168, 4.2], "l0": [-2, 236, 8], "l1": [-2, 236, 11], "lens": 24, "dist": 1.0}
base[20]['cam'] = {"preset": "PROP_INSERT", "at": [-2, 96, -3.0], "scale": 2.0, "blur": False}
base[27]['cam'] = {"preset": "INTRO_PUSH", "at": "reed"}
base[28]['cam']['scale'] = 1.3
base[33]['cam']['scale'] = 0.75
base[5]['insert'] = True
base[28]['chars'] = [c for c in base[28]['chars'] if c['id'] != 'hawk']
base[5]['chars'] = [c for c in base[5]['chars'] if c['id'] != 'hawk']
S = [gunify(s) for s in base]

def V(i, x, y, face='angry', act=None, look=None):
    c = {"id": f"v{i}", "cast": "viper", "x": x, "y": y, "face": face, "prop": GV, "propShow": "always",
         "act": act or [[0, "aim", face, {"look": look or [5, 194, 4]}], ["30%", "fire", "angry", {"look": look or [5, 194, 4]}]]}
    c["rz"] = [x, 230]; return c
VIP = lambda act=None, face='angry': [V(1, -5, 166, face, act), V(2, -1.5, 167, face, act), V(3, 2, 166.5, face, act), V(4, 5.5, 167.5, face, act)]
LOGS = {"type": "logs", "y": 152}
TUN = dict(set="rail_tunnel", look="rail_night")
NEW = [
 ("Then one of them turned around.", dict(cam={"preset": "INTRO_PUSH", "at": "v3", "yaw": 180},
   chars=[V(3, 2, 166.5, 'calm', [[0, "ready", "calm", {"look": "cam"}], ["w:turned", "flinch", "shocked", {"look": [6.5, 194, 4]}]])], props=[LOGS])),
 ("Contact! Contact!", dict(cam={"preset": "MEDIUM_PUSH", "at": "v3", "yaw": 180, "shake": [0.2]}, talk=True,
   chars=[V(3, 2, 166.5, 'angry', [[0, "point", "angry", {"look": [6.5, 194, 4]}], ["w:Contact#2", "aim", "angry", {"look": [6.5, 194, 4]}]])], props=[LOGS], sfx=["alarm_beep_1:0.4@0.0"])),
 ("The whole tunnel lit up with gunfire.", dict(cam={"preset": "TWO_SHOT_ORBIT", "at": [0, 166], "yaw": 180, "scale": 1.7, "shake": [0.3, 0.8, 1.3]},
   chars=VIP(), props=[LOGS], sfx=["machinegun@0.1", "gunshot@0.6", "gunshot2@1.1"])),
 ("Brooks! Cover left!", dict(cam={"preset": "TWO_SHOT_ORBIT", "at": [2, 196], "scale": 1.2, "shake": [0.4, 1.0]},
   chars=[{"id": "hawk", "cast": "hawk", "x": 5, "y": 194, "face": "angry", "talk": True, "act": [[0, "fire", "angry", {"look": [0, 166, 4]}], ["w:Cover", "point", "determined", {"look": [-8, 190, 3]}]]},
          {"id": "brooks", "cast": "brooks", "x": -2, "y": 197, "face": "scared", "act": [[0, "cower", "scared"], ["w:left", "fire", "determined", {"look": [0, 166, 4]}]]}], props=[LOGS], sfx=["machinegun:0.7@0.2"])),
 ("Bullets sparked off the rails.", dict(cam={"preset": "PROP_INSERT", "at": [1, 180, 0.6], "scale": 1.8, "blur": False}, insert=True,
   props=[LOGS], fx=[{"type": "sparks", "t": 0.2, "pos": [1, 180, 0.3]}, {"type": "sparks", "t": 0.7, "pos": [-1, 178, 0.3]}, {"type": "sparks", "t": 1.1, "pos": [2, 182, 0.3]}], sfx=["gunshot@0.2", "gunshot2@0.7", "gunshot@1.1"])),
 ("Then their leader pulled out a detonator.", dict(cam={"preset": "INTRO_PUSH", "at": "v2", "yaw": 180},
   chars=[V(2, -1.5, 167, 'smug', [[0, "ready", "angry", {"look": "cam"}], ["w:detonator", "hold", "sneaky", {"look": "cam"}]])], props=[LOGS, {"type": "redblink", "x": -2.9, "y": 166.2, "z": 2.0, "every": 0.4}])),
 ("If we go down, this tunnel goes with us!", dict(capY=1600, cam={"preset": "ECU_REVEAL", "at": "v2", "yaw": 180}, talk=True,
   chars=[V(2, -1.5, 167, 'smug', [[0, "hold", "smug", {"look": "cam"}], ["w:tunnel", "laugh", "sneaky", {"look": "cam"}], ["w:us", "keep", "angry", {"look": "cam"}]])], props=[LOGS, {"type": "redblink", "x": -2.9, "y": 166.2, "z": 2.0, "every": 0.25}])),
 ("I didn't think. I shot the wire.", dict(cam={"preset": "LOW_POWER_ORBIT", "at": "hawk", "shake": [1.2]},
   chars=[{"id": "hawk", "cast": "hawk", "x": 5, "y": 194, "face": "determined", "act": [[0, "aim", "determined", {"look": [-1.5, 167, 4]}], ["w:shot", "fire", "angry", {"look": [-1.5, 167, 4]}], ["85%", "aim", "smug", {"look": [-1.5, 167, 4]}]]}],
   props=[LOGS], sfx=["gunshot@1.15"])),
 ("But one charge was already burning.", dict(cam={"p0": [5, 143, 3.2], "p1": [4, 146, 2.6], "l0": [0, 152.5, 1.2], "l1": [0, 152.5, 1.2], "lens": 28, "dist": 1.0}, insert=True, noFix=True,
   props=[LOGS, {"type": "vdb", "name": "campfire", "x": 0, "y": 152.5, "z": 0.5, "t": -1, "height": 4, "loop": True, "fire": 5, "flash": 2e4}, {"type": "redblink", "x": 1, "y": 152, "z": 1.2, "every": 0.15}], sfx=["alarm_beep_2:0.5@0.3"])),
 ("Everybody out! Run!", dict(cam={"preset": "INTRO_PUSH", "at": "hawk", "shake": [0.3]}, talk=True,
   chars=[{"id": "hawk", "cast": "hawk", "x": 5, "y": 194, "face": "terrified", "act": [[0, "beckon", "scared", {"look": "cam"}], ["w:Run", "wave", "terrified", {"look": [0, 240, 4]}]]}], props=[LOGS])),
 ("We sprinted for the light.", dict(cam={"preset": "SQUAD_WALK_TOWARD", "at": [1, 212], "yaw": 180, "travel": 10},
   chars=[{"id": "hawk", "cast": "hawk", "x": 1, "y": 200, "face": "determined", "act": [[0, "keep", "determined"], ["w:light", "keep", "scared"]], "to": [1, 216], "toDur": 1.6, "pose": "run"},
          {"id": "brooks", "cast": "brooks", "x": -4, "y": 197, "face": "scared", "act": [[0, "keep", "terrified"], ["w:sprinted", "keep", "scared"]], "to": [-4, 213], "toDur": 1.6, "pose": "run"},
          {"id": "reed", "cast": "reed", "x": 5.5, "y": 196, "face": "scared", "act": [[0, "keep", "determined"], ["w:light", "keep", "scared"]], "to": [5.5, 212], "toDur": 1.6, "pose": "run"}], props=[LOGS], sfx=["footsteps_gravel_1@0"])),
 ("Behind us, the logs exploded.", dict(cam={"p0": [3, 236, 3.6], "p1": [3, 240, 3.2], "l0": [0, 165, 7], "l1": [0, 165, 7], "lens": 20, "dist": 1.0, "shake": [0.15, 0.5, 0.9]}, slow=0.75, noFix=True,
   chars=[{"id": "hawk", "cast": "hawk", "x": 1, "y": 208, "face": "terrified", "act": [[0, "keep", "terrified"], ["50%", "keep", "scared"]], "to": [1, 226], "toDur": 2.4, "pose": "run"},
          {"id": "brooks", "cast": "brooks", "x": -5, "y": 205, "face": "terrified", "act": [[0, "keep", "scared"], ["50%", "keep", "terrified"]], "to": [-5, 223], "toDur": 2.4, "pose": "run"},
          {"id": "reed", "cast": "reed", "x": 5.5, "y": 204, "face": "scared", "act": [[0, "keep", "terrified"], ["50%", "keep", "determined"]], "to": [5.5, 222], "toDur": 2.4, "pose": "run"}],
   props=[{"type": "vdb", "name": "ground_explosion", "x": 0, "y": 160, "z": 0, "t": 0.1, "height": 15, "hold": True, "fire": 6, "flash": 3e5}], fx=[{"type": "flash", "t": 0.12}], sfx=["explosion_2@0.08", "explosion_distant_1:0.6@0.6"], pad=0.9)),
 ("Fire chased us down the tunnel.", dict(cam={"p0": [-3, 242, 2.8], "p1": [-3, 246, 2.6], "l0": [0, 190, 6], "l1": [0, 190, 6], "lens": 22, "dist": 1.0, "shake": [0.4, 1.0]}, noFix=True,
   chars=[{"id": "hawk", "cast": "hawk", "x": 1, "y": 222, "face": "terrified", "act": [[0, "keep", "terrified"], ["w:chased", "keep", "scared"]], "to": [1, 236], "toDur": 1.9, "pose": "run"},
          {"id": "brooks", "cast": "brooks", "x": -5, "y": 219, "face": "terrified", "act": [[0, "keep", "scared"], ["w:tunnel", "keep", "terrified"]], "to": [-5, 233], "toDur": 1.9, "pose": "run"}],
   props=[{"type": "vdb", "name": "gasoline_explosion", "x": 0, "y": 192, "z": 0, "t": 0.0, "height": 15, "hold": True, "fire": 6, "flash": 2e5}], sfx=["explosion_3:0.7@0.1"])),
 ("We hit the platform as the smoke rolled out.", dict(set="rail_station", look="rail_night", cam={"p0": [13, 172, 3.4], "p1": [13, 176, 3.0], "l0": [2, 226, 8], "l1": [2, 226, 10], "lens": 22, "dist": 1.0, "shake": [0.3]}, noFix=True,
   chars=[{"id": "hawk", "cast": "hawk", "x": 9, "y": 210, "face": "scared", "act": [[0, "keep", "terrified"], ["w:platform", "keep", "determined"]], "to": [10, 194], "toDur": 1.8, "pose": "run"},
          {"id": "brooks", "cast": "brooks", "x": 14, "y": 214, "face": "scared", "act": [[0, "keep", "scared"], ["w:smoke", "keep", "shocked"]], "to": [15, 198], "toDur": 1.8, "pose": "run"}],
   props=[{"type": "train", "y": 150, "wagons": 2}, {"type": "vdb", "name": "gasoline_explosion", "x": -2, "y": 238, "z": -3.4, "t": -7, "height": 34, "hold": True, "fire": 2, "light": False}])),
 ("The Vipers crawled out, coughing, hands up.", dict(set="rail_station", look="rail_night", cam={"preset": "TWO_SHOT_ORBIT", "at": [14, 206], "scale": 1.5},
   chars=[{"id": f"v{i}", "cast": "viper", "x": 8+i*3.5, "y": 205+(i % 2), "face": "sad", "act": [[0, "slump", "sad"], ["w:hands", "armsup", "nervous"], ["w:coughing", "keep", "teary"]]} for i in range(4)],
   props=[{"type": "vdb", "name": "gasoline_explosion", "x": -2, "y": 238, "z": -3.4, "t": -8, "height": 34, "hold": True, "fire": 2, "light": False}], sfx=["crowd_cheer_1:0.25@1.2"])),
]
for line, d in NEW:
    sh = {"line": line, **TUN}; sh.update({k: v for k, v in d.items() if k != 'talk'})
    if d.get('talk'): sh['chars'][0]['talk'] = True
    S.append(gunify(sh))
end = [copy.deepcopy(T['shots'][i]) for i in (40, 41, 42, 43, 44, 45)]
end[0]['line'] = "Echo, the tunnel is clear. For real this time."
end[0]['set'] = 'rail_station'; end[0]['chars'][0].update(x=12, y=58); end[0]['props'][0].update(x=10.9, y=57.2)
end[1]['line'] = "The train roared through Tunnel Nine,"; end[1]['cam']['blur'] = False
end[1]['props'].append({"type": "vdb", "name": "gasoline_explosion", "x": -2, "y": 238, "z": -3.4, "t": -9, "height": 30, "hold": True, "fire": 1, "light": False})
end[2]['line'] = "right through the smoke, right on time."
end[2]['cam'] = {"preset": "MEDIUM_PUSH", "at": "reed"}; end[2].pop('insert', None)
end[2]['chars'] = [{"id": "reed", "cast": "reed", "x": 17.5, "y": 62, "face": "calm", "act": [[0, "keep", "proud", {"look": [-2, 236, 6]}], ["w:time", "nod", "happy", {"look": "cam"}]]}]
end[5]['chars'][0]['act'] += [['w:guy', 'keep', 'smug', {'look': 'cam'}], ['92%', 'nod', 'proud', {'look': 'cam'}]]
S += [gunify(e) for e in end]
J = {k: v for k, v in T.items() if k != 'shots'}
J.update(title="Army Secret Missions: Tunnel Nine", slug="tunnel9x", shots=S)
J['musicChanges'] = [{"shot": 37, "music": "file:music/cartoon_chase_trap.mp3"}]
for i, p in ((39, 0.7), (41, 0.4), (44, 0.5), (45, 0.4), (49, 0.6), (50, 0.5), (53, 0.8), (57, 1.6)): S[i]['pad'] = p
json.dump(J, open('tunnel9x.json', 'w'), indent=1)
open('lines.txt', 'w').write('\n'.join(s['line'] for s in S)+'\n')
json.dump({"slug": "tunnel9x", "story": "tunnel9x.json", "mode": "final", "size": "864x1536", "fps": 24,
           "extra": ["anims", "avatars", "rigs", "faces", "sets", "bk", "sfx", "music", "glb"]}, open('job.json', 'w'))
print(len(S), 'shots')
