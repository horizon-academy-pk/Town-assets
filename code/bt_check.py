# bt_check.py - automatic pre-render director's check for a story.json (pure python, runs in ~1 s, no Blender).
# usage: python3 -I bt_check.py <story.json> [--map map.jpg] [--shots 3,7]
# Simulates every shot at 5 moments with the SAME camera/orientation maths as bt_render (bt_orient) and reports:
#   ERROR  camera inside a house / tree line / car / lamp / character, head cut off, character out of frame,
#          face hidden (back to camera) on a standing character, bodies overlapping, a walk path through someone
#   ("insert": true on a shot = deliberate prop close-up, no character needed)
#   WARN   caption over a face, view blocked by a car/tree/lamp, character too tiny / too close, empty shot,
#          walking away from the camera all shot, static camera, a walk that never arrives
#   FIXED  what the renderer corrects by itself (clamped rz, walk pose added, walk-in-place -> idle)
# --map draws a top-down sheet (camera frustum, characters with facing arrows, paths, obstacles) to eyeball staging.
# Exit code 1 when any ERROR is left: fix the json (never render with errors).
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt_orient as O
import bt_cam
import bt_act   # acting plan + lint (shared with bt_render)

SPREAD = ('cheer', 'scared', 'holdbreath', 'cower', 'shrug', 'point', 'dance')
CHAR_H = 5.1

# ---------------- set obstacles: (name, x, y, r, h) circles + forbidden-camera test ----------------
def obstacles(set_name):
    ob = []
    if set_name == 'elm_street':
        for (x, y) in ((-6.5, -30), (6.5, 55), (-6.5, 100)):
            for dy in (-5.5, 0, 5.5): ob.append(('car', x, y+dy, 3.6, 5.5))
        for sx in (-1, 1):
            for y in (-85, -35, 15, 65, 115): ob.append(('lamp', sx*11.5, y, 0.9, 16))
            for y in (-110, -60, -10, 40, 90, 140): ob.append(('fir', sx*20, y+22, 5.0, 20))
        ob.append(('hydrant', 11, 28, 0.9, 2.8))
    elif set_name == 'frozen_lake':
        rnd = random.Random(5)
        for k in range(90): rnd.uniform(0, 2*math.pi); rnd.uniform(152, 230); rnd.uniform(0, 360); rnd.uniform(40, 70)
        for k in range(18):
            a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(124, 148); rad = rnd.uniform(3, 6)
            ob.append(('snow mound', math.cos(a)*r, math.sin(a)*r, rad*1.5, rad*0.45-1))
        ob += [('lamp', 14, -134, 0.9, 16), ('lamp', -18, -134, 0.9, 16), ('bench', 22, -132, 3.5, 3)]
        for k in range(-2, 3): ob.append(('fallen log', 44+math.cos(math.radians(110))*k*8, -138+math.sin(math.radians(110))*k*8, 3.2, 4))
    elif set_name == 'pov_lunch':   # cafeteria tables (bt_school.TABLES): 9 x 7 incl. benches, cameras must not sit in them
        for (cx, cy) in ((-7, 0), (7, 0), (-9, -8.6), (9, -8.6)):
            for dx in (-3.3, 0, 3.3): ob.append(('table', cx+dx, cy, 1.45, 3.0))
    elif set_name == 'max_room':
        ob.append(('bed', -14, -2, 6.5, 4.5))
    elif set_name == 'school_track':   # Dec 16 Long #1 (bt_track): finish posts, goals, scoreboard legs, light towers, school, tents
        ob += [('finish post', 30, -39.4, 0.8, 14), ('finish post', 30, -65.8, 0.8, 14), ('scoreboard', -24, 96, 10, 30)]
        for sx in (-1, 1): ob.append(('goal', sx*50, 0, 3, 8))
        for (x, y) in ((-150, -110), (150, -110), (-150, 120), (150, 120)): ob.append(('light tower', x, y, 2, 70))
        for x in (96, 118, 140): ob.append(('tent', x, -86, 9, 13))
        for x in range(-130, 131, 26): ob.append(('flag pole', x, 76, 0.6, 26))
    elif set_name == 'rail_station':   # Dec 10: direct01 stood Hawk inside a lamp post at (9,60)
        for y in range(-90, 120, 30): ob.append(('lamp post', 9, y, 0.9, 16)); ob.append(('lamp post', -24, y, 0.9, 16))
        try:   # army set dressing (bt_rail.DRESS): sandbags, crates, barrels, tents, tower
            import bt_dress as _br
            for d in _br.DRESS:
                r = (d[4][1]/2 if isinstance(d[4], tuple) else max(1.2, d[4]*0.55)); hgt = (4.0 if isinstance(d[4], tuple) else d[4])
                ob.append(('set dressing', d[1], d[2], r, hgt))
        except Exception: pass
    elif set_name == 'jungle':   # Dec 17 Long #2 (bt_jungle): ribbon trees on the path, big tree, stepping stones are walkable
        for (x, y) in ((7, 4), (-8, 34), (-8, 64), (-8, 94), (-8.5, 126), (9, 126), (34, 157), (-8, 190), (-8, 222), (-8, 300), (-8, 330)): ob.append(('ribbon tree', x, y, 1.6, 50))
        ob.append(('big tree', 24, 280, 2.6, 58))
    elif set_name in (None, 'hollowmere'):
        if set_name == 'hollowmere':
            for (x, y) in ((-5.2, -40), (5.2, -20), (-5.2, 24), (5.2, 32), (-5.2, 80), (5.2, 96), (-5.2, 120)):
                for dy in (-3, 0, 3): ob.append(('car', x, y+dy, 2.2, 4))
    return ob

