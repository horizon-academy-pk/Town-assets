# cycle01 director: "In This Town, Nobody Stops Pedaling" (toon_street, Roblox avatars on bikes, the purple monster)
# python3 direct.py  -> cycle01.json (needs durs.json + audio/ for word times)
import json, os, sys, math
sys.path.insert(0, os.environ.get('BT_CODE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../code')))
import bt_act
W_ = os.path.dirname(os.path.abspath(__file__))
L = [l.strip() for l in open(f'{W_}/lines.txt') if l.strip()]
D = json.load(open(f'{W_}/durs.json'))
def T(i, w):
    W = bt_act.words(L[i], f'{W_}/audio/s{i:02d}.wav', D[i]); return round(bt_act.when('w:'+w, W, D[i]), 2)

COL = {'max': '#e83a3a', 'lily': '#40b0ff', 'twinA': '#3ac060', 'twinB': '#f0c020', 'grandma': '#ff8ac8', 'police': '#2a3a7a',
       'mayor': '#202024', 'pink': '#c060ff', 'emo': '#3a3a3a', 'tommy': '#c84a2a'}
def rider(cid, x, y, i, v=7.0, act=None, face='happy', look=None, talk=None, ease=None, dur=None, dx=0.0, **kw):
    d = (dur or D[i]+0.3); e = {'id': cid, 'cast': cid, 'x': x, 'y': y, 'to': [x+dx, round(y-v*d, 2)], 'toDur': round(d, 2), 'ride': COL[cid], 'face': face}
    if act: e['act'] = act
    if look: e['look'] = look
    if talk: e['talk'] = talk
    if ease: e['ease'] = ease
    e.update(kw); return e
def stand(cid, x, y, act=None, face='calm', look=None, talk=None, **kw):
    e = {'id': cid, 'cast': cid, 'x': x, 'y': y, 'face': face}
    if act: e['act'] = act
    if look: e['look'] = look
    if talk: e['talk'] = talk
    e.update(kw); return e
def mv(i, v=7.0): return round(v*(D[i]+0.3)*0.9, 2)   # how far the camera/look travels with riders over the shot (eased)
def cam(p0, p1, l0, l1, lens=24, **kw): c = {'p0': p0, 'p1': p1, 'l0': l0, 'l1': l1, 'lens': lens, 'dist': 1.0}; c.update(kw); return c
def orbit(a0, a1, r, h, l0, l1, lens=26, **kw):
    c = {'orbit': [a0, a1], 'r': r, 'h': h, 'p0': l0, 'p1': l1, 'l0': l0, 'l1': l1, 'lens': lens, 'dist': 1.0}; c.update(kw); return c
def monster(x, y, **kw): m = {'type': 'monster', 'x': x, 'y': y, 'rz': 0}; m.update(kw); return m   # faces -Y (the kids), not the camera

S = []
def shot(i, **kw): kw['line'] = L[i]; S.append(kw)
DUSK = {'look': 'toon_dusk', 'party': False, 'hoop': False}

# 0 hook: sky drop onto four kids pedalling at night
v = 7; m = v*(D[0]+0.3)
shot(0, cam=cam([0, -110, 70], [4, -22, 5.5], [0, 14, 1], [0, 2, 3.6], 24), text='IN THIS TOWN', sfx=['whoosh@0', 'pop@1.6'], chars=[
    rider('max', -1.6, 20, 0, act=[[0, 'keep', 'happy'], ['w:nobody', 'wave', 'excited'], ['w:once', 'keep', 'proud', {'look': 'cam'}]]),
    rider('lily', 1.8, 17, 0, face='joy', act=[[0, 'keep', 'joy'], ['w:pedaling', 'fistpump', 'excited'], ['w:once', 'keep', 'giggle']]),
    rider('twinA', -5.8, 25, 0, face='excited', act=[[0, 'keep', 'excited'], ['w:ever', 'laugh', 'laugh']]),
    rider('twinB', 5.8, 23, 0, act=[[0, 'keep', 'happy'], ['w:stops', 'nod', 'proud'], ['w:once', 'keep', 'giggle']])])
# 1 kids to school, grandma to the store: orbit that travels with them
y0 = 8; shot(1, cam=orbit(-35, 25, 16, 1.5, [0, y0, 3.6], [0, y0-mv(1), 3.6], 26), sfx=['laugh@0.4'], chars=[
    rider('twinA', -2.2, 10, 1, act=[[0, 'keep', 'happy'], ['w:Kids', 'wave', 'excited'], ['w:school', 'keep', 'joy']]),
    rider('twinB', 2.2, 8, 1, face='joy', act=[[0, 'keep', 'joy'], ['w:pedal', 'laugh', 'giggle'], ['w:Grandma', 'keep', 'surprised', {'look': 'grandma'}]]),
    rider('grandma', 0, 18, 1, face='calm', act=[[0, 'keep', 'calm'], ['w:Grandma', 'proud', 'proud'], ['w:store', 'keep', 'happy', {'look': 'cam'}]])])
