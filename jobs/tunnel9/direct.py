"""Tunnel Nine (army01) - director file: writes tunnel9.json. Run: python3 direct.py"""
import json
L = [l.strip() for l in open('lines.txt')]
cast = {
    "hawk": {"avatar": "army_cap", "facekit": {"iris": "#3a6a3a", "brow": "#3a2a1a"}},
    "reed": {"avatar": "army_gen", "facekit": {"iris": "#4a5a6a", "brow": "#a0a0a0"}},
    "brooks": {"avatar": "army_brooks", "facekit": {"iris": "#4a3020", "brow": "#2a1a10"}},
    "s1": {"avatar": "army_scout", "facekit": {"iris": "#3a3a2a", "brow": "#3a2a1a"}},
    "s2": {"avatar": "army_radio", "facekit": {"iris": "#2a4a6a", "brow": "#5a3a1a"}},
    "viper": {"avatar": "army_rival", "facekit": {"iris": "#5a3a1a", "brow": "#1a1a1a"}},
}
def C(i, c, x, y, act, face='calm', **k):
    d = {"id": i, "cast": c, "x": x, "y": y, "face": face, "act": act}; d.update(k); return d
def amb(f0, f1, a='nod', look=None):   # background acting: 2 beats + a face change
    o = {"look": look} if look else {}
    return [[0, "keep", f0, o] if o else [0, "keep", f0], ["55%", a, f1]]
TRAIN = {"type": "train", "y": 150, "wagons": 2}
CLOCK = lambda t: {"type": "clock", "x": 12, "y": 30, "z": 11, "time": t}
ST = "rail_station"; TU = "rail_tunnel"
H0 = (12, 58); R0 = (17.5, 62); B0 = (21.5, 58)
TAG_H = {"name": "HAWK", "role": "Scout", "level": "Task Force Falcon", "at": 0.1}
S = []
def shot(line, set_, cam, chars, props=(), **k):
    d = {"line": line, "set": set_, "cam": cam, "chars": chars, "props": list(props)}; d.update(k); S.append(d)

# 0-5 the station, the clock, the radio
shot(L[0], ST, {"preset": "SKY_DROP", "at": [16, 60]}, [
    C("hawk", "hawk", *H0, [[0, "keep", "determined", {"look": "cam"}], ["w:train", "nod", "determined"], ["w:tunnel", "keep", "curious", {"look": [-2, 236, 6]}]]),
    C("reed", "reed", *R0, amb("calm", "determined", "cross")),
    C("brooks", "brooks", *B0, amb("bored", "grumpy", "shrug"))], [TRAIN, CLOCK("11:58")], sfx=["whoosh@0", "train_horn:0.5@0.6"])
shot(L[1], ST, {"preset": "PROP_INSERT", "at": [12, 29.4, 13.2], "scale": 4.2}, [], [CLOCK("11:58")], sfx=["heartbeat@0.2"], insert=True)
shot(L[2], ST, {"preset": "TWO_SHOT_ORBIT", "at": [16, 82], "scale": 1.3}, [
    C("s1", "s1", 14, 80, [[0, "hold", "calm"], ["w:medicine", "nod", "proud"]]),
    C("s2", "s2", 18.5, 84, [[0, "keep", "calm"], ["w:valley", "point", "happy", {"look": [-2, 70, 4]}]])], [TRAIN, {"type": "crates", "x": 20, "y": 76}])
shot(L[3], ST, {"path": [[[-2, 110, 3], [-2, 236, 4]], [[1, 160, 7], [-2, 236, 6]], [[-2, 200, 12], [-2, 240, 7]], [[-2, 222, 14], [-2, 250, 7]]], "lens": 22},
     [C("hawk", "hawk", 8, 176, [[0, "keep", "determined"], ["w:Nine", "keep", "worried"]], back=True, rz=[-2, 236])], [{"type": "redblink", "y": 330, "every": 1.1}], sfx=["wind_strong:0.6@0"])
shot(L[4], ST, {"preset": "PROP_INSERT", "at": [10.6, 57.0, 3.6], "scale": 2.8}, [
    C("hawk", "hawk", *H0, [[0, "keep", "curious", {"look": [10.6, 57, 3.6]}], ["w:crackled", "keep", "surprised", {"look": [10.6, 57, 3.6]}]])],
     [{"type": "radio", "x": 10.6, "y": 57.0, "z": 3.6, "rz": -10, "led": [0.3, 0.6, 0.9]}, TRAIN], sfx=["radio_static:0.7@0.15"])
