# famreact01 'How my family reacts to my report card' - Leo & Friends POV meme Short (Dec 17 2026). Writes famreact01.json + durs.json.
# Format (YourNoobDude refs, 'How parent react when you bring friend at home'): hook (hero walks in with the thing) -> one 2-3 s gag
# per family member, each with a LEFT label ('Mom', 'Dad'...) and a whip between reactions -> wide of the chaos -> hero's deadpan close-up.
# Faces carry it: big expressions, ECUs. Song: song.mp3 'Cartoon Crush' (Flow), 120 bpm, beat k = 0.348 + 0.5 k, 15.98 s.
import json, os
B = lambda k: 0.395 + 0.5714*k   # Dec 17: the reference's own sound (song_ref.mp3, 105 bpm, 14.63 s); 2 beats per gag shot like the reference
D = os.path.dirname(os.path.abspath(__file__)); IMG = 'img'
CAST = {
    'leo': {'avatar': 'pov_kid', 'facekit': {'iris': '#3a7ad0', 'freckles': True}},
    'mom': {'avatar': 'pov_mom', 'facekit': {'iris': '#3a8a6a', 'lashes': True}},
    'dad': {'avatar': 'pov_dad', 'facekit': {'iris': '#5a3a20', 'brow': '#1a1410'}},
    'grandpa': {'avatar': 'pov_grandpa', 'facekit': {'iris': '#5a4a3a'}},
    'mia': {'avatar': 'pov_sister', 'facekit': {'iris': '#6a4a2a', 'lashes': True, 'freckles': True}},
}
CARD = IMG+'/report.png'
# the family waits in the living room (pov_home), Leo comes in from the dining side (+Y) toward the sofa (-Y)
LEO = (-2.6, 1.2); MOM = (-6.0, -1.2); DAD = (5.6, -1.0); GPA = (-1.0, -4.4); MIA = (9.6, -3.4)
def C(p0, p1, l0, l1=None, lens=24, size='med', **k):
    c = {'p0': list(p0), 'p1': list(p1), 'l0': list(l0), 'l1': list(l1 or l0), 'lens': lens, 'dist': 1.0, 'size': size, 'ease': 'inout'}; c.update(k); return c
def P(i, xy, face, act, **k):
    e = {'id': i, 'cast': i, 'x': xy[0], 'y': xy[1], 'face': face, 'act': act}; e.update(k); return e
def CH(xy, z=4.4): return [xy[0], xy[1]+6, z]   # cheat look: toward Leo/the lens side (+Y), never a raw partner position
def ecu(xy, z=4.5, d=5.4, side=0.0, h=0.2):   # face close-up from the Leo side, slight low angle, slow push
    return C((xy[0]+side, xy[1]+d, z+h), (xy[0]+side*0.8, xy[1]+d*0.82, z+h-0.05), (xy[0], xy[1], z), None, 26, 'close', noFix=True)
W_OUT = {'deg': 70, 'dur': 0.22, 'dir': 1}; W_IN = {'deg': 70, 'dur': 0.22, 'dir': 1}
leo_bg = lambda f='nervous': P('leo', LEO, f, [[0, 'keep', f]], prop='paper', paperImg=CARD, propShow='always', rz=[0, -6], bg=True)

