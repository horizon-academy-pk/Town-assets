"""tiny01: 'Tiny Blocks' concept test (Dec 10 2026). Jake is 3 cm tall and lives in a kitchen sink; Mom turns on the tap
to rinse ONE spoon. Tests: real-scale macro set (bt_tiny tiny_sink), water rise + tap stream + splash, floating jar lid,
giant spoon, shallow macro focus, acting on the words."""
import json
J0 = (-10, -6)      # Jake, opening position
SP = dict(x=10, y=-12, rz=8)      # sponge
LID = dict(x=-13, y=-18, rz=20)   # jam jar lid (planted in the opener, used in shot 7)
JK = dict(id='jake', cast='jake')
def c(**k): d = dict(JK); d.update(k); return d
def T(**k):
    d = dict(sponge=SP, lid=LID); d.update(k); return d
MAC = 0.35   # macro f-stop: tiny world = shallow focus

S = [
 dict(line="Jake is three centimetres tall.", capY=1000, tiny=T(),
      overlays=[{"type": "title", "text": "3 CM|TALL.", "t": 0, "dur": 1.5, "y": 0.15}, {"type": "ring", "on": "jake", "t": 0.9, "dur": 1.0, "z": 2.6, "s": 0.6}],
      cam={"p0": [-26, -92, 120], "p1": [-20, -78, 104], "l0": [-6, 22, 18], "l1": [-7, 24, 17], "lens": 22, "dist": 1.0, "fstop": 2.0},
      chars=[c(x=J0[0], y=J0[1], face='happy', act=[[0, 'keep', 'happy', {'look': 'cam'}], ['w:three', 'wave', 'excited', {'look': 'cam'}], ['w:tall', 'proud', 'proud', {'look': 'cam'}]])]),
 dict(line="He lives in a kitchen sink.", tiny=T(),
      cam={"preset": "INTRO_PUSH", "at": "jake", "fstop": MAC},
      chars=[c(x=J0[0], y=J0[1], face='happy', tag={"name": "JAKE", "role": "3 cm tall", "lines": ["JAKE", "Lives in: the sink"]},
               act=[[0, 'keep', 'happy', {'look': 'cam'}], ['w:lives', 'present', 'proud', {'look': 'cam'}], ['w:sink', 'nod', 'smugcat', {'look': 'cam'}]])]),
 dict(line="His bed is a sponge.", tiny=T(),
      cam={"p0": [0.5, -28.4, 5.8], "p1": [1.5, -26.8, 5.2], "l0": [1.2, -14, 3.8], "l1": [1.6, -14, 3.6], "lens": 22, "dist": 1.0, "fstop": MAC*1.5},
      chars=[c(x=-0.5, y=-16, rz='cam', face='proud', act=[[0, 'keep', 'proud', {'look': 'cam'}], ['w:bed', 'present', 'love', {'look': 'cam'}], ['w:sponge', 'hips', 'smugcat', {'look': 'cam'}]])]),
 dict(line="Then, the tap handle moved.", insert=True, pad=0.35, tiny=T(lever=[[0, 0], [0.75, 0], [1.2, 40]], stream={"on": 1.45}),
      sfx=["faucet_squeak:0.8@0.8", "tap_water:0.7@1.45"],
      overlays=[{"type": "alert", "on": [20, 44, 60], "t": 0.85, "dur": 1.0, "s": 0.8}],
      cam={"p0": [46, -6, 72], "p1": [42, -2, 70], "l0": [6, 36, 58], "l1": [6, 36, 59], "lens": 26, "dist": 1.0, "fstop": 1.2, "hand": 0.05}, chars=[]),
 dict(line="A waterfall crashed down.", tiny=T(stream={"on": 0.1}, water=[[0, 0], [0.4, 0], [2.0, 0.35]]),
      sfx=["water_splash:0.9@0.38", "tap_water:0.8@0", "cartoon_thunk:0.5@0.4"],
      overlays=[{"type": "alert", "on": "jake", "t": 0.45, "dur": 1.0, "s": 0.8}],
      cam={"p0": [-30, -27, 3.4], "p1": [-29, -25.5, 4.4], "l0": [-6, 4, 14], "l1": [-6, 4, 17], "lens": 16, "dist": 1.0, "fstop": 1.4, "shake": [0.42]},
      chars=[c(x=-18, y=-2, face='curious', act=[[0, 'keep', 'curious', {'look': [0, 12, 40]}], [0.42, 'flinch', 'gasp', {'look': [-8, -14, 12]}], ['w:down', 'handshead', 'panic', {'look': 'cam'}]])]),
 dict(line="Forty times bigger than him!", tiny=T(stream={"on": -9}, water=[[0, 0.35], [2.0, 0.7]]),
      sfx=["tap_water:0.8@0"],
      cam={"p0": [-26.6, -8.8, 2.0], "p1": [-25.4, -7.8, 2.5], "l0": [-18, -2, 5.2], "l1": [-18, -2, 5.6], "lens": 24, "dist": 1.0, "fstop": MAC},
      chars=[c(x=-18, y=-2, face='panic', act=[[0, 'tremble', 'panic', {'look': 'cam'}], ['w:bigger', 'gasp', 'terrified', {'look': [0, 12, 40]}], ['w:him', 'handshead', 'panic', {'look': 'cam'}]])]),
 dict(line="The water rose. Fast.", tiny=T(stream={"on": -9}, water=[[0, 0.7], [1.8, 1.4]]),
      sfx=["tap_water:0.8@0", "water_splash:0.5@0.5", "water_splash:0.5@1.0"],
      cam={"p0": [-27, -12, 2.8], "p1": [-28.5, -17, 2.6], "l0": [-15, 1, 5.2], "l1": [-19, -7, 5.0], "lens": 22, "dist": 1.0, "fstop": MAC*1.4},
      chars=[c(x=-13, y=2, to=[-20, -8], toDur=1.5, toAt=0.1, face='panic', act=[[0, 'keep', 'panic', {'look': [-26, -14, 4]}], ['w:rose', 'keep', 'terrified', {'look': [-26, -14, 4]}], ['w:Fast', 'keep', 'panic', {'look': 'cam'}]])]),
 dict(line="He jumped into a jam jar lid.", pad=0.4, tiny=T(stream={"on": -9}, water=[[0, 1.4], [2.2, 1.8]]),
      sfx=["tap_water:0.7@0", "boing:0.5@0.15"],
      cam={"preset": "MEDIUM_PUSH", "at": [LID['x'], LID['y'], 1.3], "scale": 0.9, "fstop": MAC},
      chars=[c(x=LID['x'], y=LID['y'], float='lid', face='relieved', act=[[0, 'jump', 'relieved', {'look': 'cam'}], ['w:jam', 'cheer', 'joy', {'look': 'cam'}], ['w:lid', 'proud', 'proud', {'look': 'cam'}]])]),
 dict(line="All this, because Mom rinsed one spoon.", punch=True, tiny=T(stream={"on": -9}, water=[[0, 1.8], [2.4, 2.0]],
      spoon=[[0, [18, -2, 130], [25, 0, -60]], [0.7, [9, 8, 40], [15, 0, -68]], [1.2, [2, 11, 10], [8, 10, -72]], [1.6, [3, 12, 11], [8, -10, -70]], [2.0, [2, 11, 10], [8, 10, -72]], [2.5, [12, 6, 60], [20, 0, -62]]]),
      sfx=["tap_water:0.7@0", "water_splash:0.4@1.2", "slide_whistle:0.5@1.9"],
      overlays=[{"type": "ring", "on": [4, 11, 12], "t": 1.5, "dur": 1.0, "s": 1.2}],
      cam={"p0": [-25, -27.5, 5.2], "p1": [-24.8, -27.2, 5.3], "l0": [-4, 2, 13], "l1": [-4, 2, 13], "lens": 17, "dist": 1.0, "fstop": 1.4},
      chars=[c(x=LID['x'], y=LID['y'], float='lid', face='curious', act=[[0, 'keep', 'curious', {'look': [6, 10, 30]}], ['w:Mom', 'gasp', 'gasp', {'look': [4, 11, 12]}], ['w:spoon', 'keep', 'shocked', {'look': [4, 11, 12]}]])]),
 dict(line="Jake said nothing.", pad=1.1, capY=1800, tiny=T(stream={"on": -9, "off": 0.5}, water=[[0, 2.0], [2, 2.0]]),
      sfx=["faucet_squeak:0.6@0.4", "crickets:0.7@0.9"],
      cam={"p0": [-11.4, -26.4, 6.4], "p1": [-12.0, -25.0, 6.5], "l0": [-13, -18, 6.6], "l1": [-13, -18, 6.7], "lens": 28, "dist": 1.0, "fstop": MAC},
      chars=[c(x=LID['x'], y=LID['y'], float='lid', face='deadpan', act=[[0, 'keep', 'deadpan', {'look': 'cam'}], ['45%', 'keep', 'stare', {'look': 'cam'}], ['85%', 'sigh', 'bored', {'look': 'cam'}]])]),
]
for s in S: s['set'] = 'tiny_sink'; s['look'] = 'tiny_day'
J = dict(title="Tiny Blocks: The Sink", slug="tiny01", fps=24, size=[450, 800], samples=3, gpuSamples=32, look='tiny_day', set='tiny_sink',
         hdr='4k/hdri/kloppenheim_06_puresky.hdr', hdrStrength=0.8, hdrRot=0, rim=True, capStyle='ref', capY=1290, lufs=-14,
         tempo=1.02, pitch=4.5, pad=0.2, music='file:music/neon_heist_groove.mp3', musicVol=0.18,
         musicChanges=[{"shot": 4, "music": "file:music/cartoon_chase_trap.mp3"}],
         cast={"jake": {"avatar": "streetboy", "facekit": {"iris": "#5a3a1a", "brow": "#4a2a14", "eyeY": 0.49, "mouthY": 0.235}}},
         bounces={'max': 16, 'transmission': 14, 'glossy': 6, 'transparent_max': 16}, shots=S)
json.dump(J, open('tiny01.json', 'w'), indent=1)
json.dump({"slug": "tiny01", "story": "tiny01.json", "mode": "final", "size": "864x1536", "fps": 24,
           "extra": ["anims", "avatars", "rigs", "faces", "sets", "bk", "sfx", "music"]}, open('job.json', 'w'))
print(len(S), 'shots')
