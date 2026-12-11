# wifi01 'No Signal Today' - In This Town POV Short #1 (Dec 11 2026). Writes wifi01.json + durs.json.
# Song: music/no_signal_today.mp3 (user, Flow Music). 103.4 bpm, beat k at 0.215 + 0.5803 k, drop on k 24 = 14.14 s.
import json, os
B = lambda k: 0.215 + 0.5803*k
SEAT = {'dad': -4.35, 'leo': -1.45, 'sis': 1.45, 'mom': 4.35}; SY = -6.0; SZ = 0.3; HZ = -0.4   # HZ: seated heads sit ~0.9 lower than standing ones
CAST = {
    'leo': {'avatar': 'pov_kid', 'facekit': {'iris': '#3a7ad0', 'freckles': True}},
    'dad': {'avatar': 'pov_dad', 'facekit': {'iris': '#5a3a20', 'brow': '#1a1410'}},
    'mom': {'avatar': 'pov_mom', 'facekit': {'iris': '#3a8a6a', 'lashes': True}},
    'sis': {'avatar': 'pov_sister', 'facekit': {'iris': '#6a4a2a', 'lashes': True, 'freckles': True}},
}
def ch(i, face, act, **k):
    e = {'id': i, 'cast': i, 'x': SEAT[i], 'y': SY, 'z': SZ, 'sit': True, 'face': face, 'act': act}
    e.update(k); return e
def phone(i, face, act, **k):   # looking down at a glowing phone (held up at the chest: 'read' at 0, later beats only change face/look)
    return ch(i, face, [[0.0, 'read', face]]+act, prop='phone', propShow='always', look=[SEAT[i]+0.3, SY+1.4, 2.6], **k)
def close(i, push=0.9):   # Dec 11: wide-lens close-up from above the seated face (lap falls out of the bottom)
    x = SEAT[i] if isinstance(i, str) else i
    return {'p0': [x+1.0, SY+6.6, 4.3], 'p1': [x+0.5, SY+6.6-push, 4.35], 'l0': [x, SY, 4.55], 'l1': [x, SY, 4.6], 'lens': 24, 'ease': 'out', 'size': 'close', 'dist': 1.0}
def wide(scale=1.0, dx=0.0):   # high front wide over the coffee table: all four + window + rain/sun
    return {'p0': [2.5+dx, SY+17*scale, 9.5], 'p1': [1.5+dx, SY+15*scale, 9.0], 'l0': [0, SY, 2.9], 'l1': [0, SY, 3.0], 'lens': 18, 'ease': 'inout', 'size': 'wide', 'dist': 1.0}
def tw(j):   # look toward a partner but cheated to the lens (faces stay 3/4, never profile/back)
    return [SEAT[j], SY+6.0, 4.4]
def all4(fn):
    return [fn(i) for i in ('dad', 'leo', 'sis', 'mom')]

cold, warm = 'pov_cold', 'pov_warm'
CARDS = [{'type': 'box', 'sx': 0.7, 'sy': 1.0, 'sz': 0.04, 'x': -1.4+0.9*k, 'y': -0.3+0.2*(k % 2), 'z': 1.8, 'c': ['#f4f2ec', '#e83a3a'][k % 2]} for k in range(4)] + \
        [{'type': 'box', 'sx': 0.55, 'sy': 0.55, 'sz': 0.75, 'x': x, 'y': y, 'z': 2.15, 'c': c} for x, y, c in ((-2.6, 0.9, '#ffffff'), (2.4, 0.7, '#f0c040'), (2.9, -0.8, '#7ad0f0'))]