shot(L[5], ST, {"preset": "PROP_INSERT", "at": [10.6, 57.0, 3.6], "scale": 2.2, "chain": True}, [
    C("hawk", "hawk", *H0, [[0, "keep", "curious", {"look": [10.6, 57, 3.6]}], ["w:speed", "keep", "worried", {"look": "cam"}]])],
     [{"type": "radio", "x": 10.6, "y": 57.0, "z": 3.6, "rz": -10, "ledEvery": 0.4, "screen": "CH 9"}, TRAIN], radio=True)
# 6-8 boarding, the pigeons
shot(L[6], ST, {"preset": "INTRO_PUSH", "at": "reed"}, [
    C("reed", "reed", *R0, [[0, "keep", "calm", {"look": "cam"}], ["w:nodded", "nod", "proud"]], tag={"name": "Captain Reed", "role": "Commander", "at": 0.1})], [TRAIN])
shot(L[7], ST, {"preset": "SQUAD_WALK_TOWARD", "at": [12.5, 84], "travel": 4}, [
    C("s1", "s1", 9.5, 90, [[0, "keep", "happy"], ["w:aboard", "wave", "joy"]], to=[9, 86], toDur=1.1, pose="walk"),
    C("s2", "s2", 13, 94, [[0, "keep", "calm"], ["w:climbed", "keep", "happy"]], to=[12.5, 90], toDur=1.1, pose="walk"),
    C("brooks", "brooks", 16.5, 90, [[0, "keep", "bored"], ["w:aboard", "keep", "smug"]], to=[16, 86], toDur=1.1, pose="walk")], [TRAIN])
shot(L[8], ST, {"preset": "INTRO_PUSH", "at": "hawk"}, [
    C("hawk", "hawk", *H0, [[0, "keep", "calm", {"look": "cam"}], ["w:saw", "keep", "curious", {"look": [-2, 236, 14]}], ["w:pigeons", "point", "surprised", {"look": [-2, 236, 14]}]], tag=TAG_H)], [TRAIN])
shot(L[9], ST, {"p0": [9, 150, 2.2], "p1": [8, 168, 3.0], "l0": [-2, 236, 9], "l1": [-2, 236, 12], "lens": 26, "dist": 1.0},
     [C("hawk", "hawk", 8, 180, [[0, "keep", "surprised"], ["w:Hundreds", "keep", "shocked"]], back=True, rz=[-2, 236])],
     [{"type": "birds", "y": 236, "z": 6, "t0": 0, "n": 34, "dir": [0.05, -1, 0.35], "speed": 16}], sfx=["whoosh@0.3"])
shot(L[10], ST, {"p0": [4, 205, 1.6], "p1": [5, 200, 2.4], "l0": [-2, 236, 8], "l1": [-2, 160, 12], "lens": 22, "dist": 1.0, "blur": True},
     [C("hawk", "hawk", 8, 176, [[0, "keep", "shocked", {"look": [-2, 220, 10]}], ["w:tunnel", "flinch", "scared"]])],
     [{"type": "birds", "y": 238, "z": 4, "t0": -0.3, "n": 40, "dir": [0.1, -1, 0.25], "speed": 20, "spread": 5}], sfx=["whoosh@0.1", "whoosh@0.6"])
shot(L[11], ST, {"preset": "PROP_INSERT", "at": [12, 29.4, 13.2], "scale": 3.6}, [], [CLOCK("12:00")], sfx=["church_bell:0.7@0.05"], insert=True,
     freeze={"t": 0.35, "dur": 0.5, "label": "MIDNIGHT?!", "cx": 225, "cy": 330, "r": 110})
# 12-14 binoculars, red light, the call
shot(L[12], ST, {"preset": "MEDIUM_PUSH", "at": "hawk", "scale": 0.8}, [
    C("hawk", "hawk", *H0, [[0, "keep", "determined", {"look": [-2, 236, 6]}], ["w:binoculars", "peek", "determined", {"look": [-2, 236, 6]}]])], [TRAIN], sfx=["binocular_zoom@0.4"])
