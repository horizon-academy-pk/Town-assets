# long02 'The Jungle Behind Our Town' - Leo & Friends long video #2 (16:9, ~5:30, Dec 17 2026). Writes long02.json.
# Story card: WANT = Leo must find Grandpa in the jungle before the storm floods the valley (deadline set in ch1).
#   Four rules from Grandpa's journal are set up early and ALL pay off (blue/red ribbons -> the net trap; flat stones ->
#   Scout slips; drumming -> the gorilla; rope -> the ravine). Clues before the twist: the searchers' 'something huge',
#   giant handprints next to Grandpa's boots, a net torn by bare hands, branches snapped far too high.
#   Twist (re-reads the cold open): the 'monster' is a mother gorilla who was GUARDING Grandpa because he stayed to save
#   her baby from a hunter's net. Payoff: compass blade cuts the net, the rope gets them out, she fells a tree as a bridge.
# Narration: Leo, first person, ElevenLabs Valf (one take, user-made on the website), split per shot; tempo 1.12.
# Director's logic test: every beat is ONE visible action that matches the line; one danger at a time; each place opens
# wide; the speaker/subject of the line is the face on screen; gestures only where the line names them (autoAct).
import json, os, math, sys
D = os.path.dirname(os.path.abspath(__file__)); IMG = 'img'
DURS = json.load(open(f'{D}/durs.json')) if os.path.exists(f'{D}/durs.json') else None
sys.path.insert(0, os.path.join(D, '..', '..', 'code'))
import bt_jungle as JG

CAST = {
    'leo':     {'avatar': 'pov_kid', 'facekit': {'iris': '#3a7ad0', 'freckles': True}},
    'grandpa': {'avatar': 'pov_grandpa', 'facekit': {'iris': '#5a4a3a'}},
    'mom':     {'avatar': 'pov_mom', 'facekit': {'iris': '#3a7ad0', 'lashes': True}},
    'dad':     {'avatar': 'pov_dad', 'facekit': {'iris': '#3a2a1a'}},
    'r1':      {'avatar': 'ranger', 'facekit': {'iris': '#3a2a1a'}},
    'r2':      {'avatar': 'police', 'facekit': {'iris': '#2a3a5a'}},
    'r3':      {'avatar': 'coach', 'facekit': {'iris': '#3a2a1a'}},
    'gorilla': {'avatar': 'gorilla', 'facekit': False, 'scale': 2.0},
    'baby':    {'avatar': 'gorilla', 'facekit': False, 'scale': 0.55},
}
DOG = '4k/models/sf/shiba_faef9f.glb'

def C(p0, p1, l0, l1=None, lens=24, size='med', **k):
    c = {'p0': [round(v, 2) for v in p0], 'p1': [round(v, 2) for v in p1], 'l0': [round(v, 2) for v in l0], 'l1': [round(v, 2) for v in (l1 or l0)],
         'lens': lens, 'dist': 1.0, 'size': size, 'ease': 'inout'}; c.update(k); return c
def PR(preset, at, **k): c = {'preset': preset, 'at': at}; c.update(k); return c
def P(i, xy, face='neutral', act=None, **k):
    e = {'id': i, 'cast': i, 'x': round(xy[0], 2), 'y': round(xy[1], 2), 'face': face, 'act': act or [[0, 'keep', face]]}; e.update(k); return e
def WALK(i, a, b, face='determined', run=False, t0=0.0, dur=None, act=None, **k):
    e = P(i, a, face, act, to=[b[0], b[1]], toAt=t0, toDur=dur or 2.0, ease='linear', pose='run' if run else 'walk', poseEnd='idle', **k)
    if dur is None: e['_fit'] = True
    return e
def dog(xy, rz=0, to=None, dur=None, t0=0.0, z=0.0, via=None):
    d = {'type': 'model', 'path': DOG, 'x': xy[0], 'y': xy[1], 'z': z, 'rz': rz+90, 'face': 90, 'height': 2.6, 'name': 'scout', 'snow': False, 'trot': True}
    if to: d.update(to=list(to), toDur=dur or 2.0, toAt=t0, _fit=dur is None)
    if via: d['via'] = via
    return d
def H(xy, z=4.4): return [round(xy[0], 2), round(xy[1], 2), z]

shots = []
def S(line, chars, cam, **k):
    d = dict(line=line, chars=chars, cam=cam); d.update(k); shots.append(d); return d
LINES = [l.split('|', 1)[1] for l in open(f'{D}/lines.txt').read().rstrip('\n').split('\n')]
def N(): return LINES[len(shots)]

SKY = 'kloofendal_48d_partly_cloudy_puresky'
J = dict(set='jungle', look='jungle_day', hdr=SKY)
JS = dict(set='jungle', look='jungle_storm', hdr=SKY, rain=True)
JD = dict(set='jungle', look='jungle_dawn', hdr=SKY)
HM = dict(set='pov_home', look='pov_warm')
FT = JG.FIRST_TREE; FY = JG.FENCE_Y; FK = JG.FORK_Y; NET = JG.NET_XY; RV = JG.RIVER; RAV = JG.RAV; RZ = RAV['z']
GR = JG.ROCK_G; BB = JG.BABY
EDGE = (0.0, RAV['y0']-3.5)   # Leo at the ravine edge, looking down (+Y)
FLASH = {'grade': 'flashback'}

# ======================= 0 COLD OPEN =======================
S(N(), [], C((0, FY-38, 7), (2, FY-14, 9), (FT[0], FT[1], 12), (FT[0], FT[1], 8), 22, 'far', ease='inout'), **J, chapter='The Jungle', music='mystery',
  sfx=['jungle_birds:0.5@0', 'wind_leaves:0.3@0'])                                                                                     # 0 fence -> first tree, blue ribbon
S(N(), [WALK('grandpa', (0, FY-6), (0, 22), 'calm', dur=None, act=[[0, 'keep', 'calm']])], C((-6, FY-22, 3.2), (-4, FY-17, 3.4), (0, 5, 3.6), (0, 18, 3.6), 24, 'wide'),
  **J, tint='flashback', sfx=['footsteps_gravel:0.3@0.2'])                                                                              # 1 Grandpa walks into the trees
S(N(), [], C((-4, FY-18, 6.5), (-4, FY-17, 6.5), (0, 22, 4), None, 24, 'wide', still=True), **J, sfx=['crickets:0.3@0']) # 2 empty: he never came back
S(N(), [WALK('leo', (0, FY-14), (0, FY+8), 'determined', act=[[0, 'keep', 'determined']])], PR('WIDE_LOW_HERO', 'leo', yaw=180), **J,
  sfx=['footsteps_gravel:0.4@0.3'])                                                                                                     # 3 Leo goes in through the gate
S(N(), [P('leo', (0, FY+8), 'smug', [[0, 'keep', 'determined'], [0.5, 'keep', 'smug', {'look': [0, FY-6, 1]}]], rz=[0, FY-6])],
  C((5, FY+16, 4), (4, FY+13, 3.6), (0, FY+2, 2), None, 24, 'wide'), props=[dog((0, FY-12), 90, to=(1.5, FY+4), dur=1.1)], **J,
  sfx=['dog_bark:0.5@0.1'])                                                                                                             # 4 Scout runs after him
S('', [], C((0, FY+10, 30), (0, FY+40, 40), (0, 120, 0), None, 22, 'far'), **J, dur=1.8,
  overlays=[{'type': 'title', 'text': 'THE JUNGLE BEHIND OUR TOWN', 't': 0.1, 'dur': 1.6, 'y': 0.42, 'size': 120}], sfx=['drum_hit:0.6@0.1'])   # 5 title card

# ======================= 1 THE JOURNAL =======================
RS = [(-3, FY-2), (2, FY-4), (6, FY-1)]
S(N(), [WALK(f'r{k+1}', (RS[k][0], RS[k][1]+18), (RS[k][0], RS[k][1]-6), 'tired', act=[[0, 'keep', 'tired']]) for k in range(3)],
  C((-10, FY-40, 3.0), (-8, FY-34, 3.0), (2, FY-4, 3.6), (2, FY-8, 3.6), 24, 'wide'), **J, chapter='The Journal', sfx=['footsteps_gravel:0.4@0'])   # 6 searchers stumble out