def cam_forbidden(set_name, p):
    x, y, z = p
    if set_name == 'elm_street' and abs(x) > 30: return 'inside a house (|x| > 30)'
    if set_name == 'frozen_lake' and math.hypot(x, y) > 148: return 'inside the pine forest (r > 148)'
    if set_name == 'max_room' and not (-21.5 < x < 21.5 and -25.5 < y < 13.8 and z < 25.5) and not (y > 14.5): return 'outside the room walls'
    if set_name == 'tiny_sink' and z < 31 and not (abs(x) < 35 and abs(y) < 29): return 'inside the counter / basin wall'
    if set_name == 'tiny_sink' and (abs(x) > 140 or y > 58 or y < -300 or z > 320): return 'outside the kitchen'
    if set_name == 'pov_lunch' and not (abs(x) < 24.5 and -10.5 < y < 28.5 and z < 16): return 'outside the cafeteria walls'
    if set_name == 'school_track':
        if -110 < x < 110 and -104 < y < -72.5 and z < 1.9+11.1*max(0, -74-y)/30+1.2: return 'inside the grandstand steps (front wall y -72.5)'
        if z < 42 and not (abs(x) < 168 and -122 < y < 132): return 'outside the school ground (trees/fence/school)'
    if set_name == 'jungle':
        if -23 < x < 23 and 351 < y < 389 and z < 0 and not (-21 < x < 21 and 353 < y < 387): return 'inside the ravine wall'
        if not (abs(x) < 150 and -200 < y < 520): return 'outside the jungle set'
    if set_name == 'hollowmere' and abs(x) > 9: return 'inside a facade (|x| > 9)'
    if set_name in ('office', 'bar', 'warehouse') and not (abs(x) < 14 and y > -24 and z < 13): return 'outside the interior'
    return None

def seg_dist(a, b, p):
    ax, ay = a; bx, by = b; px, py = p; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    u = 0 if L < 1e-9 else max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(ax+dx*u-px, ay+dy*u-py)

def actors_of(sh, cast):
    """characters + crowd + snowmen as uniform entries"""
    out = []
    for c in sh.get('chars', []): out.append(dict(c, kind='char'))
    if sh.get('crowd'):
        cr = sh['crowd']; n = cr.get('n', 8)
        for k in range(n):
            if cr.get('mode') == 'ring':
                a = k/n*2*math.pi; r = cr.get('r', 4.2); e = dict(x=math.cos(a)*r, y=math.sin(a)*r, rz=math.degrees(a)-90, back=True)
            else: e = dict(x=cr.get('x0', -5)+(cr.get('x1', 5)-cr.get('x0', -5))*(k % cr.get('cols', 4))/max(1, cr.get('cols', 4)-1), y=cr.get('y0', 6), rz=cr.get('rz', 0), back=True)
            e.update(pose=cr.get('pose', 'zstand'), kind='crowd', id=f'crowd{k}')
            if 'to_dy' in cr or 'to_dx' in cr: e['to'] = [e['x']+cr.get('to_dx', 0), e['y']+cr.get('to_dy', 0)]; e['toDur'] = cr.get('toDur', 2.0)
            out.append(e)
    for k, p in enumerate(sh.get('props', [])):
        if p.get('type') == 'snowman' and not p.get('burst') and not p.get('scenery'): out.append(dict(p, kind='snowman', id=p.get('id', f'snowman{k}')))   # a bursting snowman is a costume (snow03): the actor inside is checked
    return out