shot(L[13], ST, {"p0": [11.5, 60, 4.6], "p1": [11.4, 61, 4.6], "l0": [-2, 330, 2.5], "l1": [-2, 330, 2.3], "lens": 120, "dist": 1.0, "hand": 0.04},
     [], [{"type": "redblink", "y": 330, "z": 2.5, "t": [0.5, 1.3], "r": 1.2, "e": 400}], bino=True, insert=True, sfx=["radio_beep:0.5@0.5"])
shot(L[14], ST, {"preset": "LOW_POWER_ORBIT", "at": "hawk", "shake": [0.3]}, [
    C("hawk", "hawk", *H0, [[0, "stop", "angry", {"look": "cam"}], ["w:trap", "keep", "shocked", {"look": "cam"}]], talk=True)], [TRAIN], sfx=["riser@0"])
# 15-18 Brooks doubts him
shot(L[15], ST, {"preset": "INTRO_PUSH", "at": "brooks"}, [
    C("brooks", "brooks", *B0, [[0, "keep", "bored", {"look": "hawk"}], ["w:rolled", "sigh", "grumpy", {"look": "cam"}]], tag={"name": "Sgt Brooks", "role": "Doubter", "at": 0.1})], [TRAIN])
shot(L[16], ST, {"preset": "DIALOG_OTS", "at": "hawk", "side": -1}, [
    C("hawk", "hawk", 15, 54, [[0, "keep", "worried"], ["w:birds", "keep", "confused"]]),
    C("brooks", "brooks", 15, 60, [[0, "keep", "smug", {"look": "hawk"}], ["w:Relax", "shrug", "bored", {"look": "hawk"}], ["w:birds", "laugh", "giggle"]], talk=True)], [TRAIN], sfx=["laugh@1.0"])
shot(L[17], ST, {"preset": "TWO_SHOT_ORBIT", "at": [15, 57]}, [
    C("hawk", "hawk", 13, 56, [[0, "keep", "worried", {"look": "brooks"}], ["w:clear", "shake", "determined", {"look": "brooks"}]]),
    C("brooks", "brooks", 17, 58, [[0, "keep", "smug", {"look": "hawk"}], ["w:radio", "point", "proud", {"look": [10.6, 57, 3.6]}]], talk=True)], [TRAIN])
shot(L[18], ST, {"preset": "MEDIUM_PUSH", "at": "brooks", "scale": 0.85}, [
    C("brooks", "brooks", 17, 58, [[0, "cross", "angry", {"look": "cam"}], ["w:medicine", "keep", "grumpy"], ["w:late", "stop", "angry"]], talk=True)], [TRAIN])
# 19-23 the clues
shot(L[19], ST, {"p0": [18, 44, 7], "p1": [16, 48, 6.2], "l0": [-2, 80, -3], "l1": [-2, 86, -3], "lens": 24, "dist": 1.0}, [
    C("hawk", "hawk", 12, 52, [[0, "keep", "determined"], ["w:pointed", "point", "determined", {"look": [-2, 86, -3]}]], back=True, rz=[-2, 86])], [TRAIN])
shot(L[20], ST, {"preset": "GROUND_TRACK", "at": [-2, 96, -2.6], "to": [-2, 104, -2.6]}, [], [], insert=True, sfx=["footsteps_gravel:0.6@0.2"])
shot(L[21], ST, {"preset": "TRAIL_TILT", "at": [-2, 180, -3.4]}, [], [{"type": "redblink", "y": 330, "every": 1.0}], insert=True, sfx=["wind_strong:0.5@0"])
shot(L[22], ST, {"preset": "MEDIUM_PUSH", "at": "hawk", "scale": 0.8}, [
    C("hawk", "hawk", *H0, [[0, "think", "thinking", {"look": "cam"}], ["w:leave", "keep", "determined", {"look": "cam"}], ["w:scares", "point", "determined", {"look": [-2, 236, 6]}]], talk=True)], [TRAIN])