S(N(), [P('r1', (-2, FY-26), 'scared', [[0, 'tremble', 'scared'], ['w:huge', 'point', 'terrified', {'look': [0, 40, 8]}], ['w:NOT', 'shake', 'scared']], rz='cam', look='cam'),
        P('r2', (3, FY-27), 'worried', [[0, 'keep', 'worried']], bg=True)], PR('LOW_WIDE_CLOSE', 'r1', yaw=0), **J, focus='r1')               # 7 'something huge chased us out'
S(N(), [P('mom', (15, -5.4), 'cry', [[0, 'cry', 'cry']], rz=[15, -12]), P('dad', (-8.5, -4), 'worried', [[0, 'keep', 'worried', {'look': [-9, -9.8, 7]}], ['w:Storm', 'keep', 'shocked']], rz=[-9, -9.8])],
  C((2, 14, 9), (0, 10, 8.5), (3, -6, 5), None, 20, 'wide'), **HM, banners=[[-9, -9.6, 7.5, 8, 4.5, 0, IMG+'/tv_storm.png']], sfx=['tv_static:0.15@0', 'thunder_distant:0.4@2.4'])   # 8 mom cries, dad + TV
S(N(), [P('dad', (-8.5, -4), 'worried', [[0, 'keep', 'worried', {'look': [-9, -9.8, 7]}]], rz=[-9, -9.8], bg=True)],
  C((-8.6, 2.5, 7.4), (-8.8, 0.5, 7.4), (-9, -9.6, 7.4), None, 26, 'insert', insert=True), **HM, banners=[[-9, -9.6, 7.5, 8, 4.5, 0, IMG+'/tv_storm.png']],
  sfx=['heartbeat:0.4@0.5'])                                                                                                            # 9 insert TV: FLOOD WARNING
S(N(), [P('leo', (4, 2), 'sad', [[0, 'keep', 'sad', {'look': [4, -1, 0.5]}], ['w:dropped', 'keep', 'surprised', {'look': [4, -1, 0.5]}]], rz=[4, -2], prop='letter', propAt=99)],
  C((7, -6, 2.2), (6.5, -4.5, 2.0), (4.2, -0.5, 1.2), (4, 0.5, 2.6), 22, 'med'), props=[dog((4.5, -9), 90, to=(4.2, -1.6), dur=1.4)], **HM, sfx=['dog_pant:0.4@0.2', 'paper_drop:0.5@1.6'])   # 10 Scout drops the journal
S(N(), [P('leo', (4, 2), 'curious', [[0, 'read', 'curious']], rz=[4, -4], prop='letter')], PR('WIDE_ROOM', 'leo', yaw=200), **HM)   # 11 last page
for k in range(4):                                                                                                                      # 12-15 the four rules (page inserts)
    S(N(), [], C((0, -1.0, 7.0), (0, -0.2, 6.9), (0, -9.6, 6.8), None, 30, 'insert', insert=True), **HM, banners=[[0, -9.6, 6.8, 4.6, 5.75, 0, IMG+f'/journal_r{k+1}.png']],
      sfx=['pencil_scratch:0.25@0.2'] + (['drum_hit:0.35@1.0'] if k == 2 else []))
S(N(), [P('leo', (-2, 3), 'determined', [[0, 'keep', 'determined'], ['w:packed', 'reach', 'determined'], ['w:compass', 'hold', 'curious']], rz=[-2, -4])],
  PR('WIDE_GROUP_DOLLY', 'leo', yaw=180), **HM, sfx=['zipper:0.5@1.6'])                                                                    # 16 packing
S(N(), [P('leo', (-2, 3), 'confused', [[0, 'hold', 'confused'], ['w:shut', 'shake', 'grumpy']], rz='cam', look=[-2, 0, 3.6])], PR('PUSH_ZOOM', 'leo', yaw=10), **HM)   # 17 rusted lid

# ======================= 2 BLUE AND RED =======================
S(N(), [WALK('leo', (1, 18), (1, 30), 'nervous', act=[[0, 'lookaround', 'nervous']])], PR('EXTREME_WIDE', 'leo', yaw=180), **J, chapter='Blue and Red', music='trail',
  sfx=['jungle_birds:0.4@0', 'birds_flutter:0.4@1.5'])                                                                                 # 18 quiet jungle
S(N(), [WALK('leo', (1, 26), (1, 66), 'curious', act=[[0, 'keep', 'curious']])], C((13, 24, 4), (13, 64, 4), (1, 32, 4), (1, 72, 4), 22, 'wide', ease='linear', noPace=True), **J,
  sfx=['footsteps_gravel:0.35@0'])                                                                                                      # 19 blue ribbon after blue ribbon (track)
S(N(), [WALK('leo', (1, 70), (1, 84), 'determined', run=True)], C((6, 66, 2.2), (6, 82, 2.0), (1, 74, 0.5), (1, 88, 1), 24, 'med', ease='linear', noPace=True),
  props=[dog((1, 72), 90, to=(1, 92), dur=None)], decals=[[0.5+0.8*(k % 2), 80+k*3.2, IMG+'/bootprint.png', 0.9, 1.8, 0] for k in range(6)], **J, sfx=['dog_sniff:0.5@0'])   # 20 boot prints
HP = (3.6, 92.0)
S(N(), [], C((HP[0]-1.5, HP[1]-5, 3.0), (HP[0]-0.5, HP[1]-2, 5.0), (HP[0], HP[1], 0), None, 26, 'insert', insert=True),
  decals=[[HP[0], HP[1], IMG+'/handprint.png', 2.6, 3.1, 10], [0.6, HP[1]+0.5, IMG+'/bootprint.png', 0.9, 1.8, 0]], **J, sfx=['heartbeat:0.35@0.3'])   # 21 HANDprints
S(N(), [P('leo', (HP[0]-2.2, HP[1]), 'shocked', [[0, 'reach', 'shocked', {'look': [HP[0], HP[1], 0]}]], rz=[HP[0], HP[1]])],
  C((HP[0]+3, HP[1]-4, 4), (HP[0]+2.5, HP[1]-3, 3.4), (HP[0]-0.6, HP[1], 0.6), None, 24, 'med'), decals=[[HP[0], HP[1], IMG+'/handprint.png', 2.6, 3.1, 10]], **J)   # 22 hand inside the print
S(N(), [P('leo', (1, FK-8), 'worried', [[0, 'keep', 'worried', {'look': [0, FK+20, 4]}]], rz=[0, FK+20])], PR('CRANE_UP_REVEAL', 'leo', yaw=180), **J, sfx=['wind_leaves:0.3@0'])   # 23 fork
S(N(), [P('leo', (0.5, FK-3), 'confused', [[0, 'keep', 'confused', {'look': [-8.5, FK+6, 7]}], ['w:right', 'keep', 'worried', {'look': [9, FK+6, 7]}], ['w:went', 'keep', 'shocked', {'look': [12, FK+16, 0]}]], rz=[0, FK+10])],
  C((0.5, FK-16, 6), (0.5, FK-11, 6), (0, FK+6, 5), None, 20, 'wide'), decals=[[4+k*2.6, FK+2+k*4.2, IMG+'/bootprint.png', 0.9, 1.8, -32] for k in range(4)], **J)   # 24 blue left, red right, prints go right
S(N(), [P('leo', (0.5, FK-3), 'confused', [[0, 'scratch', 'confused']], rz='cam', look='cam')], PR('LOW_WIDE_CLOSE', 'leo', yaw=0), **J, focus='leo')   # 25 Grandpa broke his own rule?
S(N(), [WALK('leo', (2, FK+2), (12, FK+18), 'determined', act=[[0, 'keep', 'determined'], ['w:called', 'beckon', 'grumpy', {'look': [0, FK-2, 1]}]])],
  C((-6, FK-10, 4), (-4, FK-6, 4.5), (6, FK+10, 3), None, 22, 'wide'), props=[dog((-1, FK-1), 0, to=(8, FK+14), t0=2.6, dur=None)], **J, sfx=['dog_whine:0.5@0.5'])        # 26 Scout doesn't want to
S(N(), [WALK('leo', (14, FK+22), (19, FK+31), 'nervous', act=[[0, 'keep', 'nervous']])], PR('PUSH_ZOOM', 'leo', yaw=200), **J, netTrap=True)   # 27 ten steps in
S(N(), [P('leo', (21, NET[1]-6), 'terrified', [[0, 'keep', 'nervous'], [0.35, 'flinch', 'terrified'], [0.8, 'cower', 'shocked']], rz=[NET[0], NET[1]])],
  C((10, NET[1]-15, 4), (11, NET[1]-13, 4.4), (NET[0]-2, NET[1]-4, 3), (NET[0], NET[1], 6.5), 22, 'wide'), netUp=[0.35], **J, sfx=['net_snap:0.9@0.3', 'whoosh:0.5@0.32'],
  shake=[0.4])                                                                                                                          # 28 SNAP
