# lunch01 'Change of Seat' - In This Town POV song Short (Dec 16 2026). Writes lunch01.json + durs.json.
# Director's logic: LEO (hero) sits at the cool table but notices SAM, the new kid, eating alone. Every rejection is shown
# (Jake points and laughs, a kid with a tray walks past Sam's empty seat). Leo's eyes go to the empty seat -> he grabs his tray.
# DROP (12.44 s): he walks across, the sun breaks through the windows (light changes because HE moved). Sits next to Sam,
# shares his song (phone), juice-box squirt = physical comedy, they laugh -> the cool kids walk over one by one, the table fills
# (staging: two tables -> one table). NEXT DAY: a new girl sits alone - this time SAM stands up with his tray (the twist re-reads
# the start). Last frame = the opening wide (loop), Leo winks at us.
# Song: Change of Seat (Flow Music) 95.7 bpm, beat k = 0.534 + 0.627 k; drop = beat 19 = 12.44 s (silence gap just before it).
import json, os
B = lambda k: 0.534 + 0.627*k
D = os.path.dirname(os.path.abspath(__file__)); IMG = 'img'
FK = lambda iris, **k: dict({'iris': iris}, **k)
CAST = {
    'leo':   {'avatar': 'pov_kid', 'facekit': FK('#3a7ad0', freckles=True)},
    'sam':   {'avatar': 'pov_sam', 'facekit': FK('#4a2e1a', eyeY=0.49, mouthY=0.235)},
    'jake':  {'avatar': 'streetboy', 'facekit': FK('#3a5a2a')},
    'mia':   {'avatar': 'pinkgirl', 'facekit': FK('#8a3a6a', lashes=True)},
    'vex':   {'avatar': 'emo', 'facekit': FK('#5a5a7a', eyeY=0.49, mouthY=0.235)},
    'ash':   {'avatar': 'squire', 'facekit': FK('#4a7ad0')},
    'zoe':   {'avatar': 'pov_newgirl', 'facekit': FK('#3a2214', lashes=True)},
    'tw1':   {'avatar': 'twin_a'}, 'tw2': {'avatar': 'twin_b'}, 'bg1': {'avatar': 'max'}, 'bg2': {'avatar': 'lily'},
}
T1, T2, T3, T4 = (-7, 0), (7, 0), (-9, -8.6), (9, -8.6)
FAR = lambda t, dx: [t[0]+dx, t[1]-2.3]     # far bench (faces the camera, +Y)
NEAR = lambda t, dx: [t[0]+dx, t[1]+2.4]    # near bench (back to the camera)
SAM = FAR(T1, 0); LEO_COOL = FAR(T2, -2.8); JAKE = FAR(T2, 0); MIA = FAR(T2, 2.8); VEX = NEAR(T2, -1.4); ASH = NEAR(T2, 1.4)
LEO_NEW = FAR(T1, -2.8)   # left of Sam: Sam's way out to the right stays free for the ending
cold, warm = 'pov_cold', 'pov_warm'

def C(p0, p1, l0, l1=None, lens=24, size='med', **k):
    c = {'p0': list(p0), 'p1': list(p1), 'l0': list(l0), 'l1': list(l1 or l0), 'lens': lens, 'dist': 1.0, 'size': size, 'ease': 'inout'}; c.update(k); return c
def P(i, xy, face, act, **k):
    e = {'id': i, 'cast': i, 'x': xy[0], 'y': xy[1], 'face': face, 'act': act}; e.update(k); return e
def S(i, xy, face, act, near=False, **k):   # seated on a bench
    tgt = [xy[0], xy[1]+(-6 if near else 6), 4.2]
    if near: k.setdefault('back', True)
    return P(i, xy, face, act, sit=True, z=0.3, look=k.pop('look', tgt), rz=k.pop('rz', tgt[:2]), **k)
def H(xy, z=4.4): return [xy[0], xy[1], z]
def CH(xy, z=4.4): return [xy[0], xy[1]+6, z]   # film cheat: look at a partner but toward the lens (no back-of-head)
def TR(xy, near=False, col='#e8823a'): return [xy[0], xy[1]+(-1.25 if near else 1.25), 180 if near else 0, col]

