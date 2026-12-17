# repcard01 'The Report Card' - In This Town POV (Dec 17 2026). Writes repcard01.json + durs.json.
# Story card: WANT = Leo wants to stop hiding the bad report card (D in Math) and still be loved.
#   cold half: rainy evening, Leo alone on the sofa with the card -> the red D -> mom walks by, he hides it under the cushion and fakes a smile
#   -> dinner: mom + dad laugh, Leo can't eat -> he decides (song dips to near silence 10-11 s) -> ON THE DROP he stands up and lays
#   the card on the table HIMSELF (the hero's action causes the flip). warm half: dad reads it, his frown turns into a smile, he circles the
#   A in Art ('proud of you!') -> mom hugs Leo -> dad pins the card on the fridge -> sun: the three study maths together, dad is the one who
#   struggles -> Leo laughs and looks at us.
# Song: song.mp3 'Heavier Than Stone' (Flow Music). 100 bpm, beat k = 0.232 + 0.6 k; drop k 20 = 12.23 s; 32.1 s long.
import json, os
B = lambda k: 0.232 + 0.6*k
D = os.path.dirname(os.path.abspath(__file__)); IMG = 'img'
CAST = {
    'leo': {'avatar': 'pov_kid', 'facekit': {'iris': '#3a7ad0', 'freckles': True}},
    'dad': {'avatar': 'pov_dad', 'facekit': {'iris': '#5a3a20', 'brow': '#1a1410'}},
    'mom': {'avatar': 'pov_mom', 'facekit': {'iris': '#3a8a6a', 'lashes': True}},
}
DAD = (-18.5, -3.6); MOM = (15.0, -5.4); SOFA = (-1.0, -4.4); TB = (0.0, 7.0); FRIDGE = (22.2, -2.5)
SEATS = {'mom': (0.0, 10.0, 180), 'leo': (-4.6, 7.0, -90), 'dad': (4.6, 7.0, 90)}
cold, warm = 'pov_cold', 'pov_warm'
CARD = IMG+'/report.png'; STAR = IMG+'/report_star.png'

def C(p0, p1, l0, l1=None, lens=24, size='med', **k):
    c = {'p0': list(p0), 'p1': list(p1), 'l0': list(l0), 'l1': list(l1 or l0), 'lens': lens, 'dist': 1.0, 'size': size, 'ease': 'inout'}; c.update(k); return c
def P(i, x, y, face, act, **k):
    e = {'id': i, 'cast': i, 'x': x, 'y': y, 'face': face, 'act': act}; e.update(k); return e
def seat(i, face, act, **k):
    x, y, f = SEATS[i]; tgt = {0: [x, y+6, 4.2], 180: [x, y-6, 4.2], -90: [x+6, y, 4.2], 90: [x-6, y, 4.2]}[f]
    return P(i, x, y, face, act, sit=True, z=0.3, look=k.pop('look', tgt), rz=k.pop('rz', [tgt[0], tgt[1]]), **k)
def lk(i): x, y, _ = SEATS[i]; return [x, y, 4.4]
def card_flat(img=CARD): return {'type': 'picture', 'img': img, 'x': -1.6, 'y': 6.2, 'z': 2.84, 'w': 1.5, 'h': 2.0, 'rz': 0, 'tilt': 0}
def sofa_leo(face, act, **k): return P('leo', SOFA[0], SOFA[1], face, act, sit=True, z=0.3, **k)
LEO_UP = (-7.4, 7.0)   # standing behind his chair