S(N(), [P('leo', (21, NET[1]-6), 'shocked', [[0, 'keep', 'shocked', {'look': [NET[0], NET[1], 9]}]], rz=[NET[0], NET[1]], sit=True)],
  C((19, NET[1]-11, 1.2), (19.5, NET[1]-10, 1.4), (NET[0], NET[1], 9.5), None, 20, 'wide'), netUp=[-1], **J, sfx=['rope_creak:0.4@0.2'])   # 29 bag swinging in the net
S(N(), [], C((NET[0]+3, NET[1]+10, 9), (NET[0]+5, NET[1]+8, 9), (NET[0]+8, NET[1]-3, 7.2), None, 30, 'insert', insert=True), netUp=[-1], **J)   # 30 red ribbon = trap marker
S(N(), [P('leo', (NET[0]-3, NET[1]+8), 'scared', [[0, 'keep', 'scared', {'look': [NET[0]+2, NET[1]+12, 1]}]], rz=[NET[0]+2, NET[1]+12])],
  C((NET[0]+6, NET[1]+16, 4.5), (NET[0]+5, NET[1]+14, 3.5), (NET[0]+2, NET[1]+12, 0.8), None, 24, 'med'), netUp=[-1], **J,
  props=[{'type': 'model', 'path': '4k/models/sf/fishing_net', 'x': 0, 'y': 0}] if False else [], decals=[], sfx=['heartbeat:0.4@0.4'], torn=[NET[0]+2, NET[1]+12])   # 31 the torn net

# ======================= 3 THE DRUMMING =======================
S(N(), [WALK('leo', (4, FK+8), (0.8, FK+30), 'determined', run=True)], C((3, FK+0, 7), (1.5, FK+20, 6), (1.5, FK+12, 3), (0.8, FK+34, 3), 22, 'wide', ease='linear', noPace=True), **J, chapter='The Drumming', music='tense')   # 32 back on the blue path
S(N(), [P('leo', (0, RV[0]-9), 'worried', [[0, 'keep', 'worried', {'look': [0, RV[1], 1]}]], rz=[0, RV[1]])], PR('EXTREME_WIDE', 'leo', yaw=180), **J, sfx=['river:0.6@0'])   # 33 the river
S(N(), [], C((7, RV[0]-6, 4), (7, RV[0]+4, 3), (0, RV[0]+6, 0.5), (0, RV[0]+14, 0.5), 26, 'insert', insert=True), **J, sfx=['river:0.6@0'])   # 34 round vs flat stones
S(N(), [P('leo', (0, RV[0]-6), 'worried', [[0, 'keep', 'worried', {'look': [-4.2, RV[0]+5.5, 0.6]}]], rz=[0, RV[0]])],
  C((6, RV[0]+2, 3), (5, RV[0]+0.5, 2.8), (-3, RV[0]+5, 0.8), None, 24, 'med'), props=[dog((-1, RV[0]-4), 70, to=(-4.2, RV[0]+5.5), dur=0.9, z=0.0)], **J, sfx=['river:0.6@0', 'splash:0.7@1.1', 'dog_yelp:0.6@1.0'])   # 35 Scout slips
S(N(), [P('leo', (-1.6, RV[0]+3), 'panic', [[0, 'reach', 'panic', {'look': [-4.2, RV[0]+5.5, 0.4]}], [1.2, 'hold', 'determined']], rz=[-4.2, RV[0]+5.5])],
  C((-8, RV[0]+1, 2.0), (-7, RV[0]+2, 2.4), (-3, RV[0]+4.5, 1.5), None, 22, 'med'), props=[dog((-4.2, RV[0]+5.5), 90, z=-0.8)], **J, sfx=['river:0.6@0', 'splash:0.5@0.2'])   # 36 grabs his collar
S(N(), [WALK('leo', (0, RV[0]+2), (0, RV[1]+4), 'determined', act=[[0, 'keep', 'determined']], hop=True)], C((-10, RV[0]+8, 3), (-10, RV[1]-2, 3), (0, RV[0]+6, 2.5), (0, RV[1]+2, 2.5), 22, 'wide', ease='linear', noPace=True),
  props=[dog((0, RV[0]-1), 90, to=(0, RV[1]+2), dur=None)], **J, sfx=['river:0.6@0', 'splash:0.2@0.6', 'splash:0.2@1.3', 'splash:0.2@2.0'])   # 37 one, two, three, four
S(N(), [P('leo', (0, RV[1]+9), 'shocked', [[0, 'keep', 'shocked', {'look': [5, RV[1]+18, 16]}]], rz=[5, RV[1]+18])], PR('LOW_WIDE_CLOSE', 'leo', yaw=200), **J,
  banners=[], broken=[[5, RV[1]+18, 15]])                                                                                               # 38 branches snapped way up high
S(N(), [P('leo', (0, RV[1]+12), 'scared', [[0, 'keep', 'scared']], rz='cam', look='cam')], PR('PUSH_ZOOM', 'leo', yaw=0), **J, sfx=['silence:1@0'])   # 39 then I heard it
S(N(), [], C((0, RV[1]+16, 5), (0, RV[1]+20, 5.5), (0, RV[1]+60, 10), None, 24, 'wide', shake=[0.3, 0.9, 1.5]), **J, sfx=['chest_drum:0.9@0.0'])   # 40 BOOM BOOM (leaves shake)
S(N(), [P('leo', (0, RV[1]+12), 'terrified', [[0, 'tremble', 'terrified']], rz=[0, RV[1]+60])], PR('HERO_OTS_TRACK', 'leo'), **J, sfx=['chest_drum:0.9@0.2'])   # 41 getting closer
S(N(), [P('leo', (0, RV[1]+12), 'panic', [[0, 'keep', 'panic'], [0.6, 'flinch', 'panic']], rz=[0, RV[1]+60])], C((1.5, RV[1]+11, 0.8), (1.3, RV[1]+11.6, 0.8), (0, RV[1]+12, 0.4), None, 24, 'insert'), **J,
  sfx=['heartbeat:0.7@0'])                                                                                                              # 42 feet want to run
S(N(), [P('leo', (0, RV[1]+12), 'scared', [[0, 'keep', 'scared', {'look': [0, RV[1]+14, 0]}]], rz=[0, RV[1]+60], look=[0, RV[1]+14, 0])], PR('ECU_REVEAL', 'leo', yaw=0), **J,
  sfx=['heartbeat:0.6@0'])                                                                                                              # 43 rule three: stand still, look down
GOR = (0, RV[1]+26)
S(N(), [P('leo', (0, RV[1]+12), 'scared', [[0, 'keep', 'scared', {'look': [0, RV[1]+14, 0]}]], rz=[0, RV[1]+60], bg=True),
        WALK('gorilla', (2, RV[1]+40), GOR, 'neutral', dur=None)], C((-6, RV[1]+2, 5), (-5, RV[1]+4, 5), (1, RV[1]+30, 7), None, 24, 'wide'), **J, sfx=['leaves_rustle:0.7@0', 'heavy_steps:0.6@0.8'])   # 44 the leaves open
S(N(), [P('gorilla', GOR, 'neutral', [[0, 'emote:gorilla_chest_beat', 'neutral']], rz=[0, RV[1]+12])], C((5, GOR[1]-20, 2.2), (3, GOR[1]-16, 2.6), (0, GOR[1], 8.5), (0, GOR[1], 9.5), 22, 'wide'), **J,
  sfx=['chest_drum:1.0@0.1', 'roar:0.5@1.4'])                                                                                          # 45 A GORILLA
S(N(), [WALK('gorilla', GOR, (0.4, RV[1]+15.5), 'neutral', dur=2.4), P('leo', (0, RV[1]+12), 'terrified', [[0, 'tremble', 'terrified', {'look': [0, RV[1]+14, 0]}]], rz=[0, RV[1]+60])],
  C((7, RV[1]+11, 6), (6, RV[1]+12, 5.6), (0.2, RV[1]+13.5, 5), None, 24, 'med'), **J, sfx=['heavy_steps:0.6@0', 'breath_heavy:0.7@2.0'])   # 47 she walks right up to him
