#!/usr/bin/env python3
"""roblox_avatar.py "name=user:156, b=outfit:123, me=outfits:SomeName" -> avatars/<name>/{avatar.obj,avatar.mtl,<hash>.png,meta.json}
Public Roblox thumbnail endpoints (avatar-3d / outfit-3d) give the avatar as a posed OBJ with layered clothing, hair and
accessories baked in (default R15 pose). The thumbnail can be 'Pending' for a while: we retry."""
import sys, os, json, time, re, gzip, urllib.request, urllib.parse, urllib.error
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{R}/avatars'
UA = {'User-Agent': 'Mozilla/5.0 town-assets', 'Accept': 'application/json'}
CK = os.environ.get('ROBLOX_COOKIE', '').strip()
if CK:   # login of a separate (alt) Roblox account: the 3D endpoints need it since 2025
    if not CK.startswith('.ROBLOSECURITY='): CK = '.ROBLOSECURITY=' + CK
    UA['Cookie'] = CK
else: print('WARNING: secret ROBLOX_COOKIE is empty - the 3D endpoints will refuse')
def get(url, raw=False, tries=4):
    for k in range(tries):
        try:
            h = UA if 'roblox.com' in url else {'User-Agent': UA['User-Agent']}   # never send the cookie to the CDN
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r: d = r.read()
            if d[:2] == b'\x1f\x8b': d = gzip.decompress(d)
            return d if raw else json.loads(d)
        except urllib.error.HTTPError as e:
            body = e.read()[:300]; print('  retry', k, url[:90], e, body); time.sleep(3+k*4)
            if e.code in (401, 403) and k >= 1 and 'roblox.com' in url: raise SystemExit('Roblox refused the login: check the ROBLOX_COOKIE secret (copy the whole .ROBLOSECURITY value again)')
        except Exception as e:
            print('  retry', k, url[:90], e); time.sleep(3+k*4)
    raise SystemExit(f'failed {url}')
