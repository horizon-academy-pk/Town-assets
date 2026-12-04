#!/usr/bin/env python3
"""collect.py - runs on GitHub Actions (every 2 h + on demand). If the town-render kernel finished, downloads its
output and publishes it as the GitHub release render-<slug>-<n>, marks jobs/<slug>/STATUS done/failed, then submits
the next waiting job. Needs KAGGLE_USERNAME, KAGGLE_KEY, GH_TOKEN (the workflow's GITHUB_TOKEN)."""
import os, glob, json, subprocess, time, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import submit as SM
from submit import k, kernel_state, status_file, submit, R

def jobs_with(word):
    out = []
    for p in sorted(glob.glob(f'{R}/jobs/*/STATUS'), key=lambda p: open(p).read().split()[1:3]):
        if open(p).read().startswith(word): out.append(os.path.basename(os.path.dirname(p)))
    return out

STUCK_MIN = 40   # a job queued this long on one account moves to the other account if its GPU is free
def move_if_stuck(slug):
    try: age_m = (time.time()-time.mktime(time.strptime(' '.join(open(f'{R}/jobs/{slug}/STATUS').read().split()[1:3]), '%Y-%m-%d %H:%M')))/60
    except Exception: return
    if age_m < STUCK_MIN: return
    here = SM.ACCT
    for a in SM.accounts():
        if a == here: continue
        SM.use(a)
        if kernel_state() in ('running', 'queued'): continue
        if any(SM.acct_of(j) == a for j in jobs_with('rendering') if j != slug):   # that account still holds another job's uncollected output
            print('account', a, 'has an uncollected job - not moving'); continue
        if 'ready' not in k('datasets', 'status', SM.ASSETDS, check=False).lower(): print('account', a, 'has no 4K pack yet - not moving'); continue
        print(f'job {slug} queued {age_m:.0f} min on account {here} -> moving to account {a}'); submit(slug, acct=a); return

def collect_one(slug):
    SM.use(SM.acct_of(slug)); st = kernel_state(); print('job', slug, 'account', SM.ACCT, 'kernel state', st)
    if st == 'queued': return move_if_stuck(slug)
    if st not in ('complete', 'error', 'cancel'): return
    O = f'/tmp/out-{slug}'; os.makedirs(O, exist_ok=True)
    k('kernels', 'output', SM.KERNEL, '-p', O, '-o', check=False)
    files = [f for f in glob.glob(f'{O}/**/*', recursive=True) if os.path.isfile(f)]
    print('output files', [os.path.relpath(f, O) for f in files])
    S = json.load(open(f'{O}/status.json')) if os.path.exists(f'{O}/status.json') else {'state': 'failed', 'error': f'kernel {st}, no status.json'}
    try: age_h = (time.time()-time.mktime(time.strptime(' '.join(open(f'{R}/jobs/{slug}/STATUS').read().split()[1:3]), '%Y-%m-%d %H:%M')))/3600   # STATUS times are UTC on the runner
    except Exception: age_h = 99
    if S.get('job') not in (slug, None) and age_h < 13:   # output of the previous run: this job has not started yet
        print('stale output from', S.get('job'), '- job', slug, 'not finished yet'); return
    ok = S.get('state') == 'done'; partial = S.get('state') == 'partial'
    tag = f'render-{slug}-{time.strftime("%m%d-%H%M")}'
    notes = json.dumps(S, indent=1)
    up, seen = [], set()   # release asset names must be unique (sheet.jpg is also in stills/)
    for f in sorted(files, key=lambda f: f.count('/')):
        if f.endswith(('.mp4', '.jpg', '.json', '.txt', '.log', '.tar')) and os.path.basename(f) not in seen: seen.add(os.path.basename(f)); up.append(f)
    big = [f for f in up if os.path.getsize(f) > 1.9e9]
    for f in big: up.remove(f)
    subprocess.run(['gh', 'release', 'create', tag, *up, '--title', f'{slug} ({"done" if ok else "FAILED"})', '--notes', notes[:12000],
                    '--prerelease'], check=True)
    status_file(slug, f'{"done" if ok else "partial" if partial else "failed"} {time.strftime("%Y-%m-%d %H:%M")} release={tag}')

def adopt_finished():
    """a version left queued on one account can still run after its job moved to the other account (Kaggle can't cancel
    from the API). Any COMPLETE kernel whose output belongs to a job still 'rendering' is adopted, so no render is lost."""
    for a in SM.accounts():
        SM.use(a)
        if kernel_state() not in ('complete', 'error'): continue
        O = f'/tmp/peek-{a}'; os.makedirs(O, exist_ok=True)
        k('kernels', 'output', SM.KERNEL, '-p', O, '-o', check=False)
        try: job = json.load(open(f'{O}/status.json')).get('job')
        except Exception: continue
        if job in jobs_with('rendering') and SM.acct_of(job) != a:
            t = open(f'{R}/jobs/{job}/STATUS').read()
            t = re.sub(r'acct=\d', f'acct={a}', t) if 'acct=' in t else t.strip()+f' acct={a}\n'
            open(f'{R}/jobs/{job}/STATUS', 'w').write(t); print('adopted finished output of', job, 'from account', a)
adopt_finished()
for slug in jobs_with('rendering'): collect_one(slug)
for a in SM.accounts():   # free kernel on any account -> next waiting job
    waiting = jobs_with('waiting')
    if not waiting: break
    SM.use(a)
    if kernel_state() not in ('running', 'queued'): print('submitting waiting job', waiting[0], 'on account', a, submit(waiting[0], acct=a))
