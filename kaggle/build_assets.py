#!/usr/bin/env python3
"""build_assets.py - runs on GitHub Actions (assets-4k.yml). Builds the 4K asset pack from assets/manifest.json:
repo binary folders + Poly Haven HDRIs/textures/models (CC0) + Sketchfab models (CC0/CC-BY, needs SKETCHFAB_TOKEN),
uploads it as the private Kaggle dataset <user>/town-assets-4k, and writes assets/catalog/ (catalog.json,
credits.txt, contact sheets) back into the repo so new chats know exactly what is in the pack."""
import os, sys, json, shutil, subprocess, time, zipfile, io, re, urllib.request, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = json.load(open(f'{R}/assets/manifest.json'))
P = os.environ.get('PACK', '/tmp/pack'); CAT = f'{R}/assets/catalog'; os.makedirs(CAT, exist_ok=True)
UA = {'User-Agent': 'town-assets-builder/1.0 (github.com/horizon-academy-pk)'}
SF = os.environ.get('SKETCHFAB_TOKEN'); ONLY = sys.argv[1:]   # e.g. "hdri textures" to rebuild part (still uploads all)
catalog = {'hdri': [], 'textures': [], 'models': [], 'sketchfab': [], 'built': time.strftime('%Y-%m-%d %H:%M UTC')}
credits = []

def get(url, hdr=None, tries=4):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(hdr or {})}), timeout=120) as r: return r.read()
        except Exception as e:
            print('retry', url[:100], e, flush=True); time.sleep(3*(t+1))
    raise RuntimeError('download failed ' + url)
def getj(url, hdr=None): return json.loads(get(url, hdr))
def save(url, path, hdr=None):
    if os.path.exists(path) and os.path.getsize(path) > 0: return path
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(get(url, hdr)); return path
def want(part): return not ONLY or part in ONLY

# ---------- repo folders (already checked out by the workflow)
os.makedirs(P, exist_ok=True)
for d in M['repo_folders']:
    if os.path.isdir(f'{R}/{d}') and not os.path.exists(f'{P}/{d}'): shutil.copytree(f'{R}/{d}', f'{P}/{d}', ignore=shutil.ignore_patterns('*.blend1', '__pycache__'))

# ---------- Poly Haven
def ph_list(t): return getj(f'https://api.polyhaven.com/assets?t={t}')
def ph_pick(lst, cats=None, kw=None, limit=3, taken=()):
    c = [(k, v) for k, v in lst.items() if k not in taken
         and (not cats or all(x in v.get('categories', []) for x in cats))
         and (not kw or kw in k.lower() or kw in v.get('name', '').lower().replace(' ', '_'))]
    c.sort(key=lambda kv: -kv[1].get('download_count', 0)); return [k for k, _ in c[:limit]]
if want('hdri'):
    H = M['hdri']; L = ph_list('hdris'); ids = [(e['id'], e.get('as', e['id'])) for e in H['ids'] if e['id'] in L]
    for q in H['queries']: ids += [(i, i) for i in ph_pick(L, q.get('categories'), None, q['limit'], {a for a, _ in ids})]
    for i, name in ids:
        try:
            f = getj(f'https://api.polyhaven.com/files/{i}')['hdri']; r = H['res'] if H['res'] in f else sorted(f)[-1]
            save(f[r]['hdr']['url'], f'{P}/4k/hdri/{name}.hdr')
            catalog['hdri'].append({'name': name, 'id': i, 'res': r, 'categories': L[i].get('categories'), 'thumb': f'https://cdn.polyhaven.com/asset_img/thumbs/{i}.png?width=256&height=256'})
            print('hdri', name, flush=True)
        except Exception as e: print('hdri FAIL', i, e)