S(N(), [P('leo', (0, RV[1]+12), 'terrified', [[0, 'keep', 'terrified', {'look': [0, RV[1]+14, 0]}], ['w:breathe', 'keep', 'scared']], rz=[0, RV[1]+60])],
  PR('ECU_REVEAL', 'leo', yaw=20), **J, sfx=['breath_heavy:0.8@0.3'])                                                                    # 48 didn't move
S(N(), [P('gorilla', (0.4, RV[1]+15.5), 'neutral', [[0, 'keep', 'neutral']], rz=[0, RV[1]+12]), P('leo', (0, RV[1]+12), 'scared', [[0, 'hold', 'scared']], rz=[0, RV[1]+60], prop='letter')],
  C((-3.5, RV[1]+12.6, 4.2), (-3.0, RV[1]+13.0, 4.0), (0, RV[1]+13.0, 3.6), None, 28, 'insert'), **J, sfx=['sniff:0.8@0.3'])            # 49 sniffs the journal
S(N(), [WALK('gorilla', (0.4, RV[1]+15.5), (2, RV[1]+30), 'neutral', dur=1.8, act=[[0, 'keep', 'neutral'], [2.0, 'keep', 'neutral', {'look': [0, RV[1]+12, 4]}]]),
        P('leo', (0, RV[1]+12), 'confused', [[0, 'keep', 'scared'], [1.6, 'keep', 'confused', {'look': [2, RV[1]+30, 6]}]], rz=[0, RV[1]+60], bg=True)],
  PR('FAR_LONG_LENS', 'gorilla', yaw=150), **J)                                                                                         # 50 turns around... and waits
S(N(), [P('leo', (0, RV[1]+12), 'nervous', [[0, 'keep', 'nervous', {'look': [-1.5, RV[1]+11, 0.5]}], [1.4, 'shrug', 'worried', {'look': 'cam'}]], rz=[0, RV[1]+40])],
  PR('TWO_SHOT_ORBIT', 'leo', yaw=170), props=[dog((-1.6, RV[1]+11), 30)], **J, sfx=['gulp:0.6@1.0'])                                    # 51 eat me or show me the way?

# ======================= 4 THE RAVINE =======================
S(N(), [WALK('gorilla', (1, RV[1]+40), (1, 330), 'neutral', dur=None), WALK('leo', (0, RV[1]+28), (0, 318), 'nervous', dur=None)],
  C((13, RV[1]+30, 4.5), (13, 316, 4.5), (0, RV[1]+36, 4), (0, 326, 4), 22, 'wide', ease='linear', noPace=True), props=[dog((0.9, RV[1]+26), 90, to=(0.9, 316), dur=None)],
  **J, chapter='The Ravine', music='warm', sfx=['footsteps_gravel:0.35@0', 'heavy_steps:0.4@0.5'])                                        # 52 following her (Scout glued to his legs)
S(N(), [P('gorilla', (7, RAV['y0']-5), 'neutral', [[0, 'keep', 'neutral', {'look': [0, 370, RZ]}]], rz=[0, 370]), P('leo', EDGE, 'nervous', [[0, 'keep', 'nervous', {'look': [0, 370, RZ]}]], rz=[0, 370])],
  PR('EXTREME_WIDE', 'leo', yaw=200), babyNet=True, **J, allowFloor=True, sfx=['wind_leaves:0.4@0'])                                                        # 53 the ravine
S(N(), [P('grandpa', GR, 'joy', [[0, 'wave', 'joy', {'look': [0, EDGE[1], 5]}]], z=RZ+3.0, sit=True, rz=[0, EDGE[1]]), P('leo', EDGE, 'shocked', [[0, 'keep', 'shocked', {'look': [GR[0], GR[1], RZ]}]], rz=[GR[0], GR[1]], bg=True)],
  C((0, EDGE[1]-2, 10), (0.5, EDGE[1]+1, 8), (GR[0], GR[1], RZ+3), None, 30, 'far'), babyNet=True, **J, sfx=['music_sting_hope:0.6@0.5'])   # 54 Grandpa at the bottom
S(N(), [P('grandpa', GR, 'excited', [[0, 'armsup', 'excited', {'look': [0, EDGE[1], 5]}]], z=RZ+3.0, sit=True, rz=[0, EDGE[1]], look=[0, EDGE[1], 5])],
  C((GR[0]+2, GR[1]-10, RZ+5.5), (GR[0]+1.5, GR[1]-8, RZ+5.0), (GR[0], GR[1], RZ+5.0), None, 26, 'med'), babyNet=True, **J, focus='grandpa')   # 55 'Leo?! What are you doing here?!'
S(N(), [P('grandpa', GR, 'hurt', [[0, 'keep', 'hurt', {'look': [GR[0]+1.2, GR[1]-1.5, RZ]}]], z=RZ+3.0, sit=True, rz=[0, EDGE[1]])],
  C((GR[0]+3, GR[1]-4, RZ+2.2), (GR[0]+2.6, GR[1]-3.4, RZ+2.0), (GR[0]+0.8, GR[1]-1, RZ+0.8), None, 28, 'insert'), babyNet=True, **J, sfx=['grunt:0.4@0.6'])   # 56 the hurt ankle
S(N(), [P('baby', (BB[0], BB[1]), 'neutral', [[0, 'keep', 'neutral']], z=RZ, rz=[BB[0], BB[1]-10], sit=True)],
  PR('PUSH_ZOOM', 'baby', yaw=0), babyNet=True, **J, allowFloor=True, sfx=['baby_whimper:0.6@0.4'])                                                        # 57 a baby gorilla in a red net
S(N(), [WALK('grandpa', (-6, RAV['y0']+1.5), (-5, RAV['y0']+6), 'worried', dur=None, z=RZ+12)], C((10, RAV['y0']+12, RZ+16), (9, RAV['y0']+10, RZ+14), (-5, RAV['y0']+3, RZ+12), None, 26, 'wide'),
  babyNet=True, **J, tint='flashback', sfx=['baby_whimper:0.4@0.2'])                                                                     # 58 flashback: he climbed down
S(N(), [P('grandpa', (BB[0]-2.4, BB[1]), 'grumpy', [[0, 'reach', 'determined'], ['w:slipped', 'flinch', 'hurt']], z=RZ, rz=[BB[0], BB[1]])],
  PR('MEDIUM_PUSH', 'grandpa', yaw=60), babyNet=True, **J, tint='flashback', sfx=['slip:0.5@0.8'])                                       # 59 knife too small
S(N(), [P('grandpa', (BB[0]-3.0, BB[1]-0.8), 'happy', [[0, 'present', 'happy', {'look': [BB[0], BB[1], RZ+1.5]}]], z=RZ, rz=[BB[0], BB[1]], sit=True),
        P('baby', (BB[0], BB[1]), 'happy', [[0, 'keep', 'happy']], z=RZ, rz=[BB[0]-2.4, BB[1]], sit=True)],
  PR('TWO_SHOT_ORBIT', 'grandpa', yaw=80), babyNet=True, **J, tint='flashback')                                                         # 60 food, water, jacket
S(N(), [P('gorilla', (-9, RAV['y0']-5), 'neutral', [[0, 'keep', 'neutral', {'look': [BB[0], BB[1], RZ]}]], rz=[BB[0], BB[1]])],
  PR('FAR_LONG_LENS', 'gorilla', yaw=180), babyNet=True, **dict(J, look='jungle_dawn'), tint='flashback')                                       # 61 she stood guard every night
S(N(), [P('r1', (0, FY-26), 'scared', [[0, 'point', 'terrified', {'look': [0, 40, 8]}]], rz='cam', look='cam')], PR('LOW_WIDE_CLOSE', 'r1', yaw=0), **J,
  sfx=['rewind:0.5@0'])                                                                                                                 # 62 match-cut to the searcher
S(N(), [P('gorilla', (7, RAV['y0']-5), 'neutral', [[0, 'keep', 'neutral', {'look': [BB[0], BB[1], RZ]}]], rz=[0, 370]),
        P('grandpa', GR, 'calm', [[0, 'keep', 'calm', {'look': [7, RAV['y0']-5, 10]}]], z=RZ+3.0, sit=True, rz=[0, EDGE[1]])],
  C((-18, 372, 6), (-16, 370, 4), (0, 366, RZ+8), None, 20, 'wide'), babyNet=True, **J)                                                  # 63 protecting him (mother above, Grandpa below)
