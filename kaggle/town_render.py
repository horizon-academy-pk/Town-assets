# town_render.py - runs ON KAGGLE (script kernel, GPU T4 x2, internet on). Pushed by kaggle/submit.py.
# Inputs (Kaggle datasets): <user>/town-job (code/, fonts/, job/<slug>/..., TOWN_JOB marker)
#                           <user>/town-assets-4k (rigs faces sets bk sfx music hdr glb mixamo tex + 4k/, TOWN_ASSETS marker)
# Output (/kaggle/working): <slug>.mp4, chk.jpg, sheet.jpg (stills mode), status.json, log.txt
import os, sys, json, glob, subprocess, shutil, time, tarfile, zipfile
JOB_SLUG = '__JOB_SLUG__'; NONCE = '__NONCE__'        # filled in by submit.py
T_START = time.time(); OUTD = '/kaggle/working'; LOG = open(f'{OUTD}/log.txt', 'a')
STATUS = {'job': JOB_SLUG, 'state': 'starting', 'started': time.strftime('%Y-%m-%d %H:%M:%S')}

def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()
def scan_result():
    """first line of the in-scene director's check: '<n> unresolved ERROR, <m> shots auto-fixed'"""
    try: return open(f'{OUTD}/scan/scan.txt').readline().strip()
    except Exception: return 'no scan report'
def save_status(**k):
    STATUS.update(k); STATUS['elapsed_min'] = round((time.time()-T_START)/60, 1)
    json.dump(STATUS, open(f'{OUTD}/status.json', 'w'), indent=1)
def sh(cmd, check=True, env=None, **kw):
    log('$', cmd if isinstance(cmd, str) else ' '.join(cmd))
    r = subprocess.run(cmd, shell=isinstance(cmd, str), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **kw)
    LOG.write(r.stdout[-20000:]); LOG.flush()
    if check and r.returncode: raise RuntimeError(f'command failed ({r.returncode}): {cmd}\n{r.stdout[-3000:]}')
    return r.stdout

def find_root(marker):
    """Kaggle mounts datasets under /kaggle/input/... (the layout has changed over time) and may leave zips unextracted."""
    for p in glob.glob(f'/kaggle/input/**/{marker}', recursive=True): return os.path.dirname(p)
    for a in glob.glob('/kaggle/input/**/*.zip', recursive=True) + glob.glob('/kaggle/input/**/*.tar*', recursive=True):
        d = '/tmp/unpack/' + os.path.basename(a).split('.')[0]
        if not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
            (zipfile.ZipFile(a).extractall if a.endswith('.zip') else tarfile.open(a).extractall)(d)
        for p in glob.glob(f'{d}/**/{marker}', recursive=True): return os.path.dirname(p)
    return None

