#!/usr/bin/env python3
"""roblox_emotes.py "kw1,kw2" -> anims/raw/<slug>.rbxm (+ the inner Animation's KeyframeSequence/CurveAnimation)
Catalog emotes (asset type 61) found by keyword, downloaded with assetdelivery (needs ROBLOX_COOKIE)."""
import sys, os, json, re, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roblox_avatar as RA
OUT = f'{RA.R}/anims/raw'; os.makedirs(OUT, exist_ok=True)
def dl(aid):
    j = RA.get(f'https://assetdelivery.roblox.com/v2/assetId/{aid}')
    loc = (j.get('locations') or [{}])[0].get('location')
    if not loc: print('  no location', aid, json.dumps(j)[:300]); return None
    with urllib.request.urlopen(urllib.request.Request(loc, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r: d = r.read()
    import gzip
    return gzip.decompress(d) if d[:2] == b'\x1f\x8b' else d
index = json.load(open(f'{OUT}/index.json')) if os.path.exists(f'{OUT}/index.json') else {}
for kw in [k.strip() for k in sys.argv[1].split(',') if k.strip()]:
    q = urllib.parse.urlencode({'Keyword': kw, 'Category': 12, 'Limit': 30, 'SortType': 0, 'IncludeNotForSale': 'true'})
    data = RA.get(f'https://catalog.roblox.com/v2/search/items/details?{q}').get('data', []); time.sleep(3)
    for it in [x for x in data if x.get('assetType') == 61][:3]:
        aid = it['id']; slug = re.sub(r'[^a-z0-9]+', '_', it['name'].lower()).strip('_')[:40]
        if slug in index: continue
        b = dl(aid); time.sleep(2)
        if not b: continue
        open(f'{OUT}/{slug}.rbxm', 'wb').write(b)
        ids = sorted(set(re.findall(rb'rbxassetid://(\d+)', b) + re.findall(rb'asset/\?id=(\d+)', b)))
        inner = []
        for k, i in enumerate(ids[:2]):
            c = dl(int(i)); time.sleep(2)
            if c: open(f'{OUT}/{slug}_anim{k}.rbxm', 'wb').write(c); inner.append(int(i))
        index[slug] = {'emote': aid, 'name': it['name'], 'anims': inner, 'kw': kw}; print('saved', slug, aid, inner, len(b))
json.dump(index, open(f'{OUT}/index.json', 'w'), indent=1)