# 2 police chase on a bike: low dolly in front
v = 10; shot(2, cam=cam([3, -12, 1.6], [2, -12-mv(2, v), 1.8], [0, 3, 3.6], [0, 3-mv(2, v), 4.2], 24), sfx=['whoosh@0.2'], chars=[
    rider('emo', 1.6, 6, 2, v, face='sneaky', act=[[0, 'keep', 'sneaky', {'look': 'police'}], ['w:police', 'lookaround', 'nervous'], ['w:bike', 'keep', 'scared', {'look': 'cam'}]]),
    rider('police', -1.8, 15, 2, v, face='determined', act=[[0, 'keep', 'determined', {'look': 'emo'}], ['w:chase', 'point', 'angry'], ['w:bike', 'keep', 'grumpy']])])
# 3 eat on a bike, sleep on a bike: side orbit
y0 = 4; shot(3, cam=orbit(-62, -28, 14, 0.8, [0, y0, 3.4], [0, y0-mv(3, 6), 3.4], 28), sfx=['pop@0.3'], chars=[
    rider('max', -1.6, 4, 3, 6, act=[[0, 'keep', 'happy'], ['w:eat', 'hold', 'joy'], ['w:sleep', 'keep', 'giggle', {'look': 'lily'}]]),
    rider('lily', 1.8, 2, 3, 6, face='calm', act=[[0, 'keep', 'calm'], ['w:sleep', 'sigh', 'sleepy']])])
# 4 every night the ground shakes: crane down in front, camera shake
tS = T(4, 'shake'); shot(4, cam=cam([6, -26, 14], [3, -20, 5], [0, 2, 3], [0, -8, 3.6], 24, shake=[tS, tS+0.3]), sfx=['rumble@0.6', 'boom@%.2f' % tS], chars=[
    rider('max', -1.6, 6, 4, act=[[0, 'keep', 'calm'], ['w:night', 'keep', 'worried'], ['w:shake', 'gasp', 'scared']]),
    rider('lily', 1.8, 4, 4, face='nervous', act=[[0, 'keep', 'nervous'], ['w:ground', 'lookaround', 'scared', {'look': [0, 60, 10]}]]),
    rider('twinA', -4.8, 12, 4, face='worried', act=[[0, 'keep', 'worried'], ['w:shake', 'tremble', 'terrified']]),
    rider('twinB', 4.8, 11, 4, face='calm', act=[[0, 'keep', 'calm'], ['w:starts', 'flinch', 'shocked'], ['w:shake', 'keep', 'scared', {'look': 'cam'}]])])
# 5 FLASHBACK 1926: something comes out of the forest (monster far up the street, Tommy in front)
shot(5, **DUSK, text='100 YEARS AGO', cam=cam([-5, -28, 3], [-3.5, -21, 3.6], [0.5, -10, 4], [0.5, 4, 7], 26), sfx=['rumble@0.2', 'boom@1.2'], music_note='flash',
     props=[monster(0, 72, to=[0, 56], toDur=D[5], mood=[[0, 'angry']], look=[2, -10, 4], s=1.0)], chars=[
    stand('tommy', 0.6, -10, face='happy', act=[[0, 'keep', 'happy'], ['w:something', 'lookaround', 'curious'], ['w:forest', 'gasp', 'shocked', {'look': [0, 60, 14]}]])])
# 6 something huge, something purple: worm's eye, roar
tP = T(6, 'purple'); shot(6, **DUSK, cam=cam([-5, -12, 1.2], [-3, -8, 1.0], [0, 26, 12], [0, 26, 16], 22, shake=[tP+0.2]), sfx=['groan@%.2f' % tP, 'boom@0.2'],
     props=[monster(0, 32, to=[0, 26], toDur=D[6], roar=[tP], mood=[[0, 'angry']], look=[1, 0, 4])], chars=[
    stand('tommy', -1.2, 6, face='scared', pose='idle', to=[-1.8, -3], toDur=D[6], act=[[0, 'keep', 'scared', {'look': 'cam'}], ['w:huge', 'keep', 'terrified'], ['w:purple', 'gasp', 'terrified']])])
# 7 it chased the whole town: drone in front of the fleeing riders, monster behind
v = 10; shot(7, **DUSK, cam=cam([12, -40, 18], [9, -40-mv(7, v), 13], [0, 0, 5], [0, -mv(7, v), 7], 24), sfx=['boom@0.1', 'boom@0.7', 'boom@1.3'],
     props=[monster(0, 30, to=[0, round(30-v*(D[7]+0.3), 1)], toDur=D[7]+0.3, mood=[[0, 'angry']], look='cam')], chars=[
    rider('tommy', -1.6, 0, 7, v, face='terrified', act=[[0, 'keep', 'terrified'], ['w:town', 'keep', 'scared', {'look': [0, 30, 14]}], ['w:Street', 'gasp', 'terrified', {'look': 'cam'}]]),
    rider('pink', 1.8, -3, 7, v, face='scared', act=[[0, 'keep', 'scared'], ['w:chased', 'handshead', 'terrified']]),
    rider('grandma', -4.8, 7, 7, v, face='shocked', act=[[0, 'keep', 'shocked'], ['w:whole', 'tremble', 'scared']]),
    rider('police', 4.8, 9, 7, v, face='worried', act=[[0, 'keep', 'worried'], ['w:Main', 'point', 'terrified', {'look': [0, 30, 14]}]])])