shots = [
 # ---------- mood A: rainy grey afternoon, four phones, nobody talks ----------
 dict(k=(0, 4), look=cold, allowFloor=True, cam=wide(), sfx=['rain_window:0.6@0', 'thunder:0.5@1.2'],
      chars=[phone('dad', 'bored', [[1.2, 'keep', 'sleepy']]), phone('leo', 'sad', [[0.9, 'sigh', 'bored']]),
             phone('sis', 'smug', [[1.6, 'keep', 'giggle']]), phone('mom', 'neutral', [[1.0, 'keep', 'bored']])]),
 dict(k=(4, 7), look=cold, cam=close('leo'),
      chars=[phone('leo', 'bored', [[0.7, 'keep', 'sad'], [1.3, 'sigh', 'sad']]), phone('dad', 'bored', [[0.8, 'keep', 'sleepy']]), phone('sis', 'smug', [[1.0, 'keep', 'giggle']])]),
 dict(k=(7, 10), look=cold, cam={'preset': 'MEDIUM_PUSH', 'at': [SEAT['dad'], SY, HZ], 'yaw': 180},
      chars=[phone('dad', 'sleepy', [[0.5, 'keep', 'bored'], [1.1, 'scratch', 'sleepy']]), phone('leo', 'bored', [[0.9, 'keep', 'sad']])]),
 dict(k=(10, 13), look=cold, cam={'preset': 'MEDIUM_PUSH', 'at': [3.0, SY, HZ], 'yaw': 180},
      chars=[ch('mom', 'hopeful' if False else 'happy', [[0.0, 'keep', 'happy', {'look': tw('sis')}], [0.45, 'wave', 'happy', {'look': tw('sis')}], [1.3, 'keep', 'worried', {'look': tw('sis')}]], prop='phone'),
             phone('sis', 'smug', [[0.6, 'keep', 'bored'], [1.1, 'shrug', 'bored']])]),
 dict(k=(13, 16), look=cold, cam=close('mom'),
      chars=[ch('mom', 'sad', [[0.3, 'sigh', 'sad', {'look': 'cam'}], [1.1, 'keep', 'teary', {'look': [SEAT['mom']-0.5, SY+3, 2.8]}]]), phone('sis', 'bored', [[0.8, 'keep', 'smug']])]),
 dict(k=(16, 19), look=cold, allowFloor=True, cam={'preset': 'WIDE_GROUP_DOLLY', 'at': [0, SY, HZ], 'yaw': 180, 'scale': 0.75}, sfx=['thunder:0.4@0.6'],
      chars=all4(lambda i: phone(i, {'dad': 'sleepy', 'leo': 'sad', 'sis': 'bored', 'mom': 'sad'}[i], [[0.5+0.2*'dlsm'.index(i[0]), 'keep', {'dad': 'bored', 'leo': 'bored', 'sis': 'smug', 'mom': 'teary'}[i]]]))),
 dict(k=(19, 21), look=cold, insert=True, routerRed=0.45, cam={'p0': [7.0, -1.6, 4.6], 'p1': [7.7, -2.7, 4.1], 'l0': [9.6, -6.4, 3.0], 'l1': [9.6, -6.4, 2.95], 'lens': 30, 'fstop': 2.8, 'dist': 1.0, 'hand': 0.04}, sfx=['phonedie@0.45'], chars=[]),
 dict(k=(21, 24), look=cold, routerRed=-1, cam={'preset': 'TWO_SHOT_ORBIT', 'at': [0, SY, HZ], 'yaw': 180, 'scale': 1.25},
      chars=all4(lambda i: ch(i, 'confused', [[0.0, 'hold', 'confused'], [0.55, 'keep', 'shocked', {'look': 'cam'}],
                                             [1.05, 'gasp', 'gasp', {'look': tw({'dad': 'leo', 'leo': 'dad', 'sis': 'mom', 'mom': 'sis'}[i])}]],
                                 prop='phone', propUntil=0.5))),
 # ---------- DROP (14.14 s): the sun comes out, cards come out ----------
 dict(k=(24, 28), look=warm, routerRed=-1, allowFloor=True, cam=wide(), props=CARDS[4:], sfx=['crowd_cheer:0.2@1.3'],
      chars=[ch('dad', 'excited', [[0.2, 'armsup', 'excited'], [1.4, 'present', 'smug']], prop='cards', propShow='always'),
             ch('leo', 'surprised', [[0.35, 'keep', 'joy', {'look': tw('dad')}], [1.2, 'clap', 'excited', {'look': tw('dad')}]]),
             ch('sis', 'surprised', [[0.5, 'keep', 'excited', {'look': tw('dad')}], [1.5, 'cheer', 'joy']]),
             ch('mom', 'surprised', [[0.4, 'keep', 'laugh', {'look': tw('dad')}], [1.3, 'clap', 'happy', {'look': tw('dad')}]])]),
 dict(k=(28, 30), look=warm, insert=True, routerRed=-1, props=CARDS, cam={'preset': 'TOPDOWN_DESCEND', 'at': [0, 0], 'yaw': 180}, sfx=['pop:0.5@0.1'], chars=[]),
 dict(k=(30, 33), look=warm, routerRed=-1, props=CARDS, cam=close('leo'),
      chars=[ch('leo', 'joy', [[0.0, 'hold', 'joy'], [0.8, 'keep', 'laugh', {'look': tw('sis')}]], prop='cards', propShow='always'),
             ch('sis', 'happy', [[0.5, 'laugh', 'laugh', {'look': tw('leo')}]]), ch('dad', 'smug', [[0.7, 'keep', 'happy', {'look': tw('leo')}]])]),
 dict(k=(33, 36), look=warm, routerRed=-1, props=CARDS, cam={'preset': 'MEDIUM_PUSH', 'at': [3.0, SY, HZ], 'yaw': 180},
      chars=[ch('sis', 'giggle', [[0.2, 'laugh', 'laugh', {'look': tw('mom')}], [1.2, 'keep', 'joy', {'look': 'cam'}]], prop='cards', propShow='always'),
             ch('mom', 'happy', [[0.4, 'clap', 'laugh', {'look': tw('sis')}], [1.3, 'keep', 'love', {'look': tw('sis')}]])]),
 dict(k=(36, 40), look=warm, routerRed=-1, props=CARDS, allowFloor=True, cam={'preset': 'WIDE_GROUP_DOLLY', 'at': [0, SY, HZ], 'yaw': 180, 'scale': 0.75},
      chars=[ch('dad', 'thinking', [[0.3, 'think', 'thinking'], [1.5, 'keep', 'smug']], prop='cards', propShow='always'),
             ch('leo', 'curious', [[0.5, 'keep', 'sneaky', {'look': tw('dad')}], [1.6, 'hush', 'sneaky', {'look': 'cam'}]], prop='cards', propShow='always'),
             ch('sis', 'happy', [[0.6, 'keep', 'giggle', {'look': tw('leo')}], [1.7, 'laugh', 'laugh']], prop='cards', propShow='always'),
             ch('mom', 'happy', [[0.8, 'keep', 'curious', {'look': tw('dad')}], [1.8, 'keep', 'happy', {'look': 'cam'}]], prop='cards', propShow='always')]),
 dict(k=(40, 43), look=warm, routerRed=-1, props=CARDS, cam={'preset': 'MEDIUM_PUSH', 'at': [SEAT['dad'], SY, HZ], 'yaw': 180},
      chars=[ch('dad', 'smug', [[0.2, 'present', 'evil'], [1.1, 'hips', 'proud', {'look': tw('leo')}]], prop='cards', propShow='always'),
             ch('leo', 'nervous', [[0.6, 'keep', 'worried', {'look': tw('dad')}]])]),
 dict(k=(43, 46), look=warm, routerRed=-1, props=CARDS, cam=close('leo'), sfx=['boing@0.55'],
      chars=[ch('leo', 'sneaky', [[0.0, 'keep', 'smug', {'look': tw('dad')}], [0.5, 'present', 'excited', {'look': tw('dad')}], [1.0, 'fistpump', 'excited']], prop='cards', propShow='always'),
             ch('dad', 'smug', [[0.7, 'keep', 'shocked', {'look': tw('leo')}]])]),
 dict(k=(46, 49), look=warm, routerRed=-1, props=CARDS, punch=True, cam={'preset': 'MEDIUM_PUSH', 'at': [SEAT['dad'], SY, HZ], 'yaw': 180, 'scale': 0.9}, sfx=['whistle_fall:0.6@0.2', 'rimshot:0.5@1.0'],
      chars=[ch('dad', 'shocked', [[0.15, 'handshead', 'panic'], [1.0, 'keep', 'cry', {'look': 'cam'}]]), ch('leo', 'excited', [[0.5, 'cheer', 'joy']])]),
 dict(k=(49, 52), look=warm, routerRed=-1, props=CARDS, cam={'preset': 'MEDIUM_PUSH', 'at': [3.0, SY, HZ], 'yaw': 180}, sfx=['kid_laugh:0.5@0.2'],
      chars=[ch('sis', 'laugh', [[0.0, 'laugh', 'laugh', {'look': tw('dad')}], [1.1, 'keep', 'giggle', {'look': tw('mom')}]]),
             ch('mom', 'laugh', [[0.2, 'facepalm', 'laugh'], [1.2, 'keep', 'love', {'look': tw('dad')}]])]),
 dict(k=(52, 56), look=warm, routerRed=-1, props=CARDS, allowFloor=True, cam=wide(1.05, -1.0), sfx=['crowd_cheer:0.2@0.3'],
      chars=[ch('dad', 'cry', [[0.3, 'keep', 'laugh', {'look': tw('leo')}], [1.4, 'hug', 'love', {'look': tw('leo')}]]),
             ch('leo', 'joy', [[0.2, 'laugh', 'laugh', {'look': tw('dad')}], [1.6, 'keep', 'joy', {'look': 'cam'}]]),
             ch('sis', 'laugh', [[0.4, 'cheer', 'joy'], [1.7, 'keep', 'happy', {'look': tw('mom')}]]),
             ch('mom', 'love', [[0.5, 'clap', 'laugh'], [1.8, 'keep', 'happy', {'look': tw('dad')}]])]),
]
out = []; durs = []
for s in shots:   # close-ups: only the hero is a framing subject; neighbours are background, and the scan may not move the camera
    if s['cam'].get('size') == 'close':
        s['noFix'] = True; hero = min(s['chars'], key=lambda c: abs(c['x']-s['cam']['l0'][0]))
        for c in s['chars']:
            if c is not hero: c['bg'] = True
