import json, urllib.request, sys
m = json.load(open('avatars/pinkgirl/meta.json')); h = m['mtl']
urls = [f'https://{p}{k}.rbxcdn.com/{h}' for p in ('t', 'c') for k in range(8)] + [f'https://tr.rbxcdn.com/{h}', f'https://tr.rbxcdn.com/{h}/0/0/Mtl', f'https://t0.rbxcdn.com/{h.replace("30DAY-","")}']
for u in urls:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20); print('OK', u, len(r.read()))
    except Exception as e: print(getattr(e, 'code', e), u)