# 8 everybody pedaled for their lives: tight orbit on grandma + police faces
v = 10; shot(8, **DUSK, cam=orbit(-30, 22, 13, 1.2, [0, 1, 4.2], [0, 1-mv(8, v), 4.2], 26), sfx=['boom@0.3', 'boom@1.2', 'whoosh@0.8'],
     props=[monster(0, 34, to=[0, round(34-v*(D[8]+0.3), 1)], toDur=D[8]+0.3, mood=[[0, 'angry']], roar=[1.0])], chars=[
    rider('grandma', -1.8, 0, 8, v, face='scared', act=[[0, 'keep', 'scared'], ['w:grabbed', 'keep', 'terrified', {'look': [0, 40, 14]}], ['w:lives', 'handshead', 'terrified', {'look': 'cam'}]]),
    rider('police', 1.8, 3, 8, v, face='shocked', act=[[0, 'keep', 'shocked'], ['w:pedaled', 'keep', 'determined'], ['w:lives', 'gasp', 'scared']])])
# 9 the town made one rule: the mayor and the rule board
shot(9, cam=cam([-5, -19, 4.5], [-3, -14, 5], [1.5, -1, 4.6], [2.5, -2, 5.0], 24), sfx=['bell@0.1'], music_note='night',
     props=[{'type': 'rule_board', 'text': 'NEVER STOP|PEDALING', 'num': 'RULE #1', 'x': 9.2, 'y': -5, 'rz': -35, 's': 1.2}], chars=[
    rider('mayor', 0.5, 3, 9, 3.5, face='proud', act=[[0, 'keep', 'proud'], ['w:rule', 'point', 'determined', {'look': [9.2, -5, 5]}], ['w:one', 'keep', 'smug', {'look': 'cam'}]])])
# 10 NEVER. STOP. PEDALING. push in on the board, twins zip past
tN, tSt, tPd = T(10, 'Never'), T(10, 'Stop'), T(10, 'Pedaling')
shot(10, noFix=True, text='NEVER STOP PEDALING', cam=cam([0, -20, 5], [2, -15.5, 5.4], [7.2, -4.6, 5], [7.8, -4.9, 5.4], 26, shake=[tSt]), sfx=['thud@%.2f' % tN, 'thud@%.2f' % tSt, 'thud@%.2f' % tPd],
     props=[{'type': 'rule_board', 'text': 'NEVER STOP|PEDALING', 'num': 'RULE #1', 'x': 9.2, 'y': -5, 'rz': -35, 's': 1.2}], chars=[
    rider('twinA', 0.6, 4, 10, 8, face='calm', act=[[0, 'keep', 'calm'], ['w:Never', 'nod', 'determined'], ['w:Pedaling', 'fistpump', 'excited']]),
    rider('twinB', 3.8, 8, 10, 8, face='worried', act=[[0, 'keep', 'worried'], ['w:Stop', 'shake', 'angry'], ['w:Pedaling', 'keep', 'determined', {'look': 'cam'}]])])
# 11 a hundred years later, still pedalling: big crane over the whole town
v = 7; shot(11, cam=cam([0, -44, 32], [8, -26, 6], [0, 16, 0], [0, 16-mv(11), 4]), sfx=['whoosh@0'], chars=[
    rider('max', -1.6, 12, 11, act=[[0, 'keep', 'calm'], ['w:still', 'nod', 'determined']]),
    rider('lily', 1.8, 10, 11, face='bored', act=[[0, 'keep', 'bored'], ['w:ago', 'sigh', 'bored']]),
    rider('twinA', -4.8, 18, 11, face='happy', act=[[0, 'keep', 'happy'], ['w:pedaling', 'laugh', 'giggle']]),
    rider('twinB', 4.8, 17, 11, face='sleepy', act=[[0, 'keep', 'sleepy'], ['w:pedaling', 'shrug', 'bored']]),
    rider('grandma', -1.6, 25, 11, face='calm', act=[[0, 'keep', 'calm'], ['w:still', 'proud', 'proud']]),
    rider('police', 2.2, 28, 11, face='calm', act=[[0, 'keep', 'calm'], ['w:years', 'wave', 'happy']])])
# 12 this is Max (low heroic, orbiting dolly)
y0 = 8; shot(12, text='MAX, 12', music_note='max', cam=orbit(-28, 18, 9.5, -1.4, [0, y0, 3.8], [0, y0-mv(12, 6), 3.8], 26), sfx=['pop@0.2'], chars=[
    rider('max', 0, 8, 12, 6, act=[[0, 'keep', 'happy', {'look': 'cam'}], ['w:Max', 'wave', 'excited'], ['w:twelve', 'proud', 'proud']])])
# 13 never seen the monster's face: Max glances back
y0 = 6; shot(13, cam=orbit(24, -12, 11, 0.4, [0, y0, 3.8], [0, y0-mv(13, 6), 3.8], 28), chars=[
    rider('max', 0, 6, 13, 6, face='calm', act=[[0, 'keep', 'calm', {'look': 'cam'}], ['w:never', 'keep', 'curious', {'look': [0, 40, 10]}], ['w:close', 'shiver', 'nervous', {'look': 'cam'}]])])
# 14 nobody who stopped: Max + Lily two-shot
y0 = 6; shot(14, cam=orbit(12, -12, 13, 0.6, [0.1, y0, 3.8], [0.1, y0-mv(14, 6), 3.8], 26), sfx=['heartbeat@0.4'], chars=[
    rider('max', -1.6, 6, 14, 6, face='worried', act=[[0, 'keep', 'worried', {'look': 'lily'}], ['w:Nobody#2', 'keep', 'nervous'], ['w:anyway', 'gasp', 'scared', {'look': 'cam'}]]),
    rider('lily', 1.8, 6, 14, 6, face='sneaky', act=[[0, 'keep', 'sneaky', {'look': 'max'}], ['w:stopped', 'hush', 'nervous'], ['w:anyway', 'keep', 'worried']])])