for s in shots:
    k0, k1 = s.pop('k'); t0 = 0.0 if k0 == 0 else B(k0); t1 = B(k1); d = round(t1-t0, 3)
    s.setdefault('props', []); s.setdefault('sfx', []); s['dur'] = d; s['line'] = ''; s['caption'] = False
    if s['look'] == cold and 'rain_window' not in str(s['sfx']): s['sfx'].append('rain_window:0.35@0')
    out.append(s); durs.append(d)
durs[-1] = round(durs[-1]+1.3, 3); out[-1]['dur'] = durs[-1]
story = {'title': 'No Signal Today', 'slug': 'wifi01', 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 32,
         'set': 'pov_living', 'look': 'pov_cold', 'cast': CAST, 'shots': out, 'kind': 'pov',
         'musicFile': 'song.mp3', 'musicStart': 0.0, 'musicVol': 0.8, 'sfxVol': 0.22, 'fadeOut': 1.4, 'lufs': -14, 'camPace': 1.0,
         'povText': {'lines': ['POV: the WiFi died and we', 'finally became a family'], 'hot': ['finally', 'family'], 'hotAt': B(24), 'y': 330}}
d = os.path.dirname(os.path.abspath(__file__))
json.dump(story, open(f'{d}/wifi01.json', 'w'), indent=1); json.dump(durs, open(f'{d}/durs.json', 'w'))
print(len(out), 'shots', round(sum(durs), 2), 's')
