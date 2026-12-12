# wifi02 'No Signal Today' v2 - In This Town POV #1 remake (Dec 12 2026). Writes wifi02.json + durs.json.
# Director's logic (user: 'direction weak, logically weak'): LEO is the hero with a WANT (cards night with his family).
#   cold half: he shows his drawing 'MY FAMILY' to each of them -> each ignores him for a screen -> alone at the rainy window,
#   'can we play cards tonight?' Seen by 3 -> his eyes find the router -> sneaky smile -> he sneaks behind the sofa and pulls the plug ON THE DROP.
#   warm half: comic panic (dad shakes his phone, Mia hunts signal on the sofa, mom 'hello?') -> all turn to Leo, who sets a deck of cards on the
#   table -> 'Dad found the cards' / 'Mom filled the cups' (cut on the lyric nouns) -> rain stops, sun -> laughing around ONE table
#   (staging: scattered corners -> one table) -> drawing now on the fridge -> mom finds the pulled plug, looks at Leo, kicks it under the sofa, winks.
# Song: no_signal_today.mp3 (Flow Music). 103.4 bpm, beat k = 0.215 + 0.5803 k; drop k 24 = 14.14 s; lyric lines every 8 beats after the drop.
import json, os
B = lambda k: 0.215 + 0.5803*k
D = os.path.dirname(os.path.abspath(__file__)); IMG = 'img'   # relative to the job folder (bt_home.rel)
CAST = {
    'leo': {'avatar': 'pov_kid', 'facekit': {'iris': '#3a7ad0', 'freckles': True}},
    'dad': {'avatar': 'pov_dad', 'facekit': {'iris': '#5a3a20', 'brow': '#1a1410'}},
    'mom': {'avatar': 'pov_mom', 'facekit': {'iris': '#3a8a6a', 'lashes': True}},
    'mia': {'avatar': 'pov_sister', 'facekit': {'iris': '#6a4a2a', 'lashes': True, 'freckles': True}},
}
# places (bt_home.HOME)
DAD = (-18.5, -3.6); MOM = (15.0, -5.4); SOFA = (-1.0, -4.4); WIN = (6.4, -8.4); TB = (0.0, 7.0)
SEATS = {'dad': (0.0, 4.0, 0), 'mom': (0.0, 10.0, 180), 'leo': (-4.6, 7.0, -90), 'mia': (4.6, 7.0, 90)}   # x, y, sitter facing (0 = +Y)
cold, warm = 'pov_cold', 'pov_warm'

def C(p0, p1, l0, l1=None, lens=24, size='med', **k):
    c = {'p0': list(p0), 'p1': list(p1), 'l0': list(l0), 'l1': list(l1 or l0), 'lens': lens, 'dist': 1.0, 'size': size, 'ease': 'inout'}; c.update(k); return c
def P(i, x, y, face, act, **k):
    e = {'id': i, 'cast': i, 'x': x, 'y': y, 'face': face, 'act': act}; e.update(k); return e
def seat(i, face, act, **k):   # at the dining table
    x, y, f = SEATS[i]; tgt = {0: [x, y+6, 4.2], 180: [x, y-6, 4.2], -90: [x+6, y, 4.2], 90: [x-6, y, 4.2]}[f]
    return P(i, x, y, face, act, sit=True, z=0.3, look=k.pop('look', tgt), rz=k.pop('rz', [tgt[0], tgt[1]]), **k)
def lk(i):   # look toward someone at the table, kept 3/4 (never profile/back to the lens)
    x, y, _ = SEATS[i]; return [x, y, 4.4]
def dad_desk(face, act, **k):
    return P('dad', DAD[0], DAD[1], face, act, sit=True, z=0.55, rz=[DAD[0], DAD[1]+6], **k)