# 15 Lily: does it eat people?
y0 = 6; shot(15, cam=orbit(-34, -18, 11, 0.5, [0.8, y0, 4.0], [0.8, y0-mv(15, 6), 4.0], 30), chars=[
    rider('lily', 1.8, 6, 15, 6, face='curious', talk='q', act=[[0, 'keep', 'curious', {'look': 'max'}], ['w:eats', 'shiver', 'worried'], ['w:asks', 'keep', 'nervous', {'look': 'cam'}]]),
    rider('max', -1.6, 6, 15, 6, face='calm', act=[[0, 'keep', 'calm', {'look': 'lily'}], ['w:people', 'think', 'thinking']])])
# 16 Max: Grandpa says it only eats bikes
y0 = 6; shot(16, cam=orbit(34, 20, 11, 0.5, [-0.8, y0, 4.0], [-0.8, y0-mv(16, 6), 4.0], 30), sfx=['laugh@1.6'], chars=[
    rider('max', -1.6, 6, 16, 6, face='smug', talk='q', act=[[0, 'keep', 'smug', {'look': 'lily'}], ['w:only', 'keep', 'thinking'], ['w:bikes', 'shrug', 'confused', {'look': 'cam'}]]),
    rider('lily', 1.8, 6, 16, 6, face='curious', act=[[0, 'keep', 'curious', {'look': 'max'}], ['w:bikes', 'facepalm', 'grumpy']])])
# 17 one night: a tiny click
tC = T(17, 'click'); y0 = 6
shot(17, music_note='tense', cam=orbit(0, 48, 10.5, 0.6, [0, y0, 3.8], [0, y0-mv(17, 6), 3.6], 30), sfx=['pop@%.2f' % tC], chars=[
    rider('max', 0, 6, 17, 6, act=[[0, 'keep', 'happy', {'look': 'cam'}], ['w:hears', 'keep', 'curious', {'look': [2, -20, 0]}], ['w:click', 'flinch', 'surprised']])])
# 18 his chain snaps: low angle at the pedals
tSn = T(18, 'snaps'); y0 = 4
shot(18, cam=orbit(58, 80, 8, -2.0, [0, y0, 3.2], [0, y0-mv(18, 6), 3.2], 26, shake=[tSn]), sfx=['clang@%.2f' % tSn, 'scratch@%.2f' % (tSn+0.1)], chars=[
    rider('max', 0, 4, 18, 6, face='surprised', pedal=8, act=[[0, 'keep', 'surprised'], ['w:snaps', 'gasp', 'shocked']])])
# 19 rolls slower and slower and stops
shot(19, cam=cam([7, -13, 3.4], [5, -9.5, 3.8], [0, 3, 3.5], [0, 0, 3.6], 26), chars=[
    rider('max', 0, 10, 19, dur=D[19], ease='out', face='worried', act=[[0, 'keep', 'worried'], ['w:slower', 'handshead', 'nervous'], ['w:stops', 'keep', 'terrified', {'look': 'cam'}]])])
for e in S[-1]['chars']: e['to'] = [0, 0]
# 20 standing still for the first time: slow orbit around Max and his bike
shot(20, cam=orbit(-62, 38, 12, 0.8, [0.6, 0, 3.4], [0.6, 0, 3.6], 26), sfx=['heartbeat@0.3', 'wind@0'], props=[{'type': 'bike', 'x': 2.8, 'y': 0.6, 'c': COL['max']}], chars=[
    stand('max', -0.8, 0, face='confused', act=[[0, 'keep', 'confused'], ['w:first', 'lookaround', 'nervous'], ['w:still', 'tremble', 'scared', {'look': 'cam'}]])])
# 21 everybody rides past him screaming (riders rush past the camera on both sides)
v = 12; shot(21, cam=cam([0.5, -15, 3], [0.3, -13, 3.2], [0, 2, 4], [0, 2, 4.2], 24), sfx=['whoosh@0.3', 'whoosh@0.9', 'laugh@1.0'], props=[{'type': 'bike', 'x': 3.0, 'y': 0.8, 'c': COL['max']}], chars=[
    stand('max', -0.4, 0, face='shocked', act=[[0, 'keep', 'shocked'], ['w:screaming', 'shrug', 'worried']]),
    rider('lily', -4.4, 14, 21, v, face='worried', act=[[0, 'keep', 'worried', {'look': 'max'}], ['w:him', 'point', 'scared']]),
    rider('twinA', 6.2, 19, 21, v, face='scared', act=[[0, 'keep', 'scared'], ['w:past', 'gasp', 'terrified']]),
    rider('grandma', -4.6, 24, 21, v, face='shocked', act=[[0, 'keep', 'shocked'], ['w:screaming', 'handshead', 'terrified']]),
    rider('twinB', 6.4, 28, 21, v, face='terrified', act=[[0, 'keep', 'terrified'], ['w:rides', 'tremble', 'scared']])])