S(N(), [P('leo', EDGE, 'surprised', [[0, 'keep', 'surprised', {'look': [0, EDGE[1], 30]}]], rz=[0, 370], look=[0, EDGE[1], 30])], PR('LOW_WIDE_CLOSE', 'leo', yaw=0),
  babyNet=True, **JS, sfx=['rain_light:0.5@0.3', 'thunder_distant:0.5@1.0'])                                                               # 64 a drop on my face
S(N(), [], C((0, 300, 8), (0, 290, 18), (0, 380, 30), None, 20, 'far'), babyNet=True, **JS, sfx=['thunder:0.8@0.2', 'rain_heavy:0.6@0'])   # 65 the storm is now
S(N(), [P('leo', (JG.ROPE_TREE[0]-1.5, RAV['y0']-2), 'determined', [[0, 'reach', 'determined'], ['w:threw', 'present', 'determined', {'look': [6, 370, RZ]}]], rz=[6, 370])],
  PR('ARC_MEDIUM', 'leo', yaw=160), rope=True, babyNet=True, **JS, sfx=['rain_heavy:0.5@0', 'rope_whoosh:0.6@1.6'])                        # 66 tie the rope, climb down
S(N(), [P('grandpa', (GR[0]+1.5, GR[1]-2), 'love', [[0, 'hug', 'love'], ['w:pressed', 'present', 'determined', {'look': [GR[0]+1.5, GR[1]-4.6, RZ+3.8]}]], z=RZ, rz=[GR[0]+1.5, GR[1]-4.6], contact=True),
        P('leo', (GR[0]+1.5, GR[1]-4.6), 'teary', [[0, 'hug', 'teary'], ['w:pressed', 'reach', 'curious']], z=RZ, rz=[GR[0]+1.5, GR[1]-2])],
  PR('TWO_SHOT_ORBIT', 'leo', yaw=90), rope=True, babyNet=True, **JS)                                                                     # 67 hug + compass
S(N(), [P('grandpa', (GR[0]+1.5, GR[1]-2), 'determined', [[0, 'point', 'determined', {'look': [GR[0]+1.5, GR[1]-4.6, RZ+3.6]}]], z=RZ, rz=[GR[0]+1.5, GR[1]-4.6], look='cam')],
  PR('LOW_WIDE_CLOSE', 'grandpa', yaw=40), rope=True, babyNet=True, **JS, focus='grandpa')                                                 # 68 'Open it now'
S(N(), [P('leo', (GR[0]+1.5, GR[1]-4.6), 'awe', [[0, 'hold', 'curious'], ['w:opened', 'keep', 'awe']], z=RZ, rz=[GR[0]+1.5, GR[1]-2])],
  C((GR[0]+3.4, GR[1]-7.6, RZ+4.4), (GR[0]+2.8, GR[1]-6.8, RZ+4.0), (GR[0]+1.5, GR[1]-4.0, RZ+3.6), None, 30, 'insert'), rope=True, babyNet=True, **JS, allowFloor=True, sfx=['click:0.8@0.6', 'shing:0.5@0.7'])   # 69 the blade
S(N(), [P('leo', (BB[0]-2.6, BB[1]-1.2), 'determined', [[0, 'reach', 'determined', {'look': [BB[0], BB[1], RZ+1]}], [1.0, 'reach', 'determined'], [2.0, 'reach', 'determined']], z=RZ, rz=[BB[0], BB[1]]),
        P('baby', (BB[0], BB[1]), 'scared', [[0, 'keep', 'scared']], z=RZ, rz=[BB[0]-2.6, BB[1]], sit=True)],
  PR('MEDIUM_PUSH', 'leo', yaw=70), rope=True, babyNet=True, **JS, sfx=['rope_cut:0.6@0.6', 'rope_cut:0.6@1.6', 'rope_cut:0.6@2.6'])         # 70 cut the net
S(N(), [P('leo', (BB[0]-2.0, BB[1]-1.2), 'joy', [[0, 'keep', 'surprised'], [0.5, 'hug', 'joy']], z=RZ, rz=[BB[0], BB[1]]),
        WALK('baby', (BB[0], BB[1]), (BB[0]-1.0, BB[1]-1.0), 'joy', dur=0.4, z=RZ, act=[[0, 'jump', 'joy']], contact=True)],
  PR('TWO_SHOT_ORBIT', 'leo', yaw=60), rope=True, babyNet=False, **JS, sfx=['rope_snap:0.6@0.2', 'baby_happy:0.6@0.6'])                   # 71 baby jumps into his arms
S(N(), [P('gorilla', (0, RAV['y0']-3.5), 'angry', [[0, 'emote:roar', 'angry']], rz=[0, 370])], PR('LOW_POWER_ORBIT', 'gorilla', yaw=0), rope=True, **JS,
  sfx=['roar:1.0@0.2', 'thunder:0.5@1.0'])                                                                                              # 72 the mother roars
S(N(), [P('leo', (BB[0]-2.0, BB[1]-1.2), 'panic', [[0, 'keep', 'panic', {'look': [-20, 352, RZ+4]}]], z=RZ, rz=[-20, 352])],
  C((14, 384, RZ+10), (12, 382, RZ+12), (-4, 368, RZ), None, 20, 'wide'), rope=True, ravineWater=[0.2, 3.5, RZ-0.5, RZ+3.0], **JS, sfx=['water_rush:0.8@0'])   # 73 the river pours in

# ======================= 5 THE BRIDGE =======================
CL = (JG.ROPE_TREE[0]-2.6, RAV['y0']+2.2)
S(N(), [P('grandpa', CL, 'determined', [[0, 'hold', 'determined']], z=RZ+12, rz=[CL[0], CL[1]-5]), P('leo', CL, 'determined', [[0, 'hold', 'determined']], z=RZ+7, rz=[CL[0], CL[1]-5], contact=True)],
  C((CL[0]+6, CL[1]+8, RZ+10), (CL[0]+5, CL[1]+7, RZ+15), (CL[0], CL[1], RZ+10), (CL[0], CL[1], RZ+15), 22, 'wide'), rope=True, ravineWater=[0, 4, RZ+3, RZ+9], **JS, allowFloor=True,
  chapter='The Bridge', music='epic', sfx=['rain_heavy:0.5@0', 'water_rush:0.6@0', 'rope_creak:0.5@0.5'])                                 # 74 climbing, don't let go
S(N(), [P('grandpa', (CL[0]-2, RAV['y0']-3), 'tired', [[0, 'keep', 'tired']], sit=True), P('leo', (CL[0]+1.5, RAV['y0']-4), 'tired', [[0, 'keep', 'relieved']], sit=True)],
  C((CL[0]+10, RAV['y0']-12, 6), (CL[0]+8, RAV['y0']-10, 9), (CL[0], RAV['y0']-2, 0), None, 22, 'wide'), rope=True, ravineWater=[0, 1, RZ+9, RZ+22], **JS, sfx=['water_rush:0.7@0'])   # 75 over the edge
S(N(), [P('leo', (2, RV[1]+12), 'shocked', [[0, 'keep', 'shocked', {'look': [0, (RV[0]+RV[1])/2, 2]}]], rz=[0, RV[0]]), P('grandpa', (-2.5, RV[1]+13), 'worried', [[0, 'keep', 'worried', {'look': [0, (RV[0]+RV[1])/2, 2]}]], rz=[0, RV[0]], bg=True)],
  PR('HERO_OTS_TRACK', 'leo'), flood=True, **JS, sfx=['flood:0.9@0'])                                                                    # 76 the river is a flood
S(N(), [P('leo', (2, RV[1]+12), 'sad', [[0, 'keep', 'sad']], rz='cam', look='cam'), P('grandpa', (-2.5, RV[1]+13), 'worried', [[0, 'keep', 'worried']], rz='cam')],
  PR('TWO_SHOT_ORBIT', 'leo', yaw=0), flood=True, **JS, allowFloor=True, sfx=['flood:0.7@0'])                                                              # 77 no way home
