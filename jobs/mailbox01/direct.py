# direct.py - acting direction for mailbox01 (Midnight Mailbox): every beat lands on a word of the narration.
# usage: python3 direct.py mailbox01.json   (rewrites chars[].act/face/look/talk, keeps cameras/props/positions)
import json, sys
P = sys.argv[1]; S = json.load(open(P))
MB = [13, -60, 3.6]; PORCH = [20.5, 35, 6]; BOX = [18, -12, 1.5]
S['cast']['max'].update({'eyewear': 'forehead', 'facekit': {'freckles': True, 'brow': '#4a2a14', 'iris': '#3a2a1a'}})
S['cast']['lily'].update({'facekit': {'lashes': True, 'iris': '#2f7a46', 'brow': '#7a4a1e'}})
S['cast']['twinA'].update({'facekit': {'freckles': True, 'brow': '#2a1a10', 'iris': '#4a3020'}})
S['cast']['twinB'].update({'facekit': {'freckles': True, 'brow': '#2a1a10', 'iris': '#4a3020'}})
S['cast']['rose'].update({'facekit': {'lashes': True, 'brow': '#a8a8a2', 'iris': '#4a6aa0', 'blush': False}})
S['cast']['henry'].update({'facekit': {'brow': '#5a4a3a', 'iris': '#3a4a6a'}})
S['cast']['henryg'].update({'facekit': {'brow': '#5a4a3a', 'iris': '#3a4a6a', 'blush': False}})