# 22 Lily looks back: "Max! Pedal!" (she crosses in profile, head turned to Max/camera)
shot(22, cam=cam([2, 14, 4.2], [1, 11, 4.4], [0, -9, 3.8], [1, -9, 4.0], 28), chars=[
    dict(rider('lily', -6, -11, 22, face='worried', talk='q', act=[[0, 'keep', 'worried', {'look': [0, 6, 4.4]}], ['w:Max', 'beckon', 'shocked'], ['w:Pedal', 'keep', 'angry']]), to=[6, -5], toDur=round(D[22]+0.3, 2))])
# 23 "I can't! My chain is broken!"
shot(23, cam=cam([-2, -12, 3.6], [-1.4, -8.5, 4.0], [0, 0, 4.2], [0.3, 0, 4.3], 30), props=[{'type': 'bike', 'x': 3.0, 'y': 0.8, 'c': COL['max']}], chars=[
    stand('max', -0.4, 0, face='scared', talk='q', act=[[0, 'keep', 'scared', {'look': 'cam'}], ["w:can't", 'handshead', 'terrified'], ['w:broken', 'point', 'angry', {'look': [3, 0.8, 1.4]}]])])
# 24 BOOM BOOM BOOM: the monster stomps in behind Max
tb = [T(24, 'Boom'), T(24, 'Boom#2'), T(24, 'Boom#3')]
shot(24, music_note='monster', cam=cam([4, -14, 1.5], [3.5, -12.5, 1.6], [0, 12, 8], [0, 12, 9.5], 22, shake=[x+0.1 for x in tb]), sfx=['boom@%.2f' % x for x in tb],
     props=[monster(0, 48, to=[0, 36], toDur=D[24], stomp=True, mood=[[0, 'angry']], look=[0, 0, 4]), {'type': 'bike', 'x': 3.0, 'y': 0.8, 'c': COL['max']}], chars=[
    stand('max', -0.4, 0, face='scared', act=[[0, 'keep', 'scared', {'look': 'cam'}], ['w:Boom#2', 'flinch', 'shocked'], ['w:Boom#3', 'tremble', 'terrified']])])
# 25 and then it's right there (tilt up the monster behind Max)
shot(25, cam=cam([3, -11, 1.4], [2.5, -9, 1.2], [0, 4, 5], [0, 8, 13], 22), sfx=['boom@0.1', 'heartbeat@0.5'],
     props=[monster(0, 12, mood=[[0, 'angry']], look=[0, 0, 4]), {'type': 'bike', 'x': 3.0, 'y': 0.8, 'c': COL['max']}], chars=[
    stand('max', -0.4, 0, face='scared', act=[[0, 'keep', 'scared', {'look': 'cam'}], ['w:there', 'gasp', 'terrified']])])
# 26 two giant eyes, big horns, teeth: orbit up the monster with Max small at the bottom
shot(26, cam=cam([5, -15, 3], [4, -12.5, 2.6], [0, 10, 15.5], [0, 10, 11], 22), sfx=['heartbeat@0.2', 'groan@2.2'],
     props=[monster(0, 12, mood=[[0, 'angry'], [T(26, 'Teeth'), 'surprised']], look=[0, 0, 4]), {'type': 'bike', 'x': 3.0, 'y': 0.8, 'c': COL['max']}], chars=[
    stand('max', -0.4, 0, face='shocked', act=[[0, 'keep', 'shocked', {'look': [0, 8, 14]}], ['w:horns', 'keep', 'scared'], ['w:Teeth', 'shiver', 'terrified']])])
# 27 the monster opens its huge mouth (roar)
tO = T(27, 'opens'); shot(27, cam=cam([2, -9, 2], [1.4, -7.5, 1.6], [0, 6, 12], [0, 7, 13.5], 22, shake=[tO+0.3, tO+0.7]), sfx=['groan@%.2f' % tO, 'rumble@%.2f' % tO],
     props=[monster(0, 12, roar=[tO], mood=[[0, 'angry']], look=[0, 0, 4]), {'type': 'bike', 'x': 3.0, 'y': 0.8, 'c': COL['max']}], chars=[
    stand('max', -0.4, 0, face='terrified', act=[[0, 'keep', 'terrified', {'look': [0, 8, 12]}], ['w:huge', 'shiver', 'squeeze']])])
# 28 Max squeezes his eyes shut (close orbit on his face)
shot(28, cam=orbit(-22, 18, 8.5, 0.2, [-0.4, 0, 4.2], [-0.4, 0, 4.2], 32), sfx=['heartbeat@0.1', 'heartbeat@0.9'],
     props=[monster(0, 12, mood=[[0, 'calm']], look=[0, 0, 2])], chars=[
    stand('max', -0.4, 0, face='terrified', act=[[0, 'shiver', 'terrified'], ['w:squeezes', 'keep', 'squeeze'], ['w:shut', 'tremble', 'squeeze']])])
# 29 but nothing happens (wide, silence)
shot(29, cam=cam([13, -18, 6], [12, -16.5, 6.2], [0, 4, 7], [0, 4, 7.5], 24), sfx=['wind@0'],
     props=[monster(0, 12, mood=[[0, 'calm'], [T(29, 'nothing'), 'shy']], look=[0, 0, 2]), {'type': 'bike', 'x': 3.0, 'y': 0.8, 'c': COL['max']}], chars=[
    stand('max', -0.4, 0, face='squeeze', act=[[0, 'shiver', 'squeeze'], ['w:nothing', 'tremble', 'squeeze'], ['w:happens', 'keep', 'worried']])])