BT = JG.BIG_TREE
S(N(), [WALK('gorilla', (BT[0]-8, BT[1]+6), (BT[0]-1.5, BT[1]+3.8), 'determined', dur=None)], PR('WIDE_REVERSE', 'gorilla', yaw=150), flood=True, **JS, sfx=['heavy_steps:0.6@0.2'])   # 78 she walks to the biggest tree
S(N(), [P('gorilla', (BT[0]-1.5, BT[1]+3.8), 'angry', [[0, 'present', 'angry'], [1.0, 'present', 'angry'], [2.0, 'emote:roar', 'angry']], rz=[BT[0], BT[1]])],
  C((-45, 225, 12), (-50, 219, 15), (20, 270, 20), (20, 258, 7), 22, 'far'), treeFall=[1.6, 1.6], flood=True, **JS,
  sfx=['wood_crack:0.9@1.0', 'tree_fall:1.0@1.6', 'big_splash:0.9@3.2'], shake=[3.2])                                                     # 79 pushes... the tree falls
S(N(), [], C((BT[0]-40, RV[0]-30, 20), (BT[0]-30, RV[0]-26, 24), (BT[0], (RV[0]+RV[1])/2, 2), None, 22, 'far'), treeDown=True, flood=True, **dict(JS, look='jungle_day', rain=False), sfx=['flood:0.6@0', 'music_sting_hope:0.6@0.2'])   # 80 a bridge
S(N(), [WALK('leo', (BT[0]+0.5, RV[1]+1), (BT[0]+0.5, RV[0]-4), 'determined', z=4.2, act=[[0, 'keep', 'determined']]), WALK('grandpa', (BT[0]+0.5, RV[1]+5.5), (BT[0]+0.5, RV[0]+0.5), 'determined', z=4.2, contact=True)],
  PR('LOW_TRACK_SIDE', 'leo', yaw=270), treeDown=True, flood=True, **JD, props=[dog((BT[0]+0.5, RV[1]+1), -90, to=(BT[0]+0.5, RV[0]-5), dur=None, z=4.2)], sfx=['flood:0.5@0', 'wood_creak:0.4@0.5'])   # 81 crossing the log
S(N(), [P('leo', (BT[0]+1, RV[0]-14), 'happy', [[0, 'present', 'happy', {'look': [BT[0]+4, RV[0]-14, 5]}]], rz=[BT[0]+4, RV[0]-14]),
        P('gorilla', (BT[0]+5.4, RV[0]-14), 'calm', [[0, 'reach', 'calm']], rz=[BT[0]+1, RV[0]-14], contact=True), P('baby', (BT[0]+2.6, RV[0]-14), 'happy', [[0, 'jump', 'joy']], rz=[BT[0]+5, RV[0]-14])],
  PR('TWO_SHOT_ORBIT', 'leo', yaw=0), treeDown=True, flood=True, **JD)                                                                     # 82 giving the baby back
S(N(), [P('gorilla', (BT[0]+3.4, RV[0]-14), 'calm', [[0, 'keep', 'calm', {'look': [BT[0]+1, RV[0]-14, 4.5]}], ['w:touched', 'reach', 'love']], rz=[BT[0]+1, RV[0]-14], contact=True),
        P('leo', (BT[0]+1, RV[0]-14), 'teary', [[0, 'keep', 'teary', {'look': [BT[0]+3.4, RV[0]-14, 9]}]], rz=[BT[0]+3.4, RV[0]-14])],
  PR('ECU_REVEAL', 'leo', yaw=300), treeDown=True, flood=True, **JD, sfx=['music_swell:0.5@0'])                                             # 83 she touches his head
S(N(), [WALK('gorilla', (BT[0]+5, RV[0]-14), (BT[0]+30, RV[0]-30), 'calm', dur=None), P('leo', (BT[0]+1, RV[0]-14), 'happy', [[0, 'wave', 'happy', {'look': [BT[0]+30, RV[0]-30, 4]}]], rz=[BT[0]+30, RV[0]-30], bg=True)],
  PR('FAR_LONG_LENS', 'leo', yaw=200), treeDown=True, flood=True, **JD)                                                                     # 84 and then they were gone
S(N(), [WALK('leo', (0.5, FY+18), (0.5, FY-4), 'happy', dur=None), WALK('grandpa', (-2.5, FY+20), (-2.5, FY-2), 'happy', dur=None),
        WALK('mom', (-3, FY-30), (-2, FY-10), 'joy', run=True, dur=None), WALK('dad', (3, FY-32), (2, FY-11), 'joy', run=True, dur=None)],
  C((14, FY-40, 6), (10, FY-32, 5), (0, FY-4, 4), None, 22, 'wide'), **JD, chapter='Home', music='warm2', sfx=['birds_morning:0.5@0'])        # 85 out past the first ribbon, sunrise
S(N(), [P('grandpa', (-1.5, FY-12), 'laugh', [[0, 'talk', 'laugh'], ['w:winked', 'keep', 'smug', {'look': [2, FY-13, 4]}]], rz=[2, FY-24]),
        P('leo', (2, FY-13), 'giggle', [[0, 'keep', 'happy'], ['w:winked', 'keep', 'giggle', {'look': [-1.5, FY-12, 5]}]], rz=[-1.5, FY-12]),
        P('mom', (-1, FY-17), 'joy', [[0, 'laugh', 'joy']], rz=[-1.5, FY-12], bg=True), P('dad', (3.5, FY-17), 'laugh', [[0, 'laugh', 'laugh']], rz=[-1.5, FY-12], bg=True)],
  C((4, FY-30, 6), (2.5, FY-24, 5), (0.5, FY-13, 4.3), None, 24, 'wide'), **JD)                                                                                            # 86 funny story, wink
S(N(), [], C((FT[0]-5, FY-8, 5), (FT[0]-3, FY-6, 4), (FT[0]-0.5, FY+0.2, 2.5), None, 26, 'insert', insert=True), **J,
  banners=[[FT[0]-0.5, FY+0.35, 2.4, 2.0, 2.4, 180, IMG+'/handprint.png']], sfx=['music_sting_mystery:0.6@0.8'])                           # 87 new ribbon + giant handprint on the fence
S(N(), [P('leo', (1, FY-6), 'happy', [[0, 'keep', 'happy', {'look': [0, 60, 8]}], [2.5, 'keep', 'excited', {'look': 'cam'}]], rz=[0, 60])],
  PR('PULL_BACK_REVEAL', 'leo', yaw=180), props=[dog((-1.5, FY-6), 90)], **J)                                                             # 88 question to the viewer

S('', [], C((0, FY-30, 14), (0, FY-60, 30), (0, 120, 10), None, 22, 'far'), **JD, dur=3.0,
  overlays=[{'type': 'title', 'text': 'LEO & FRIENDS', 't': 0.2, 'dur': 2.7, 'y': 0.42, 'size': 130}])                                   # 89 end card

def FC(i, who, ang=30, dist=9.0, dz=0.3, lens=26, push=0.85, size='med', ldz=-0.3, side=1):
    """camera in FRONT of character 'who' in shot i (works at any z: ravine floor, log, rope): ang degrees off his facing"""
    e = next(c for c in shots[i]['chars'] if c['id'] == who); x, y = e['x'], e['y']; z = (e.get('z') or 0)
    sc = CAST.get(e['cast'], {}).get('scale', 1.0); hz = z+(3.3 if e.get('sit') else 4.4)*sc
    rz = e.get('rz'); tx, ty = (rz if isinstance(rz, list) else [x, y-1])
    a0 = math.atan2(ty-y, tx-x) if math.hypot(tx-x, ty-y) > 0.1 else -math.pi/2
    a = a0+math.radians(ang)*side
    p0 = [x+math.cos(a)*dist, y+math.sin(a)*dist, hz+dz]; p1 = [x+math.cos(a)*dist*push, y+math.sin(a)*dist*push, hz+dz*0.8]
    shots[i]['cam'] = C(p0, p1, [x, y, hz+ldz], None, lens, size); shots[i]['noPace'] = True
    if z < -1: shots[i]['cam']['floorZ'] = z