shots = [
 # =============== COLD: the card nobody has seen ===============
 dict(k=(0, 4), look=cold, allowFloor=True, noFix=True, sfx=['rain_window:0.6@0', 'thunder:0.4@0.4'],   # 1 WIDE: rainy evening, Leo alone on the sofa, mom far in the kitchen, dad at his desk
      cam=C((7.0, 11.0, 8.0), (5.0, 8.8, 7.0), (-1.2, -4.0, 3.4), (-1.0, -4.2, 3.6), 18, 'wide'),
      chars=[sofa_leo('sad', [[0, 'read', 'sad'], [1.6, 'keep', 'worried']], prop='paper', paperImg=CARD, propShow='always', look=[SOFA[0], SOFA[1]+1.4, 3.0]),
             P('mom', MOM[0], MOM[1], 'happy', [[0, 'pour', 'happy']], prop='jug', propShow='always', bg=True),
             P('dad', DAD[0], DAD[1], 'bored', [[0, 'type', 'bored']], sit=True, z=0.55, rz=[DAD[0], DAD[1]+6], bg=True)]),
 dict(k=(4, 6), look=cold, insert=True, props=[{'type': 'picture', 'img': CARD, 'x': -1.0, 'y': -1.9, 'z': 3.6, 'w': 1.5, 'h': 2.0, 'rz': 180, 'tilt': 72}],   # 2 the card: red D (push in)
      cam=C((-1.0, 2.6, 5.9), (-1.0, 1.2, 5.0), (-1.0, -1.9, 3.6), (-1.0, -1.9, 3.5), 24, 'insert', noFix=True), sfx=['heartbeat:0.45@0.1'], chars=[]),
 dict(k=(6, 8), look=cold, sfx=['sad_trombone:0.0@0'],   # 3 ECU Leo: teary, looks down at it
      cam=C((-0.4, 0.4, 4.9), (-0.5, -0.4, 4.85), (-0.9, -4.4, 4.6), None, 26, 'close', noFix=True),
      chars=[sofa_leo('teary', [[0, 'keep', 'worried', {'look': [SOFA[0], SOFA[1]+1.4, 2.6]}], [0.7, 'sigh', 'teary', {'look': [SOFA[0], SOFA[1]+1.4, 2.6]}]], prop='paper', paperImg=CARD, propShow='always', rz='cam')]),
 dict(k=(8, 10), look=cold, sfx=['footsteps_concrete:0.35@0'],   # 4 mom walks past behind him -> he stuffs the card under the cushion
      cam=C((7.5, -0.6, 5.8), (6.8, -1.0, 5.6), (1.6, -6.4, 3.8), None, 20, 'wide'),
      chars=[sofa_leo('shocked', [[0, 'keep', 'shocked', {'look': [6.0, -8.2, 4.6]}], [0.35, 'post', 'panic', {'look': [SOFA[0]+1.0, SOFA[1], 1.6]}], [0.9, 'keep', 'nervous', {'look': 'cam'}]], prop='paper', paperImg=CARD, propUntil=0.7),
             P('mom', 8.5, -8.4, 'happy', [[0, 'keep', 'happy']], to=[3.4, -8.4], toDur=1.2, pose='walk', poseEnd='idle', bg=True)]),
 dict(k=(10, 12), look=cold,   # 5 mom smiles at him ('hi sweetie'), Leo's fake smile
      cam=C((2.6, -2.6, 5.0), (2.9, -3.2, 4.95), (3.4, -8.4, 4.6), None, 26, 'med'),
      chars=[P('mom', 3.4, -8.4, 'happy', [[0, 'wave', 'happy', {'look': [SOFA[0], SOFA[1], 4.2]}], [0.8, 'keep', 'love', {'look': [SOFA[0], SOFA[1], 4.2]}]], rz=[2.0, -2.0]),
             sofa_leo('cringe', [[0.2, 'keep', 'cringe', {'look': [3.4, -8.4, 4.6]}]], bg=True)]),
 dict(k=(12, 16), look=cold, allowFloor=True, glasses=True, sfx=['spoon_bowl:0.35@0.3', 'kid_laugh:0.12@1.0'],   # 6 WIDE dinner: mom + dad laugh, Leo silent
      cam=C((7.0, 0.0, 8.8), (5.6, 0.6, 8.4), (-0.4, 7.4, 3.2), None, 18, 'wide'),
      chars=[seat('mom', 'laugh', [[0, 'laugh', 'laugh', {'look': lk('dad')}], [1.4, 'keep', 'happy', {'look': lk('dad')}]]),
             seat('dad', 'laugh', [[0.2, 'laugh', 'laugh', {'look': lk('mom')}], [1.6, 'keep', 'happy', {'look': lk('mom')}]]),
             seat('leo', 'sad', [[0, 'keep', 'sad', {'look': [-2.4, 7.0, 2.8]}], [1.5, 'slump', 'sad', {'look': [-2.4, 7.0, 2.8]}]])]),
 dict(k=(16, 18), look=cold, glasses=True,   # 7 Leo close at the table, can't eat
      cam=C((-0.6, 9.4, 4.7), (-1.1, 9.0, 4.6), (-4.6, 7.0, 4.4), None, 26, 'close', noFix=True),
      chars=[seat('leo', 'teary', [[0, 'keep', 'sad', {'look': [-2.4, 7.0, 2.8]}], [0.8, 'sigh', 'teary', {'look': [-2.4, 7.0, 2.8]}]])]),
 dict(k=(18, 20), look=cold, glasses=True, sfx=['heartbeat:0.55@0'],   # 8 the silence before the drop: his eyes go up, he decides
      cam=C((-1.4, 8.6, 4.6), (-2.0, 8.2, 4.6), (-4.6, 7.0, 4.75), None, 26, 'close', noFix=True),
      chars=[seat('leo', 'worried', [[0, 'keep', 'worried', {'look': [-2.4, 7.0, 2.8]}], [0.6, 'keep', 'determined', {'look': 'cam'}]])]),
 # =============== DROP 12.23: he puts it on the table himself ===============
 dict(k=(20, 22), look=cold, glasses=True, sfx=['cartoon_thunk:0.5@0.05', 'record_scratch:0.35@0.1'],   # 9 LOW hero angle: Leo stands and lays the card down
      cam=C((-3.6, 0.8, 2.6), (-4.2, 1.6, 2.9), (-7.8, 7.0, 4.3), None, 20, 'wide'),
      chars=[P('leo', LEO_UP[0], LEO_UP[1], 'determined', [[0, 'present', 'determined', {'look': 'cam'}], [0.7, 'keep', 'nervous', {'look': lk('dad')}]], rz=[0.0, 4.0], prop='paper', paperImg=CARD, propUntil=0.5),
             seat('mom', 'surprised', [[0.3, 'keep', 'surprised', {'look': [LEO_UP[0], LEO_UP[1], 4.6]}]], bg=True),
             seat('dad', 'surprised', [[0.3, 'keep', 'surprised', {'look': [LEO_UP[0], LEO_UP[1], 4.6]}]], bg=True)],
      props=[card_flat()]),
 dict(k=(22, 24), look=cold, insert=True, glasses=True, props=[card_flat()], sfx=['heartbeat:0.4@0'],   # 10 top-down: the card on the table, the D
      cam=C((-1.6, 6.0, 8.6), (-1.6, 6.1, 6.6), (-1.6, 6.2, 2.84), None, 30, 'insert', noFix=True, roll=[0, 8]), chars=[]),
 dict(k=(24, 26), look=cold, glasses=True,   # 11 dad reads it: frown ... then a slow smile
      cam=C((0.8, 9.6, 4.8), (1.3, 9.2, 4.7), (4.6, 7.0, 4.5), None, 26, 'close', noFix=True),
      chars=[seat('dad', 'thinking', [[0, 'read', 'grumpy', {'look': [4.6, 5.6, 3.2]}], [0.75, 'keep', 'surprised', {'look': [4.6, 5.6, 3.2]}], [1.0, 'keep', 'happy', {'look': lk('leo')}]], prop='paper', paperImg=CARD, propShow='always')]),
 # =============== WARM: 'proud of you' ===============
 dict(k=(26, 28), look=warm, insert=True, props=[{'type': 'picture', 'img': STAR, 'x': -1.0, 'y': -1.9, 'z': 3.6, 'w': 1.5, 'h': 2.0, 'rz': 180, 'tilt': 72}],   # 12 the red circle around the A: 'proud of you!'
      cam=C((-1.0, 2.2, 5.6), (-1.0, 1.0, 4.9), (-1.0, -1.9, 3.5), None, 24, 'insert', noFix=True), sfx=['pop:0.45@0.15', 'fanfare:0.2@0.3'], chars=[]),
 dict(k=(28, 30), look=warm, glasses=True, sfx=['kid_laugh:0.15@0.6'],   # 13 mom gets up and hugs him
      cam=C((-8.8, -0.6, 5.4), (-8.8, 0.6, 5.2), (-8.8, 7.3, 4.2), None, 20, 'wide'),
      chars=[P('leo', LEO_UP[0], LEO_UP[1], 'teary', [[0, 'keep', 'teary', {'look': [-10.3, 8.4, 5.0]}], [0.6, 'hug', 'love', {'look': 'cam'}]], rz='3q:mom'),
             P('mom', -11.2, 10.4, 'love', [[0, 'keep', 'love', {'look': [LEO_UP[0], LEO_UP[1], 4.6]}], [0.6, 'hug', 'love', {'look': [LEO_UP[0], LEO_UP[1], 4.4]}]], to=[-10.3, 8.4], toDur=0.6, pose='walk', poseEnd='idle', rz='3q:leo')]),
 dict(k=(30, 32), look=warm,   # 14 ECU Leo: tears -> the first smile
      cam=C((-4.6, 3.4, 4.8), (-5.0, 3.9, 4.75), (-7.4, 7.0, 4.6), None, 28, 'close', noFix=True),
      chars=[P('leo', LEO_UP[0], LEO_UP[1], 'teary', [[0, 'keep', 'teary', {'look': 'cam'}], [0.7, 'keep', 'joy', {'look': 'cam'}]], rz='cam')]),
 dict(k=(32, 36), look=warm, drawingOnFridge=True, drawingImg=STAR, allowFloor=True, sfx=['pop:0.35@1.2'],   # 15 dad pins the card on the fridge, proud
      cam=C((14.6, 5.6, 6.0), (15.2, 4.8, 5.8), (19.2, -1.6, 4.9), None, 20, 'med'),
      chars=[P('dad', 18.2, -4.6, 'proud', [[0, 'post', 'proud', {'look': [19.9, -2.6, 6.4]}], [1.3, 'proud', 'proud', {'look': 'cam'}]], rz=[19.9, -2.0]),
             P('leo', 13.6, 0.6, 'joy', [[0.4, 'clap', 'joy', {'look': [19.9, -2.5, 6.4]}]], rz=[19.9, -2.5], bg=True)]),
 dict(k=(36, 38), look=warm, insert=True, drawingOnFridge=True, drawingImg=STAR,   # 16 the card on the fridge in the sun
      cam=C((15.0, 2.4, 7.4), (15.6, 1.6, 7.1), (19.9, -2.5, 6.4), None, 30, 'insert', noFix=True), chars=[]),
 dict(k=(38, 44), look=warm, glasses=True, sfx=['kid_laugh:0.3@1.4'],   # 17 WIDE orbit: the three do maths together at one table
      cam=C((9.0, -0.6, 9.4), (5.0, -1.4, 9.4), (0.0, 7.4, 3.2), None, 18, 'wide'),
      chars=[seat('leo', 'happy', [[0, 'read', 'happy'], [1.6, 'laugh', 'laugh', {'look': lk('dad')}]]),
             seat('dad', 'confused', [[0, 'scratch', 'confused'], [1.8, 'shrug', 'confused', {'look': lk('leo')}]]),
             seat('mom', 'laugh', [[0.4, 'laugh', 'laugh', {'look': lk('dad')}]], back=True)]),
 dict(k=(44, 47), look=warm, punch=True, sfx=['whistle_fall:0.45@0.2', 'boing:0.35@1.0'],   # 18 dad can't do the maths either: head in hands
      cam=C((0.8, 9.6, 4.8), (1.3, 9.2, 4.7), (4.6, 7.0, 4.5), None, 26, 'close', noFix=True),
      chars=[seat('dad', 'confused', [[0, 'scratch', 'confused', {'look': [3.2, 7.0, 2.8]}], [0.9, 'handshead', 'panic', {'look': 'cam'}]])]),
 dict(k=(47, 49), look=warm, sfx=['kid_laugh:0.45@0.1'],   # 19 reverse: Leo + mom crack up
      cam=C((2.6, 1.0, 6.0), (2.0, 1.6, 5.8), (-2.3, 8.5, 4.2), None, 20, 'med'),
      chars=[seat('leo', 'laugh', [[0, 'laugh', 'laugh', {'look': lk('dad')}]]), seat('mom', 'laugh', [[0.2, 'laugh', 'laugh', {'look': lk('dad')}]])]),
 dict(k=(49, 53), look=warm, sfx=['crowd_cheer:0.08@0.4'],   # 20 END: Leo looks at us, proud grin (comment bait)
      cam=C((-0.4, 9.6, 4.7), (-1.2, 8.9, 4.6), (-4.6, 7.0, 4.5), None, 28, 'close', noFix=True),
      chars=[seat('leo', 'joy', [[0, 'keep', 'joy', {'look': 'cam'}], [1.3, 'keep', 'wink', {'look': 'cam'}]])]),
]
out, durs = [], []
for s in shots:
    k0, k1 = s.pop('k'); t0 = 0.0 if k0 == 0 else B(k0); d = round(B(k1)-t0, 3)
    s.setdefault('props', []); s.setdefault('sfx', []); s['dur'] = d; s['line'] = ''; s['caption'] = False
    s['sfx'] = [x for x in s['sfx'] if ':0.0@' not in x]
    if s['look'] == cold and 'rain_window' not in str(s['sfx']): s['sfx'].append('rain_window:0.3@0')
    out.append(s); durs.append(d)
durs[-1] = round(durs[-1]+1.3, 3); out[-1]['dur'] = durs[-1]
story = {'title': 'The Report Card', 'slug': 'repcard01', 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 32,
         'set': 'pov_home', 'look': 'pov_cold', 'cast': CAST, 'shots': out, 'kind': 'pov',
         'musicFile': 'song.mp3', 'musicStart': 0.0, 'musicVol': 0.8, 'sfxVol': 0.24, 'fadeOut': 1.4, 'lufs': -14, 'camPace': 1.0,
         'povText': {'lines': ['POV: you finally show your parents', 'the report card you hid all week'], 'hot': ['report', 'card'], 'hotAt': B(20), 'y': 330}}
json.dump(story, open(f'{D}/repcard01.json', 'w'), indent=1); json.dump(durs, open(f'{D}/durs.json', 'w'))
print(len(out), 'shots', round(sum(durs), 2), 's')
