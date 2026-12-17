#!/usr/bin/env python3
"""submit.py <slug> - runs on GitHub Actions. Uploads jobs/<slug> + code as the private Kaggle dataset town-job,
then pushes the town-render GPU kernel for it. Writes jobs/<slug>/STATUS (the workflow commits it).
If the kernel is busy with another job, the job waits (STATUS=waiting) and collect.py submits it later.
Needs env KAGGLE_USERNAME + KAGGLE_KEY (repo secrets)."""
import os, sys, json, shutil, subprocess, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = {v: os.environ.get(v) for v in ('KAGGLE_USERNAME', 'KAGGLE_API_TOKEN', 'KAGGLE_KEY', 'KAGGLE_CONFIG_DIR')}
def accounts():
    """logged-in accounts: 1 = main (KAGGLE_*), 2 = wife's account (KAGGLE_*2), each with its own kernel/datasets/GPU quota"""
    return [1]   # Dec 17: user - never send renders to account 2 again (it stays logged in only for collecting old results)
def use(acct):
    """point the kaggle CLI + KERNEL/JOBDS/ASSETDS at account 1 or 2"""
    global U, KERNEL, JOBDS, ASSETDS, ACCT
    sfx = '' if int(acct) == 1 else str(acct)
    for v in BASE:
        val = BASE[v] if not sfx else os.environ.get(v + sfx)
        if val: os.environ[v] = val
        else: os.environ.pop(v, None)
    ACCT = int(acct); U = os.environ['KAGGLE_USERNAME']
    KERNEL = f'{U}/town-render'; JOBDS = f'{U}/town-job'; ASSETDS = f'{U}/town-assets-4k'
    print(f'-- account {ACCT}: {U}', flush=True)
use(1)
def acct_of(slug):
    try: t = open(f'{R}/jobs/{slug}/STATUS').read()
    except Exception: return 1
    import re as _re; m = _re.search(r'acct=(\d)', t); return int(m.group(1)) if m else 1

def k(*a, check=True):
    r = subprocess.run(['kaggle', *a], capture_output=True, text=True); out = (r.stdout + r.stderr).strip()
    print('kaggle', ' '.join(a), '->', out[-800:], flush=True)
    if check and r.returncode: raise SystemExit(f'kaggle {a[0]} {a[1]} failed: {out[-800:]}')
    return out
def status_file(slug, text): open(f'{R}/jobs/{slug}/STATUS', 'w').write(text.strip() + '\n')
def kernel_state():
    o = k('kernels', 'status', KERNEL, check=False).lower()
    for s in ('running', 'queued', 'complete', 'error', 'cancel'):
        if f'"{s}' in o or f'status {s}' in o or f'kernelworkerstatus.{s}' in o: return s
    return 'none'   # never pushed yet