if want('textures'):
    T = M['textures']; L = ph_list('textures'); taken = set()
    for q in T['keywords']:
        for i in ph_pick(L, None, q['k'], q['limit'], taken):
            taken.add(i)
            try:
                f = getj(f'https://api.polyhaven.com/files/{i}'); got = {}
                for m in T['maps']:
                    if m in f:
                        r = T['res'] if T['res'] in f[m] else sorted(f[m])[-1]; fmt = 'jpg' if 'jpg' in f[m][r] else sorted(f[m][r])[0]
                        got[m] = os.path.relpath(save(f[m][r][fmt]['url'], f'{P}/4k/tex/{i}/{m}.{fmt}'), P)
                catalog['textures'].append({'id': i, 'kw': q['k'], 'maps': got, 'thumb': f'https://cdn.polyhaven.com/asset_img/thumbs/{i}.png?width=256&height=256'})
                print('tex', i, flush=True)
            except Exception as e: print('tex FAIL', i, e)
if want('models'):
    Mo = M['models']; L = ph_list('models'); taken = set()
    for q in Mo['keywords']:
        for i in ph_pick(L, None, q['k'], q['limit'], taken):
            taken.add(i)
            try:
                g = getj(f'https://api.polyhaven.com/files/{i}')['gltf']; r = Mo['res'] if Mo['res'] in g else sorted(g)[0]; e = g[r]['gltf']
                d = f'{P}/4k/models/ph/{i}'; main = save(e['url'], f'{d}/{i}.gltf')
                for rel, inc in e.get('include', {}).items(): save(inc['url'], f'{d}/{rel}')
                catalog['models'].append({'id': i, 'kw': q['k'], 'file': os.path.relpath(main, P), 'categories': L[i].get('categories'), 'thumb': f'https://cdn.polyhaven.com/asset_img/thumbs/{i}.png?width=256&height=256'})
                print('model', i, flush=True)
            except Exception as e: print('model FAIL', i, e)

# ---------- Sketchfab (search -> top by likes; or pinned uids)
if want('sketchfab'):
    S = M['sketchfab']; AH = {'Authorization': f'Token {SF}'} if SF else None; seen = set()
    if not SF: print('SKETCHFAB_TOKEN missing: skipping Sketchfab models')
    def sf_get(uid, meta, q):
        if uid in seen: return
        seen.add(uid)
        try:
            dl = getj(f'https://api.sketchfab.com/v3/models/{uid}/download', AH)
            slug = re.sub(r'[^a-z0-9]+', '_', meta.get('name', uid).lower()).strip('_')[:40] + '_' + uid[:6]
            if 'glb' in dl: f = save(dl['glb']['url'], f'{P}/4k/models/sf/{slug}.glb')
            else:
                z = zipfile.ZipFile(io.BytesIO(get(dl['gltf']['url']))); d = f'{P}/4k/models/sf/{slug}'; z.extractall(d)
                f = next((os.path.join(a, b) for a, _, bs in os.walk(d) for b in bs if b.endswith('.gltf')), d)
            lic = meta.get('license', {}) or {}; user = meta.get('user', {}) or {}
            th = sorted((meta.get('thumbnails', {}) or {}).get('images', []), key=lambda x: abs(x.get('width', 0)-256))
            catalog['sketchfab'].append({'uid': uid, 'name': meta.get('name'), 'q': q, 'file': os.path.relpath(f, P), 'faces': meta.get('faceCount'),
                                         'license': lic.get('label') or lic.get('slug'), 'author': user.get('displayName') or user.get('username'),
                                         'url': meta.get('viewerUrl'), 'thumb': th[0]['url'] if th else None})
            if 'cc0' not in str(lic.get('slug', '')).lower():
                credits.append(f'"{meta.get("name")}" by {user.get("displayName") or user.get("username")} ({meta.get("viewerUrl")}) - {lic.get("label", "CC BY")}')
            print('sketchfab', slug, flush=True)
        except Exception as e: print('sketchfab FAIL', uid, e)
    if SF:
        for uid in S.get('uids', []):
            try: sf_get(uid, getj(f'https://api.sketchfab.com/v3/models/{uid}', AH), 'pinned')
            except Exception as e: print('pinned FAIL', uid, e)
        for q in S['queries']:
            res = []
            for lic in S['licenses']:
                p = urllib.parse.urlencode({'type': 'models', 'q': q['q'], 'downloadable': 'true', 'license': lic, 'max_face_count': S['max_faces'], 'sort_by': '-likeCount', 'count': 12})
                try: res += getj(f'https://api.sketchfab.com/v3/search?{p}', AH).get('results', [])
                except Exception as e: print('search FAIL', q, e)
            res.sort(key=lambda m: -(m.get('likeCount') or 0))
            for m in res[:q['limit']]: sf_get(m['uid'], m, q['q'])