D = {   # shot: {char id: dict(face, look, talk, act=[[when, action, face, opts]])}
0: {'lily': dict(face='happy', look='cam', act=[['w:letter', 'hold', 'joy'], ['w:christmas', 'jump', 'excited']]),
    'twinA': dict(face='curious', act=[[0.0, 'lookaround'], ['w:everybody', 'clap', 'happy', {'look': 'lily'}], ['w:christmas', 'cheer', 'excited', {'look': 'cam'}]])},
1: {'max': dict(face='neutral', act=[['w:except', 'sigh', 'sad'], ['w:max', 'slump', 'sad']])},
2: {'lily': dict(face='curious', act=[['w:lily', 'jump', 'excited'], ['w:twins', 'hold', 'joy', {'look': 'twinA'}], ['w:dog', 'laugh', 'laugh', {'look': 'cam'}]]),
    'twinA': dict(face='neutral', look='lily', act=[['w:lily', 'clap', 'happy'], ['w:twins', 'fistpump', 'excited', {'look': 'cam'}], ['w:dog', 'laugh', 'giggle', {'look': 'twinB'}]]),
    'twinB': dict(face='bored', look='twinA', act=[['w:twins', 'cheer', 'excited', {'look': 'cam'}], ['w:dog', 'shrug', 'confused']])},
3: {'max': dict(face='curious', act=[[0.0, 'read'], ['w:pizza', 'read', 'shocked'], ['w:coupon', 'facepalm', 'grumpy']])},
4: {'max': dict(face='neutral', look='lily', act=[['w:weird', 'keep', 'curious'], ['w:rule', 'keep', 'worried', {'look': 'cam'}]]),
    'lily': dict(face='sneaky', look='max', act=[['w:town', 'hush', 'sneaky'], ['w:rule', 'keep', 'smug', {'look': 'cam'}]])},
5: {'lily': dict(face='sneaky', look='max', act=[[0.0, 'hush'], ['w:never', 'point', 'determined', {'look': MB}], ['w:midnight', 'keep', 'angry', {'look': 'max'}]]),
    'max': dict(face='curious', look='lily', act=[['w:mail', 'keep', 'worried', {'look': MB}], ['w:midnight', 'gasp', 'shocked']])},
6: {'max': dict(face='worried', look=MB, act=[[0.0, 'tremble'], ['w:writes', 'flinch', 'shocked'], ['w:back', 'handshead', 'terrified', {'look': 'cam'}]])},
7: {'henry': dict(face='determined', act=[[0.0, 'hold'], ['w:henry', 'keep', 'proud'], ['w:snowstorm', 'shiver', 'cold']])},
8: {'henry': dict(face='calm', act=[[0.0, 'read'], ['w:last', 'read', 'sad'], ['w:deliver', 'nod', 'determined', {'look': 'cam'}]])},
9: {'henry': dict(face='determined', act=[[0.0, 'shiver', 'cold']])},
10: {'twinA': dict(face='curious', look='cam', act=[[0.0, 'read'], ['w:answers', 'flinch', 'shocked', {'look': 'cam'}], ['w:shaky', 'tremble', 'scared']])},
11: {'max': dict(face='smug', look='lily', talk='q', act=[['w:that', 'hips', 'smug'], ['w:dumbest', 'laugh', 'laugh'], ['w:town', 'keep', 'smug', {'look': 'cam'}]]),
     'lily': dict(face='worried', look='max', act=[['w:dumbest', 'cross', 'grumpy'], ['w:town', 'shake', 'angry']])},
12: {'max': dict(face='sneaky', act=[[0.0, 'hold'], ['w:snuck', 'hush', 'sneaky']])},
13: {'max': dict(face='curious', look='cam', talk='q', act=[[0.0, 'read'], ['w:prove', 'hips', 'smug', {'look': 'cam'}], ['w:dog', 'present', 'joy']])},
14: {'max': dict(face='determined', look=MB, act=[['w:dropped', 'post'], ['w:nothing', 'lookaround', 'curious'], ['w:happened', 'hips', 'bored', {'look': 'cam'}]])},
15: {'max': dict(face='smug', talk='q', act=[[0.0, 'hips'], ['w:fake', 'shrug', 'smug']])},
16: {'max': dict(face='smug', act=[[0.0, 'hips'], ['w:flag', 'keep', 'surprised', {'look': MB}], ['w:went', 'flinch', 'shocked'], ['w:itself', 'gasp', 'terrified']])},
17: {'max': dict(face='scared', look=MB, act=[[0.0, 'tremble'], ['w:glowed', 'handshead', 'terrified']])},
18: {'max': dict(face='scared', look=[11, -59, 0.5], act=[[0.0, 'tremble'], ['w:walking', 'keep', 'terrified', {'look': [10, -62, 0.5]}], ['w:nobody', 'cower', 'terrified', {'look': 'cam'}]])},
19: {'max': dict(face='terrified', act=[[0.0, 'armsup', 'terrified'], ['w:boot', 'keep', 'shocked']])},
20: {'max': dict(face='terrified', look='lily', act=[[0.0, 'cower'], ['w:blanket', 'keep', 'scared', {'look': 'cam'}]]),
     'lily': dict(face='curious', look='max', act=[['w:found', 'hips', 'confused'], ['w:blanket', 'scratch', 'confused']])},
21: {'max': dict(face='scared', talk='q', act=[['w:lily', 'stop', 'scared'], ['w:haunted', 'handshead', 'terrified'], ['w:boot', 'slump', 'teary']])},
22: {'twinA': dict(face='nervous', look=MB, act=[[0.0, 'tremble', 'nervous']]),
     'twinB': dict(face='nervous', look='twinA', act=[[0.0, 'hold', 'nervous'], ['w:okay', 'keep', 'scared', {'look': MB}]]),
     'max': dict(face='determined', look=MB, act=[[0.0, 'cross'], ['w:okay', 'keep', 'smug', {'look': 'lily'}], ['w:twins', 'laugh', 'giggle', {'look': 'twinA'}]]),
     'lily': dict(face='determined', look=MB, act=[[0.0, 'hips'], ['w:sent', 'hush', 'giggle', {'look': 'max'}], ['w:first', 'laugh', 'laugh']])},
23: {'max': dict(face='curious', look=MB, act=[[0.0, 'peek'], ['w:letter', 'reach', 'surprised'], ['w:max', 'fistpump', 'excited', {'look': 'cam'}]])},
24: {'max': dict(face='surprised', look='cam', act=[[0.0, 'read'], ['w:real', 'read', 'shocked'], ['w:boot', 'read', 'giggle'], ['w:help', 'keep', 'curious', {'look': 'lily'}]]),
     'lily': dict(face='curious', look='max', act=[['w:real', 'gasp', 'shocked'], ['w:help', 'hug', 'worried']])},
25: {'henry': dict(face='sad', talk='q', act=[[0.0, 'hold'], ['w:finished', 'sigh', 'sad'], ['w:forty', 'slump', 'teary']])},
26: {'max': dict(face='curious', look='cam', act=[[0.0, 'read'], ['w:yellow', 'read', 'surprised'], ['w:frozen', 'shiver', 'cold'], ['w:1979', 'read', 'awe', {'look': 'cam'}]])},
27: {'max': dict(face='curious', act=[[0.0, 'read'], ['w:rose', 'keep', 'surprised', {'look': 'lily'}], ['w:street', 'nod', 'determined', {'look': PORCH}]]),
     'lily': dict(face='curious', look='max', act=[['w:rose', 'keep', 'surprised', {'look': 'max'}], ['w:14', 'point', 'determined', {'look': PORCH}]])},
28: {'rose': dict(face='grumpy', act=[['w:lady', 'cross', 'grumpy'], ['w:never', 'keep', 'bored'], ['w:smiles', 'slump', 'sad']])},
29: {'max': dict(face='nervous', look='rose', act=[['w:knocked', 'knock', 'nervous'], ['w:shaking', 'tremble', 'scared', {'look': 'cam'}], ['w:cold', 'shiver', 'cold']]),
     'rose': dict(face='grumpy', look='max', act=[['w:shaking', 'cross', 'grumpy'], ['w:cold', 'keep', 'curious']])},
30: {'rose': dict(face='calm', act=[[0.0, 'read'], ['w:letter', 'read', 'curious'], ['w:wide', 'gasp', 'shocked']]),
     'max': dict(face='nervous', look='rose', act=[[0.0, 'hold'], ['w:wide', 'keep', 'surprised']])},
31: {'rose': dict(face='teary', talk='q', act=[[0.0, 'read'], ['w:home', 'read', 'cry'], ['w:porch', 'cry', 'cry']])},
32: {'rose': dict(face='teary', look=PORCH, act=[[0.0, 'hold'], ['w:every', 'hug', 'teary', {'look': 'cam'}], ['w:forty', 'sigh', 'sad']])},
33: {'henryg': dict(face='calm', act=[[0.0, 'float'], ['w:appeared', 'float', 'happy']]),
     'rose': dict(face='teary', look='cam', act=[['w:mailman', 'keep', 'surprised', {'look': 'henryg'}], ['w:appeared', 'gasp', 'awe']]),
     'max': dict(face='scared', look='henryg', act=[['w:snow', 'tremble', 'scared'], ['w:mailman', 'flinch', 'shocked'], ['w:appeared', 'handshead', 'awe']]),
     'lily': dict(face='scared', look='henryg', act=[['w:mailman', 'gasp', 'shocked'], ['w:appeared', 'hug', 'awe']])},
34: {'henryg': dict(face='happy', talk='q', act=[['w:tipped', 'tiphat', 'happy'], ['w:delivery', 'float', 'proud'], ['w:complete', 'nod', 'love']])},
35: {'rose': dict(face='teary', look='henryg', act=[['w:smiled', 'hug', 'love'], ['w:remember', 'wave', 'joy']])},
36: {'henryg': dict(face='love', look='rose', act=[[0.0, 'wave'], ['w:faded', 'keep', 'happy', {'look': 'cam'}], ['w:snowflakes', 'float', 'love'], ['w:porch', 'keep', 'happy', {'look': PORCH}]]),
     'rose': dict(face='love', look='henryg', act=[[0.0, 'hug'], ['w:porch', 'keep', 'teary', {'look': PORCH}], ['w:off', 'nod', 'love']]),
     'max': dict(face='awe', look='henryg', act=[['w:faded', 'keep', 'awe'], ['w:porch', 'keep', 'surprised', {'look': PORCH}], ['w:off', 'hug', 'love', {'look': 'rose'}]]),
     'lily': dict(face='awe', look='henryg', act=[['w:faded', 'hug', 'teary'], ['w:snowflakes', 'keep', 'love'], ['w:porch', 'keep', 'surprised', {'look': PORCH}], ['w:off', 'keep', 'love', {'look': 'max'}]])},
37: {'max': dict(face='curious', look='cam', act=[[0.0, 'read'], ['w:letter', 'jump', 'excited', {'look': 'cam'}], ['w:christmas', 'cheer', 'joy']])},
38: {'max': dict(face='love', talk='q', act=[[0.0, 'read'], ['w:max', 'read', 'happy'], ['w:check', 'lookaround', 'curious'], ['w:porch', 'flinch', 'surprised']])},
39: {'max': dict(face='surprised', look=BOX, act=[[0.0, 'gasp', 'awe'], ['w:puppy', 'jump', 'excited'], ['w:boot', 'laugh', 'laugh', {'look': 'lily'}]]),
     'lily': dict(face='surprised', look=BOX, act=[['w:puppy', 'clap', 'joy'], ['w:box', 'keep', 'happy', {'look': 'max'}], ['w:boot', 'laugh', 'laugh']])},
40: {'max': dict(face='love', look=[17.5, -11, 1], act=[[0.0, 'hug'], ['w:named', 'keep', 'proud', {'look': 'cam'}], ['w:henry', 'nod', 'joy']])},
41: {'max': dict(face='curious', act=[['w:here', 'present', 'happy'], ['w:question', 'keep', 'sneaky']]),
     'lily': dict(face='happy', look='max', act=[['w:my', 'think', 'thinking', {'look': 'cam'}]]),
     'twinA': dict(face='curious', look='twinB', act=[['w:here', 'scratch', 'confused', {'look': 'cam'}]]),
     'twinB': dict(face='happy', act=[[0.0, 'hips', 'proud'], ['w:question', 'keep', 'curious', {'look': 'twinA'}]])},
42: {'max': dict(face='curious', act=[[0.0, 'think'], ['w:midnight', 'keep', 'sneaky'], ['w:what', 'point', 'excited'], ['w:ask', 'keep', 'joy']])},
}
HELD = {0: ['lily'], 2: ['lily'], 3: ['max'], 7: ['henry'], 8: ['henry'], 10: ['twinA'], 12: ['max'], 13: ['max'], 14: ['max'], 24: ['max'], 26: ['max'],
        27: ['max'], 30: ['rose'], 31: ['rose'], 37: ['max'], 38: ['max']}
