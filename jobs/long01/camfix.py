# Dec 17 v2 shot fixes (exec'd by direct.py after extend(); DURS final)
for _i, _w, _p in [(4, 'coach', 'jake'), (9, 'coach', 'jake'), (19, 'sam', 'leo'), (45, 'leo', 'grandpa'), (32, 'grandpa', None), (46, 'grandpa', 'leo'),
                   (53, 'leo', 'jake'), (54, 'jake', 'leo'), (80, 'blake', 'leo'), (81, 'leo', 'blake')]:
    SPKCAM(_i, _w, frame_with=_p, dist={80: 9.5, 81: 11.0}.get(_i, 7.5), lens={80: 24, 81: 22}.get(_i, 26))
shots[81]['cam']['size'] = 'wide'
# team pick: over Jake's shoulder onto the line (faces), then Leo alone in the middle with the new team on the right
shots[5]['cam'] = C((19.0, -53.0, 5.6), (18.5, -57.0, 5.4), (2.0, -50.0, 3.6), (4.0, -58.0, 3.4), 24, 'wide')
shots[6]['cam'] = C((9.5, -46.0, 5.4), (8.5, -47.5, 5.2), (4.0, -58.0, 3.4), (3.5, -57.5, 3.4), 22, 'wide')
# living-room practice: Leo faces the window (north), Grandpa behind him; 3/4 from the north-east shows Leo's face AND the hand-behind
for _i in (35, 36):
    for _c in shots[_i]['chars']: _c['rz'] = [-1.0, 12.0]
shots[35]['cam'] = C((9.0, 7.0, 5.6), (8.2, 6.2, 5.3), (-1.0, -1.2, 3.4), None, 20, 'wide')
shots[36]['cam'] = C((7.5, 2.0, 5.2), (5.0, 6.0, 5.0), (-1.0, -1.2, 3.4), (-1.0, -0.8, 3.4), 22, 'wide')
# handoffs seen FROM BEHIND (user: 'peeche se khilari aata, aage Leo pehle hi daudne lagta'): camera trails the giver, Leo starts ahead
def BEHIND(i, giver, recv, side=3.2, h=5.4, back=7.0):
    sh = shots[i]; g = _ch(sh, giver); r = _ch(sh, recv); Dd = DURS[i]
    gx0, gy0, *_ = _O.travel(g, 0.0); rx0, ry0, *_ = _O.travel(r, 0.0); rx1, ry1, *_ = _O.travel(r, Dd)
    dx, dy = rx0-gx0, ry0-gy0; L_ = math.hypot(dx, dy) or 1; dx, dy = dx/L_, dy/L_; nx, ny = dy, -dx   # outward (right of the runner)
    sh['cam'] = C((gx0-dx*back+nx*side, gy0-dy*back+ny*side, h), (rx1-dx*(back+5)+nx*side, ry1-dy*(back+5)+ny*side, h),
                  ((rx0+gx0)/2+dx*2, (ry0+gy0)/2+dy*2, 3.0), (rx1+dx*2, ry1+dy*2, 3.0), 24, 'med', ease='linear')
    sh['noPace'] = True
BEHIND(41, 'jake', 'leo', side=3.0, h=10.0, back=8.0); BEHIND(64, 'jake', 'leo', side=3.0, h=10.0, back=8.0)
# race: 7B pulls ahead, seen beside Ash with 7B's runner in frame
_c = TRK(A, 30, 11.5, DURS[57], side=-12.0, h=4.5, ahead=8, lens=22, size='wide', lead=5); _c.pop('_trk', None); _c.pop('noPace', None); shots[57]['cam'] = _c; shots[57]['noPace'] = True
# photo finish: side-on at the line, a little high so both heads read
shots[72]['cam'] = C((FIN+3.2, -67.5, 7.0), (FIN+2.8, -67.0, 7.0), (FIN, -52.5, 3.0), None, 26, 'wide')
shots[72]['fx'] = [{'type': 'flash', 't': 0.38}]; shots[72]['freeze'] = dict(shots[72]['freeze'], t=0.42)
# 'that's my son': start close on Mom, not on the crowd
shots[79]['cam'] = C((MOM[0]+4.5, R0Y+11.0, R0Z+5.4), (MOM[0]+2.4, R0Y+7.8, R0Z+4.8), (MOM[0], R0Y, R0Z+4.2), (MOM[0], R0Y, R0Z+4.4), 26, 'med')

# Sam rides and shouts FORWARD (at the camera that leads them), not sideways at Leo
for _i in (14, 16):
    _e = _ch(shots[_i], 'sam')
    for b in _e['act']:
        if len(b) > 3 and isinstance(b[3], dict): b[3].pop('look', None)
    _e.pop('look', None)