# ---------- catalog, credits, contact sheets (into the repo) + marker
json.dump(catalog, open(f'{CAT}/catalog.json', 'w'), indent=1)
open(f'{CAT}/credits.txt', 'w').write('3D models (CC BY) - credit in video descriptions:\n' + '\n'.join(sorted(set(credits))) + '\nHDRIs, textures and props: Poly Haven (CC0)\n')
def sheet(items, label, path, cols=6):
    from PIL import Image, ImageDraw, ImageFont
    items = [x for x in items if x.get('thumb')]
    if not items: return
    W = 256; rows = -(-len(items)//cols); im = Image.new('RGB', (cols*W, rows*(W+34)), (20, 20, 24)); d = ImageDraw.Draw(im)
    try: F = ImageFont.truetype(f'{R}/fonts/Poppins-Medium.ttf', 15)
    except Exception: F = ImageFont.load_default()
    for n, x in enumerate(items):
        try: t = Image.open(io.BytesIO(get(x['thumb']))).convert('RGB'); t.thumbnail((W, W)); im.paste(t, ((n % cols)*W, (n//cols)*(W+34)))
        except Exception: pass
        d.text(((n % cols)*W+4, (n//cols)*(W+34)+W+6), f'{n}:{label(x)}'[:30], font=F, fill=(240, 240, 240))
    im.save(path, quality=85)
sheet(catalog['hdri'], lambda x: x['name'], f'{CAT}/hdri.jpg')
sheet(catalog['textures'], lambda x: x['id'], f'{CAT}/textures.jpg')
sheet(catalog['models'], lambda x: x['id'], f'{CAT}/models.jpg')
sheet(catalog['sketchfab'], lambda x: (x['name'] or '')[:22], f'{CAT}/sketchfab.jpg')
shutil.copy(f'{CAT}/catalog.json', f'{P}/catalog.json'); shutil.copy(f'{CAT}/credits.txt', f'{P}/credits.txt'); open(f'{P}/TOWN_ASSETS', 'w').write(catalog['built'])
print('pack size', subprocess.run(['du', '-sh', P], capture_output=True, text=True).stdout)

# ---------- upload to Kaggle
U = os.environ.get('KAGGLE_USERNAME')
if U and '--no-upload' not in os.environ.get('BUILD_FLAGS', ''):
    DS = f'{U}/town-assets-4k'; UP = '/tmp/pack-up'; shutil.rmtree(UP, ignore_errors=True); os.makedirs(UP)
    subprocess.run(['tar', '-cf', f'{UP}/pack.bin', '-C', P, '.'], check=True); shutil.rmtree(P)   # one blob (see submit.py); frees runner disk
    open(f'{UP}/TOWN_ASSETS', 'w').write(catalog['built']); shutil.copy(f'{CAT}/catalog.json', UP); P = UP
    print('pack blob GB', round(os.path.getsize(f'{UP}/pack.bin')/1e9, 2), flush=True)
    json.dump({'title': 'town-assets-4k', 'id': DS, 'licenses': [{'name': 'other'}]}, open(f'{P}/dataset-metadata.json', 'w'))
    st = subprocess.run(['kaggle', 'datasets', 'status', DS], capture_output=True, text=True); print(st.stdout, st.stderr)
    cmd = ['kaggle', 'datasets', 'version', '-p', P, '-m', 'pack ' + catalog['built'], '-r', 'skip', '-q'] if 'ready' in st.stdout.lower() else ['kaggle', 'datasets', 'create', '-p', P, '-r', 'skip', '-q']
    r = subprocess.run(cmd, capture_output=True, text=True); print(r.stdout[-2000:], r.stderr[-2000:])
    if r.returncode or any(w in (r.stdout + r.stderr).lower() for w in ('error', 'invalid', 'denied')): sys.exit('kaggle upload failed')