def cdn(h, rounds=8):
    """CDN file for a hash: the t0..t7 host comes from the hash (old 32-char and new '30DAY-...' hashes); try them all"""
    i = 31
    for c in h: i ^= ord(c)
    hosts = [i % 8] + [k for k in range(8) if k != i % 8]
    for rnd in range(rounds):   # files appear on the CDN a little after the thumbnail says Completed (S3 answers 403 until then)
        for k in hosts:
            try:
                with urllib.request.urlopen(urllib.request.Request(f'https://t{k}.rbxcdn.com/{h}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r:
                    d = r.read(); print('  cdn ok t', k, h[:20], 'round', rnd); return gzip.decompress(d) if d[:2] == b'\x1f\x8b' else d
            except Exception: pass
        time.sleep(8)
    print(f'  CDN has no {h} on t0..t7'); return None
def three_d(kind, ident):
    url = {'user': f'https://thumbnails.roblox.com/v1/users/avatar-3d?userId={ident}', 'outfit': f'https://thumbnails.roblox.com/v1/users/outfit-3d?outfitId={ident}',
           'asset': f'https://thumbnails.roblox.com/v1/assets-thumbnail-3d?assetId={ident}'}[kind]
    for k in range(12):
        j = get(url); st = j.get('state'); print(' ', kind, ident, st)
        if st == 'Completed' and j.get('imageUrl'):
            print('  imageUrl', j['imageUrl']); m = get(j['imageUrl']); print('  meta', json.dumps(m)[:600]); return m
        time.sleep(5)
    raise SystemExit(f'3d thumbnail never completed for {kind} {ident}: {j}')
def save(name, meta):
    d = f'{OUT}/{name}'; os.makedirs(d, exist_ok=True)
    ob = cdn(meta['obj'])
    if ob is None: raise SystemExit('avatar obj missing on the CDN')
    obj = ob.decode('utf-8', 'replace'); mb = cdn(meta['mtl'], 30); tex = []
    for h in meta.get('textures', []):
        b = cdn(h)
        if b: open(f'{d}/{h}.png', 'wb').write(b); tex.append(h)
    mats = list(dict.fromkeys(re.findall(r'^usemtl (\S+)', obj, flags=re.M)))
    print('  materials', mats, 'textures', len(tex))
    if mb: mtl = mb.decode('utf-8', 'replace')
    else:   # no MTL on the CDN: one material per usemtl, the first texture on all of them (bt_avatar reassigns)
        mtl = '# generated (MTL missing on the CDN)\n' + ''.join(f'newmtl {m}\nKd 1 1 1\n' + (f'map_Kd {tex[0]}.png\n' if tex else '') + '\n' for m in mats)
    for h in meta.get('textures', []): mtl = mtl.replace(h, f'{h}.png') if f'{h}.png' not in mtl else mtl
    obj = re.sub(r'^mtllib .*$', 'mtllib avatar.mtl', obj, flags=re.M)
    open(f'{d}/avatar.obj', 'w').write(obj); open(f'{d}/avatar.mtl', 'w').write(mtl); json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print('saved', name, len(obj)//1024, 'KB obj,', len(meta.get('textures', [])), 'textures')
def user_id(username):
    req = urllib.request.Request('https://users.roblox.com/v1/usernames/users', data=json.dumps({'usernames': [username], 'excludeBannedUsers': True}).encode(),
                                 headers={'User-Agent': UA['User-Agent'], 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r: d = json.loads(r.read())['data']
    if not d: raise SystemExit(f'no Roblox user {username}')
    return d[0]['id']
def bundle_outfit(bid):
    d = get(f'https://catalog.roblox.com/v1/bundles/{bid}/details')
    oid = next((i['id'] for i in d.get('items', []) if i.get('type') == 'UserOutfit'), None)
    return d.get('name', str(bid)), oid
def top_bundles(n):
    url = 'https://catalog.roblox.com/v1/search/items?category=CharacterBundles&salesTypeFilter=1&sortType=1&limit=30'
    try: data = get(url).get('data', [])
    except SystemExit: data = get('https://catalog.roblox.com/v1/search/items?category=Bundles&sortType=1&limit=30').get('data', [])
    return [x['id'] for x in data if x.get('itemType') == 'Bundle'][:n]
def fix_mtl(name):
    """re-fetch the real MTL for an avatar saved with a generated one"""
    d = f'{OUT}/{name}'; meta = json.load(open(f'{d}/meta.json')); mb = cdn(meta['mtl'], 30)
    if not mb: print('  still no MTL for', name); return
    mtl = mb.decode('utf-8', 'replace')
    for h in meta.get('textures', []):
        if f'{h}.png' not in mtl: mtl = mtl.replace(h, f'{h}.png')
    open(f'{d}/avatar.mtl', 'w').write(mtl); print('  MTL fixed', name)

if __name__ == '__main__':
    if sys.argv[1].startswith('fixmtl'):
        for n in sorted(os.listdir(OUT)):
            if os.path.exists(f'{OUT}/{n}/avatar.mtl') and open(f'{OUT}/{n}/avatar.mtl').read().startswith('# generated') or (os.path.isdir(f'{OUT}/{n}') and sys.argv[1] == 'fixmtl:all'): fix_mtl(n)
        sys.exit(0)
    for item in [x.strip() for x in sys.argv[1].split(',') if x.strip()]:
        name, spec = item.split('=', 1); kind, ident = spec.split(':', 1); name = re.sub(r'[^a-z0-9_-]', '_', name.lower())
        print('==', name, kind, ident)
        if kind == 'username': save(name, three_d('user', user_id(ident)))
        elif kind == 'outfits':
            uid = user_id(ident); data = get(f'https://avatar.roblox.com/v1/users/{uid}/outfits?page=1&itemsPerPage=50&isEditable=true').get('data', [])
            print('  outfits:', [o['name'] for o in data])
            for o in data: save(f"{name}_{re.sub(r'[^a-z0-9]+', '_', o['name'].lower()).strip('_')}", three_d('outfit', o['id']))
        elif kind == 'bundle':
            bn, oid = bundle_outfit(ident); print('  bundle', bn, 'outfit', oid)
            if oid: save(name, three_d('outfit', oid))
        elif kind == 'topbundles':
            for bid in top_bundles(int(ident)):
                try:
                    bn, oid = bundle_outfit(bid); print('  bundle', bid, bn, 'outfit', oid)
                    if oid: save(f"{name}_{re.sub(r'[^a-z0-9]+', '_', bn.lower()).strip('_')[:30]}", three_d('outfit', oid))
                except SystemExit as e: print('  skip', bid, e)
        else: save(name, three_d(kind, ident))


