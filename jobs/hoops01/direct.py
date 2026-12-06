# hoops01 director: "In This Town, Nobody Plays Basketball After Dark" (toon_street + Roblox avatars, ghost Eddie 1958)
# 20 s SAMPLE = the first 8 lines (hook + legend + Max). python3 direct.py -> hoops01.json (needs durs.json + audio/)
import json, os, sys
sys.path.insert(0, os.environ.get('BT_CODE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../code')))
import bt_act
W_ = os.path.dirname(os.path.abspath(__file__))
L = [l.strip() for l in open(f'{W_}/lines.txt') if l.strip()]
D = json.load(open(f'{W_}/durs.json'))
def T(i, w):
    W = bt_act.words(L[i], f'{W_}/audio/s{i:02d}.wav', D[i]); return round(bt_act.when('w:'+w, W, D[i]), 2)
def stand(cid, x, y, act=None, face='calm', look=None, talk=None, **kw):
    e = {'id': cid, 'cast': cid, 'x': x, 'y': y, 'face': face}
    if act: e['act'] = act
    if look: e['look'] = look
    if talk: e['talk'] = talk
    e.update(kw); return e
def cam(p0, p1, l0, l1, lens=24, **kw): c = {'p0': p0, 'p1': p1, 'l0': l0, 'l1': l1, 'lens': lens, 'dist': 1.0}; c.update(kw); return c
def orbit(a0, a1, r, h, l0, l1, lens=26, **kw):
    c = {'orbit': [a0, a1], 'r': r, 'h': h, 'p0': l0, 'p1': l1, 'l0': l0, 'l1': l1, 'lens': lens, 'dist': 1.0}; c.update(kw); return c
RIM = [19.9, -16, 12.2]
S = []
def shot(i, **kw): kw['line'] = L[i]; S.append(kw)

# 0 hook: sky drop onto Max + Lily at the driveway hoop, the ball lying still
shot(0, text='IN THIS TOWN', cam=cam([0, -90, 60], [2, -30, 4.5], [10, -12, 2], [13, -14.5, 4.2], 24), sfx=['whoosh@0', 'pop@%.2f' % T(0, 'dark')],
     props=[{'type': 'ball', 'x': 18.6, 'y': -17.5, 'h': 0.0, 'rate': 0}], chars=[
    stand('max', 11, -14, face='happy', act=[[0, 'keep', 'happy', {'look': 'cam'}], ['w:nobody', 'shake', 'nervous'], ['w:dark', 'keep', 'scared', {'look': [18.6, -17.5, 0.6], 'amt': 0.5}]]),
    stand('lily', 14.8, -12.5, face='worried', act=[[0, 'keep', 'worried', {'look': 'cam'}], ['w:basketball', 'hush', 'nervous', {'look': 'cam'}], ['w:dark', 'keep', 'scared']])])
# 1 not the kids, not the coach, not even Grandma (dolly along the line, each one refuses on their word)
shot(1, cam=cam([-8, -22, 5.0], [4.5, -22, 5.2], [-5, 0, 3.8], [2, 0, 3.8], 24), sfx=['pop@%.2f' % T(1, 'kids'), 'pop@%.2f' % T(1, 'coach'), 'laugh@%.2f' % T(1, 'dirty')], chars=[
    stand('twinA', -8.6, 0, face='nervous', act=[[0, 'keep', 'calm'], ['w:kids', 'shake', 'nervous'], ['w:Grandma', 'keep', 'curious', {'look': 'grandma'}]]),
    stand('twinB', -5.0, 0.5, face='calm', act=[[0, 'keep', 'calm'], ['w:kids', 'cross', 'grumpy'], ['w:dirty', 'laugh', 'giggle']]),
    stand('coach', -0.8, 0, face='calm', act=[[0, 'keep', 'calm'], ['w:coach', 'stop', 'determined'], ['w:dirty', 'keep', 'shocked', {'look': 'grandma'}]]),
    stand('grandma', 3.6, 0.5, face='calm', act=[[0, 'keep', 'calm'], ['w:Grandma', 'hips', 'proud'], ['w:dirty', 'keep', 'sneaky', {'look': 'cam'}]])])
# 2 every night at nine, every ball disappears: the ball shoots into the sky in front of Lily
tD = T(2, 'disappears')
shot(2, cam=cam([3, -27, 3.6], [5, -24, 4.2], [12.8, -15.5, 3.4], [13, -15.5, 5.5], 26), sfx=['bell@%.2f' % T(2, 'nine'), 'whoosh@%.2f' % tD],
     props=[{'type': 'ball', 'x': 13.4, 'y': -18, 'h': 0.5, 'rate': 1.4, 'shot': [tD, 1.2], 'to': [13.4, -18, 90], 'arc': 0}], chars=[
    stand('lily', 12.2, -13, face='calm', act=[[0, 'keep', 'calm', {'look': 'cam'}], ['w:nine', 'keep', 'curious'], ['w:disappears', 'gasp', 'shocked', {'look': [13.4, -18, 30], 'amt': 0.5}]])])
# 3 bounce, bounce, bounce: the ball dribbles by itself under the hoop, Max peeks from the porch side
tb = [T(3, 'Bounce'), T(3, 'Bounce#2'), T(3, 'Bounce#3')]
shot(3, cam=cam([3, -27, 3.2], [5, -24, 3.4], [15.5, -14, 3.2], [15.5, -14, 3.6], 26), sfx=['heartbeat@0.2'] + ['thud@%.2f' % x for x in tb],
     props=[{'type': 'ball', 'x': 15.2, 'y': -19, 'h': 2.4, 'rate': 1.0/max(0.3, (tb[2]-tb[0])/2)}], chars=[
    stand('max', 13.6, -11.5, face='curious', act=[[0, 'keep', 'curious', {'look': [15.2, -19, 1.5], 'amt': 0.5}], ['w:hear', 'keep', 'nervous'], ['w:Bounce', 'flinch', 'scared'], ['w:Bounce#3', 'tremble', 'terrified', {'look': 'cam'}]])])
