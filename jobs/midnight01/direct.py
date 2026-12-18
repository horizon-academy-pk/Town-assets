import json, os
B = lambda k: k/2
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

shots=[]
def add(a,b,label,cam,chars,sfx=[],**opts):
 shots.append(dict(k=(a,b),label=label,cam=cam,chars=chars,sfx=sfx,allowFloor=True,**opts))
def av(name,xy,acts,**kw):
 return P(name,xy,acts[0][2],acts,rz='cam',look='cam',**kw)
def cam(xy,d=8,h=5,z=3.55,x=-1.6,l=22):
 a,b=xy
 return C((a+x,b+d,h),(a-x*.4,b+d*.85,h-.4),(a,b,z),None,l,'med' if d<10 else 'wide')
def dance(name,xy,slug,face='joy',speed=1):
 return av(name,xy,[[0,'dance',face,dict(slug=slug,speed=speed)]])
G=(-1.0,-.6)
add(0,2,'Leo',C((-12,17,8),(-9,14,6),(-2.6,1.2,3),None,21,'wide'),[av('leo',LEO,[[0,'read','sneaky'],[.55,'present','smug']],prop='phone',propShow='always')],['pop:0.22@0.46'])
add(2,4,'Leo',dict(ecu(LEO,d=6.4),whipOut=W_OUT),[av('leo',LEO,[[0,'hush','wink'],[.62,'nod','happy']])])
add(4,6,'Mom',dict(ecu(MOM,d=6.6)),[av('mom',MOM,[[0,'gasp','shocked'],[.43,'shake','angry']])],['whoosh:0.25@0'])
add(6,8,'Mom',cam(MOM,10.7,4,3.2,2),[av('mom',MOM,[[0,'point','angry'],[.6,'cross','grumpy']])])
add(8,10,'Dad',ecu(DAD,d=6.3),[av('dad',DAD,[[0,'think','thinking'],[.52,'nod','smug']])])
add(10,12,'Dad',cam(DAD,11,3.8,3,-2,20),[dance('dad',DAD,'robot_dance','joy',1.15)])
add(12,14,'Mia',cam(MIA,8.2,5,3.8),[av('mia',MIA,[[0,'laugh','laugh'],[.58,'selfie','wink']],prop='phone')])
add(14,16,'Mia',cam(MIA,7,5,4.12,1.8),[av('mia',MIA,[[0,'selfie','troll'],[.5,'selfie','smug']],prop='phone',propShow='always')],['camera_shutter:0.35@0.48'])
add(16,18,'Grandpa',cam(GPA,11,4.4,3.15),[av('grandpa',GPA,[[0,'cross','grumpy'],[.52,'think','thinking']],sit=True,z=.3)])
add(18,20,'Grandpa',ecu(GPA,z=3.85,d=7.2),[av('grandpa',GPA,[[0,'shake','confused'],[.55,'keep','smug']],sit=True,z=.3)])
add(20,22,'Grandpa',cam(G,8,5.1,3.7),[av('grandpa',G,[[0,'read','thinking'],[.58,'present','wink']],prop='phone',propShow='always')])
add(22,24,'Grandpa',cam(G,9,3.2,3.55,2.1),[av('grandpa',G,[[0,'phoneup','excited'],[.52,'cheer','joy']],prop='phone',propShow='always')],['pop:0.3@0'])
add(24,28,'Grandpa',cam(G,11,3.6,2.9,-3,21),[dance('grandpa',G,'electro_shuffle')],['whoosh:0.3@0'])
add(28,32,'Grandpa',cam(G,10,5,3,3.3,20),[dance('grandpa',G,'hype_dance','laugh')])
add(32,35,'Mom & Dad',C((-2,11,4),(2,10,4.6),(0,-1,3),None,18,'wide'),[dance('mom',(-2.25,-1),'floss_dance'),dance('dad',(2.25,-1),'fist_pump_house_jack_dance')])
add(35,38,'Party time',C((2,16,6),(-2,15,5),(0,0,2.8),None,18,'wide'),[dance('grandpa',(0,1),'late_night_shuffle'),dance('mia',(-4.1,-1),'victory_dance'),dance('dad',(4.1,-1),'robot_dance')])
add(38,40,'Leo',ecu(LEO,d=6.2),[av('leo',LEO,[[0,'gasp','shocked'],[.5,'keep','deadpan']])],['crickets:0.25@0.2'])
out, durs = [], []
for s in shots:
    k0, k1 = s.pop('k'); t0 = 0.0 if k0 == 0 else B(k0); d = round(B(k1)-t0, 3)
    s.setdefault('props', []); s['sfx'] = [x for x in s.get('sfx', []) if ':0.0@' not in x]
    s['dur'] = d; s['line'] = ''; s['caption'] = False; s.setdefault('look', 'pov_warm')
    s['midnightMix'] = True; s['beatDrop'] = 24 <= k0 < 38
    out.append(s); durs.append(d)
durs[-1] = round(20-sum(durs[:-1]), 3); out[-1]['dur'] = durs[-1]   # end exactly with the sound
story = {'title': 'One Beat at Midnight', 'slug': 'midnight01', 'fps': 24, 'size': [450, 800], 'samples': 3, 'gpuSamples': 32,
         'set': 'pov_home', 'look': 'pov_warm', 'cast': CAST, 'shots': out, 'kind': 'pov',
         'musicFile': 'midnight.mp3', 'musicStart': 0.0, 'musicVol': 0.8, 'sfxVol': 0.3, 'fadeOut': 0.3, 'lufs': -14, 'camPace': 1.0,
         'povText': {'lines': ['POV: One beat', 'at midnight'], 'hot': [], 'hotAt': 99, 'y': 300}}
json.dump(story, open(f'{D}/midnight01.json', 'w'), indent=1); json.dump(durs, open(f'{D}/durs.json', 'w'))
print(len(out), 'shots', round(sum(durs), 2), 's')