assert len(shots) == len(LINES), (len(shots), len(LINES))
# ---- camera pass v2 (smoke stills, Dec 17): presets ignore a character's z and some landed inside bodies ----
FC(3, 'leo', 0, 16, 1.0, 24, 0.8, 'wide')              # Leo walks in toward the camera
FC(4, 'leo', 25, 10, 0.2, 24, 0.9, 'med')
FC(10, 'leo', 20, 9, 0.6, 26)
FC(20, 'leo', 35, 11, 0.0, 24, 0.9)
FC(22, 'leo', 60, 8, 0.5, 26, 0.9)
FC(27, 'leo', 15, 12, 0.2, 24, 0.85, 'wide')
FC(29, 'leo', 20, 10, -1.5, 22, 0.9, 'wide', 1.5)
FC(36, 'leo', 40, 9, 0.0, 24)
FC(42, 'leo', 10, 8, -2.6, 28, 0.9, 'med', -3.4)        # low on his feet
FC(48, 'leo', -35, 8, 0.2, 28, 0.9)
FC(55, 'grandpa', 25, 12, 1.0, 24)
FC(56, 'baby', 10, 7, 0.6, 28, 0.8)
FC(58, 'grandpa', 30, 12, 1.0, 24)
FC(59, 'grandpa', -50, 10, 0.6, 24, 0.85, 'wide')
FC(63, 'leo', 10, 7, -0.6, 24, 0.85, 'med', 2.0)
FC(65, 'leo', -30, 12, 1.2, 24)
FC(66, 'leo', 70, 15, 2.0, 22, 0.9, 'wide')
FC(67, 'grandpa', -20, 11, 1.0, 24)
FC(69, 'leo', -45, 11, 1.5, 24, 0.9)
FC(70, 'leo', -55, 11, 1.2, 24, 0.9)
FC(71, 'gorilla', 0, 26, -6.0, 22, 0.9, 'wide', 0.0)
FC(74, 'leo', 30, 13, 2.0, 22, 0.9, 'wide')
FC(80, 'leo', 75, 14, 0.5, 22, 1.0, 'wide')
shots[78]['cam'] = C((-12, 224, 7), (-16, 220, 9), (22, 274, 15), (22, 262, 6), 26, 'far')
FC(68, 'leo', 40, 7, 1.0, 26, 0.9, 'med', -1.4)   # on the compass in his hands, face in frame
FC(63, 'leo', 15, 7, 1.0, 24, 0.85, 'med', 0.6)
shots[79]['cam'] = C((-40, 300, 26), (-30, 306, 30), (22, 255, 2), None, 22, 'far')
for _i in (8, 9, 12, 13, 14, 15):
    for _b in shots[_i].get('banners', []): _b[5] = 180   # image planes face the camera (rz 0 showed them mirrored)
for _b in shots[86].get('banners', []): _b[5] = 0
shots[48]['insert'] = True
for _c in shots[48]['chars']:
    if _c['id'] == 'gorilla': _c['crop'] = True   # close on her nose: the head is meant to be out of frame
for _i in (58, 66, 67, 70): shots[_i]['allowFloor'] = True
shots[31]['netTorn'] = True; shots[31].pop('netUp', None); shots[31]['cam'] = C((NET[0]-6, NET[1]-7, 5), (NET[0]-4.5, NET[1]-5, 4.2), (NET[0], NET[1], 1.4), None, 26, 'insert'); shots[31]['insert'] = True
for _i in (53, 54, 55, 62, 63, 64, 65, 66, 67, 68):   # the baby sits in the red net whenever the ravine floor is in view (before Leo frees it)
    if not any(c['id'] == 'baby' for c in shots[_i]['chars']):
        shots[_i]['chars'].append(P('baby', BB, 'sad', [[0, 'keep', 'sad']], z=RZ, rz=[GR[0], GR[1]], sit=True, bg=True))
SFXMAP = {'chest_drum': 'gorilla_chest', 'roar': 'gorilla_roar', 'jungle_birds': 'jungle_ambience', 'birds_morning': 'birds_forest', 'birds_flutter': 'wing_flap',
          'wind_leaves': 'leaves_rustle', 'crickets': 'crickets_g1', 'splash': 'water_splash', 'big_splash': 'water_splash', 'gulp': 'cartoon_gulp',
          'thunder_distant': 'thunder', 'rain_light': 'rain_window', 'flood': 'river', 'water_rush': 'river', 'heavy_steps': 'footsteps_gravel',
          'drum_hit': 'snare_roll_g1', 'net_snap': 'rope_snap', 'rope_whoosh': 'whoosh', 'rope_cut': 'knife_cut', 'click': 'metal_click', 'shing': 'sword_draw',
          'sniff': None, 'dog_sniff': None, 'dog_yelp': 'dog_bark', 'dog_whine': 'dog_bark', 'dog_pant': None, 'baby_whimper': None, 'baby_happy': None,
          'breath_heavy': None, 'tree_fall': 'wood_crack', 'wood_creak': 'rope_creak', 'slip': 'whoosh', 'grunt': 'cartoon_thunk_g1', 'rewind': 'record_scratch',
          'music_sting_hope': None, 'music_sting_mystery': None, 'music_swell': None, 'silence': None}
for _s in shots:
    out = []
    for x in _s.get('sfx', []):
        n = x.split(':')[0].split('@')[0]; m = SFXMAP.get(n, n)
        if m: out.append(m + x[len(n):])
    _s['sfx'] = out

# ======================= v2 fixes (user review of animatic v1, Dec 17) =======================
# 1) stepping stones: Leo + Scout walk ON the stones (top z 1.2), not through them
for _i in (35, 36, 37):
    for _c in shots[_i]['chars']:
        if _c['id'] == 'leo': _c['z'] = 1.2
for _k in ('p0', 'p1', 'l0', 'l1'): shots[37]['cam'][_k][2] += 2.0
shots[36]['chars'] = [P('leo', (-1.6, RV[0]+3.4), 'panic', [[0, 'reach', 'panic', {'look': [-4.2, RV[0]+5.5, 0.4]}], [1.1, 'hold', 'determined', {'look': [-4.2, RV[0]+5.5, 1.0]}], [2.4, 'hug', 'relieved']], z=1.2, rz=[-4.2, RV[0]+5.5])]
shots[36]['props'] = [dog((-4.6, RV[0]+5.8), 0, to=(-2.2, RV[0]+3.9), dur=1.6, t0=1.0, z=-1.0) | {'z1': 2.6}]   # pulled up out of the water into his arms
FC(36, 'leo', 50, 13, 0.6, 24, 0.9, 'med')
shots[37]['props'] = [dog((0, RV[0]-1), 90, to=(0, RV[1]+2), dur=None, z=1.2)]
# 2) baby gorilla rides on Leo's back (climb + log crossing)
def BACK(e, dz=2.3):
    b = dict(e); b.update(id='baby', cast='baby', face='happy', act=[[0, 'keep', 'happy']], z=round((e.get('z') or 0)+dz, 2), sit=True, contact=True, bg=True)
    b['y'] = round(e['y']-0.9, 2)
    if e.get('to'): b['to'] = [e['to'][0], round(e['to'][1]-0.9, 2)]
    return b