# 30 Max opens one eye
shot(30, music_note='sweet', cam=cam([1.4, -9, 4.2], [0.9, -7.8, 4.4], [-0.4, 0, 4.0], [-0.4, 0, 4.3], 32), sfx=['pop@0.5'],
     props=[monster(0, 12, mood=[[0, 'shy']], look=[0, 0, 2])], chars=[
    stand('max', -0.4, 0, face='squeeze', act=[[0, 'shiver', 'squeeze'], ['w:opens', 'peek', 'curious', {'look': [0, 6, 11]}]])])
# 31 the monster is kneeling and holding something (wide side orbit)
tH = T(31, 'holding'); shot(31, cam=cam([-6, -22, 6], [-5, -19.5, 6.5], [3, 4, 7], [3, 4, 7.5], 24), sfx=['thud@0.4'],
     props=[monster(0, 12, kneel=[0.1, 0.9], give=[tH, 0.8], hold='teddy', holdAt=0, mood=[[0, 'shy']], look=[7.6, 4.4, 4])], chars=[
    stand('max', -0.4, 0, face='surprised', rz=[3.3, 3], to=[7.6, 4.4], toDur=1.3, poseEnd='idle', act=[[0, 'keep', 'surprised', {'look': [0, 8, 9]}], ['w:kneeling', 'keep', 'awe'], ['w:holding', 'point', 'curious', {'look': [2, 4, 6]}]])])
# 32 the teddy close up (in the monster's hand), Max reaching in
shot(32, cam=cam([-1, -8, 5.2], [-0.4, -7, 5.4], [4.6, 3.4, 5.8], [4.6, 3.4, 6.0], 28), sfx=['pop@0.3'],
     props=[monster(0, 12, kneel=[0, 0.05], give=[0, 0.05], hold='teddy', holdAt=0, mood=[[0, 'shy']], look=[7.6, 4.4, 4])], chars=[
    stand('max', 7.6, 4.4, face='awe', rz=[3.3, 3], act=[[0, 'keep', 'awe', {'look': [3.3, 3, 6.8]}], ['w:teddy', 'keep', 'curious', {'look': [3.3, 3, 6.8]}], ['w:bow', 'reach', 'happy']])])
# 33 Max knows that bear
shot(33, cam=orbit(-40, -22, 9, 0.3, [7.6, 4.4, 4.0], [7.6, 4.4, 4.0], 30),
     props=[monster(0, 12, kneel=[0, 0.05], give=[0, 0.05], hold='teddy', holdAt=0, mood=[[0, 'shy']], look=[7.6, 4.4, 4])], chars=[
    stand('max', 7.6, 4.4, face='curious', act=[[0, 'keep', 'curious'], ['w:knows', 'think', 'thinking'], ['w:before', 'gasp', 'surprised', {'look': 'cam'}]])])
# 34 FLASHBACK: the old photo - Tommy holding the teddy
shot(34, **DUSK, text='TOMMY, 1926', cam=cam([0.5, -17, 4], [0.3, -11, 4.2], [0, 0, 3.6], [0, 0, 3.8], 30), sfx=['pop@0.1'], chars=[
    stand('tommy', 0, 0, face='happy', prop='teddy', propShow='always', act=[[0, 'hold', 'happy', {'look': 'cam'}], ['w:Tommy', 'keep', 'proud'], ['w:holding', 'hug', 'joy']])])
# 35 FLASHBACK: Tommy drops it while everybody runs
tD = T(35, 'dropped'); v = 10
shot(35, **DUSK, cam=cam([2, -15, 2.6], [1.5, -15-v*(D[35]+0.3), 3.0], [0, 2, 3.2], [0, 2-v*(D[35]+0.3), 3.6], 24), sfx=['boom@0.2', 'boom@1.0', 'pop@%.2f' % tD],
     props=[{'type': 'teddy', 'x': 0.4, 'y': round(2-v*tD+2.5, 1), 'z': 0.2, 'fall': True, 'at': tD, 's': 0.9}], chars=[
    rider('tommy', 0, 2, 35, v, face='terrified', prop='teddy', propShow='always', propUntil=tD, act=[[0, 'keep', 'terrified'], ['w:dropped', 'gasp', 'shocked', {'look': [0.4, 2-v*tD+2.5, 0.3]}], ['w:ran', 'keep', 'scared', {'look': 'cam'}]]),
    rider('grandma', -4.6, 10, 35, v, face='scared', act=[[0, 'keep', 'scared'], ['w:everybody', 'handshead', 'terrified']]),
    rider('police', 4.6, 12, 35, v, face='shocked', act=[[0, 'keep', 'shocked'], ['w:everybody', 'point', 'terrified', {'look': [0, 40, 14]}]])])
# 36 FLASHBACK: the monster chases them ever since - waving the teddy (side drone tracking)
v = 9; shot(36, **DUSK, cam=cam([16, -26, 9], [14, -26-mv(36, v), 9], [0, 10, 8], [0, 10-mv(36, v), 9], 22), sfx=['boom@0.2', 'boom@0.9', 'boom@1.6'],
     props=[monster(0, 26, to=[0, round(26-v*(D[36]+0.3), 1)], toDur=D[36]+0.3, hold='teddy', holdAt=0, wave=[T(36, 'chasing')], mood=[[0, 'calm'], [T(36, 'since'), 'sad']], look=[0, 0, 4])], chars=[
    rider('tommy', -1.6, 2, 36, v, face='terrified', act=[[0, 'keep', 'terrified'], ['w:monster', 'keep', 'scared', {'look': [0, 26, 14]}], ['w:since', 'gasp', 'terrified', {'look': 'cam'}]]),
    rider('grandma', 1.8, 6, 36, v, face='scared', act=[[0, 'keep', 'scared'], ['w:chasing', 'handshead', 'terrified']])])
