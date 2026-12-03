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
def search(kw):
    q = urllib.parse.urlencode({'Keyword': kw, 'Limit': 30, 'SortType': 0, 'IncludeNotForSale': 'true'})
    for url in (f'https://catalog.roblox.com/v2/search/items/details?{q}', f'https://catalog.roblox.com/v1/search/items/details?{q}'):
        try: return RA.get(url).get('data', [])
        except SystemExit: pass
    return []
def pick(kw, used_types):
    want = None
    if '@' in kw: kw, want = kw.split('@'); want = {int(x) for x in want.split('|')}   # "puffer jacket@67" = only JacketAccessory
    for it in search(kw):
        at = it.get('assetType')
        if want and at not in want: continue
        if it.get('itemType') == 'Asset' and at in WEAR and at not in used_types:
            return it['id'], at, it.get('name')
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
for name in names:
    s = SPEC[name]; print('==', name); time.sleep(30)   # Roblox rate limits catalog + render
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
