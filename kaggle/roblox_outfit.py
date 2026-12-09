#!/usr/bin/env python3
"""roblox_outfit.py [names] - builds the characters in avatars/outfits.json WITHOUT owning the items:
catalog search per keyword -> asset ids, body bundle -> body part ids, then the website's 'Try On' renderer
(POST avatar.roblox.com/v1/avatar/render, 3d) -> OBJ like roblox_avatar.py. Needs secret ROBLOX_COOKIE (alt account)."""
import sys, os, json, time, re, urllib.request, urllib.error, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roblox_avatar as RA   # get(), save(), UA with the cookie
R = RA.R; SPEC = json.load(open(f'{R}/avatars/outfits.json'))
# asset types the avatar can wear: layered clothing 64-72, hair 41, hats 8, face acc 42, neck 43, shoulder 44, front 45, back 46, waist 47, face 18, classic shirt/pants 11/12
WEAR = {64, 65, 66, 67, 68, 69, 70, 71, 72, 41, 8, 42, 43, 44, 45, 46, 47, 18, 11, 12, 2}
LAYERED = {64, 65, 66, 67, 68, 69, 70, 71, 72}
CSRF = {'t': ''}
def post(url, body):
    for k in range(6):
        h = dict(RA.UA, **{'Content-Type': 'application/json', 'X-CSRF-TOKEN': CSRF['t']})
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method='POST'), timeout=60) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            t = e.headers.get('x-csrf-token')
            if e.code == 403 and t and t != CSRF['t']: CSRF['t'] = t; continue
            err = e.read()[:400]; print('  post', e.code, err)
            if e.code == 400: break   # bad definition: retrying will not help
            time.sleep(45*(k+1) if e.code == 429 else 10)
    raise SystemExit('render request failed')
def search(kw, extra=None):
    p = {'Keyword': kw, 'Limit': 30, 'SortType': 0, 'IncludeNotForSale': 'true'}; p.update(extra or {})
    q = urllib.parse.urlencode(p)
    for url in (f'https://catalog.roblox.com/v2/search/items/details?{q}', f'https://catalog.roblox.com/v1/search/items/details?{q}'):
        try: return RA.get(url).get('data', [])
        except SystemExit: pass
    return []
# classic (2D, skin-tight) clothing hides under the Clothing category: plain keyword search returns mostly accessories
CLASSIC_Q = {11: [{'Category': 3, 'Subcategory': 12}, {'Category': 3, 'Subcategory': 56}, {'Category': 3, 'Subcategory': 55}],
             12: [{'Category': 3, 'Subcategory': 14}, {'Category': 3, 'Subcategory': 57}, {'Category': 3, 'Subcategory': 58}],
             2:  [{'Category': 3, 'Subcategory': 13}, {'Category': 3, 'Subcategory': 55}]}
NO_LAYERED = os.environ.get('NO_LAYERED', '1') == '1'   # Dec 9 2026: layered/3D clothing ballooned and stretched (dance01) -> never unless asked with @64-72
def pick(kw, used_types):
    want = None
    if '@' in kw: kw, want = kw.split('@'); want = {int(x) for x in want.split('|')}   # "puffer jacket@67" = only JacketAccessory
    ok = lambda at: at in WEAR and at not in used_types and (want and at in want or not want and not (NO_LAYERED and at in LAYERED))
    words = [w for w in re.findall(r'[a-z]+', kw.lower()) if len(w) > 2 and w not in ('shirt', 'pants', 'top', 'tee', 'with', 'and', 'the', 'classic')]
    def score(nm): n = (nm or '').lower(); return sum(w in n for w in words)
    classic = bool(want and want & {2, 11, 12})
    tries = [None] if not classic else [None] + [dict(q, SortType=0) for t in want for q in CLASSIC_Q.get(t, [])[:2]]
    best = None
    for extra in tries:
        res = search(kw, extra)
        for it in res:
            at = it.get('assetType')
            if not (it.get('itemType') == 'Asset' and ok(at)): continue
            if not classic: return it['id'], at, it.get('name')
            sc = score(it.get('name'))   # classic clothes: the name must match the keyword (Dec 9: bestselling sort gave everyone the same denim jacket)
            if sc and (best is None or sc > best[0]): best = (sc, it['id'], at, it.get('name'))
        if best and best[0] >= len(words): break
        time.sleep(1.2)
    if best and best[0] >= len(words): return best[1], best[2], best[3]   # every word must match ('red hoodie' != 'Denim Jacket with White Hoodie')
    if best: print(f'  ({kw}: best match only "{best[3]}")')
    print(f'  ({kw}: no matching {want} item -> body colours, Max style)')
    return None, None, None