# 37 just to give it back (night again, kneeling monster offers it)
shot(37, music_note='sweet2', cam=cam([-5, -14, 6], [-4, -12, 6.4], [3.5, 3.5, 7.4], [3.5, 3.5, 7.8], 24),
     props=[monster(0, 12, kneel=[0, 0.05], give=[0, 0.05], hold='teddy', holdAt=0, mood=[[0, 'shy']], look=[0, 0, 4])], chars=[
    stand('max', 7.6, 4.4, face='awe', rz=[3.3, 3], act=[[0, 'keep', 'awe', {'look': [3.3, 3, 6.8]}], ['w:give', 'keep', 'teary'], ['w:back', 'reach', 'teary']])])
# 38 Max takes the bear, the monster smiles
tK = T(38, 'takes'); shot(38, cam=cam([-2, -11, 5], [-1.5, -9.5, 5.4], [5, 3.5, 6], [5, 3.5, 6.4], 26), sfx=['pop@%.2f' % (tK+0.3), 'laugh@1.4'],
     props=[monster(0, 12, kneel=[0, 0.05], give=[0, 0.05], hold='teddy', holdAt=0, dropAt=tK+0.3, mood=[[0, 'shy'], [T(38, 'smiles'), 'happy']], look=[7.6, 4.4, 4])], chars=[
    stand('max', 7.6, 4.4, face='awe', rz=[3.3, 3], prop='teddy', propShow='always', propAt=tK+0.3, act=[[0, 'keep', 'awe', {'look': [3.3, 3, 6.8]}], ['w:takes', 'reach', 'happy'], ['w:smiles', 'hold', 'joy', {'look': 'cam'}]])])
# 39 Max does something nobody has done in 100 years
shot(39, cam=orbit(-42, 8, 11, 0.4, [0.6, 0, 4.0], [0.6, 0, 4.0], 28),
     props=[monster(0, 12, kneel=[0, 0.05], mood=[[0, 'happy']], look=[0.6, 0, 4])], chars=[
    stand('max', 0.6, 0, face='calm', prop='teddy', propShow='always', act=[[0, 'hold', 'calm'], ['w:something', 'keep', 'determined', {'look': 'cam'}], ['w:hundred', 'proud', 'proud']])])
# 40 "Everybody, stop pedaling!" (low heroic push in)
shot(40, music_note='hero', cam=cam([-1, -12, 1.6], [-1.6, -8.5, 2.0], [0.6, 0, 4.4], [0.6, 0, 4.8], 26, shake=[T(40, 'stop')]), sfx=['whoosh@0.1'],
     props=[monster(0, 12, kneel=[0, 0.05], mood=[[0, 'happy']], look=[0.6, 0, 4])], chars=[
    stand('max', 0.6, 0, face='determined', talk='q', prop='teddy', propShow='always', act=[[0, 'keep', 'determined', {'look': 'cam'}], ['w:Everybody', 'armsup', 'excited'], ['w:stop', 'stop', 'determined']])])
# 41 the whole town stands still: everybody stopped in a row facing us, the monster waves behind (crane down)
shot(41, noFix=True, cam=cam([-5, -44, 22], [-2, -33, 10], [0, -2, 4], [0, 0, 6.5], 24), sfx=['laugh@1.2'],
     props=[monster(0, 14, mood=[[0, 'happy']], wave=[T(41, 'whole')], look='cam')], chars=[
    stand('max', 0, -2, face='happy', prop='teddy', propShow='always', act=[[0, 'hold', 'happy'], ['w:still', 'keep', 'joy', {'look': 'cam'}]]),
    dict(stand('lily', -4.4, -5, face='surprised', act=[[0, 'keep', 'surprised'], ['w:first', 'gasp', 'shocked'], ['w:still', 'keep', 'happy']]), ride=COL['lily']),
    dict(stand('twinA', 4.4, -5, face='shocked', act=[[0, 'keep', 'shocked'], ['w:whole', 'clap', 'happy']]), ride=COL['twinA']),
    dict(stand('twinB', 9.6, -7, face='awe', act=[[0, 'keep', 'awe'], ['w:town', 'cheer', 'excited']]), ride=COL['twinB']),
    dict(stand('grandma', -8.8, -8, face='surprised', act=[[0, 'keep', 'surprised'], ['w:ever', 'handshead', 'shocked'], ['w:still', 'keep', 'love']]), ride=COL['grandma']),
    dict(stand('police', 6.6, -11.5, face='calm', act=[[0, 'keep', 'calm'], ['w:stands', 'nod', 'proud']]), ride=COL['police'])])