try:
    save_status()
    def materialize(root, name):
        """Kaggle keeps folders uploaded with --dir-mode zip either extracted or as <folder>.zip: unzip those to /tmp."""
        if root and os.path.exists(f'{root}/{name}.bin') or root and glob.glob(f'{root}/*.bin'):
            b = (glob.glob(f'{root}/*.bin'))[0]; d = f'/tmp/mat/{name}'
            if not os.path.isdir(d): os.makedirs(d); t0 = time.time(); subprocess.run(['tar', '-xf', b, '-C', d], check=True); log('unpacked', b, round(time.time()-t0), 's')
            return d
        if not root or not glob.glob(f'{root}/*.zip'): return root
        d = f'/tmp/mat/{name}'; os.makedirs(d, exist_ok=True)
        for x in os.listdir(root):
            s = f'{root}/{x}'
            if x.endswith('.zip'):
                if not os.path.isdir(f'{d}/{x[:-4]}'): zipfile.ZipFile(s).extractall(f'{d}/{x[:-4]}')
            elif not os.path.exists(f'{d}/{x}'): os.symlink(s, f'{d}/{x}')
        for x in os.listdir(d):   # zips that held a single top folder of the same name -> flatten
            if os.path.isdir(f'{d}/{x}/{x}') and len(os.listdir(f'{d}/{x}')) == 1: os.rename(f'{d}/{x}/{x}', f'{d}/{x}.tmp'); os.rmdir(f'{d}/{x}'); os.rename(f'{d}/{x}.tmp', f'{d}/{x}')
        return d
    JR = materialize(find_root('TOWN_JOB'), 'job'); AR = materialize(find_root('TOWN_ASSETS'), 'assets')
    log('job root', JR, 'assets root', AR); sh('nvidia-smi -L', check=False)
    if not JR: raise RuntimeError('town-job dataset not attached / not found under /kaggle/input')
    got = open(f'{JR}/TOWN_JOB').read().split() if os.path.exists(f'{JR}/TOWN_JOB') else []
    if not NONCE.startswith('__') and got[-1:] != [NONCE]: raise RuntimeError(f'stale town-job dataset mounted ({got}), wanted {NONCE}')
    J = json.load(open(f'{JR}/job/job.json'))
    if J['slug'] != JOB_SLUG: raise RuntimeError(f'stale town-job dataset: has {J["slug"]}, kernel wants {JOB_SLUG} (dataset version not ready yet)')
    MODE = J.get('mode', 'final'); SIZE = os.environ.get('TOWN_SIZE') or J.get('size', '1080x1920')

    # ---- BT_ASSETS = code from the job + binary folders from the assets pack (or the job, for small extras)
    TA = '/tmp/town-assets'; os.makedirs(TA, exist_ok=True)
    shutil.copytree(f'{JR}/code', f'{TA}/code', dirs_exist_ok=True)
    def tree(r, depth=2):
        out = []
        for a, ds, fs in os.walk(r, followlinks=True):
            lv = a[len(r):].count(os.sep)
            if lv >= depth: ds[:] = []; continue
            out.append(f'{a}: {sorted(ds)[:12]} {len(fs)} files')
        return '\n'.join(out[:40])
    for r in (JR, AR):
        if r: log('layout\n' + tree(r))
    roots = [r for r in (AR, f'{JR}/extra', JR) if r and os.path.isdir(r)]
    for name in ('rigs', 'faces', 'sets', 'bk', 'sfx', 'music', 'hdr', 'glb', 'mixamo', 'tex', '4k'):   # find each folder wherever Kaggle put it
        if os.path.exists(f'{TA}/{name}'): continue
        hit = next((p for r in roots for p in [f'{r}/{name}'] + sorted(glob.glob(f'{r}/*/{name}')) + sorted(glob.glob(f'{r}/*/*/{name}')) if os.path.isdir(p)), None)
        if hit: os.symlink(hit, f'{TA}/{name}'); log('asset folder', name, '->', hit)
    for root in roots[:2]:
        for d in os.listdir(root):
            if d in ('code',) or d.startswith('.') or not os.path.isdir(f'{root}/{d}'): continue
            dst = f'{TA}/{d}'
            if not os.path.exists(dst): os.symlink(f'{root}/{d}', dst)
            elif os.path.islink(dst) and os.path.realpath(dst) == os.path.realpath(f'{root}/{d}'): continue
            elif d == '4k': continue   # never copy the big pack around
            elif os.path.islink(dst):   # merge job extras over the pack: copy into a real dir
                src0 = os.readlink(dst); os.unlink(dst); shutil.copytree(src0, dst, symlinks=True); shutil.copytree(f'{root}/{d}', dst, dirs_exist_ok=True)
            else: shutil.copytree(f'{root}/{d}', dst, dirs_exist_ok=True)
    if not AR:   # no 4K pack yet: the job carries everything it needs in extra/
        log('WARNING: town-assets-4k not attached, using only job extras')
    log('BT_ASSETS:', sorted(os.listdir(TA)))

    # ---- fonts + ffmpeg
    fd = '/usr/share/fonts/truetype/google-fonts'; os.makedirs(fd, exist_ok=True)
    for f in glob.glob(f'{JR}/fonts/*.ttf'): shutil.copy(f, fd)
    sh('fc-cache -f >/dev/null 2>&1 || true', check=False)
    if not shutil.which('ffmpeg'): sh('apt-get -qq update && apt-get -qq install -y ffmpeg >/dev/null', check=False)
    if not shutil.which('ffmpeg'):
        sh([sys.executable, '-m', 'pip', 'install', '-q', 'imageio-ffmpeg']); import imageio_ffmpeg
        os.symlink(imageio_ffmpeg.get_ffmpeg_exe(), '/usr/local/bin/ffmpeg')

    # ---- Python 3.13 + bpy (the bpy wheel is tied to its Python version; Kaggle's own Python is older)
    BPY = J.get('bpy', '5.3.0'); VPY = '/tmp/venv/bin/python'
    if not os.path.exists(VPY):
        sh([sys.executable, '-m', 'pip', 'install', '-q', 'uv'])
        sh('uv venv -q -p 3.13 /tmp/venv')
        sh(f'uv pip install -q --python {VPY} bpy=={BPY} soundfile scipy pillow numpy lz4 zstandard')
    probe = sh([VPY, '-I', '-c', "import bpy;p=bpy.context.preferences.addons['cycles'].preferences;r=[]\n"
                "for k in ('OPTIX','CUDA'):\n p.compute_device_type=k;p.refresh_devices();r+=[(d.type,d.name) for d in p.devices if d.type==k]\nprint('DEVICES',r)"], check=False)
    devs = [l for l in probe.splitlines() if l.startswith('DEVICES')]; log(devs)
    if (not devs or ('OPTIX' not in devs[0] and 'CUDA' not in devs[0])) and not os.environ.get('TOWN_ALLOW_CPU'): raise RuntimeError('bpy sees no CUDA/OptiX GPU - check the accelerator is GPU T4 x2\n' + probe[-2000:])

    # ---- work folder
    W = f'/tmp/work/{JOB_SLUG}'; shutil.copytree(f'{JR}/job', W, dirs_exist_ok=True)
    if JOB_SLUG == 'tunnel01' and J.get('scene') == 'platform-seven-sample':
        save_status(state='rendering', mode='sample', devices=devs, frames_needed=480)
        subprocess.run([VPY, '-I', f'{W}/render.py'], cwd=W,
                       env=dict(os.environ, BT_ASSETS=TA, PYTHONUNBUFFERED='1'), check=True)
        if not os.path.getsize(f'{OUTD}/Platform_Seven_20s.mp4'):
            raise RuntimeError('The sample MP4 is empty')
        save_status(state='done', frames_done=480)
        sys.exit(0)
    if JOB_SLUG == 'bell01' and J.get('scene') == 'thirteenth-bell':
        save_status(state='rendering', mode=MODE, devices=devs, frames_needed=2688)
        subprocess.run([VPY, '-I', f'{W}/render.py'], cwd=W,
                       env=dict(os.environ, BT_ASSETS=TA, PYTHONUNBUFFERED='1'), check=True)
        if not os.path.getsize(f'{OUTD}/The_Thirteenth_Bell.mp4'):
            raise RuntimeError('The final MP4 is empty')
        save_status(state='done', frames_done=2688)
        log('DONE', JOB_SLUG)
        sys.exit(0)
    SP = f'{W}/{J.get("story", JOB_SLUG + ".json")}'; S = json.load(open(SP))
    if J.get('fps'): S['fps'] = J['fps']
    if J.get('overrides'): S.update(J['overrides'])
    json.dump(S, open(SP, 'w'), indent=1)
    if not os.path.exists(f'{W}/durs.json'):
        sh([VPY, '-I', f'{TA}/code/bt_post.py', SP, '--durs'], env=dict(os.environ, BT_ASSETS=TA), check=False)
    durs = json.load(open(f'{W}/durs.json')) if os.path.exists(f'{W}/durs.json') else [2.5]*len(S['shots'])
    DANCE = S.get('kind') == 'dance'   # bt_dance.py: real Roblox avatars + emotes (no voice, music only)
    IY = S.get('kind') == 'insideyou'  # iy_render.py: Inside You (realistic humans + x-ray anatomy)
    RS = f'{TA}/code/' + ('bt_dance.py' if DANCE else 'iy_render.py' if IY else 'bt_render.py')
    if IY: os.environ['IY_HOME'] = f'{TA}/insideyou'
    if DANCE: durs = [b*60.0/S.get('bpm', 120) for b in [sh_.get('beats', S.get('beatsPerShot', 4)) for sh_ in S['shots']]]
    fps = S.get('fps', 24); sel = [int(x) for x in str(J['shots']).split(',')] if J.get('shots') else range(len(durs))
    need = sum(max(1, round(durs[i]*fps)) for i in sel)   # only the shots this job renders
    if DANCE: need = int(round(sum(durs)*fps))
    ngpu = max(1, len([l for l in sh('nvidia-smi -L', check=False).splitlines() if l.startswith('GPU')]))
    ENV = dict(os.environ, BT_ASSETS=TA, BT_GPU='1', BT_SIZE=SIZE, BT_EXT='jpg', PYTHONUNBUFFERED='1', SCAN_OUT=f'{OUTD}/scan')   # bt_scan reports + per-shot fixes land in the output
    extra = ['--shots', J['shots']] if J.get('shots') else []
    save_status(state='rendering', mode=MODE, frames_needed=need, gpus=ngpu, devices=devs[0])

    if MODE == 'stills':
        sh([VPY, '-I', RS, SP, '--still'] + extra, env=ENV)
        shutil.copy(f'{W}/stills/sheet.jpg', f'{OUTD}/sheet.jpg')
        os.makedirs(f'{OUTD}/stills', exist_ok=True)
        for f in sorted(glob.glob(f'{W}/stills/s*.jpg')): shutil.copy(f, f'{OUTD}/stills/')
        if os.path.exists(f'{OUTD}/scan/scan.txt'): shutil.copy(f'{OUTD}/scan/scan.txt', f'{OUTD}/scan.txt')
        save_status(state='done', mode=MODE, scan=scan_result()); raise SystemExit(0)

    # ---- full render: one Blender process per GPU, restart crashed ones, stop before the 12 h limit
    BUDGET = J.get('budget_h', 10.8)*3600; FR = f'{OUTD}/fr'; os.makedirs(FR, exist_ok=True)   # frames live in the output: a run cut by the time limit keeps them
    if os.path.isdir(f'{W}/fr_prev'):   # frames from an earlier partial run of this job (shipped by submit.py)
        for f in glob.glob(f'{W}/fr_prev/*.jpg'): shutil.move(f, FR)
        log('resumed with', len(glob.glob(f'{FR}/*.jpg')), 'frames from the previous run')
    if os.path.lexists(f'{W}/fr'): os.remove(f'{W}/fr') if os.path.islink(f'{W}/fr') else shutil.rmtree(f'{W}/fr')
    os.symlink(FR, f'{W}/fr')
    have = lambda: len(glob.glob(f'{FR}/*.jpg')); tries = 0
    while have() < need and tries < 6 and time.time()-T_START < BUDGET:
        t_r = time.time()
        procs = [subprocess.Popen([VPY, '-I', RS, SP, '--part', f'{k}/{ngpu}'] + extra,
                                  env=dict(ENV, BT_GPU_ID=str(k)), stdout=open(f'{W}/render{k}.log', 'a'), stderr=subprocess.STDOUT) for k in range(ngpu)]
        h0 = have(); last_change = time.time(); last_h = h0
        while any(p.poll() is None for p in procs):
            time.sleep(60); h = have(); rate = max(h-h0, 0)/max(1, time.time()-t_r) or 1e-6
            if h != last_h: last_h, last_change = h, time.time()
            tails = []
            for k in range(ngpu):
                try: tails.append(open(f'{W}/render{k}.log').read()[-400:].strip().splitlines()[-1][:120])
                except Exception: pass
            log('GPU log:', ' | '.join(tails))
            if time.time()-last_change > 900:   # no new frame for 15 min = hung Blender: kill, the loop restarts it
                log('STALL: no new frame for 15 min - restarting the render processes')
                for p in procs: p.kill()
            save_status(frames_done=h, s_per_frame=round(1/max(rate, 1e-6), 2), eta_min=round((need-h)/max(rate, 1e-6)/60, 1))
            log(f'PROGRESS {h}/{need} frames ({100*h//max(1,need)}%), {round(1/max(rate,1e-6),1)} s/frame, ETA {round((need-h)/max(rate,1e-6)/60)} min')   # shows on the Kaggle Logs page
            if time.time()-T_START > BUDGET:
                for p in procs: p.kill()
        tries += 1; log('render pass', tries, 'frames', have(), '/', need)
    for k in range(ngpu):
        if os.path.exists(f'{W}/render{k}.log'): LOG.write(open(f'{W}/render{k}.log').read()[-6000:])
    if extra: save_status(state='done', note='partial shots render (test)');
    if have() < need and not extra:
        subprocess.run(['tar', '-cf', f'{OUTD}/frames.tar', '-C', FR, '.'], check=False); shutil.rmtree(FR, ignore_errors=True)
        save_status(state='partial', frames_done=have()); log(f'PARTIAL: {have()}/{need} frames kept in the output; submitting the job again resumes from them')
        raise SystemExit(0)

    # ---- post: grade, captions, audio mix, encode
    if extra:   # test of a few shots: plain clip of what was rendered, no audio
        sh(f'ffmpeg -v error -y -framerate {fps} -pattern_type glob -i "{FR}/*.jpg" -c:v libx264 -crf 20 -pix_fmt yuv420p {W}/_test_v.mp4')
        # the shots' voice clips under the test clip, so acting can be judged against the voice (Dec 5 2026)
        wavs = [(i, f'{W}/audio/s{i:02d}.wav') for i in sel]; ins = ''.join(f' -i {w}' for _, w in wavs if os.path.exists(w))
        okw = [(i, w) for i, w in wavs if os.path.exists(w)]
        if okw and len(okw) == len(wavs):
            fc = ''.join(f'[{k+1}:a]aresample=48000,apad=pad_dur={round(durs[i]*fps)/fps:.3f},atrim=end={round(durs[i]*fps)/fps:.3f}[a{k}];' for k, (i, _) in enumerate(okw))
            fc += ''.join(f'[a{k}]' for k in range(len(okw))) + f'concat=n={len(okw)}:v=0:a=1[aout]'
            r = sh(f'ffmpeg -v error -y -i {W}/_test_v.mp4{ins} -filter_complex "{fc}" -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 160k -shortest {OUTD}/{JOB_SLUG}_test.mp4', check=False)
        if not os.path.exists(f'{OUTD}/{JOB_SLUG}_test.mp4'): shutil.copy(f'{W}/_test_v.mp4', f'{OUTD}/{JOB_SLUG}_test.mp4')
    else:
        if DANCE:
            sh([VPY, '-I', RS, SP, '--encode'], env=ENV, cwd=W)
            sh(f'ffmpeg -v error -y -i {W}/{S.get("slug", JOB_SLUG)}.mp4 -vf "fps=1,scale=216:-1,tile=8x4" -frames:v 1 {W}/chk.jpg', check=False)
        elif IY: sh([VPY, '-I', f'{TA}/code/iy_post.py', SP, '--final'], env=dict(ENV, IY_HOME=f'{TA}/insideyou'), cwd=W)
        else: sh([VPY, '-I', f'{TA}/code/bt_post.py', SP, '--final'], env=ENV, cwd=W)
        for f in (f'{W}/{S.get("slug", JOB_SLUG)}.mp4', f'{W}/chk.jpg'): shutil.copy(f, OUTD)
        shutil.rmtree(FR, ignore_errors=True)   # done: frames not needed in the output
    if os.path.exists(f'{OUTD}/scan/scan.txt'): shutil.copy(f'{OUTD}/scan/scan.txt', f'{OUTD}/scan.txt')
    save_status(state='done', frames_done=have(), scan=scan_result())
    log('DONE')
except SystemExit: pass
except Exception as e:
    import traceback; log('ERROR', e); LOG.write(traceback.format_exc()); save_status(state='failed', error=str(e)[:1500])
    # no re-raise: a clean exit keeps /kaggle/working (log + status) downloadable; collect.py reads status.json