def body(kw):
    if not kw: return []
    for it in search(kw + ' bundle'):
        if it.get('itemType') == 'Bundle':
            d = RA.get(f"https://catalog.roblox.com/v1/bundles/{it['id']}/details")
            ids = [i['id'] for i in d.get('items', []) if i.get('type') == 'Asset' and not re.search(r'hair|hat|cap|helmet', i.get('name', ''), re.I)]   # body only: our own hair/hats
            print('  body', d.get('name'), ids); return ids
    return []
def render(defn):
    body_ = {'thumbnailConfig': {'thumbnailId': 1, 'thumbnailType': '3d', 'size': '420x420'}, 'avatarDefinition': defn}
    for k in range(20):
        j = post('https://avatar.roblox.com/v1/avatar/render', body_); st = j.get('state'); print('  render', st)
        if st == 'Completed' and j.get('imageUrl'): return RA.get(j['imageUrl'])
        time.sleep(4)
    raise SystemExit(f'render never completed: {j}')
names = [n for n in (sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] else SPEC)]
import signal
def _timeout(*a): raise TimeoutError('avatar took > 8 min (stuck CDN/render): skipped')
signal.signal(signal.SIGALRM, _timeout)
for name in names:
  signal.alarm(480)   # Dec 9: one stuck item hung a 20-avatar run for 2 h
  try:
    s = SPEC[name]; print('==', name, flush=True); time.sleep(20)   # Roblox rate limits catalog + render
    assets = [{'id': i} for i in body(s.get('body'))]; used = set(); chosen = []
    for kw in s.get('items', []):
        aid, at, nm = pick(kw, used)
        if not aid: print('  nothing for', kw); continue
        if at not in (41, 8, 42, 43, 44, 45, 46, 47): used.add(at)
        a = {'id': aid}
        if at in LAYERED: a['meta'] = {'order': 3 + len(chosen), 'version': 1}
        assets.append(a); chosen.append((kw, aid, at, nm)); print('  item', kw, '->', aid, at, nm)
    c = s.get('colors', {}); al = c.get('all')
    cols = {k+'Color': c.get(k, al or '#EAB892') for k in ('head', 'torso', 'leftArm', 'rightArm', 'leftLeg', 'rightLeg')}
    defn = {'assets': assets, 'bodyColors': cols, 'scales': dict({'height': 1, 'width': 1, 'head': 1, 'depth': 1, 'proportion': 0, 'bodyType': 0}, **s.get('scales', {})),
            'playerAvatarType': {'playerAvatarType': 'R15'}}
    try:
        if os.path.exists(f'{R}/avatars/{name}/outfit.json') and os.environ.get('SKIP_DONE', '1') == '1' and json.load(open(f'{R}/avatars/{name}/outfit.json')).get('definition') == defn:
            print('  already built'); continue
        meta = render(defn); RA.save(name, meta)
        json.dump({'items': chosen, 'definition': defn}, open(f'{R}/avatars/{name}/outfit.json', 'w'), indent=1)
    except (SystemExit, Exception) as e: print('  FAILED', name, e)
  except TimeoutError as e: print('  FAILED', name, e, flush=True)
  finally: signal.alarm(0)