DROP_GROUND = (3, 8, 13, 26, 30, 37)   # the letter is in the hand now
MOVE = {22: {'max': (3.4, -40), 'lily': (0.4, -41)}, 30: {'max': (14.3, 37.4)}, 39: {'max': (15.2, -15.3), 'lily': (11.9, -15.9)},
        41: {'max': (8.6, -66), 'lily': (5.4, -66.8), 'twinA': (3.2, -62), 'twinB': (10.6, -62.5)}}   # mailbox01 v1: both stood outside the frame (only an arm at the edge)
for i, mv in MOVE.items():
    for c in S['shots'][i]['chars']:
        if c['id'] in mv: c['x'], c['y'] = mv[c['id']]
for i, sh in enumerate(S['shots']):
    if i in DROP_GROUND: sh['props'] = [p for p in sh.get('props', []) if p.get('type') != 'letter']
    for c in sh.get('chars', []):
        if c['id'] in HELD.get(i, []): c['prop'] = 'letter'
for i, sh in enumerate(S['shots']):
    d = D.get(i, {})
    for c in sh.get('chars', []):
        dd = d.get(c['id'])
        if not dd: continue
        for k in ('act', 'face', 'look', 'talk', 'faceAt'): c.pop(k, None)
        c.update(dd)
        if c.get('pose') not in ('walk', 'run'): c['pose'] = 'idle'
json.dump(S, open(P, 'w'), indent=1)
print('directed', sum(len(v) for v in D.values()), 'character performances')