shot(L[23], ST, {"preset": "TWO_SHOT_ORBIT", "at": [15, 60]}, [
    C("hawk", "hawk", 11, 56, [[0, "keep", "determined", {"look": "reed"}], ["w:captain", "keep", "determined", {"look": "reed"}]], to=[13.8, 58.2], toDur=1.0, pose="walk"),
    C("reed", "reed", *R0, [[0, "keep", "calm", {"look": "hawk"}], ["w:front", "cross", "grumpy", {"look": "hawk"}]])], [TRAIN])
# 24-28 the captain
shot(L[24], ST, {"preset": "DIALOG_OTS", "at": "reed"}, [
    C("reed", "reed", 16, 54, [[0, "keep", "grumpy"], ["w:lose", "keep", "worried"]]),
    C("hawk", "hawk", 16, 60, [[0, "keep", "determined", {"look": "reed"}], ["w:Sir", "stop", "determined", {"look": "reed"}], ["w:train", "keep", "worried", {"look": "reed"}]], talk=True)], [TRAIN])
shot(L[25], ST, {"preset": "MEDIUM_PUSH", "at": "hawk"}, [
    C("hawk", "hawk", *H0, [[0, "keep", "determined", {"look": "cam"}], ["w:service", "point", "sneaky", {"look": [44, 200, 3]}]], talk=True)], [TRAIN])
shot(L[26], ST, {"preset": "INTRO_PUSH", "at": "reed", "ease": "linear"}, [
    C("reed", "reed", *R0, [[0, "keep", "thinking", {"look": "cam"}], ["w:stared", "keep", "grumpy", {"look": "cam"}]])], [TRAIN])
shot(L[27], ST, {"preset": "ECU_REVEAL", "at": "reed"}, [
    C("reed", "reed", *R0, [[0, "keep", "grumpy", {"look": "cam"}], ["w:second", "keep", "thinking", {"look": "cam"}]])], [TRAIN], sfx=["heartbeat@0.1"], capY=1600)
shot(L[28], ST, {"preset": "LOW_POWER_ORBIT", "at": "reed"}, [
    C("reed", "reed", *R0, [[0, "keep", "determined", {"look": "cam"}], ["w:Follow", "point", "determined", {"look": "hawk"}]], talk=True),
    C("hawk", "hawk", 13, 57.5, [[0, "keep", "curious"], ["w:Hawk", "fistpump", "proud"]])], [TRAIN])
# 29-31 the service tunnel
shot(L[29], TU, {"preset": "SQUAD_WALK_TOWARD", "at": [0, 80], "travel": 6}, [
    C("hawk", "hawk", 0, 80, [[0, "sneak", "determined"], ["w:service", "hush", "sneaky"]], to=[0, 74], toDur=1.4, pose="walk"),
    C("brooks", "brooks", -3.4, 86, [[0, "sneak", "nervous"], ["w:old", "keep", "scared"]], to=[-3.4, 80], toDur=1.4, pose="walk"),
    C("reed", "reed", 3.4, 86, [[0, "sneak", "determined"], ["w:tunnel", "keep", "curious"]], to=[3.4, 80], toDur=1.4, pose="walk")], [], service=True, sfx=["footsteps_concrete:0.5@0", "cave_ambience:0.4@0"])
shot(L[30], TU, {"p0": [1.5, 52, 0.7], "p1": [1.0, 56, 0.9], "l0": [0, 66, 0.4], "l1": [0, 70, 1.2], "lens": 24, "dist": 1.0}, [
    C("hawk", "hawk", -1, 72, [[0, "sneak", "worried"], ["w:silence", "keep", "nervous"]], to=[-1, 66], toDur=1.4, pose="walk")], [], service=True, sfx=["tunnel_drip@0.1", "tunnel_drip@0.9"])
shot(L[31], TU, {"preset": "MEDIUM_PUSH", "at": "hawk", "scale": 0.8}, [
    C("hawk", "hawk", 0, 70, [[0, "keep", "nervous", {"look": "cam"}], ["w:whispering", "hush", "scared", {"look": [0, 20, 4]}]]),
    C("brooks", "brooks", -3.6, 75, [[0, "keep", "scared"], ["w:heard", "tremble", "terrified"]])], [], service=True)