# 4 FLASHBACK 1958: Eddie takes one last shot at midnight (low heroic angle)
tS = T(4, 'shot')
shot(4, text='1958', cam=cam([16.5, -34, 1.8], [16, -30, 2.2], [14.5, -14, 5.0], [15.5, -14.5, 7.5], 24), sfx=['wind@0', 'whoosh@%.2f' % tS],
     props=[{'type': 'ball', 'x': 16.2, 'y': -14.6, 'h': 1.6, 'rate': 1.8, 'shot': [tS, 9.0], 'to': [17.5, -16, 160], 'arc': 0}], chars=[
    stand('eddie', 14, -13, face='happy', act=[[0, 'keep', 'happy', {'look': 'cam'}], ['w:Eddie', 'keep', 'determined', {'look': [19.9, -16, 12], 'amt': 0.5}], ['w:shot', 'armsup', 'excited'], ['w:midnight', 'keep', 'awe', {'look': [17, -13, 40], 'amt': 0.5}]])])
# 5 it went up and never came down: tilt up after the ball, Eddie staring
shot(5, cam=cam([16.5, -36, 1.6], [16.5, -35, 1.4], [14.5, -14, 5.5], [15.5, -15, 13], 22), sfx=['whoosh@0', 'wind@0.5'],
     props=[{'type': 'ball', 'x': 16.2, 'y': -14.6, 'h': 0.0, 'rate': 0, 'shot': [0, 9.0], 'to': [17.5, -16, 260], 'arc': 0}], chars=[
    stand('eddie', 14, -13, face='awe', act=[[0, 'keep', 'awe', {'look': [17, -13, 30], 'amt': 0.5}], ['w:up', 'keep', 'surprised'], ['w:never', 'scratch', 'confused', {'look': 'cam'}]])])
# 6 Max thinks that's the dumbest story (orbit around Max laughing, Lily unimpressed)
shot(6, text='MAX, 12', cam=orbit(-24, 14, 15, 0.6, [0.1, 10, 3.9], [0.1, 10, 3.9], 26), sfx=['laugh@%.2f' % T(6, 'dumbest')], music_note='max', chars=[
    stand('max', -1.6, 10, face='smug', act=[[0, 'keep', 'smug', {'look': 'cam'}], ['w:dumbest', 'laugh', 'laugh'], ['w:heard', 'keep', 'smug', {'look': 'lily'}]]),
    stand('lily', 1.8, 10, face='worried', act=[[0, 'keep', 'worried', {'look': 'cam'}], ['w:story', 'facepalm', 'grumpy'], ['w:heard', 'keep', 'nervous', {'look': 'cam'}]])])
# 7 so tonight Max is going to the court (walks toward the camera, camera leads; ends on his face)
shot(7, cam=cam([0, -6, 4.0], [0, -9, 4.2], [0, 8, 3.9], [0, 2, 3.9], 26), sfx=['steps@0.2', 'pop@%.2f' % T(7, 'court')], chars=[
    stand('max', 0, 10, face='determined', to=[0, 4], toDur=round(D[7]-1.0, 2), poseEnd='idle',
          act=[[0, 'keep', 'determined', {'look': 'cam'}], ['w:tonight', 'keep', 'smug'], ['w:court', 'fistpump', 'excited']])])

notes = {s_.pop('music_note', None): k for k, s_ in enumerate(S)}
cast = {
    'max': {'avatar': 'max', 'eyewear': 'forehead', 'facekit': {'freckles': True, 'brow': '#4a2a14', 'iris': '#3a2a1a'}},
    'lily': {'avatar': 'lily', 'facekit': {'lashes': True, 'iris': '#2f7a46', 'brow': '#7a4a1e'}},
    'twinA': {'avatar': 'twin_a', 'facekit': {'freckles': True, 'brow': '#2a1a10', 'iris': '#4a3020'}},
    'twinB': {'avatar': 'twin_b', 'facekit': {'freckles': True, 'brow': '#2a1a10', 'iris': '#4a3020'}},
    'grandma': {'avatar': 'grandma', 'facekit': {'lashes': True, 'brow': '#b8b8b0', 'iris': '#4a6aa0'}},
    'coach': {'avatar': 'buff', 'facekit': {'brow': '#3a2a1a', 'iris': '#3a3020'}},
    'eddie': {'avatar': 'danny', 'facekit': {'freckles': True, 'brow': '#3a2a1a', 'iris': '#3a2a1a'}},
}
J = {'title': 'In This Town, Nobody Plays Basketball After Dark', 'slug': 'hoops01', 'voice': 'kokoro am_liam speed 1.1, tempo 1.12, pitch +4.5',
     'tempo': 1.12, 'pitch': 4.5, 'pad': 0.15, 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 48,
     'look': 'toon_night', 'set': 'toon_street', 'party': False, 'rim': True, 'capStyle': 'clean', 'capY': 1320,
     'music': 'musicbox', 'musicChanges': [{'shot': 3, 'music': 'horror'}, {'shot': notes['max'], 'music': 'file:music/cartoon_chase_trap.mp3'}],
     'cast': cast, 'shots': S}
for k_ in (4, 5): J['shots'][k_]['capY'] = 760
json.dump(J, open(f'{W_}/hoops01.json', 'w'), indent=1)
print('shots', len(S), 'total', round(sum(D), 1))