def check(js, durs, only=None):
    rep = []; nerr = 0; frames = []
    FH = O.frame_wh(js)[1]; capY = js.get('capY', 900 if O.is_landscape(js) else 1320); cap_ndc = 1-2*capY/FH
    for i, sh in enumerate(js['shots']):
        if only is not None and i not in only: continue
        msgs = []; D = durs[i] if i < len(durs) else 2.5
        def M(level, text):
            if (level, text) not in msgs: msgs.append((level, text))
        cam = sh['cam']; lens = cam.get('lens', 30); SET = sh.get('set', js.get('set')); ob = obstacles(SET)
        A = actors_of(sh, js.get('cast', {})); seen = set(); back_all = {}; small = {}; lowfeet = {}
        snaps = []
        for u in [k/8 for k in range(9)]:
            t = u*D*sh.get('slow', 1.0); p, l = O.cam_at(cam, u); lens = bt_cam.lens_at(cam, bt_cam.ease(cam, u))
            why = cam_forbidden(SET, p)
            if why: M('ERROR', f'camera {why} at u={u:.2f} p=({p[0]:.1f},{p[1]:.1f},{p[2]:.1f})')
            for o in ob:
                if math.hypot(p[0]-o[1], p[1]-o[2]) < o[3]+0.8 and p[2] < o[4]+1: M('ERROR', f'camera inside the {o[0]} at ({o[1]:.0f},{o[2]:.0f})')
            others = dict(sh.get('_offscreen', {}))
            for e in A:
                if e.get('id'): x_, y_, *_ = O.travel(e, t); others[e['id']] = [x_, y_, 4.4]
            S = []
            for e in A:
                if e['kind'] == 'snowman':
                    x, y, mv, k, d = O.travel(e, t)
                    if e.get('appear') and t < e['appear'][0]: continue
                    if e.get('sink') and t > e['sink'][0]+e['sink'][1]*0.6: continue
                    if mv and d and math.hypot(d[0], d[1]) > 0.3: rz = O.ang_to([0, 0, 0], d); note = 'travel'
                    else: rz, note = O.target_rz(e, [x, y, 0], p, others)
                    st = dict(x=x, y=y, rz=rz, pose='snowman', note=note); hz = 5.25*e.get('s', 1.0); top = 6.9*e.get('s', 1.0)
                else:
                    st = O.actor_state(e, t, p, others); zz = e.get('z', 0) or 0; hz = 4.5+zz; top = (5.6 if not any(a in e.get('acc', []) for a in ('tophat', 'fedora')) else 6.4)+zz
                    if 'clamped' in st['note']: M('FIXED', f"{e.get('id')}: rz {e.get('rz')} would hide the face -> turned toward the camera")
                    if 'walk-without-to' in st['note']: M('FIXED', f"{e.get('id')}: walk pose without 'to' (walking in place) -> idle")
                    if e.get('to') and e.get('pose', 'idle') not in O.MOVE_POSES and e['kind'] == 'char' and st['note'] == 'travel': M('FIXED', f"{e.get('id')}: moving with pose {e.get('pose', 'idle')} -> walk/run while moving")
                st['e'] = e; S.append(st)
                head = [st['x'], st['y'], hz]; pr = O.project(p, l, lens, head)
                if st.get('e', e).get('kind', 'char') != 'crowd':
                    for o in ob:
                        if math.hypot(st['x']-o[1], st['y']-o[2]) < o[3]+0.7: M('ERROR', f"{e.get('id')} stands inside the {o[0]} at ({o[1]:.0f},{o[2]:.0f})")
                        elif o[4] > hz and seg_dist((p[0], p[1]), (st['x'], st['y']), (o[1], o[2])) < o[3]*0.9 and math.hypot(p[0]-o[1], p[1]-o[2]) > o[3]: M('ERROR', f"{e.get('id')}'s face blocked by the {o[0]} at ({o[1]:.0f},{o[2]:.0f}) u={u:.2f}")
                feet = O.project(p, l, lens, [st['x'], st['y'], 0.2+(e.get('z', 0) or 0)]); tp = O.project(p, l, lens, [st['x'], st['y'], top])
                dist = math.dist(p, head); nm = e.get('id', e['kind'])
                if dist < 2.2: M('ERROR', f'camera inside {nm} (dist {dist:.1f})')
                inframe = pr is not None and abs(pr[0]) < 0.95 and abs(pr[1]) < 0.97
                if inframe:
                    seen.add(nm)
                    if feet: lowfeet[u] = min(lowfeet.get(u, 2.0), feet[1])   # screen y (up = +1) of the lowest feet in frame
                    if tp and tp[1] > 1.0 and pr[1] < 0.95 and e['kind'] != 'crowd' and not e.get('crop'): M('WARN' if pr[1] > 0.55 else 'ERROR', f'{nm}: top of head cut off by the frame (u={u:.2f})')
                    if feet and tp: small.setdefault(nm, []).append(tp[1]-feet[1])
                    if abs(pr[1]-(1-2*sh.get('capY', capY)/FH)) < 0.11 and abs(pr[0]) < 0.45 and e['kind'] != 'crowd': M('WARN', f'{nm}: caption sits on the face (move camera/capY)')
                    if dist < (3.0 if lens <= 28 else 5.0) and e['kind'] != 'crowd' and not e.get('back'): M('WARN', f'{nm}: camera {dist:.1f} from the face (Dec 9 bar: 3-10 units with lens 20-26, 5+ with lens 35-40)')
                    tocam = O.norm([p[0]-st['x'], p[1]-st['y'], 0]); fv = O.dot(O.front(st['rz']), tocam)
                    thr = 0.0 if e.get('look') == 'cam' else 0.2
                    back_all.setdefault(nm, []).append(fv < thr and not e.get('back'))
                    for o in ob:   # line of sight from camera to the face
                        for s in range(1, 12):
                            q = O.lerp(p, head, s/12)
                            if math.hypot(q[0]-o[1], q[1]-o[2]) < o[3]*0.8 and q[2] < o[4]: M('WARN', f'{nm}: view blocked by the {o[0]} at ({o[1]:.0f},{o[2]:.0f})'); break
                st['pr'] = pr; st['dist'] = dist
            for a_ in range(len(S)):         # overlaps + occlusion between actors
                for b_ in range(a_+1, len(S)):
                    sa, sb = S[a_], S[b_]
                    if 'crowd' in (sa['e']['kind'], sb['e']['kind']) and sa['e']['kind'] == sb['e']['kind']: lim = 2.5
                    else: lim = 3.2 if (sa['pose'] in SPREAD or sb['pose'] in SPREAD) else 2.8
                    if 'snowman' in (sa['e']['kind'], sb['e']['kind']): lim = 3.6
                    if sa['e'].get('contact') or sb['e'].get('contact'): lim = 0.0   # Dec 17: hugs, carrying, a hand on a head (intended contact)
                    dd = math.hypot(sa['x']-sb['x'], sa['y']-sb['y'])
                    if dd < lim: M('ERROR', f"{sa['e'].get('id')} and {sb['e'].get('id')} only {dd:.1f} apart (need {lim}) at u={u:.2f}")
                    pa, pb = sa.get('pr'), sb.get('pr')
                    if pa and pb and math.hypot(pa[0]-pb[0], (pa[1]-pb[1])*16/9) < 0.16 and abs(pa[2]-pb[2]) > 2:
                        near, far = (sa, sb) if pa[2] < pb[2] else (sb, sa)
                        if far['e']['kind'] != 'crowd': M('WARN', f"{far['e'].get('id')}'s face hidden behind {near['e'].get('id')} at u={u:.2f}")
            snaps.append((u, p, l, S))
        for e in A:                          # walk paths through other people
            if e.get('to') and e['kind'] != 'crowd':
                for o2 in A:
                    if o2 is e or o2.get('to') or o2['kind'] == 'crowd' or e.get('contact') or o2.get('contact'): continue
                    pts = [(e.get('x', 0), e.get('y', 0))] + [tuple(v[:2]) for v in e.get('via', [])] + [tuple(e['to'][:2])]   # Dec 16: curved walks
                    if min(seg_dist(pts[j], pts[j+1], (o2.get('x', 0), o2.get('y', 0))) for j in range(len(pts)-1)) < 2.6:
                        M('ERROR', f"{e.get('id')} walks through {o2.get('id')}")
                if e.get('toAt', 0)+e.get('toDur', 2.0) > D*sh.get('slow', 1.0)*1.25: M('WARN', f"{e.get('id')}: toDur longer than the shot ({D:.1f}s) - it never arrives")
        for nm, fl in back_all.items():
            if all(fl):
                e = next((x for x in A if x.get('id', x['kind']) == nm), {})
                if e.get('to'): M('WARN', f"{nm}: walks away from the camera the whole shot (back only) - add \"back\":true if intended")
                elif e.get('kind') != 'crowd': M('ERROR', f'{nm}: face never visible (back to camera)')
        for nm, hs in small.items():
            if max(hs) < 0.09: M('WARN', f'{nm}: tiny on screen ({max(hs)*50:.0f}% of frame height)')
        # Dec 17 (long01 user verdict: 'bol rahe hain lekin face dusri taraf', mom's 'that's my son' with the camera elsewhere):
        # whoever speaks must be in frame, facing the camera and big enough to read, most of the shot ('vo':true / 'reaction':true to skip)
        if not sh.get('reaction'):
            for e in A:
                if not (e.get('talk') or e.get('focus')) or e.get('vo') or e['kind'] != 'char': continue
                okf = 0; ins = 0; big = 0; n = 0
                for u, p, l, S_ in snaps:
                    if u < 0.12 or u > 0.88: continue
                    st = next((s for s in S_ if s['e'] is e), None)
                    if not st: continue
                    n += 1; pr = st.get('pr')
                    if pr is None or abs(pr[0]) > 0.9 or abs(pr[1]) > 0.95: continue
                    ins += 1
                    tocam = O.norm([p[0]-st['x'], p[1]-st['y'], 0])
                    g = e.get('look')   # the HEAD turns to the look target on top of the body: judge the gaze, not the clamped body
                    if g is None: g = next((b[3]['look'] for b in e.get('act', []) if len(b) > 3 and isinstance(b[3], dict) and 'look' in b[3]), None)
                    if g is None and isinstance(e.get('rz'), (list, str)): g = e['rz']
                    if isinstance(g, str): g = others.get(g) if g != 'cam' else p
                    gv = O.norm([g[0]-st['x'], g[1]-st['y'], 0]) if isinstance(g, (list, tuple)) and math.hypot(g[0]-st['x'], g[1]-st['y']) > 0.3 else O.front(st['rz'])
                    okf += O.dot(gv, tocam) > 0.35 and O.dot(O.front(st['rz']), tocam) > 0.3
                    zz = e.get('z', 0) or 0; feet = O.project(p, l, lens, [st['x'], st['y'], 0.2+zz]); tp = O.project(p, l, lens, [st['x'], st['y'], 5.6+zz])
                    big += bool(feet and tp and (tp[1]-feet[1]) > 0.28)
                nm = e.get('id')
                if n and ins < 0.6*n: M('ERROR', f'FOCUS {nm} is out of frame most of the line - put the camera on whoever talks (or "vo":true)')
                elif n and okf < 0.6*n: M('ERROR', f'FOCUS {nm} faces away from the camera while talking - camera in front of the face (3/4 or front)')
                elif n and big < 0.5*n: M('ERROR', f'FOCUS {nm} too small while talking (< 14% of frame height) - closer / longer lens')
        if A and not seen and not sh.get('insert'): M('WARN', 'nobody in frame (empty shot)')
        # Dec 10 (direct01 v2: the establishing shot was 60% empty floor): subjects must anchor the lower part of the frame
        if lowfeet and not sh.get('insert') and not cam.get('back') and not sh.get('allowFloor') and not all(c.get('sit') for c in A):   # seated people: legs/table fill the bottom
            vals = sorted(lowfeet.values()); fy = vals[len(vals)//2]   # median over the shot
            empty = max(0.0, min(100.0, (fy+1)*50))
            if empty > 30:
                lvl = 'WARN' if cam.get('preset') in ('SKY_DROP', 'TOWN_FLYOVER', 'DRONE_RISE', 'OVERWATCH_HIGH', 'TOPDOWN_DESCEND') or bt_cam.SIZE.get(cam.get('preset')) == 'far' else 'ERROR'
                M(lvl, f'empty floor: the bottom {empty:.0f}% of the frame has nobody in it - camera lower/closer or a foreground character')
        if not A and not sh.get('insert'): M('WARN', 'no character in this shot (reference rule: every shot has a character)')
        if cam.get('p0') == cam.get('p1') and cam.get('l0') == cam.get('l1') and not cam.get('orbit'): M('WARN', 'camera does not move')
        # acting check (Dec 5 2026, mailbox01: avatars stood in one loop with a fixed face for whole shots)
        W = bt_act.words(sh.get('line', ''), os.path.join(js.get('_work', '.'), 'audio', f's{i:02d}.wav'), D)
        ids = [c.get('id') for c in sh.get('chars', []) if c.get('id')]
        for k, c in enumerate(sh.get('chars', [])):
            spec = js.get('cast', {}).get(c.get('cast', c.get('id')), {})
            if not spec.get('avatar') or c.get('emote'): continue
            for b in bt_act.unresolved(c, W): M('ERROR', f"{c.get('id')}: act '{b}' not found in the line/actions")
            for pr in bt_act.lint(dict(c, _calm=sh.get('calm')), bt_act.plan(c, sh, W, D, ids, seed=i*31+k), D, visible=c.get('id') in seen):
                M('ERROR', f"{c.get('id')}: acting - {pr}")
        nerr += sum(1 for lv, _ in msgs if lv == 'ERROR')
        rep.append((i, sh.get('line', '')[:48], msgs)); frames.append((i, SET, ob, snaps, msgs))
    return rep, nerr, frames

# ---------------- direction checks (Dec 10 2026, Tunnel Nine review) ----------------
# user: 'speed zyada, camera tez, andar jaate hain to kon gun chala raha hai pata nahi, humour feel nahi hua'
ESTABLISH = ('EXTREME_WIDE', 'AERIAL_ORBIT', 'PULL_BACK_REVEAL', 'CRANE_UP_REVEAL', 'WIDE_TO_CLOSE', 'FAR_LONG_LENS', 'WIDE_ROOM', 'WIDE_REVERSE', 'WIDE_GROUP_DOLLY', 'WIDE_LOW_HERO', 'SKY_DROP', 'TOWN_FLYOVER', 'DRONE_RISE', 'OVERWATCH_HIGH', 'TWO_SHOT_ORBIT', 'SQUAD_WALK_TOWARD', 'TOPDOWN_DESCEND', 'CREST_PEEK')
COMEDY_SFX = ('record_scratch', 'boing', 'crickets', 'rimshot', 'slide_whistle', 'cartoon', 'gulp', 'squeak', 'honk', 'sad_trombone', 'pop')
def _team(js, c):
    cn = c.get('cast', c.get('id', '')); spec = js.get('cast', {}).get(cn, {})
    if spec.get('team'): return spec['team']
    return 'enemy' if any(k in str(cn)+str(spec.get('avatar', '')) for k in ('viper', 'rival', 'enemy', 'zombie')) else 'hero'
def _fires(c):
    out = []
    for b in c.get('act', []):
        if len(b) > 1 and b[1] == 'fire':
            o = b[3] if len(b) > 3 and isinstance(b[3], dict) else {}; out.append(o.get('at') or o.get('look') or c.get('look', 'cam'))
    return out
def _syl(line):
    import re
    n = 0
    for w in re.findall(r"[A-Za-z']+", line.lower()):
        w = w.replace("'", '')
        if len(w) > 2 and w.endswith('e') and not w.endswith(('le', 'ee')): w = w[:-1]
        n += max(1, len(re.findall(r'[aeiouy]+', w)))
    return n
def direction(js, durs, rep):
    """story-level clarity: pacing, establishing shots, who-shoots-whom, 180-degree rule, comedy timing. Adds to rep."""
    R = {i: msgs for i, _, msgs in rep}; nerr = 0
    def M(i, lv, t):
        nonlocal nerr
        if i in R and (lv, t) not in R[i]: R[i].append((lv, t)); nerr += lv == 'ERROR'
    sh = js['shots']; seen_loc = set(); prev_loc = None; side = {}; cent = {}; whips = []; tt = 0.0; sizes = []; fars = []; presets = []
    for i, s in enumerate(sh):
        D = durs[i] if i < len(durs) else 2.5; cam = s['cam']; t0 = tt; tt += D
        loc = (s.get('set', js.get('set')), bool(s.get('service')))
        P0, L0 = O.cam_at(cam, 0.0); P1, L1 = O.cam_at(cam, 1.0); d = (math.dist(P0, L0)+math.dist(P1, L1))/2
        if cam.get('_pace', 1) < 0.999: M(i, 'FIXED', f"camera move slowed to {cam['_pace']*100:.0f}% (pace rule: the viewer must read the shot)")
        sps = _syl(s.get('line', ''))/max(0.5, D)
        fast = js.get('pace') == 'fast'   # Dec 17 retention formula: ~230-260 wpm non-stop narration is wanted
        if sps > (6.6 if fast else 4.6): M(i, 'ERROR' if sps > (7.4 if fast else 5.2) else 'WARN', f'line too fast ({sps:.1f} syllables/s, keep <= 4.3): slower voice (tempo 1.0), fewer words or more pad')
        if cam.get('whipIn') or cam.get('whipOut'): whips.append(t0)
        # 1) establishing shot for every NEW place (who is where)
        if loc != prev_loc and loc not in seen_loc and not s.get('insert'):
            wide = cam.get('preset') in ESTABLISH or (cam.get('lens', 30) <= 24 and d >= 14) \
                or len({_team(js, c) for c in s.get('chars', [])}) >= 2 and d >= 12   # both sides in one frame = geography
            if not wide: M(i, 'ERROR', 'new place without an establishing WIDE shot first (lens <= 24, >= 14 units, both sides visible) - the viewer gets lost')
        seen_loc.add(loc); prev_loc = loc
        # shot size for the coverage rhythm (view ~ frame height at the subject, in units)
        view = d*24/max(cam.get('lens', 26), 10)
        size = 'insert' if s.get('insert') else cam['size'] if cam.get('size') in ('wide', 'med', 'close') else {'far': 'wide'}.get(bt_cam.SIZE.get(cam.get('preset')), bt_cam.SIZE.get(cam.get('preset'))) if bt_cam.SIZE.get(cam.get('preset')) in ('far', 'wide', 'med', 'close') else 'close' if cam.get('preset') in ('LOW_WIDE_CLOSE', 'ECU_REVEAL') else ('wide' if cam.get('preset') in ESTABLISH or view >= 13 else ('close' if view < 7.5 else 'med'))
        sizes.append(size); fars.append(bt_cam.SIZE.get(cam.get('preset')) == 'far' or view >= 30)
        presets.append(cam.get('preset'))
        # Dec 16 (user: 'camera movement karta rahe'): a dead camera is an error unless locked on purpose
        mvd = math.dist(P0, P1)+0.6*math.dist(L0, L1)+(abs(cam['orbit'][1]-cam['orbit'][0])*0.15 if cam.get('orbit') else 0)+(abs(cam.get('lens1', cam.get('lens', 30))-cam.get('lens', 30))*0.2)
        if mvd < 0.2 and not cam.get('still') and not s.get('insert') and not cam.get('_drift'): M(i, 'ERROR', 'camera does not move: use a preset, or "still": true for a deliberate locked shot')
        chars = [c for c in s.get('chars', [])]
        teams = {}
        for c in chars: teams.setdefault(_team(js, c), []).append(c)
        for tm, cs in teams.items():
            xs = [c.get('to', [c.get('x', 0), c.get('y', 0)]) for c in cs]
            cent[(loc, tm)] = (sum(x[0] for x in xs)/len(xs), sum(x[1] for x in xs)/len(xs))
        # 2) who shoots whom
        shooters = [(c, lk) for c in chars for lk in _fires(c)]
        for c, lk in shooters:
            if lk in (None, 'cam'): M(i, 'ERROR', f"{c.get('id')} fires at the camera: aim (look) at a character or point so the target is clear")
        if shooters:
            mine = {_team(js, c) for c, _ in shooters}
            nb = [j for j in (i-1, i+1) if 0 <= j < len(sh)]
            if not any(_team(js, c) not in mine for j in nb+[i] for c in sh[j].get('chars', [])):
                M(i, 'ERROR', 'shooting with no target/reaction shot next to it: cut to who is being shot at (shot before or after)')
            if len({c.get('id') for c, _ in shooters}) > 2 and d < 14: M(i, 'WARN', 'more than 2 shooters in a close shot: hard to read who fires')
            if not any(str(x).split('@')[0].split(':')[0].startswith(('gunshot', 'machinegun', 'rifle')) for x in s.get('sfx', [])):
                M(i, 'WARN', 'shooting without a gunshot sfx in this shot')
        # 3) 180-degree rule between the two teams in one place
        if len([1 for k in cent if k[0] == loc]) >= 2 and (shooters or len(teams) >= 1):
            tms = sorted(tm for (lc, tm) in cent if lc == loc)[:2]
            A, B = cent[(loc, tms[0])], cent[(loc, tms[1])]
            cr = (B[0]-A[0])*(P0[1]-A[1])-(B[1]-A[1])*(P0[0]-A[0])
            sg = 1 if cr > 0 else -1
            last = side.get(loc)
            if last and last[0] != sg and i-last[1] <= 3 and not s.get('crossLine') and (shooters or sh[last[1]].get('_fight')):
                M(i, 'ERROR', f"camera crossed the line between {tms[0]} and {tms[1]} (180 rule): screen sides flip, who fires where gets confusing")
            side[loc] = (sg, i)
            if shooters: s['_fight'] = True
        # 4) comedy timing
        if s.get('punch'):
            if i == 0 or sh[i-1].get('pad', js.get('pad', 0.4)) < 0.35: M(i, 'ERROR', 'punchline: give the shot before it "pad" >= 0.35 (a beat of silence before the joke)')
            if math.dist(P0, P1) > 0.12*max(d, 2): M(i, 'WARN', 'punchline camera should be nearly still (let the joke land)')
            nx = sh[i+1] if i+1 < len(sh) else None
            spk = {c.get('id') for c in chars if c.get('talk')}
            ok = nx and any(c.get('id') not in spk for c in nx.get('chars', [])) and (durs[i+1] if i+1 < len(durs) else 0) >= 1.2
            if not ok: M(i, 'ERROR', 'punchline needs a REACTION shot right after (another character, >= 1.2 s, big face change) - show the laugh, do not tell it')
            sx = (nx or {}).get('sfx', [])+s.get('sfx', [])
            if not any(any(k in str(x) for k in COMEDY_SFX) for x in sx): M(i, 'WARN', 'no comedy sfx on the punchline/reaction (record_scratch, boing, crickets, rimshot...)')
    if js.get('kind') != 'dance' and not any(s.get('punch') for s in sh) and len(sh) > 20:
        M(len(sh)-1, 'WARN', 'no punchline marked ("punch": true on the joke shot) - comedy timing is not checked')
    # coverage rhythm (Dec 11, user: 'camera zyada wide angles nahi dikhata, cinematic nahi lagta')
    run = 0
    for i, z in enumerate(sizes):
        if z == 'wide': run = 0; continue
        if z == 'insert': continue
        run += 1
        if run == 5: M(i, 'ERROR', '5 shots in a row without a WIDE: add WIDE_ROOM / WIDE_GROUP_DOLLY / WIDE_LOW_HERO so the viewer sees the whole place (max 4 close/medium in a row)')
        elif run == 4: M(i, 'WARN', '4 close/medium shots in a row: the next one should be a wide')
    nz = [z for z in sizes if z != 'insert']
    if len(nz) >= 10:
        sw = sum(z == 'wide' for z in nz)/len(nz); sc = sum(z == 'close' for z in nz)/len(nz)
        if sw < 0.25: M(0, 'ERROR', f'only {sw*100:.0f}% wide shots (need 25-35%): cinematic = wides + close-ups, not only medium/close')
        if sc < 0.2: M(0, 'WARN', f'only {sc*100:.0f}% close-ups: faces on the emotional beats need ECU / LOW_WIDE_CLOSE')
    if len(sh) >= 12 and not any(fars): M(0, 'WARN', 'no FAR shot (EXTREME_WIDE / AERIAL_ORBIT / FAR_LONG_LENS / PULL_BACK_REVEAL): show the place from far away at least once per place')
    for i in range(2, len(presets)):
        if presets[i] and presets[i] == presets[i-1] == presets[i-2]: M(i, 'WARN', f'{presets[i]} three times in a row: vary the camera (wide / zoom / slide / arc)')
    for k, t in enumerate(whips):
        if sum(1 for u in whips if t <= u < t+12) > 1: M(0, 'WARN', f'{sum(1 for u in whips if t <= u < t+12)} whips within 12 s from {t:.0f}s: max 1 (fast moves kill clarity)'); break
    return nerr

def draw_map(frames, path, cols=6, W=300):
    from PIL import Image, ImageDraw
    rows = -(-len(frames)//cols); img = Image.new('RGB', (cols*W, rows*W), (18, 20, 26)); dr = ImageDraw.Draw(img)
    for n, (i, SET, ob, snaps, msgs) in enumerate(frames):
        ox, oy = (n % cols)*W, (n//cols)*W; mid = snaps[2]; cx, cy = mid[2][0], mid[2][1]
        allp = [s[1] for s in snaps]+[[st['x'], st['y']] for s in snaps for st in s[3]]
        span = max(20, max(max(abs(q[0]-cx), abs(q[1]-cy)) for q in allp)*1.15)
        sc = (W/2-8)/span; T = lambda x, y: (ox+W/2+(x-cx)*sc, oy+W/2-(y-cy)*sc)
        for o in ob:
            px, py = T(o[1], o[2]); r = o[3]*sc
            if -r < px-ox < W+r and -r < py-oy < W+r: dr.ellipse([px-r, py-r, px+r, py+r], outline=(90, 95, 110))
        cam_pts = [T(s[1][0], s[1][1]) for s in snaps]; dr.line(cam_pts, fill=(80, 160, 255), width=2)
        for u, p, l, S in (snaps[0], snaps[len(snaps)//2], snaps[-1]):
            a = math.atan2(l[1]-p[1], l[0]-p[0])
            px, py = T(p[0], p[1])
            for da in (-0.32, 0.32): dr.line([px, py, px+math.cos(a+da)*60, py-math.sin(a+da)*60], fill=(60, 120, 200))
        for st in snaps[len(snaps)//2][3]:
            px, py = T(st['x'], st['y']); e = st['e']; col = (255, 230, 120) if e['kind'] == 'snowman' else (120, 230, 140)
            if e.get('to'): dr.line([T(e.get('x', 0), e.get('y', 0)), T(*e['to'][:2])], fill=(200, 200, 90))
            dr.ellipse([px-4, py-4, px+4, py+4], fill=col); f = O.front(st['rz']); dr.line([px, py, px+f[0]*14, py-f[1]*14], fill=(255, 90, 90), width=2)
            dr.text((px+5, py-12), str(e.get('id', ''))[:6], fill=(220, 220, 220))
        ne = sum(1 for lv, _ in msgs if lv == 'ERROR'); nw = sum(1 for lv, _ in msgs if lv == 'WARN')
        dr.rectangle([ox, oy, ox+W-1, oy+W-1], outline=(200, 60, 60) if ne else (60, 60, 70))
        dr.text((ox+5, oy+4), f'#{i} E{ne} W{nw}', fill=(255, 120, 120) if ne else (200, 200, 200))
    img.save(path, quality=88)

if __name__ == '__main__':
    argv = sys.argv[1:]; sp = argv[0]; js = json.load(open(sp)); js['_work'] = os.path.dirname(os.path.abspath(sp))
    import bt_cam; bt_cam.prepare(js)   # camera presets / chain / path -> explicit p0/p1/l0/l1 (same as the render)
    dp = os.path.join(os.path.dirname(os.path.abspath(sp)), 'durs.json'); durs = json.load(open(dp)) if os.path.exists(dp) else [2.5]*len(js['shots'])
    only = [int(x) for x in argv[argv.index('--shots')+1].split(',')] if '--shots' in argv else None
    rep, nerr, frames = check(js, durs, only)
    if only is None: nerr += direction(js, durs, rep)
    nw = 0
    for i, line, msgs in rep:
        if not msgs: continue
        print(f'--- shot {i}: {line}')
        for lv, m in sorted(msgs, key=lambda x: ('ERROR', 'WARN', 'FIXED').index(x[0])):
            print(f'  {lv:5} {m}'); nw += lv == 'WARN'
    print(f'\n{nerr} ERROR, {nw} WARN in {len(rep)} shots' + (' -> fix the json before rendering' if nerr else ' -> ok to render stills'))
    if '--map' in argv: draw_map(frames, argv[argv.index('--map')+1]); print('map', argv[argv.index('--map')+1])
    sys.exit(1 if nerr else 0)