# 32-36 the Vipers
VIP = lambda act=None: [C("v1", "viper", -5, 166, act or amb("sneaky", "smug", "keep"), rz=[-5, 0]), C("v2", "viper", -1.5, 167, amb("smug", "sneaky", "lookaround"), rz=[-1.5, 0]),
                        C("v3", "viper", 2, 166.5, amb("sneaky", "giggle", "keep"), rz=[2, 0]), C("v4", "viper", 5.5, 167.5, amb("calm", "smug", "nod"), rz=[5.5, 0])]
LOGS = {"type": "logs", "y": 152}; VRAD = {"type": "radio", "x": -1.0, "y": 165.6, "z": 4.0, "rz": 170, "ledEvery": 0.5, "screen": "CH 9"}
shot(L[32], TU, {"preset": "CREST_PEEK", "at": [4, 190], "yaw": 180}, [
    C("hawk", "hawk", 8.6, 188, [[0, "peek", "sneaky"], ["50%", "keep", "shocked"]], back=True, rz=[0, 160])] + VIP(), [LOGS, VRAD])
shot(L[33], TU, {"preset": "OVERWATCH_HIGH", "at": [0, 168], "yaw": 180}, VIP(), [LOGS, VRAD],
     sfx=["radio_squelch@0.4"])
shot(L[34], TU, {"preset": "TWO_SHOT_ORBIT", "at": [0, 158], "yaw": 180, "scale": 1.4}, VIP(), [LOGS, VRAD])
shot(L[35], TU, {"preset": "PROP_INSERT", "at": [-1.0, 165.6, 4.3], "scale": 2.5}, [
    C("v2", "viper", -1.5, 167, [[0, "keep", "sneaky", {"look": [-1, 165.6, 3.7]}], ["w:radio", "keep", "smug", {"look": [-1, 165.6, 3.7]}]], rz=[-1.5, 160])], [LOGS, VRAD], insert=True,
     freeze={"t": 0.5, "dur": 0.5, "label": "FAKE RADIO!", "cx": 225, "cy": 420, "r": 120}, sfx=["radio_static:0.6@0"])
shot(L[36], TU, {"preset": "MEDIUM_PUSH", "at": "hawk", "yaw": 180, "scale": 0.8}, [
    C("hawk", "hawk", 6.5, 194, [[0, "keep", "determined", {"look": "cam"}], ["w:clear", "keep", "smug", {"look": "cam"}]], rz="cam")], [LOGS, VRAD])
# 37-41 the capture
shot(L[37], TU, {"preset": "TWO_SHOT_ORBIT", "at": [1, 172], "scale": 1.3, "shake": [0.4, 0.9]}, [
    C("hawk", "hawk", 4, 196, [[0, "keep", "determined"], ["w:jumped", "keep", "angry"]], to=[3, 175], toDur=1.2, pose="run"),
    C("brooks", "brooks", -3, 198, [[0, "keep", "determined"], ["w:behind", "keep", "angry"]], to=[-4, 177], toDur=1.2, pose="run"),
    C("reed", "reed", 9, 199, [[0, "keep", "determined"], ["w:them", "keep", "angry"]], to=[8.5, 178], toDur=1.2, pose="run")] + VIP([[0, "keep", "smug"], ["w:behind", "flinch", "shocked"]]), [LOGS],
     sfx=["whoosh@0.1", "footsteps_gravel@0", "thud@0.9"])
shot(L[38], TU, {"preset": "OVERWATCH_HIGH", "at": [0, 168], "yaw": 180, "scale": 0.9}, [
    C("v1", "viper", -5, 166, [[0, "armsup", "shocked"], ["w:tied", "keep", "sad"]]), C("v2", "viper", -1.5, 167, [[0, "armsup", "terrified"], ["w:turn", "keep", "sad"]]),
    C("v3", "viper", 2, 166.5, [[0, "armsup", "shocked"], ["w:before", "keep", "nervous"]]), C("v4", "viper", 5.5, 167.5, [[0, "armsup", "scared"], ["w:around", "keep", "sad"]]),
    C("hawk", "hawk", 3, 176, [[0, "keep", "determined"], ["w:tied", "proud", "proud"]]), C("brooks", "brooks", -4.5, 177, [[0, "keep", "angry"], ["w:turn", "keep", "smug"]])], [LOGS], sfx=["thud@0.3"])