shots = [
 dict(k=(0, 3), sfx=['footsteps_concrete:0.4@0', 'cartoon_gulp:0.4@1.4'],   # 1 walk-in: Leo comes toward the lens with the card, camera dollies back
      cam=C((0.0, -8.2, 8.0), (-1.0, -4.8, 5.0), (-9.0, 8.0, 2.8), (-3.4, 6.0, 3.9), 18, 'wide', ease='out'),
      chars=[P('leo', (-9.6, 9.0), 'nervous', [[0, 'keep', 'nervous', {'look': 'cam'}], [1.5, 'keep', 'worried', {'look': 'cam'}]], to=list(LEO), via=[[-8.0, 3.0]], toDur=1.5, pose='walk', poseEnd='idle',
               prop='paper', paperImg=CARD, propShow='always')], allowFloor=True),
 dict(k=(3, 5), insert=True, sfx=['record_scratch:0.4@0.05'],   # 2 the card: red D (push in)
      props=[{'type': 'picture', 'img': CARD, 'x': -1.0, 'y': -1.9, 'z': 3.6, 'w': 1.5, 'h': 2.0, 'rz': 180, 'tilt': 72}],
      cam=C((-1.0, 2.6, 5.9), (-1.0, 1.0, 5.0), (-1.0, -1.9, 3.6), (-1.0, -1.9, 3.5), 24, 'insert', noFix=True, whipOut=W_OUT), chars=[]),
 # ---- MOM ----
 dict(k=(5, 7), label='Mom', sfx=['pop:0.35@0.1', 'gasp:0.0@0'],   # 3 mom: big smile ... sees the D -> shock
      cam=dict(ecu(MOM), whipIn=W_IN), chars=[P('mom', MOM, 'joy', [[0, 'keep', 'joy', {'look': CH(MOM)}], [0.55, 'gasp', 'shocked', {'look': CH(MOM)}]], rz=[MOM[0], MOM[1]+6])]),
 dict(k=(7, 9), label='Mom', sfx=['body_fall:0.55@0.55', 'slide_whistle:0.35@0.1'],   # 4 mom faints flat (low angle)
      cam=C((MOM[0]-2.4, MOM[1]+8.0, 5.4), (MOM[0]-2.0, MOM[1]+7.0, 5.0), (MOM[0], MOM[1]-0.6, 2.4), None, 20, 'wide', whipOut=W_OUT),
      chars=[P('mom', MOM, 'shocked', [[0, 'handshead', 'shocked', {'look': CH(MOM)}], [0.5, 'fall', 'ko']], rz=[MOM[0], MOM[1]+6])]),
 # ---- DAD ----
 dict(k=(9, 11), label='Dad', sfx=['whoosh:0.3@0'],   # 5 dad holds the card right in front of his face, squints
      cam=dict(ecu(DAD, d=5.0), whipIn=W_IN), chars=[P('dad', DAD, 'thinking', [[0, 'read', 'stare', {'look': [DAD[0], DAD[1]+1.6, 4.0]}], [0.6, 'keep', 'thinking']], prop='paper', paperImg=CARD, propShow='always', rz=[DAD[0], DAD[1]+6])]),
 dict(k=(11, 13), label='Dad', sfx=['boing:0.4@0.6'],   # 6 dad turns it, shrugs (maybe upside down it's an A?) -> facepalm
      cam=C((DAD[0]-1.0, DAD[1]+6.4, 4.8), (DAD[0]-0.6, DAD[1]+5.6, 4.7), (DAD[0], DAD[1], 4.2), None, 22, 'med', whipOut=W_OUT),
      chars=[P('dad', DAD, 'confused', [[0, 'shrug', 'confused', {'look': 'cam'}], [0.8, 'facepalm', 'deadpan']], rz=[DAD[0], DAD[1]+6])]),
 # ---- GRANDPA ----
 dict(k=(13, 15), label='Grandpa',   # 7 grandpa on the sofa: slow sly grin -> wink
      cam=dict(ecu(GPA, z=3.6, d=6.2), whipIn=W_IN), chars=[P('grandpa', GPA, 'smug', [[0, 'keep', 'smug', {'look': 'cam'}], [0.5, 'keep', 'wink', {'look': 'cam'}]], sit=True, z=0.3, rz='cam')]),
 dict(k=(15, 17), label='Grandpa', sfx=['pop:0.35@0.7'],   # 8 grandpa: finger to his lips, slips him a candy
      cam=C((GPA[0]+4.6, GPA[1]+9.0, 5.0), (GPA[0]+3.8, GPA[1]+8.0, 4.8), (GPA[0]+0.4, GPA[1], 3.2), None, 20, 'wide', whipOut=W_OUT),
      chars=[P('grandpa', GPA, 'sneaky', [[0, 'hush', 'sneaky', {'look': 'cam'}], [0.7, 'present', 'smug', {'look': CH(GPA, 3.4)}]], sit=True, z=0.3, rz='cam')]),
 # ---- SISTER ----
 dict(k=(17, 19), label='Sister', sfx=['kid_laugh:0.5@0'],   # 9 Mia: cries laughing
      cam=dict(ecu(MIA), whipIn=W_IN), chars=[P('mia', MIA, 'laugh', [[0, 'laugh', 'laugh', {'look': 'cam'}]], rz=[MIA[0], MIA[1]+6])]),
 dict(k=(19, 21), label='Sister', sfx=['camera_shutter:0.55@0.8'],   # 10 Mia: selfie with the D, peace face
      cam=C((MIA[0]-1.2, MIA[1]+6.2, 4.8), (MIA[0]-0.8, MIA[1]+5.4, 4.7), (MIA[0], MIA[1], 4.3), None, 22, 'med'),
      chars=[P('mia', MIA, 'troll', [[0, 'selfie', 'troll', {'look': 'cam'}], [0.8, 'keep', 'smug', {'look': 'cam'}]], prop='phone', propShow='always', rz=[MIA[0], MIA[1]+6])]),
 # ---- the whole house ----
 dict(k=(21, 22), allowFloor=True, noFix=True, sfx=['crowd_cheer:0.0@0'],   # 11 WIDE: mom on the floor, dad facepalm, grandpa winks, Mia selfie, Leo in the middle
      cam=C((2.4, 14.5, 11.5), (2.0, 13.2, 10.8), (1.4, -1.8, 2.2), None, 16, 'wide'),
      chars=[P('leo', LEO, 'cringe', [[0, 'keep', 'cringe']], prop='paper', paperImg=CARD, propShow='always', rz='cam'),
             P('mom', MOM, 'ko', [[0, 'fall', 'ko']], poseEnd='fall'), P('dad', DAD, 'deadpan', [[0, 'facepalm', 'deadpan']], rz=[DAD[0], DAD[1]+6]),
             P('grandpa', GPA, 'wink', [[0, 'keep', 'wink']], sit=True, z=0.3, rz='cam'), P('mia', MIA, 'troll', [[0, 'selfie', 'troll']], prop='phone', propShow='always', rz=[MIA[0], MIA[1]+6])]),
 dict(k=(22, 24.9), sfx=['crickets:0.4@0.3'],   # 12 END: Leo's deadpan close-up, then a slow look at us (comment bait)
      cam=C((LEO[0]+0.6, LEO[1]-5.0, 4.7), (LEO[0]+0.5, LEO[1]-4.2, 4.6), (LEO[0], LEO[1], 4.5), None, 26, 'close', noFix=True),
      chars=[P('leo', LEO, 'deadpan', [[0, 'keep', 'deadpan', {'look': [-6, -1, 4.4]}], [0.9, 'keep', 'cringe', {'look': 'cam'}]], prop='paper', paperImg=CARD, propShow='always', rz='cam')]),
]
out, durs = [], []
for s in shots:
    k0, k1 = s.pop('k'); t0 = 0.0 if k0 == 0 else B(k0); d = round(B(k1)-t0, 3)
    s.setdefault('props', []); s['sfx'] = [x for x in s.get('sfx', []) if ':0.0@' not in x]
    s['dur'] = d; s['line'] = ''; s['caption'] = False; s.setdefault('look', 'pov_warm')
    out.append(s); durs.append(d)
durs[-1] = round(14.63-sum(durs[:-1]), 3); out[-1]['dur'] = durs[-1]   # end exactly with the sound
story = {'title': 'How my family reacts to my report card', 'slug': 'famreact01', 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 32,
         'set': 'pov_home', 'look': 'pov_warm', 'cast': CAST, 'shots': out, 'kind': 'pov',
         'musicFile': 'song_ref.mp3', 'musicStart': 0.0, 'musicVol': 0.8, 'sfxVol': 0.3, 'fadeOut': 0.3, 'lufs': -14, 'camPace': 1.0,
         'povText': {'lines': ['How my family reacts', 'to my report card'], 'hot': [], 'hotAt': 99, 'y': 300}}
json.dump(story, open(f'{D}/famreact01.json', 'w'), indent=1); json.dump(durs, open(f'{D}/durs.json', 'w'))
print(len(out), 'shots', round(sum(durs), 2), 's')