# 42 the monster was just lonely
shot(42, cam=orbit(-14, 12, 18, -1.5, [1.6, 3, 6.5], [1.6, 3, 7.5], 24), sfx=['sob@0.9'],
     props=[monster(0, 12, kneel=[0, 0.05], mood=[[0, 'calm'], [T(42, 'lonely'), 'sad']], look=[-3, -1, 3])], chars=[
    stand('max', 0.6, 0, face='calm', prop='teddy', propShow='always', act=[[0, 'hold', 'calm'], ['w:monster', 'sigh', 'sad'], ['w:lonely', 'keep', 'teary']]),
    stand('lily', 3.8, -1.6, face='sad', look='max', act=[[0, 'keep', 'sad', {'look': 'max'}], ['w:lonely', 'reach', 'shy']])])
# 43 now it rides with us, on a very very big bike
v = 7; shot(43, music_note='happy', cam=cam([0, -26, 5], [0, -26-mv(43), 7], [0, 10, 9], [0, 10-mv(43), 10], 22), sfx=['laugh@0.4', 'pop@1.6'],
     props=[monster(0, 32, z=6.7, bike=True, to=[0, round(32-v*(D[43]+0.3), 1)], toDur=D[43]+0.3, mood=[[0, 'happy']], look='cam')], chars=[
    rider('max', -5.6, 9, 43, face='happy', act=[[0, 'keep', 'happy'], ['w:rides', 'laugh', 'laugh']]),
    rider('lily', 5.6, 8, 43, face='joy', act=[[0, 'keep', 'joy'], ['w:big', 'cheer', 'excited']]),
    rider('twinA', -2.2, 0, 43, face='excited', act=[[0, 'keep', 'excited'], ['w:very#2', 'armsup', 'joy']]),
    rider('twinB', 2.4, -2, 43, face='happy', act=[[0, 'keep', 'happy'], ['w:bike', 'wave', 'giggle']])])
# 44 would you have stopped pedaling? (Max to camera, loops to the opening)
y0 = 8; shot(44, cam=orbit(-14, 10, 11.5, 0.2, [0, y0, 4.0], [0, y0-mv(44, 6), 4.0], 26), sfx=['pop@0.4'],
     props=[monster(0, 46, z=6.7, bike=True, to=[0, 30], toDur=D[44], mood=[[0, 'happy']], look='cam')], chars=[
    rider('max', 0, 8, 44, 6, act=[[0, 'keep', 'happy', {'look': 'cam'}], ['w:you', 'point', 'curious'], ['w:pedaling', 'keep', 'smug']])])

notes = {s_.pop('music_note', None): k for k, s_ in enumerate(S)}
cast = {
    'max': {'avatar': 'max', 'eyewear': 'forehead', 'facekit': {'freckles': True, 'brow': '#4a2a14', 'iris': '#3a2a1a'}},
    'lily': {'avatar': 'lily', 'facekit': {'lashes': True, 'iris': '#2f7a46', 'brow': '#7a4a1e'}},
    'twinA': {'avatar': 'twin_a', 'facekit': {'freckles': True, 'brow': '#2a1a10', 'iris': '#4a3020'}},
    'twinB': {'avatar': 'twin_b', 'facekit': {'freckles': True, 'brow': '#2a1a10', 'iris': '#4a3020'}},
    'grandma': {'avatar': 'grandma', 'facekit': {'lashes': True, 'brow': '#b8b8b0', 'iris': '#4a6aa0'}},
    'police': {'avatar': 'police', 'facekit': {'brow': '#3a2a1a', 'iris': '#3a3020'}},
    'mayor': {'avatar': 'gentleman', 'facekit': {'brow': '#d8d8d0', 'iris': '#3a3a4a'}},
    'pink': {'avatar': 'pinkgirl', 'facekit': {'lashes': True, 'iris': '#a04a8a', 'brow': '#8a3a5a'}},
    'emo': {'avatar': 'emo', 'facekit': {'brow': '#1a1a1a', 'iris': '#3a3a3a'}},
    'tommy': {'avatar': 'danny', 'facekit': {'freckles': True, 'brow': '#3a2a1a', 'iris': '#3a2a1a'}},
}
J = {'title': 'In This Town, Nobody Stops Pedaling', 'slug': 'cycle01', 'voice': 'kokoro am_liam speed 1.1, tempo 1.12, pitch +4.5',
     'tempo': 1.12, 'pitch': 4.5, 'pad': 0.15, 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 48,
     'look': 'toon_night', 'set': 'toon_street', 'rim': True, 'capStyle': 'clean', 'capY': 1320,
     'music': 'musicbox', 'musicChanges': [{'shot': notes['flash'], 'music': 'epic'}, {'shot': notes['max'], 'music': 'file:music/cartoon_chase_trap.mp3'},
                                          {'shot': notes['tense'], 'music': 'horror'}, {'shot': notes['sweet'], 'music': 'musicbox'},
                                          {'shot': notes['hero'], 'music': 'epic'}, {'shot': notes['happy'], 'music': 'file:music/cartoon_chase_trap.mp3'}],
     'cast': cast, 'shots': S}
json.dump(J, open(f'{W_}/cycle01.json', 'w'), indent=1)
print('shots', len(S), 'total', round(sum(D), 1))
# per-shot caption height where faces sit low in frame (bt_check caption WARNs)
for k_, cy_ in {25: 1620, 29: 1620, 37: 1620, 38: 1620, 42: 1620, 43: 1620}.items(): J['shots'][k_]['capY'] = cy_
json.dump(J, open(f'{W_}/cycle01.json', 'w'), indent=1)