def submit(slug, force=False, acct=None):
    """acct None: first account whose kernel is free (job.json "account" pins one). force: cancel/replace on that account."""
    jd = f'{R}/jobs/{slug}'; job = json.load(open(f'{jd}/job.json')); job['slug'] = slug
    acct = acct or job.get('account')
    if acct: use(acct); st = kernel_state()
    else:
        for a in accounts():
            use(a); st = kernel_state()
            if st not in ('running', 'queued'): break
        else:
            if force: use(acct_of(slug)); st = kernel_state()
    if st in ('running', 'queued') and not force:
        status_file(slug, f'waiting {time.strftime("%Y-%m-%d %H:%M")} (kernel busy)'); print('all kernels busy -> waiting'); return 'waiting'
    # 1) job dataset
    D = '/tmp/town-job'; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
    shutil.copytree(f'{R}/code', f'{D}/code', ignore=shutil.ignore_patterns('__pycache__', '*.blend1'))
    shutil.copytree(f'{R}/fonts', f'{D}/fonts')
    shutil.copytree(jd, f'{D}/job', ignore=shutil.ignore_patterns('STATUS', 'RENDER', 'out'))
    json.dump(job, open(f'{D}/job/job.json', 'w'), indent=1)
    try:   # resume: frames.tar from this job's latest release (a run cut by the time limit)
        rel = json.loads(subprocess.run(['gh', 'release', 'list', '--json', 'tagName,createdAt', '-L', '50'], capture_output=True, text=True).stdout or '[]')
        rel = sorted([r for r in rel if r['tagName'].startswith(f'render-{slug}-')], key=lambda r: r['createdAt'])
        if rel and not job.get('fresh'):
            d = '/tmp/prevfr'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            r = subprocess.run(['gh', 'release', 'download', rel[-1]['tagName'], '-p', 'frames.tar', '-D', d], capture_output=True, text=True)
            if os.path.exists(f'{d}/frames.tar'):
                os.makedirs(f'{D}/job/fr_prev', exist_ok=True); subprocess.run(['tar', '-xf', f'{d}/frames.tar', '-C', f'{D}/job/fr_prev'], check=True)
                print('resuming with', len(os.listdir(f'{D}/job/fr_prev')), 'frames from', rel[-1]['tagName'])
    except Exception as e: print('resume check failed', e)
    for extra in job.get('extra', []):   # repo folders the job needs when the 4K pack does not have them yet
        if os.path.isdir(f'{R}/{extra}'): shutil.copytree(f'{R}/{extra}', f'{D}/extra/{extra}', dirs_exist_ok=True)
    nonce = time.strftime('%Y%m%d%H%M%S'); open(f'{D}/TOWN_JOB', 'w').write(f'{slug} {nonce}'); open(f'{D}/0_ver_{nonce}.txt', 'w').write(slug)
    UP = '/tmp/town-job-up'; shutil.rmtree(UP, ignore_errors=True); os.makedirs(UP)   # one tar blob: Kaggle silently drops versions whose folders hold odd file names
    subprocess.run(['tar', '-cf', f'{UP}/job.bin', '-C', D, '.'], check=True)
    shutil.copy(f'{D}/TOWN_JOB', UP); shutil.copy(f'{D}/0_ver_{nonce}.txt', UP); D = UP
    print('job blob MB', round(os.path.getsize(f'{UP}/job.bin')/1e6, 1))
    json.dump({'title': 'town-job', 'id': JOBDS, 'licenses': [{'name': 'CC0-1.0'}]}, open(f'{D}/dataset-metadata.json', 'w'))
    exists = 'ready' in k('datasets', 'status', JOBDS, check=False).lower()
    o = k('datasets', 'version', '-p', D, '-m', f'job {slug}', '-r', 'skip', '-q') if exists else k('datasets', 'create', '-p', D, '-r', 'skip', '-q')
    if 'error' in o.lower() or 'invalid' in o.lower(): raise SystemExit('job dataset upload failed: ' + o[-500:])
    for i in range(90):   # 'status' says ready for the OLD version: wait until the new version's files are listed
        time.sleep(10)
        if f'0_ver_{nonce}.txt' in k('datasets', 'files', JOBDS, '--page-size', '200', check=False): print('job dataset version live after', (i+1)*10, 's'); break
    else: raise SystemExit('new town-job dataset version did not go live in 15 min')
    # 2) kernel
    KD = '/tmp/town-kernel'; shutil.rmtree(KD, ignore_errors=True); os.makedirs(KD)
    open(f'{KD}/town_render.py', 'w').write(open(f'{R}/kaggle/town_render.py').read().replace('__JOB_SLUG__', slug).replace('__NONCE__', nonce))
    src = [JOBDS]
    for ds in dict.fromkeys([ASSETDS, f"{BASE['KAGGLE_USERNAME']}/town-assets-4k"]):   # own 4K pack, else the main account's pack shared with this account
        if 'ready' in k('datasets', 'status', ds, check=False).lower(): src.append(ds); break
    meta = {'id': KERNEL, 'title': 'town-render', 'code_file': 'town_render.py', 'language': 'python', 'kernel_type': 'script',
            'is_private': True, 'enable_gpu': True, 'enable_tpu': False, 'enable_internet': True,
            'dataset_sources': src, 'competition_sources': [], 'kernel_sources': [], 'model_sources': [],
            'machine_shape': job.get('machine', 'NvidiaTeslaT4')}
    if not meta['machine_shape']: meta.pop('machine_shape')   # let Kaggle pick its default GPU
    json.dump(meta, open(f'{KD}/kernel-metadata.json', 'w'), indent=1)
    out = k('kernels', 'push', '-p', KD, check=False)
    if 'error' in out.lower() and 'machine_shape' in out.lower():   # older CLI / API without machine_shape
        meta.pop('machine_shape'); json.dump(meta, open(f'{KD}/kernel-metadata.json', 'w'), indent=1); out = k('kernels', 'push', '-p', KD)
    elif any(w in out.lower() for w in ('error', 'invalid', 'not valid', 'denied')): raise SystemExit('kernel push failed: ' + out)
    status_file(slug, f'rendering {time.strftime("%Y-%m-%d %H:%M")} mode={job.get("mode", "final")} 4k={"yes" if len(src) > 1 else "no"} acct={ACCT}')
    return 'rendering'

if __name__ == '__main__':
    a = next((x.split('=')[1] for x in sys.argv if x.startswith('--account=')), '') 
    print(submit(sys.argv[1], '--force' in sys.argv, int(a) if a else None))