shot(L[39], TU, {"preset": "TWO_SHOT_ORBIT", "at": [0, 150], "scale": 1.3}, [
    C("s1", "s1", -2.8, 146, [[0, "reach", "determined"], ["w:rolled", "keep", "happy"]]), C("brooks", "brooks", 2.8, 146, [[0, "reach", "grumpy"], ["w:tracks", "keep", "proud"]])], [LOGS], sfx=["thud@0.4", "thud@1.0"])
shot(L[40], TU, {"preset": "MEDIUM_PUSH", "at": "hawk", "scale": 0.8}, [
    C("hawk", "hawk", 2, 160, [[0, "keep", "proud", {"look": [0.9, 159.2, 3.8]}], ["w:clear", "keep", "smug", {"look": "cam"}]], talk=True)],
     [{"type": "radio", "x": 0.9, "y": 159.2, "z": 3.8, "rz": 20, "led": [0.4, 0.8, 1.2]}], sfx=["radio_squelch@0"])
# 41-45 the train, the punchline
shot(L[41], ST, {"p0": [12, 214, 1.4], "p1": [10, 218, 1.8], "l0": [-2, 150, 6], "l1": [-2, 236, 8], "lens": 20, "dist": 1.0, "blur": True}, [],
     [{"type": "train", "y": 150, "wagons": 2, "to": [-2, 470], "toDur": 3.2, "toAt": 0}], sfx=["train_pass@0", "train_horn@0.2"], insert=True)
shot(L[42], ST, {"preset": "PROP_INSERT", "at": [12, 29.4, 13.2], "scale": 3.6}, [], [CLOCK("12:01")], insert=True, sfx=["church_bell:0.4@0.1"])
shot(L[43], ST, {"preset": "MEDIUM_PUSH", "at": "brooks", "scale": 0.85}, [
    C("brooks", "brooks", 17, 60, [[0, "keep", "shocked", {"look": "hawk"}], ["w:know", "shrug", "confused", {"look": "hawk"}]], talk=True),
    C("hawk", "hawk", 13, 58, [[0, "keep", "calm"], ["w:stared", "keep", "smug"]])])
shot(L[44], ST, {"preset": "DIALOG_OTS", "at": "hawk", "side": -1}, [
    C("hawk", "hawk", 15, 54, [[0, "keep", "smug"], ["w:genius", "keep", "proud"]]),
    C("brooks", "brooks", 15, 60, [[0, "keep", "curious", {"look": "hawk"}], ["w:genius", "point", "awe", {"look": "hawk"}]], talk=True)])
shot(L[45], ST, {"preset": "INTRO_PUSH", "at": "hawk", "ease": "out"}, [
    C("hawk", "hawk", *H0, [[0, "keep", "smug", {"look": "cam"}], ["w:smiled", "keep", "happy", {"look": "cam"}], ["w:pigeons", "tiphat", "proud", {"look": "cam"}]], talk=True),
    C("brooks", "brooks", 16.8, 61.5, [[0, "keep", "curious", {"look": "hawk"}], ["w:feeds", "keep", "shocked", {"look": "hawk"}]])],
     [{"type": "birds", "x": 30, "y": 100, "z": 20, "t0": 0.2, "n": 6, "dir": [-1, -2.2, -0.9], "speed": 9, "spread": 3}], sfx=["laugh@2.2"])

for s in S:
    if s["set"] == TU and not s.get("service"): s.setdefault("look", "rail_night")
js = {"title": "Army Secret Missions: Tunnel Nine", "slug": "tunnel9", "voice": "kokoro am_liam speed 1.1, tempo 1.12, pitch +4.5",
      "tempo": 1.12, "pitch": 4.5, "pad": 0.06, "fps": 24, "size": [450, 800], "samples": 3, "gpuSamples": 48,
      "look": "rail_night", "hdr": "4k/hdri/satara_night.hdr", "hdrStrength": 0.35, "rim": True, "capStyle": "ref", "capY": 1290, "lufs": -14,
      "music": "file:music/neon_heist_groove.mp3", "musicVol": 0.2, "musicChanges": [{"shot": 37, "music": "file:music/cartoon_chase_trap.mp3"}],
      "cast": cast, "shots": S}
json.dump(js, open('tunnel9.json', 'w'), indent=1)
print(len(S), 'shots')