TR_COOL = [TR(LEO_COOL), TR(JAKE, col='#3a9ad8'), TR(MIA, col='#e85a9a'), TR(VEX, True, '#7a7a8a'), TR(ASH, True, '#5ac070')]
TR_SAM = [TR(SAM, col='#9aa0a8')]
TR_BG = [TR(FAR(T3, -1.4), col='#3a9ad8'), TR(FAR(T3, 1.4)), TR(FAR(T4, -1.4), col='#e85a9a'), TR(FAR(T4, 1.4), col='#5ac070')]
BGK = lambda: [S('tw1', FAR(T3, -1.4), 'laugh', [[0, 'laugh', 'laugh']], bg=True, look=H(FAR(T3, 1.4))),
               S('tw2', FAR(T3, 1.4), 'happy', [[0.3, 'talk', 'happy']], bg=True, look=H(FAR(T3, -1.4))),
               S('bg1', FAR(T4, -1.4), 'happy', [[0.2, 'talk', 'happy']], bg=True, look=H(FAR(T4, 1.4))),
               S('bg2', FAR(T4, 1.4), 'giggle', [[0, 'laugh', 'giggle']], bg=True, look=H(FAR(T4, -1.4)))]
COOL = lambda leo=True, **k: ([S('leo', LEO_COOL, 'neutral', [[0, 'keep', 'neutral']], bg=True)] if leo else []) + [
    S('jake', JAKE, 'laugh', [[0, 'laugh', 'laugh']], bg=True), S('mia', MIA, 'giggle', [[0.2, 'keep', 'giggle']], bg=True),
    S('vex', VEX, 'smug', [[0, 'keep', 'smug']], near=True, bg=True), S('ash', ASH, 'laugh', [[0, 'laugh', 'laugh']], near=True, bg=True)]
WIDE0 = C((-14.5, 15.0, 8.8), (-13.2, 13.8, 8.4), (1.0, -3.0, 3.2), (1.4, -3.0, 3.2), 18, 'wide')   # Sam's table near, the laughing table behind   # opening = ending frame (loop)