shots = [
 # =============== COLD: Leo wants his family, everyone wants a screen ===============
 dict(k=(0, 4), look=cold, allowFloor=True, noFix=True, sfx=['rain_window:0.6@0', 'thunder:0.45@0.3', 'footsteps_gravel:0.15@0.6'],   # 1 WIDE geography: dad desk / Mia sofa / mom kitchen / rain
      cam=C((10.5, 20.5, 10.0), (9.0, 19.0, 9.6), (-7.0, -1.0, 3.4), (-7.5, -1.0, 3.4), 18, 'wide'),
      chars=[dad_desk('bored', [[0, 'type', 'bored'], [1.4, 'keep', 'sleepy']], look=[DAD[0], DAD[1]+2.4, 3.0]),
             P('mia', SOFA[0], SOFA[1], 'smug', [[0, 'selfie', 'smug'], [1.2, 'keep', 'giggle']], sit=True, z=0.3, prop='phone', propShow='always'),
             P('mom', MOM[0], MOM[1], 'happy', [[0, 'call', 'happy'], [1.3, 'keep', 'laugh']], prop='phone', propShow='always', look=[MOM[0]-3, MOM[1]+3, 4.4], bg=True),
             P('leo', -7.0, 8.5, 'excited', [[0, 'present', 'excited'], [1.6, 'keep', 'happy']], to=[-12.5, 4.5], toDur=2.4, toAt=0.0, prop='letter', propShow='always')]),
 dict(k=(4, 6), look=cold, props=[{'type': 'picture', 'img': IMG+'/drawing.png', 'x': -17.6, 'y': 1.9, 'z': 4.1, 'w': 2.2, 'h': 1.65, 'rz': 0}],   # 2 dad's POV: drawing + Leo's hopeful face
      cam=C((-19.0, -5.4, 6.5), (-18.8, -4.8, 6.3), (-17.7, 2.6, 4.5), None, 30, 'close'),
      chars=[P('leo', -17.6, 3.1, 'excited', [[0, 'present', 'excited'], [0.7, 'keep', 'love', {'look': [DAD[0], DAD[1], 4.2]}]], look=[DAD[0], DAD[1], 4.2])]),
 dict(k=(6, 8), look=cold, sfx=['keyboard_typing:0.3@0'],   # 3 OTS behind Leo (kid height): dad raises 'later' hand without looking
      cam=C((-11.0, 9.0, 5.0), (-11.4, 8.0, 4.9), (-18.3, -3.6, 4.2), None, 26, 'med', back=True),
      chars=[P('leo', -17.6, 3.1, 'happy', [[0, 'present', 'happy'], [0.9, 'keep', 'sad']], look=[DAD[0], DAD[1], 4.2], back=True, bg=True),
             dad_desk('bored', [[0.0, 'type', 'bored'], [0.45, 'later', 'bored'], [0.95, 'keep', 'grumpy']], look=[DAD[0], DAD[1]+2.4, 3.0])]),
 dict(k=(8, 10), look=cold,   # 4 OTS behind Leo: mom on the phone shushes him
      cam=C((14.0, 4.6, 4.7), (14.2, 3.8, 4.6), (14.8, -5.4, 4.4), None, 26, 'med', back=True),
      chars=[P('leo', 10.8, 0.6, 'happy', [[0, 'present', 'happy'], [0.8, 'keep', 'sad']], look=[MOM[0], MOM[1], 4.4], back=True, bg=True),
             P('mom', MOM[0], MOM[1], 'laugh', [[0, 'call', 'laugh'], [0.4, 'hush', 'grumpy', {'look': [11.5, 1.0, 3.6]}], [1.0, 'call', 'happy']], prop='phone', propShow='always', look=[MOM[0]-2, MOM[1]+4, 4.4])]),
 dict(k=(10, 12), look=cold, sfx=['camera_shutter:0.5@0.3'],   # 5 from Mia's selfie camera: Leo pops in behind her, she shoves him out
      cam=C((-0.3, -0.2, 4.9), (-0.4, -0.8, 4.85), (-0.4, -5.6, 4.6), None, 24, 'med', noFix=True),
      chars=[P('mia', SOFA[0], SOFA[1], 'smug', [[0, 'selfie', 'excited'], [0.55, 'shove', 'angry'], [1.0, 'selfie', 'excited']], sit=True, z=0.3, prop='phone', propShow='always', look='cam'),
             P('leo', 1.0, -8.7, 'excited', [[0, 'keep', 'excited', {'look': 'cam'}], [0.6, 'flinch', 'shocked'], [1.0, 'keep', 'sad', {'look': [SOFA[0], SOFA[1], 4.4]}]], rz='cam')]),
 dict(k=(12, 15), look=cold, noGlass=True, sfx=['thunder:0.35@0.5'],   # 6 WIDE from OUTSIDE the window through the rain: Leo alone, the family far behind him
      cam=C((4.8, -14.2, 4.6), (5.1, -13.2, 4.5), (5.6, -8.4, 4.6), (5.7, -8.4, 4.6), 18, 'wide'),
      chars=[P('leo', WIN[0], WIN[1], 'sad', [[0, 'keep', 'sad', {'look': 'cam'}], [1.3, 'keep', 'teary', {'look': 'cam'}]], rz='cam', look='cam', prop='letter', propShow='always'),
             P('mia', SOFA[0], SOFA[1], 'smug', [[0, 'selfie', 'smug'], [1.2, 'keep', 'giggle']], sit=True, z=0.3, prop='phone', propShow='always', back=True),
             P('mom', MOM[0], MOM[1], 'happy', [[0, 'call', 'happy'], [1.0, 'keep', 'laugh']], prop='phone', propShow='always', back=True)]),
 dict(k=(15, 17), look=cold, insert=True, sfx=['pop:0.3@0.6'],   # 7 his phone: 'can we play cards tonight?' - Seen by 3
      props=[{'type': 'phone', 'img': IMG+'/chat.png', 'x': 6.3, 'y': -7.3, 'z': 3.9, 'tilt': 55, 'rz': 180}],
      cam=C((7.9, -5.6, 5.7), (7.7, -5.9, 5.4), (6.3, -7.3, 3.95), None, 34, 'insert', noFix=True),
      chars=[]),
 dict(k=(17, 19), look=cold, sfx=['rain_window:0.3@0'],   # 8 ECU: tear -> eyes find the router -> sneaky smile
      cam=C((4.7, -1.8, 4.7), (5.0, -2.6, 4.65), (6.4, -8.4, 4.5), None, 28, 'close', noFix=True),
      chars=[P('leo', WIN[0], WIN[1], 'teary', [[0, 'keep', 'teary', {'look': 'cam'}], [0.6, 'keep', 'curious', {'look': [-9.6, -7.0, 2.7]}], [1.15, 'keep', 'sneaky', {'look': [-9.6, -7.0, 2.7]}]],
                rz='cam', look='cam')]),
 dict(k=(19, 22), look=cold, allowFloor=True, noFix=True, sfx=['steps:0.25@0.1'],   # 9 WIDE: Leo sneaks behind the sofa, Mia (selfies) never notices
      cam=C((-2.0, 11.5, 11.5), (-3.0, 10.5, 11.0), (-2.5, -7.6, 2.6), None, 18, 'wide'),
      chars=[P('leo', 3.4, -8.9, 'sneaky', [[0, 'sneak', 'sneaky'], [0.9, 'keep', 'smug', {'look': 'cam'}]], to=[-6.8, -8.9], toDur=1.7, toAt=0.0, glide=False, look='cam'),
             P('mia', SOFA[0], SOFA[1], 'smug', [[0, 'selfie', 'smug'], [0.8, 'keep', 'giggle']], sit=True, z=0.3, prop='phone', propShow='always'),
             dad_desk('bored', [[0, 'type', 'bored'], [1.0, 'keep', 'sleepy']], look=[DAD[0], DAD[1]+2.4, 3.0], bg=True)]),
 dict(k=(22, 24), look=cold, routerOff=1.0, sfx=['phonedie@1.05', 'whoosh:0.4@0.9'],   # 10 Leo's sneaky face + the router; he yanks ON the drop, LEDs die
      cam=C((-4.2, -2.0, 4.2), (-4.8, -2.9, 4.1), (-8.7, -7.9, 3.3), None, 22, 'close', noFix=True),
      chars=[P('leo', -8.0, -8.6, 'sneaky', [[0, 'keep', 'sneaky', {'look': 'cam'}], [0.3, 'reach', 'smug', {'look': 'cam'}], [0.7, 'pull', 'evil', {'look': 'cam'}]], rz='cam')]),
 # =============== DROP 14.14: comic panic ===============
 dict(k=(24, 26), look=cold, routerOff=-1, sfx=['record_scratch:0.5@0', 'boing:0.3@0.6'],   # 11 dad shakes his phone ('No Internet')
      cam=C((-17.0, 5.0, 6.0), (-17.5, 3.6, 5.8), (-18.5, -3.6, 4.7), None, 26, 'med'),
      chars=[dad_desk('panic', [[0, 'shakeit', 'panic'], [0.9, 'keep', 'furious']], prop='phone', propShow='always', screen=IMG+'/nointernet.png', look=[DAD[0], DAD[1]+2, 4.6])]),
 dict(k=(26, 28), look=cold, routerOff=-1, sfx=['slide_whistle:0.35@0.2'],   # 12 Mia stands ON the sofa, phone to the ceiling
      cam=C((0.6, 3.2, 5.8), (0.2, 2.4, 5.9), (-1.0, -4.4, 6.5), None, 22, 'med'),
      chars=[P('mia', SOFA[0], SOFA[1], 'panic', [[0, 'phoneup', 'panic'], [0.9, 'keep', 'cringe']], z=1.9, prop='phone', propShow='always', screen=IMG+'/nointernet.png', look=[SOFA[0], SOFA[1], 12])]),
 dict(k=(28, 30), look=cold, routerOff=-1,   # 13 mom: 'hello? hello?'
      cam=C((13.6, 1.6, 4.6), (14.0, 0.6, 4.5), (15.0, -5.4, 4.4), None, 26, 'med'),
      chars=[P('mom', MOM[0], MOM[1], 'confused', [[0, 'call', 'confused'], [0.6, 'read', 'shocked', {'look': [MOM[0], MOM[1]+1.2, 3.0]}], [1.0, 'keep', 'gasp', {'look': 'cam'}]], prop='phone', propShow='always', screen=IMG+'/nointernet.png')]),
 dict(k=(30, 32), look=cold, allowFloor=True, noFix=True, routerOff=-1, deck=True, sfx=['crickets:0.4@0.2'],   # 14 WIDE: the house is silent... they all turn to Leo, who sets a deck on the table
      cam=C((3.0, 22.0, 10.5), (2.0, 20.5, 10.0), (-1.0, 1.0, 3.6), None, 18, 'wide'),
      chars=[P('leo', TB[0]-1.6, TB[1]-3.6, 'shy', [[0, 'present', 'shy', {'look': 'cam'}], [1.0, 'keep', 'happy', {'look': 'cam'}]], rz='cam'),
             dad_desk('confused', [[0.2, 'keep', 'confused', {'look': [TB[0]-1.6, TB[1]-3.6, 4.4]}], [0.9, 'keep', 'curious', {'look': [TB[0]-1.6, TB[1]-3.6, 4.4]}]], prop='phone', bg=True),
             P('mia', SOFA[0], SOFA[1], 'confused', [[0.3, 'keep', 'confused', {'look': [TB[0]-1.6, TB[1]-3.6, 4.4]}], [1.0, 'keep', 'curious', {'look': [TB[0]-1.6, TB[1]-3.6, 4.4]}]], sit=True, z=0.3, prop='phone', bg=True),
             P('mom', MOM[0], MOM[1], 'confused', [[0.4, 'keep', 'confused', {'look': [TB[0]-1.6, TB[1]-3.6, 4.4]}], [1.1, 'keep', 'curious', {'look': [TB[0]-1.6, TB[1]-3.6, 4.4]}]], prop='phone', bg=True)]),
 # =============== 'Dad found the cards' / 'Mom filled the cups' ===============
 dict(k=(32, 34), look=cold, routerOff=-1, sfx=['card_shuffle:0.5@0.4'],   # 15 dad picks up the cards, a slow grin
      cam=C((1.6, 12.6, 5.0), (1.2, 11.4, 4.8), (0.0, 4.0, 4.0), None, 28, 'med'),
      chars=[seat('dad', 'curious', [[0, 'hold', 'curious'], [0.7, 'keep', 'smug', {'look': 'cam'}], [1.2, 'deal', 'happy']], prop='cards', propShow='always'),
             seat('leo', 'excited', [[0.4, 'keep', 'excited', {'look': lk('dad')}], [1.0, 'clap', 'joy', {'look': lk('dad')}]], bg=True)]),
 dict(k=(34, 36), look=cold, routerOff=-1, glasses=True, sfx=['pour:0.5@0.3'],   # 16 mom fills the cups
      cam=C((1.4, 1.8, 5.6), (1.2, 2.6, 5.3), (0.0, 9.8, 3.6), None, 26, 'med'),
      chars=[P('mom', 0.0, 10.6, 'happy', [[0, 'pour', 'happy'], [1.0, 'keep', 'love', {'look': 'cam'}]], rz='cam', prop='jug', propShow='always'),
             seat('mia', 'happy', [[0.3, 'keep', 'happy', {'look': [0, 10.6, 4.6]}], [1.0, 'keep', 'giggle']], bg=True)]),
 # =============== WARM: the rain stops, one table ===============
 dict(k=(36, 40), look=warm, routerOff=-1, dealt=True, glasses=True, sfx=['crowd_cheer:0.12@0.5'],   # 17 WIDE orbit: the sun comes out, all four around one table
      cam=C((-9.0, 21.0, 9.4), (7.0, 21.0, 9.4), (0.0, 5.0, 3.2), (0.0, 5.0, 3.2), 18, 'wide'),
      chars=[seat('dad', 'happy', [[0, 'deal', 'happy'], [1.4, 'keep', 'smug']], prop='cards', propShow='always'),
             seat('mom', 'happy', [[0.4, 'keep', 'laugh'], [1.5, 'clap', 'happy']], back=True),
             seat('leo', 'joy', [[0.2, 'hold', 'joy'], [1.2, 'keep', 'laugh', {'look': lk('dad')}]], prop='cards', propShow='always'),
             seat('mia', 'happy', [[0.3, 'hold', 'giggle'], [1.6, 'laugh', 'laugh']], prop='cards', propShow='always')]),
 dict(k=(40, 42), look=warm, routerOff=-1, dealt=True, glasses=True, sfx=['kid_laugh:0.45@0.1'],   # 18 ECU Leo laughing ('we laughed so loud')
      cam=C((-0.6, 9.2, 4.6), (-1.2, 8.8, 4.55), (-4.6, 7.0, 4.5), None, 26, 'close', noFix=True),
      chars=[seat('leo', 'laugh', [[0, 'laugh', 'laugh'], [0.9, 'keep', 'joy', {'look': 'cam'}]], prop='cards', propShow='always')]),
 dict(k=(42, 44), look=warm, routerOff=-1, dealt=True, glasses=True, punch=True, sfx=['whistle_fall:0.55@0.15', 'rimshot:0.45@0.95'],   # 19 dad loses: drama
      cam=C((3.6, 13.6, 5.2), (3.2, 12.6, 5.1), (0.0, 4.0, 4.3), None, 28, 'med'),
      chars=[seat('dad', 'shocked', [[0, 'handshead', 'panic'], [0.8, 'keep', 'cry', {'look': 'cam'}]]),
             seat('leo', 'excited', [[0.3, 'cheer', 'joy']], bg=True)]),
 dict(k=(44, 47), look=warm, routerOff=-1, dealt=True, glasses=True, sfx=['kid_laugh:0.3@0.2'],   # 20 reverse: mom + Mia crack up
      cam=C((4.0, 0.6, 5.2), (3.7, 1.3, 5.1), (2.0, 8.6, 4.2), None, 22, 'med'),
      chars=[seat('mom', 'laugh', [[0, 'laugh', 'laugh'], [1.0, 'keep', 'love', {'look': lk('dad')}]]),
             seat('mia', 'laugh', [[0.2, 'facepalm', 'laugh'], [1.0, 'keep', 'giggle', {'look': lk('dad')}]])]),
 dict(k=(47, 49), look=warm, routerOff=-1, insert=True, drawingOnFridge=True, drawingImg=IMG+'/drawing.png',   # 21 his drawing, now on the fridge in the sun
      cam=C((15.0, 2.4, 7.4), (15.6, 1.6, 7.1), (19.9, -2.5, 6.4), None, 30, 'insert', noFix=True), chars=[]),
 dict(k=(49, 52), look=warm, allowFloor=True, noFix=True, routerOff=-1, cablePulled=True, dealt=True, glasses=True,   # 22 WIDE: mom (getting snacks) finds the pulled plug by the sofa... looks at Leo
      cam=C((-13.6, 10.0, 7.2), (-13.0, 9.2, 7.0), (-6.4, -1.6, 3.2), None, 18, 'wide'),
      chars=[P('mom', -8.0, -2.4, 'curious', [[0, 'reach', 'curious', {'look': [-8.0, -3.9, 0.2]}], [0.9, 'hold', 'thinking', {'look': [-8.0, -3.9, 2.5]}], [1.4, 'keep', 'smug', {'look': [-4.6, 7.0, 4.4]}]], prop='plug', propAt=0.8, rz=[-4.6, 7.0]),
             seat('leo', 'happy', [[0, 'hold', 'happy'], [1.3, 'keep', 'nervous', {'look': [-8.0, -2.4, 4.6]}]], prop='cards', propShow='always', bg=True),
             seat('dad', 'happy', [[0.2, 'deal', 'happy'], [1.2, 'keep', 'smug']], prop='cards', propShow='always', bg=True),
             seat('mia', 'happy', [[0.4, 'hold', 'giggle']], prop='cards', propShow='always', bg=True)]),
 dict(k=(52, 54), look=warm, routerOff=-1, dealt=True, glasses=True, sfx=['cartoon_gulp:0.5@0.4'],   # 23 Leo freezes: busted grin
      cam=C((-8.4, 2.0, 4.8), (-8.1, 2.6, 4.75), (-4.6, 7.0, 4.5), None, 28, 'close', noFix=True),
      chars=[seat('leo', 'nervous', [[0, 'keep', 'cringe', {'look': [-8.0, -2.4, 4.6]}], [0.8, 'scratch', 'embarrassed', {'look': [-8.0, -2.4, 4.6]}]], prop='cards', propShow='always', rz=[-8.0, -2.4])]),
 dict(k=(54, 56), look=warm, routerOff=-1, cablePulled=True, cableHeld=True, sfx=['pop:0.4@0.85', 'crowd_cheer:0.1@1.6'],   # 24 mom: drops it, kicks it under the sofa, WINKS at us
      cam=C((-6.6, 3.6, 4.9), (-7.0, 2.6, 4.8), (-8.0, -2.4, 4.7), None, 28, 'close', noFix=True),
      chars=[P('mom', -8.0, -2.4, 'smug', [[0, 'hold', 'smug', {'look': 'cam'}], [0.7, 'kick', 'smug', {'look': [-8.0, -5.0, 0.3]}], [1.35, 'hush', 'wink', {'look': 'cam'}]], prop='plug', propUntil=0.75, rz='cam')]),
]
out, durs = [], []
for s in shots:
    k0, k1 = s.pop('k'); t0 = 0.0 if k0 == 0 else B(k0); d = round(B(k1)-t0, 3)
    s.setdefault('props', []); s.setdefault('sfx', []); s['dur'] = d; s['line'] = ''; s['caption'] = False
    if s['look'] == cold and 'rain_window' not in str(s['sfx']): s['sfx'].append('rain_window:0.3@0')
    for c in s['chars']:
        if c.get('bg') or c.get('back'): continue
    out.append(s); durs.append(d)
durs[-1] = round(durs[-1]+1.3, 3); out[-1]['dur'] = durs[-1]
story = {'title': 'No Signal Today', 'slug': 'wifi02', 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 32,
         'set': 'pov_home', 'look': 'pov_cold', 'cast': CAST, 'shots': out, 'kind': 'pov',
         'musicFile': 'song.mp3', 'musicStart': 0.0, 'musicVol': 0.8, 'sfxVol': 0.24, 'fadeOut': 1.4, 'lufs': -14, 'camPace': 1.0,
         'povText': {'lines': ['POV: the WiFi died and we', 'finally became a family'], 'hot': ['finally', 'family'], 'hotAt': B(24), 'y': 330}}
json.dump(story, open(f'{D}/wifi02.json', 'w'), indent=1); json.dump(durs, open(f'{D}/durs.json', 'w'))
print(len(out), 'shots', round(sum(durs), 2), 's')
