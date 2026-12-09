"""sfx_commons.py - downloads free sound effects from Wikimedia Commons (CC0 / public domain / CC BY only)
listed in assets/sfx_queries.txt into sfx/army/<name>_<k>.mp3 (mono 44.1k, trimmed, loudness-normalised)
and writes sfx/army/CREDITS.txt + sfx/army/index.json. Run by .github/workflows/sfx-commons.yml."""
import json, os, re, subprocess, sys, urllib.parse, urllib.request, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{R}/sfx/army'; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'town-assets-sfx/1.0 (github.com/horizon-academy-pk; educational video production)'}
OK = re.compile(r'^(cc0|cc-zero|public domain|pd|cc by \d|cc-by-\d|cc by$|cc-by$|attribution)', re.I)
def getj(url):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
        except Exception as e: print('retry', e); time.sleep(3 + 3 * i)
    return {}
only = set(sys.argv[1:])
idx = json.load(open(f'{OUT}/index.json')) if os.path.exists(f'{OUT}/index.json') else {}
for line in open(f'{R}/assets/sfx_queries.txt'):
    if not line.strip() or line.startswith('#'): continue
    name, words, maxs, n = [x.strip() for x in line.split('|')]
    if only and name not in only: continue
    if not only and any(k.startswith(name + '_') for k in idx): continue
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrlimit': 40,
                                'gsrsearch': f'{words} filetype:audio', 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata|mediatype'})
    pages = sorted(getj(f'https://commons.wikimedia.org/w/api.php?{q}').get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
    got = 0
    for p in pages:
        if got >= int(n): break
        ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata', {})
        lic = (md.get('LicenseShortName', {}) or {}).get('value', '')
        if not OK.search(lic.strip()) or 'sa' in lic.lower().replace('usa', ''): continue
        if ii.get('size', 0) > 60e6: continue
        src = f'/tmp/sfx_{name}'
        try:
            urllib.request.urlretrieve(ii['url'], src) if False else open(src, 'wb').write(urllib.request.urlopen(urllib.request.Request(ii['url'], headers=UA), timeout=120).read())
        except Exception as e: print('dl fail', p['title'], e); continue
        dst = f'{OUT}/{name}_{got+1}.mp3'
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-t', maxs, '-ac', '1', '-ar', '44100',
                            '-af', f'silenceremove=start_periods=1:start_threshold=-50dB,afade=t=out:st={max(0.1, float(maxs)-0.3)}:d=0.3,loudnorm=I=-18:TP=-1.5',
                            '-b:a', '128k', dst])
        if r.returncode or not os.path.exists(dst) or os.path.getsize(dst) < 3000: continue
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst], capture_output=True, text=True).stdout or 0)
        if dur < 0.3: os.remove(dst); continue
        artist = re.sub('<[^>]+>', '', (md.get('Artist', {}) or {}).get('value', 'unknown')).strip()
        idx[f'{name}_{got+1}'] = {'title': p['title'], 'license': lic, 'artist': artist, 'url': ii.get('descriptionurl'), 'dur': round(dur, 2), 'query': words}
        got += 1; print('OK', name, got, p['title'], lic, round(dur, 1), flush=True)
    if not got: print('NONE', name)
json.dump(idx, open(f'{OUT}/index.json', 'w'), indent=1)
open(f'{OUT}/CREDITS.txt', 'w').write('Sound effects from Wikimedia Commons (credit CC BY ones in the video description):\n' +
    '\n'.join(f'{k}: "{v["title"][5:]}" by {v["artist"]} - {v["license"]} - {v["url"]}' for k, v in sorted(idx.items())) + '\n')