shots = [
 # =============== COLD: rain, Sam alone ===============
 dict(k=(0, 3), look=cold, noFix=True, allowFloor=True, trays=TR_COOL+TR_SAM+TR_BG, sfx=['rain_window:0.7@0', 'thunder:0.4@0.2', 'crowd_cheer:0.06@0'],   # 1 WIDE: cool table laughing (right), Sam alone (left)
      cam=WIDE0, chars=[S('sam', SAM, 'sad', [[0, 'keep', 'sad', {'look': [SAM[0], SAM[1]+1.6, 2.9]}]])] + COOL() + BGK()),
 dict(k=(3, 5), look=cold, noFix=True, trays=TR_SAM, sfx=['rain_window:0.4@0'],   # 2 Sam close: pokes his food, nobody near
      cam=C((-5.2, 5.6, 4.3), (-5.7, 4.9, 4.35), H(SAM, 4.2), None, 26, 'close'),
      chars=[S('sam', SAM, 'sad', [[0, 'keep', 'sad', {'look': [SAM[0], SAM[1]+1.4, 2.9]}], [0.7, 'sigh', 'teary', {'look': [SAM[0], SAM[1]+1.4, 2.9]}]])]),
 dict(k=(5, 7), look=cold, noFix=True, trays=TR_COOL, sfx=['kid_laugh:0.5@0.2'],   # 3 cool table: Jake points at Sam and laughs, Mia giggles, Leo does NOT laugh
      cam=C((5.2, 8.8, 4.9), (5.4, 8.0, 4.85), [5.6, -2.3, 4.1], None, 22, 'med'),
      chars=[S('jake', JAKE, 'troll', [[0, 'point', 'troll', {'look': CH(SAM)}], [0.7, 'laugh', 'laugh', {'look': CH(MIA)}]]),
             S('mia', MIA, 'giggle', [[0.2, 'keep', 'giggle', {'look': CH(SAM)}], [0.8, 'laugh', 'laugh', {'look': CH(JAKE)}]], bg=True),
             S('leo', LEO_COOL, 'neutral', [[0, 'keep', 'confused', {'look': CH(JAKE)}], [0.7, 'keep', 'worried', {'look': CH(SAM)}]])]),
 dict(k=(7, 9), look=cold, insert=True, noFix=True, trays=TR_SAM, sfx=['rain_window:0.4@0'],   # 4 insert: Sam's untouched tray + the empty bench across
      cam=C((-8.4, 3.9, 3.7), (-8.0, 3.3, 3.55), (-6.6, -0.6, 2.7), None, 30, 'insert'),
      chars=[S('sam', SAM, 'sad', [[0, 'keep', 'sad', {'look': [SAM[0], SAM[1]+1.4, 2.9]}]], bg=True)]),
 dict(k=(9, 11), look=cold, noFix=True, allowFloor=True, trays=TR_SAM+TR_COOL, sfx=['footsteps_concrete:0.3@0'],   # 5 a kid with a tray comes... Sam looks up hopeful... the kid walks past
      cam=C((3.5, 13.0, 7.0), (2.6, 12.0, 6.6), [-6.5, -1.0, 3.6], [-6.0, -1.0, 3.6], 18, 'wide'),
      chars=[S('sam', SAM, 'sad', [[0, 'keep', 'sad', {'look': [SAM[0], SAM[1]+1.4, 2.9]}], [0.35, 'keep', 'excited', {'look': [-9.0, 4.4, 4.4]}], [1.0, 'keep', 'sad', {'look': [-2.0, 4.4, 4.4]}]]),
             P('ash', [-13.0, 4.4], 'smug', [[0, 'hold', 'smug']], to=[-3.0, 4.4], toDur=1.25, prop='tray', propShow='always', ease='linear')] + COOL()),
 dict(k=(11, 13), look=cold, noFix=True, trays=TR_SAM, sfx=['rain_window:0.5@0'],   # 6 ECU Sam: the hope goes out of his face
      cam=C((-6.6, 3.2, 4.45), (-6.75, 2.7, 4.45), H(SAM, 4.55), None, 30, 'close'),
      chars=[S('sam', SAM, 'hurt', [[0, 'keep', 'hurt', {'look': [-2.0, 4.4, 4.4]}], [0.6, 'keep', 'teary', {'look': [SAM[0], SAM[1]+1.4, 2.9]}]])]),
 dict(k=(13, 15), look=cold, noFix=True, trays=TR_COOL, sfx=['kid_laugh:0.25@0'],   # 7 ECU Leo: looks from the laughing table to Sam's empty seat -> decides
      cam=C((4.9, 3.2, 4.45), (4.75, 2.6, 4.45), H(LEO_COOL, 4.55), None, 30, 'close', lens1=36),
      chars=[S('leo', LEO_COOL, 'worried', [[0, 'keep', 'worried', {'look': CH(JAKE)}], [0.55, 'keep', 'sad', {'look': [2.4, 4.6, 3.9]}], [1.0, 'keep', 'determined', {'look': [2.4, 4.6, 3.9]}]])]),
 dict(k=(15, 17), look=cold, insert=True, noFix=True, trays=[t for t in TR_COOL if t[:2] != TR(LEO_COOL)[:2]], sfx=['spoon_bowl:0.4@0.3'],   # 8 hands: Leo lifts his tray off the table
      cam=C((5.6, 3.2, 4.3), (5.3, 2.8, 4.6), [LEO_COOL[0], LEO_COOL[1]+0.6, 3.6], [LEO_COOL[0], LEO_COOL[1]+0.4, 4.1], 26, 'insert'),
      chars=[S('leo', LEO_COOL, 'determined', [[0, 'hold', 'determined', {'look': [2.4, 4.6, 3.9]}]], prop='tray', propShow='always')]),
 dict(k=(17, 19), look=cold, noFix=True, trays=[t for t in TR_COOL if t[:2] != TR(LEO_COOL)[:2]], sfx=['record_scratch:0.35@0.9'],   # 9 Jake + Mia: 'where are you going?' Leo already standing
      cam=C((5.6, 10.4, 5.4), (5.8, 9.6, 5.3), [5.6, -2.8, 4.2], None, 20, 'med'),
      chars=[S('jake', JAKE, 'confused', [[0, 'shrug', 'confused', {'look': [3.2, 3.0, 4.8]}]]),
             S('mia', MIA, 'gasp', [[0.2, 'keep', 'gasp', {'look': [3.2, 3.0, 4.8]}]], bg=True),
             P('leo', [3.4, -3.9], 'determined', [[0, 'hold', 'determined', {'look': [-7, -2.4, 4.4]}]], prop='tray', propShow='always', rz=[-7, -2.4])]),
 # =============== DROP 12.44: he walks across, the sun comes out ===============
 dict(k=(19, 23), look=warm, noFix=True, allowFloor=True, trays=TR_SAM+[t for t in TR_COOL if t[:2] != TR(LEO_COOL)[:2]], sfx=['whoosh:0.4@0', 'footsteps_concrete:0.35@0.2'],   # 10 WIDE: Leo walks across with his tray, sun beams
      cam=C((-17.5, -6.0, 6.2), (-16.8, -6.0, 5.9), [0.0, -4.4, 3.8], [-5.0, -4.2, 3.8], 18, 'wide'),
      chars=[P('leo', [2.8, -4.0], 'determined', [[0, 'hold', 'determined'], [1.6, 'keep', 'happy', {'look': CH(SAM)}]], to=[-9.8, -4.0], via=[[-1.0, -5.3], [-9.8, -5.3]], toDur=2.3, prop='tray', propShow='always'),
             S('sam', SAM, 'sad', [[0, 'keep', 'sad', {'look': [SAM[0], SAM[1]+1.4, 2.9]}], [1.6, 'keep', 'surprised', {'look': [-9.8, -4.6, 4.6]}]]),
             S('jake', JAKE, 'confused', [[0, 'keep', 'confused', {'look': [-1, -4, 4.4]}]], bg=True), S('mia', MIA, 'curious', [[0, 'keep', 'curious', {'look': [-1, -4, 4.4]}]], bg=True)]),
 dict(k=(23, 25), look=warm, noFix=True, trays=TR_SAM+[TR(LEO_NEW)], sfx=['spoon_bowl:0.35@0.1'],   # 11 he sits down next to Sam; Sam can't believe it
      cam=C((-8.1, 7.6, 4.5), (-8.3, 6.6, 4.45), [-8.4, -2.4, 4.1], None, 24, 'med'),
      chars=[S('leo', LEO_NEW, 'happy', [[0, 'wave', 'happy', {'look': CH(SAM)}], [1.0, 'keep', 'shy', {'look': CH(SAM)}]], rz=[LEO_NEW[0]+3, LEO_NEW[1]+5]),
             S('sam', SAM, 'surprised', [[0, 'keep', 'shocked', {'look': CH(LEO_NEW)}], [1.1, 'keep', 'shy', {'look': CH(LEO_NEW)}]], rz=[SAM[0]-3, SAM[1]+5])]),
 dict(k=(25, 27), look=warm, noFix=True, trays=TR_SAM, sfx=['pop:0.3@0.4'],   # 12 Sam close: shy smile
      cam=C((-6.4, 3.4, 4.45), (-6.55, 2.9, 4.45), H(SAM, 4.55), None, 28, 'close'),
      chars=[S('sam', SAM, 'shy', [[0, 'keep', 'surprised', {'look': CH(LEO_NEW)}], [0.5, 'keep', 'shy', {'look': CH(LEO_NEW)}], [0.95, 'keep', 'happy', {'look': CH(LEO_NEW)}]], rz=[SAM[0]-3, SAM[1]+5])]),
 dict(k=(27, 30), look=warm, noFix=True, trays=TR_SAM+[TR(LEO_NEW)], sfx=[],   # 13 'half of my song': Leo shows his phone, both nod on the beat
      cam=C((-8.4, 6.2, 4.6), (-8.4, 5.2, 4.55), [-8.4, -2.0, 4.0], None, 24, 'med'),
      chars=[S('leo', LEO_NEW, 'happy', [[0, 'present', 'happy', {'look': CH(SAM)}], [0.95, 'nod', 'joy', {'look': CH(SAM)}]], prop='phone', propShow='always', screen=IMG+'/player.png', rz=[LEO_NEW[0]+3, LEO_NEW[1]+5]),
             S('sam', SAM, 'curious', [[0, 'keep', 'curious', {'look': [LEO_NEW[0]+0.6, LEO_NEW[1]+0.8, 3.6]}], [0.95, 'nod', 'excited', {'look': CH(LEO_NEW)}]], rz=[SAM[0]-3, SAM[1]+5])]),
 dict(k=(30, 32), look=warm, noFix=True, punch=True, trays=TR_SAM+[TR(LEO_NEW)], squirt=[0.55, [LEO_NEW[0]+0.7, LEO_NEW[1]-0.3, 3.5], [SAM[0]-0.25, SAM[1]-0.55, 4.55]],
      sfx=['boing:0.5@0.55', 'cartoon_gulp:0.4@1.0'],   # 14 PUNCH: Leo squeezes his juice box - straight into Sam's face
      cam=C((-8.4, 4.9, 4.5), (-8.4, 4.7, 4.5), [-8.4, -2.4, 4.3], None, 24, 'med', still=True),
      chars=[S('leo', LEO_NEW, 'happy', [[0, 'present', 'happy', {'look': CH(SAM)}], [0.6, 'keep', 'gasp', {'look': CH(SAM)}]], prop='juice', propShow='always', rz=[LEO_NEW[0]+3, LEO_NEW[1]+5]),
             S('sam', SAM, 'happy', [[0, 'keep', 'happy', {'look': CH(LEO_NEW)}], [0.6, 'flinch', 'squeeze', {'look': CH(LEO_NEW)}], [1.0, 'keep', 'deadpan', {'look': 'cam'}]], rz=[SAM[0]-3, SAM[1]+5])]),
 dict(k=(32, 34), look=warm, noFix=True, allowFloor=True, trays=TR_SAM+[TR(LEO_NEW)]+TR_COOL[1:], sfx=['kid_laugh:0.55@0.1'],   # 15 WIDE: both crack up, the cool table turns to look
      cam=C((-15.0, 7.6, 6.4), (-13.6, 6.6, 6.1), [-6.0, -2.4, 3.8], None, 18, 'wide'),
      chars=[S('leo', LEO_NEW, 'laugh', [[0, 'laugh', 'laugh', {'look': CH(SAM)}], [1.2, 'keep', 'joy', {'look': CH(SAM)}]], rz=[LEO_NEW[0]+3, LEO_NEW[1]+5]),
             S('sam', SAM, 'laugh', [[0.1, 'laugh', 'laugh', {'look': CH(LEO_NEW)}], [1.2, 'keep', 'joy', {'look': CH(LEO_NEW)}]], rz=[SAM[0]-3, SAM[1]+5])] + COOL(leo=False)),
 dict(k=(34, 36), look=warm, noFix=True, trays=[t for t in TR_COOL if t[:2] != TR(LEO_COOL)[:2]], sfx=['footsteps_concrete:0.4@0.6'],   # 16 reverse: the cool table watches... Mia smiles and gets up
      cam=C((5.2, 7.0, 4.6), (5.6, 6.2, 4.55), [8.2, -2.4, 4.2], None, 24, 'med'),
      chars=[S('jake', JAKE, 'confused', [[0, 'keep', 'confused', {'look': [-5.6, 4.0, 4.4]}], [1.0, 'keep', 'smug', {'look': CH(MIA)}]]),
             S('mia', MIA, 'curious', [[0, 'keep', 'curious', {'look': [-5.6, 4.0, 4.4]}], [0.6, 'keep', 'happy', {'look': [-5.6, 4.0, 4.4]}]])]),
 dict(k=(36, 40), look=warm, noFix=True, allowFloor=True, trays=TR_SAM+[TR(LEO_NEW)]+TR_BG, sfx=['footsteps_concrete:0.3@0.2', 'crowd_cheer:0.1@1.6'],   # 17 WIDE: one by one they bring their trays over
      cam=C((-13.0, 19.0, 11.5), (-12.0, 18.0, 11.0), [-3.0, 0.5, 3.2], [-4.0, 0.5, 3.2], 18, 'wide'),
      chars=[S('leo', LEO_NEW, 'joy', [[0, 'keep', 'surprised', {'look': [0, 3.8, 4.4]}], [1.2, 'wave', 'joy', {'look': [0, 3.8, 4.4]}]], rz=[LEO_NEW[0], LEO_NEW[1]+5]),
             S('sam', SAM, 'awe', [[0, 'keep', 'awe', {'look': [0, 3.8, 4.4]}]]),
             P('mia', [9.5, 4.4], 'happy', [[0, 'hold', 'happy']], to=[-2.8, 4.4], toDur=2.0, toAt=0.4, prop='tray', propShow='always', bg=True),
             P('jake', [6.0, 4.4], 'smug', [[0, 'hold', 'smug']], to=[-11.2, 4.4], toDur=2.3, prop='tray', propShow='always', bg=True),
             P('ash', [13.0, 4.4], 'happy', [[0, 'hold', 'happy']], to=[0.6, 3.2], toDur=1.8, toAt=0.7, prop='tray', propShow='always', bg=True)] + BGK()),
 dict(k=(40, 42), look=warm, noFix=True, trays=TR_SAM+[TR(LEO_NEW), TR(NEAR(T1, 4.2), True, '#e85a9a'), TR(NEAR(T1, -4.2), True, '#3a9ad8')],
      sfx=['kid_laugh:0.45@0.3'],   # 18 the full table laughing in the sun
      cam=C((-10.0, 15.5, 10.0), (-4.5, 15.5, 10.0), [-6.6, -1.0, 3.4], [-5.6, -1.0, 3.4], 18, 'wide'),
      chars=[S('mia', NEAR(T1, 4.2), 'laugh', [[0, 'laugh', 'laugh', {'look': CH(SAM)}]], near=True, back=False, rz='cam'),
             S('sam', SAM, 'joy', [[0.2, 'laugh', 'joy', {'look': CH(LEO_NEW)}]]),
             S('leo', LEO_NEW, 'laugh', [[0, 'clap', 'laugh', {'look': CH(SAM)}]]),
             S('jake', NEAR(T1, -4.2), 'laugh', [[0.1, 'laugh', 'laugh', {'look': CH(LEO_NEW)}]], near=True, back=False, rz='cam', bg=True),
             P('ash', [0.6, 0.6], 'happy', [[0, 'talk', 'happy', {'look': CH(SAM)}]], rz='cam', bg=True)]),
 # =============== NEXT DAY: the twist ===============
 dict(k=(42, 45), look=warm, noFix=True, allowFloor=True, trays=TR_SAM+[TR(LEO_NEW), TR(NEAR(T1, 4.2), True), TR(FAR(T4, 0), col='#b07ae0')],
      overlays=[{'type': 'title', 'text': 'NEXT DAY', 't': 0.1, 'dur': 1.5, 'y': 0.72}], sfx=['pop:0.3@0.1'],   # 19 WIDE: a new girl sits alone at the window table
      cam=C((14.2, 0.2, 5.4), (13.4, -0.6, 5.2), [9.0, -10.6, 3.9], [8.8, -10.6, 3.9], 20, 'wide'),
      chars=[S('zoe', FAR(T4, 0), 'sad', [[0, 'keep', 'sad', {'look': [9.0, -8.6, 2.9]}], [1.2, 'sigh', 'teary', {'look': [9.0, -8.6, 2.9]}]]),
             S('sam', SAM, 'happy', [[0, 'laugh', 'happy', {'look': CH(LEO_NEW)}]], bg=True), S('leo', LEO_NEW, 'happy', [[0, 'talk', 'happy', {'look': CH(SAM)}]], bg=True),
             S('mia', NEAR(T1, 4.2), 'giggle', [[0, 'keep', 'giggle']], near=True, bg=True)]),
 dict(k=(45, 47), look=warm, noFix=True, trays=[TR(LEO_NEW), TR(NEAR(T1, 4.2), True)], sfx=['footsteps_concrete:0.35@0.2'],   # 20 Sam sees her... stands up with his tray
      cam=C((-6.6, 3.0, 4.5), (-6.8, 2.5, 4.6), [-7.0, -3.9, 4.6], None, 26, 'close'),
      chars=[P('sam', [-7.0, -3.9], 'curious', [[0, 'hold', 'curious', {'look': [-2.0, 2.0, 4.6]}], [0.6, 'keep', 'determined', {'look': [-2.0, 2.0, 4.6]}], [1.0, 'keep', 'happy', {'look': [-2.0, 2.0, 4.6]}]],
               prop='tray', propShow='always', rz='cam'),
             S('leo', LEO_NEW, 'proud', [[0, 'keep', 'curious', {'look': [-7, -3.9, 5]}], [0.8, 'keep', 'proud', {'look': [-7, -3.9, 5]}]], bg=True)]),
 dict(k=(47, 51), look=warm, noFix=True, allowFloor=True, trays=[TR(LEO_NEW), TR(NEAR(T1, 4.2), True), TR(FAR(T4, 0), col='#b07ae0')]+TR_BG[:2],
      sfx=['footsteps_concrete:0.3@0', 'crowd_cheer:0.12@1.2'],   # 21 END: from behind the new girl's table - Sam walks to her with his tray, Leo winks in the back
      cam=C((11.2, -10.3, 5.6), (11.0, -10.0, 5.5), [-1.0, -3.5, 4.2], [3.0, -5.0, 4.3], 22, 'wide'),
      chars=[P('sam', [-7.0, -3.9], 'happy', [[0, 'hold', 'happy']], to=[6.6, -5.0], via=[[-4.0, -4.3], [1.0, -4.6]], toDur=2.2, prop='tray', propShow='always'),
             S('zoe', FAR(T4, 0), 'sad', [[0, 'keep', 'sad', {'look': [9.0, -8.6, 2.9]}], [1.6, 'keep', 'surprised', {'look': [6.6, -5.0, 4.6]}]], bg=True),
             S('leo', LEO_NEW, 'proud', [[0, 'keep', 'proud', {'look': [0, -4.6, 4.6]}], [1.4, 'keep', 'wink', {'look': 'cam'}]]),
             S('mia', NEAR(T1, 4.2), 'happy', [[0, 'keep', 'happy', {'look': [0, -4.6, 4.6]}]], near=True, bg=True)] + BGK()[:2]),
]
out, durs = [], []
END = 32.6
for s in shots:
    k0, k1 = s.pop('k'); t0 = 0.0 if k0 == 0 else B(k0); t1 = END if s is shots[-1] else B(k1); d = round(t1-t0, 3)
    s.setdefault('props', []); s.setdefault('sfx', []); s['dur'] = d; s['line'] = ''; s['caption'] = False
    if s['look'] == cold and 'rain_window' not in str(s['sfx']): s['sfx'].append('rain_window:0.3@0')
    out.append(s); durs.append(d)
story = {'title': 'Change of Seat', 'slug': 'lunch01', 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 32,
         'set': 'pov_lunch', 'look': 'pov_cold', 'cast': CAST, 'shots': out, 'kind': 'pov', 'camAuto': True,
         'musicFile': 'song.mp3', 'musicStart': 0.0, 'musicVol': 0.8, 'sfxVol': 0.22, 'fadeOut': 1.2, 'lufs': -14, 'camPace': 1.0,
         'povText': {'lines': ['POV: you sat with', 'the kid nobody sits with'], 'hot': ['nobody'], 'hotAt': B(19), 'y': 330}}
json.dump(story, open(f'{D}/lunch01.json', 'w'), indent=1); json.dump(durs, open(f'{D}/durs.json', 'w'))
print(len(out), 'shots', round(sum(durs), 2), 's')