_l = next(c for c in shots[73]['chars'] if c['id'] == 'leo'); _l['contact'] = True; shots[73]['chars'].append(BACK(_l))
shots[80]['chars'] = [WALK('leo', (BT[0]+0.5, RV[1]+1), (BT[0]+0.5, RV[0]-6), 'determined', z=4.8, contact=True), WALK('grandpa', (BT[0]+0.5, RV[1]+5.5), (BT[0]+0.5, RV[0]-1.5), 'determined', z=4.8, contact=True)]
shots[80]['chars'].append(BACK(shots[80]['chars'][0]))
shots[80]['props'] = [dog((BT[0]+0.5, RV[1]-2.5), -90, to=(BT[0]+0.5, RV[0]-9.5), dur=None, z=4.8)]
# 3) the tree falls ACROSS the river: side-on cameras that see both banks
shots[78]['cam'] = C((-38, 262, 12), (-42, 258, 15), (22, 270, 16), (22, 256, 5), 22, 'far')
shots[79]['cam'] = C((-6, 214, 14), (-10, 208, 20), (24, 252, 4), None, 22, 'far')
shots[77]['cam'] = C((2, 302, 7), (5, 304, 8), (BT[0]-1.5, BT[1]+3.8, 9), None, 24, 'wide')
shots[80]['cam'] = C((BT[0]-22, RV[0]-16, 10), (BT[0]-19, RV[0]-12, 10), (BT[0]+0.5, RV[1]-4, 6), (BT[0]+0.5, RV[0]+2, 6), 22, 'far'); shots[80]['noPace'] = True
# 4) no empty frames under the voice: a person on screen in every narrated shot
shots[2]['chars'] = [P('leo', (2, FY-8), 'sad', [[0, 'keep', 'sad', {'look': [0, 30, 5]}]], rz=[0, 30])]
shots[2]['cam'] = C((7, FY-24, 4.5), (6, FY-21, 4.5), (1, FY+6, 4.0), None, 22, 'wide')
shots[30]['chars'] = [P('leo', (NET[0]+3, NET[1]-6), 'shocked', [[0, 'keep', 'shocked', {'look': [NET[0]+8, NET[1]-3, 7]}]], rz=[NET[0]+8, NET[1]-3])]
shots[30]['cam'] = C((NET[0]-6, NET[1]-14, 6), (NET[0]-4, NET[1]-12, 6.5), (NET[0]+6, NET[1]-4, 5.5), None, 22, 'wide'); shots[30].pop('insert', None)
shots[34]['chars'] = [P('leo', (0, RV[0]-5), 'thinking', [[0, 'keep', 'thinking', {'look': [0, RV[0]+8, 0]}]], rz=[0, RV[0]+8])]
shots[34]['cam'] = C((9, RV[0]-11, 7), (8, RV[0]-8, 7.5), (0, RV[0]+8, 0.5), None, 22, 'wide'); shots[34].pop('insert', None)
shots[40]['chars'] = [P('leo', (0, RV[1]+12), 'scared', [[0, 'flinch', 'scared']], rz=[0, RV[1]+60])]
shots[40]['cam'] = C((2.5, RV[1]+2, 5.5), (2.5, RV[1]+5, 5.5), (0, RV[1]+50, 9), None, 22, 'wide', shake=[0.3, 0.9, 1.5])
shots[64]['chars'] = [P('leo', EDGE, 'worried', [[0, 'keep', 'worried', {'look': [0, 340, 30]}]], rz=[0, 340])]
shots[64]['cam'] = C((10, EDGE[1]-16, 6), (12, EDGE[1]-22, 14), (0, EDGE[1], 6), (0, 380, 20), 22, 'far')
shots[86]['chars'] = [P('leo', (FT[0]-3.5, FY-4.5), 'awe', [[0, 'keep', 'curious', {'look': [FT[0]-0.5, FY+0.2, 2.5]}], ['w:handprint', 'reach', 'awe']], rz=[FT[0]-0.5, FY+0.2])]
shots[86]['cam'] = C((FT[0]-11, FY-12, 5.5), (FT[0]-9, FY-10, 5), (FT[0]-1.5, FY, 3.0), None, 24, 'med'); shots[86].pop('insert', None)
shots[11]['cam'] = C((10, 14, 8), (9, 12.5, 7.6), (4, 2, 4.4), None, 22, 'wide')   # v2 final: the WIDE_ROOM preset sat inside a wall (grey frames)
shots[17]['cam'] = C((3, 12, 6), (2, 10, 5.6), (-2, 3, 4.6), None, 24, 'med')     # lid rusted shut (v1: camera was inside the wall)
# 5) mom crying in the kitchen: her own clear shot (dad + TV in the next one)
for _c in shots[8]['chars']:
    if _c['id'] == 'mom': _c['rz'] = [6, 4]
FC(8, 'mom', 25, 16, 1.4, 22, 0.92, 'wide')
# 6) 16:9 = step back: medium/close cameras 1.45x further from the subject, every preset 1.4x (whole bodies + the place)
for _i, _s in enumerate(shots):
    _c = _s['cam']
    if _s.get('insert') or _c.get('size') == 'insert' or _s.get('set') == 'pov_home': continue   # indoors: stepping back put the lens through the walls (grey/black frames in the final)
    if 'preset' in _c: _c['scale'] = max(_c.get('scale', 1.0), 1.4); continue
    k = {'close': 1.6, 'med': 1.45, 'wide': 1.15}.get(_c.get('size'), 1.0)
    if _c.get('floorZ') is not None: k = 1.0   # inside the ravine: walls are close (FC distances already set)
    if k == 1.0: continue
    for a, b in (('p0', 'l0'), ('p1', 'l1')):
        p, l = _c[a], _c[b]; _c[a] = [round(l[0]+(p[0]-l[0])*k, 2), round(l[1]+(p[1]-l[1])*k, 2), round(l[2]+(p[2]-l[2])*k*0.7, 2)]
        if _c.get('floorZ') is not None: _c[a][2] = max(_c[a][2], _c['floorZ']+1.5)
    _c['lens'] = min(_c.get('lens', 24), 24)

for _i in (81, 82, 83):   # the fallen crown lands at y ~222 x 24: hand the baby back well clear of it (v1 final: whole frames of leaves)
    for _c in shots[_i]['chars']:
        _c['x'] = round(_c['x']-16, 2); _c['y'] = round(_c['y']-6, 2)
        if isinstance(_c.get('rz'), list): _c['rz'] = [_c['rz'][0]-16, _c['rz'][1]-6]
        if _c.get('to'): _c['to'] = [_c['to'][0]-16, _c['to'][1]-6]
        for _a in _c.get('act', []):
            if len(_a) > 3 and isinstance(_a[3], dict) and isinstance(_a[3].get('look'), list): _a[3]['look'] = [_a[3]['look'][0]-16, _a[3]['look'][1]-6, _a[3]['look'][2]]
for _i in (1, 6, 11, 16, 26, 37, 53, 57, 74, 77, 80): shots[_i]['allowFloor'] = True   # establishing / looking down into the ravine / over the flood: the ground IS the subject
for _c in shots[81]['chars']: _c['contact'] = True                      # handing the baby back

# ---------------- finish ----------------
MF = {'mystery': 'file:sfx/army/mus_fun2_1.mp3', 'trail': 'file:sfx/army/mus_fun2_1.mp3', 'tense': 'file:sfx/army/mus_epic3_1.mp3',
      'warm': 'file:sfx/army/mus_warm2_1.mp3', 'epic': 'file:sfx/army/mus_epic6_1.mp3', 'warm2': 'file:sfx/army/mus_warm_1.mp3'}
UNKNOWN_KEYS = ('torn', 'broken', 'hop')
for i, s in enumerate(shots):
    for k in UNKNOWN_KEYS: s.pop(k, None)
    if not s['line'] and s.get('dur') is None: s['dur'] = 1.8
    if s['line'] and 'pad' not in s:
        sz = s['cam'].get('size') or {'EXTREME_WIDE': 'far', 'FAR_LONG_LENS': 'far', 'PULL_BACK_REVEAL': 'far', 'CRANE_UP_REVEAL': 'wide', 'WIDE_LOW_HERO': 'wide',
                                      'WIDE_REVERSE': 'wide', 'WIDE_TO_CLOSE': 'wide', 'ECU_REVEAL': 'close'}.get(s['cam'].get('preset'), 'med')
        s['pad'] = {'far': 0.45, 'wide': 0.3, 'insert': 0.25, 'close': 0.2}.get(sz, 0.2)   # retention formula: non-stop narration
        if s.get('chapter'): s['pad'] = max(s['pad'], 0.5)
    if s['cam'].pop('noPace', None): s['noPace'] = True
    if s.pop('tint', None): s['grade'] = 'flashback'
    s.update(autoAct=True, calm=True, hero='leo')
    for c in s['chars']:
        if c.get('pose') in ('walk', 'run') and c.get('_fit'):
            Dd = DURS[i] if DURS and i < len(DURS) else 3.0
            c['toDur'] = round(max(0.6, Dd-c.get('toAt', 0)-0.1), 2)
        c.pop('_fit', None)
    for p in s.get('props', []):
        if p.pop('_fit', None):
            Dd = DURS[i] if DURS and i < len(DURS) else 3.0; p['toDur'] = round(max(0.6, Dd-p.get('toAt', 0)-0.1), 2)
story = {'title': 'The Jungle Behind Our Town', 'slug': 'long02', 'aspect': '16:9', 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 16,
         'capStyle': 'ref', 'capY': 900, 'voiceFx': 'natural', 'tempo': 1.12, 'pitch': 0, 'pad': 0.2, 'rim': True, 'lufs': -14,
         'musicVol': 0.2, 'pace': 'fast', 'sfxVol': 0.5, 'cast': CAST, 'shots': shots, 'music': 'none'}
story['musicChanges'] = [{'shot': i, 'music': MF[sh.pop('music')]} for i, sh in enumerate(shots) if sh.get('music')]
json.dump(story, open(f'{D}/long02.json', 'w'), indent=1)
print(len(shots), 'shots')