_c16 = shots[16]['cam']; _c16['l0'][0] = 0.3; _c16['l1'][0] = 0.3; _c16['lens'] = 20
_c16['p0'][0] = max(_c16['p0'][0], -1.0); _c16['p1'][0] = max(_c16['p1'][0], -1.0)
# runner shouting: camera ahead of him, a little to the outside, looking back at his face
def FRONT(i, who, ahead=7.0, side=4.0, h=4.6, lens=24):
    sh = shots[i]; e = _ch(sh, who); Dd = DURS[i]; P_ = []
    for t in (0.0, Dd):
        x, y, mv, k, d = _O.travel(e, t); L_ = math.hypot(d[0], d[1]) or 1; dx, dy = d[0]/L_, d[1]/L_; P_.append((x, y, dx, dy))
    (x0, y0, dx, dy), (x1, y1, _, _) = P_; nx, ny = dy, -dx
    sh['cam'] = C((x0+dx*ahead+nx*side, y0+dy*ahead+ny*side, h), (x1+dx*ahead+nx*side, y1+dy*ahead+ny*side, h), (x0, y0, 4.2), (x1, y1, 4.2), lens, 'med', ease='linear'); sh['noPace'] = True
FRONT(63, 'jake')
# start line: a real WIDE (both teams + coach)
shots[55]['cam'] = C((46.0, -62.0, 3.4), (45.0, -61.0, 3.6), (31.0, -50.0, 3.0), None, 22, 'wide')
# 'told you': Jake runs into Leo, seen from the south-east
shots[77]['cam'] = C((69.0, -63.0, 5.4), (68.0, -62.0, 5.2), (57.0, -54.5, 4.0), None, 24, 'med')
# Blake walks up: over Leo's shoulder onto Blake's face
shots[80]['cam'] = C((57.5, -59.5, 5.8), (58.2, -58.6, 5.6), (64.0, -47.7, 4.4), (64.0, -47.9, 4.4), 26, 'med')
# animatic v2 review fixes
_c = shots[15]['cam']; _c['p0'][0] = 15.5; _c['p1'][0] = 15.5; _c['p0'][2] = _c['p1'][2] = 4.2          # was passing through a blue mailbox at x 13
_c = shots[17]['cam']; _c['p0'][0] = 3.4; _c['p1'][0] = 3.6; _c['p0'][2] = 3.2; _c['p1'][2] = 3.4          # the bin no longer fills half the frame
shots[19]['cam'] = C((14.5, BIN[1]+9.5, 5.6), (14.0, BIN[1]+8.6, 5.4), (8.0, BIN[1]+1.0, 2.2), None, 22, 'med')   # Sam's face + Leo on the ground, bin behind
shots[46]['cam'] = C((9.2, -8.4, 5.4), (8.8, -8.1, 5.3), (2.0, -2.2, 4.3), None, 26, 'med')                 # over Leo's shoulder onto Grandpa's face
shots[80]['cam'] = C((55.5, -62.5, 7.0), (56.2, -61.6, 6.8), (64.0, -47.7, 4.4), (64.0, -47.9, 4.4), 26, 'med')   # Leo's head was filling the frame
# v2b review
_c = shots[15]['cam']; _c['p1'][1] = max(_c['p1'][1], -14.0); _c['l1'][1] = max(_c['l1'][1], -12.0)
shots[17]['cam'] = C((13.5, BIN[1]-8.0, 3.6), (13.2, BIN[1]-6.5, 3.6), (8.0, y17-6, 3.8), (9.0, BIN[1]+4, 3.6), 22, 'med', ease='linear'); shots[17]['noPace'] = True
_c = shots[19]['cam']; _c['p0'][0] = 16.5; _c['p1'][0] = 16.0
shots[46]['chars'] = [c for c in shots[46]['chars'] if c.get('id') != 'leo']   # Leo's point of view onto Grandpa
shots[46]['cam'] = C((6.0, -6.3, 4.8), (5.5, -5.8, 4.7), (2.0, -2.2, 4.3), None, 28, 'med')
shots[19]['cam'] = C((15.5, -44.5, 6.6), (14.8, -43.8, 6.3), (8.0, -36.4, 2.4), None, 22, 'med')
shots[46]['cam'] = C((6.6, -6.9, 5.0), (6.1, -6.4, 4.9), (2.0, -2.2, 3.9), None, 26, 'med')
shots[46]['cam'] = C((6.8, -7.1, 5.2), (6.3, -6.6, 5.1), (2.0, -2.2, 4.8), None, 22, 'med')
# v2c: the lamp + bin sit right by the gag spot -> look from the road side
shots[17]['cam'] = C((-1.0, BIN[1]-9.0, 4.2), (-0.5, BIN[1]-8.0, 4.2), (7.5, BIN[1]+8.0, 3.5), (8.5, BIN[1]+5.0, 3.2), 22, 'med', ease='linear')
_s = _ch(shots[19], 'sam'); _s['x'], _s['y'] = 12.5, -38.5; _s['rz'] = [10.0, -36.0]
for b in _s['act']:
    if len(b) > 3 and isinstance(b[3], dict) and 'look' in b[3]: b[3]['look'] = [10.0, -36.0, 0.5] if b[1] != 'point' else [10.0, -50.0, 1.0]
shots[19]['cam'] = C((2.0, -33.0, 6.5), (2.6, -33.6, 6.2), (11.0, -37.0, 3.3), None, 22, 'med')
_s = _ch(shots[19], 'sam'); _s['x'], _s['y'] = 13.0, -32.5; _s['rz'] = [10.0, -36.0]
shots[19]['cam'] = C((2.0, -31.0, 6.3), (2.6, -31.6, 6.0), (11.2, -34.5, 3.3), None, 22, 'med')
