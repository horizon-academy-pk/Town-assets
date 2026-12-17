# bt_act.py - acting plan for every character in a shot (pure python: used by bt_render AND bt_check).
# Why (Dec 5 2026, mailbox01): avatars got ONE looping animation per shot and a fixed face, so nothing reacted
# to the voice. The old Remotion pipelines acted well because every action was timed to a WORD. Same here:
#   chars[].act  = [[when, action, face?, {opts}], ...]   when = seconds | "w:word" | "w:word#2" | "w:word-0.2" | "60%"
#   chars[].face = starting expression (bt_face.EXPR), chars[].look = 'cam' | '<char id>' | [x,y,z]
#   chars[].talk = true (whole line) | "q" (only the quoted part of the line) | [[t0,t1],...]  -> lip flap from the voice
#   opts: look (new gaze target), amt (0..1 gesture size), hold (s) for one-shots
# Life rules (auto, so nobody freezes): blinks every 2-4.5 s, a blink on every face change, gaze shifts to the
# subject named in the line, a micro beat (look/nod/weight shift) wherever 2 s pass with nothing new.
import os, re, json, math, random

ACTIONS = {   # action -> (kind, default face, one-shot length s or None = holds until the next beat)
    'idle': ('base', None, None), 'talk': ('base', None, None),
    'hit': ('g', 'hurt', 0.7), 'fall': ('g', 'ko', None),   # Dec 10: shot -> jerks back / falls flat (Roblox 'oof', no gore)
    'gasp': ('g', 'shocked', None), 'handshead': ('g', 'shocked', None), 'facepalm': ('g', 'grumpy', None),
    'think': ('g', 'thinking', None), 'shrug': ('g', 'confused', None), 'point': ('g', None, None),
    'wave': ('g', 'happy', None), 'fistpump': ('g', 'excited', 0.9), 'hips': ('g', 'proud', None),
    'cross': ('g', 'grumpy', None), 'nod': ('g', None, 0.8), 'shake': ('g', None, 0.9), 'shiver': ('g', 'cold', None),
    'hold': ('g', None, None), 'present': ('g', 'happy', None), 'sneak': ('g', 'sneaky', None), 'slump': ('g', 'sad', None),
    'cower': ('g', 'terrified', None), 'jump': ('g', 'excited', 0.75), 'flinch': ('g', 'shocked', 0.55), 'knock': ('g', None, None),
    'post': ('g', None, 0.9), 'reach': ('g', None, None), 'lookaround': ('g', 'curious', None), 'clap': ('g', 'happy', None),
    'tremble': ('g', 'scared', None), 'sigh': ('g', 'sad', 1.2), 'beckon': ('g', 'happy', None), 'stop': ('g', 'shocked', None),
    'hug': ('g', 'love', None), 'laugh': ('g', 'laugh', None), 'cheer': ('g', 'excited', None), 'armsup': ('g', 'joy', None),
    'aim': ('g', 'determined', None), 'ready': ('g', None, None), 'fire': ('g', 'angry', None),   # bt_vfx guns (Dec 9)
    'read': ('g', None, None), 'tiphat': ('g', 'happy', 1.1), 'float': ('g', None, None), 'scratch': ('g', 'confused', None),
    'peek': ('g', 'curious', None), 'proud': ('g', 'proud', None), 'cry': ('g', 'cry', None), 'hush': ('g', 'sneaky', None),
    'dance': ('emote', 'excited', None), 'emote': ('emote', None, None),
    # Dec 12 family gestures (POV v2)
    'call': ('g', None, None), 'selfie': ('g', 'smug', None), 'type': ('g', 'bored', None), 'shakeit': ('g', 'panic', None),
    'phoneup': ('g', 'panic', None), 'pour': ('g', 'happy', None), 'pull': ('g', 'sneaky', None), 'shove': ('g', 'grumpy', 0.7),
    'later': ('g', 'bored', None), 'deal': ('g', 'happy', None), 'kick': ('g', 'smug', 0.6),
}
OLD_POSE = {   # story pose names (old jsons) -> action
    'idle': 'idle', 'stand': 'idle', 'cheer': 'cheer', 'laugh': 'laugh', 'sad': 'slump', 'scared': 'tremble', 'freeze': 'flinch',
    'shrug': 'shrug', 'point': 'point', 'wave': 'wave', 'cower': 'cower', 'knock': 'knock', 'holdbreath': 'gasp', 'talk': 'talk',
    'lookaround': 'lookaround', 'hold': 'hold', 'dance': 'dance', 'sing': 'talk', 'applaud': 'clap', 'clean': 'idle', 'crossed': 'cross',
}
WORD = re.compile(r"[A-Za-z0-9']+")

def _syl(w):
    w = w.lower(); n = len(re.findall(r'[aeiouy]+', w)) - (1 if w.endswith('e') and len(w) > 3 else 0)
    if w.isdigit(): n = 2*len(w)          # "1979" is said as several syllables
    return max(1, n)

_WCACHE = {}
def words(line, wav=None, dur=None):
    """[(word_lower, t0, t1)] - words spread over the voiced part of the clip by syllables, with pauses at
    punctuation; silences found in the clip are matched to the punctuation breaks."""
    key = (line, wav)
    if key in _WCACHE: return _WCACHE[key]
    toks = []   # (word, syllables, pause_after)
    for m in re.finditer(r"[A-Za-z0-9']+|[.,!?;:]+|\.\.\.", line):
        s = m.group(0)
        if WORD.fullmatch(s): toks.append([s.lower(), _syl(s), 0.0])
        elif toks: toks[-1][2] = 0.55 if s in ('...', '.', '!', '?') else 0.35
    if not toks: _WCACHE[key] = []; return []
    v0, v1 = 0.05, (dur or 2.0)-0.1; gaps = []
    if wav and os.path.exists(wav):
        try:
            import soundfile as sf, numpy as np
            x, sr = sf.read(wav); x = x.mean(1) if x.ndim > 1 else x; hop = int(sr*0.01)
            e = np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0, max(1, len(x)-hop), hop)]); th = 0.06*e.max()
            on = np.nonzero(e > th)[0]
            if len(on): v0, v1 = on[0]*0.01, (on[-1]+1)*0.01
            q = e < th; k = 0
            while k < len(q):   # silent gaps >= 50 ms inside the voiced part = pauses at punctuation
                if q[k]:
                    j = k
                    while j < len(q) and q[j]: j += 1
                    if j-k >= 5 and k*0.01 > v0+0.1 and j*0.01 < v1-0.1: gaps.append((k*0.01+j*0.01)/2)
                    k = j
                else: k += 1
        except Exception: pass
    units = sum(t[1] for t in toks) + sum(t[2] for t in toks[:-1])
    k = (v1-v0)/max(1e-6, units); t = v0; out = []; pauses = []
    for w, s, p in toks:
        out.append((w, t, t+s*k)); t += s*k
        if p: pauses.append(t+p*k/2)
        t += p*k
    if gaps and pauses:   # anchor the predicted punctuation pauses to the real silences, then remap every word
        import numpy as np
        anchors = [(v0, v0)]; used = set()
        for g in gaps:
            c = min((j for j in range(len(pauses)) if j not in used), key=lambda j: abs(pauses[j]-g), default=None)
            if c is not None and abs(pauses[c]-g) < 0.6 and pauses[c] > anchors[-1][0]: anchors.append((pauses[c], g)); used.add(c)
        anchors.append((v1, v1)); A = np.array(anchors)
        f = lambda x: float(np.interp(x, A[:, 0], A[:, 1]))
        out = [(w, f(a), f(b)) for w, a, b in out]
    _WCACHE[key] = out; return out

def when(spec, W, dur, default=0.0):
    """time (s) of a beat spec"""
    if spec is None: return default
    if isinstance(spec, (int, float)): return float(spec)
    s = str(spec).strip()
    if s.endswith('%'): return dur*float(s[:-1])/100
    if s.startswith('w:'):
        m = re.match(r"w:([A-Za-z0-9']+)(?:#(\d+))?([+-][0-9.]+)?$", s)
        if not m: return default
        wd, occ, off = m.group(1).lower(), int(m.group(2) or 1), float(m.group(3) or 0)
        hits = [w for w in W if w[0] == wd]
        if not hits: hits = [w for w in W if w[0].startswith(wd)]
        if not hits: return default
        return max(0.0, hits[min(occ, len(hits))-1][1] + off - 0.12)   # land the action a little before the word (anticipation)
    try: return float(s)
    except ValueError: return default

def quoted(line, W):
    """[(t0, t1)] spans of the line inside quotes (a character speaking)"""
    spans = []; pos = 0; idx = 0; inside = False; cur = None
    for m in re.finditer(r'"|[A-Za-z0-9\']+', line):
        if m.group(0) == '"':
            inside = not inside
            if inside: cur = idx
            elif cur is not None and idx > cur and idx-1 < len(W): spans.append((W[cur][1], W[idx-1][2])); cur = None
            continue
        idx += 1
    if inside and cur is not None and cur < len(W): spans.append((W[cur][1], W[-1][2]))
    return spans

NAMES = {'max': ['max', 'max\'s'], 'lily': ['lily'], 'twina': ['twins', 'twin'], 'twinb': ['twins', 'twin'], 'rose': ['rose', 'lady'],
         'henry': ['henry', 'mailman', 'he', 'his'], 'henryg': ['henry', 'mailman']}

# ---------------- Dec 17 auto-acting from the narration (user: 'gestures voice over ke mutabiq nahi, bekaar default movement') ----
# A word in the narration that names an action becomes a gesture of the character the sentence is about
# ("Jake laughed" -> Jake laughs on 'laughed'; "I sighed" -> the hero sighs). Words that name no action add nothing.
VERB = {   # word stem -> (action, face)
    'laugh': ('laugh', 'laugh'), 'giggl': ('laugh', 'giggle'), 'cry': ('cry', 'cry'), 'cried': ('cry', 'cry'), 'sob': ('cry', 'cry'),
    'sigh': ('sigh', 'sad'), 'shrug': ('shrug', 'confused'), 'point': ('point', None), 'picked': ('point', 'smug'), 'chose': ('point', None),
    'wave': ('wave', 'happy'), 'waved': ('wave', 'happy'), 'cheer': ('cheer', 'excited'), 'scream': ('cheer', 'excited'), 'yell': ('point', 'angry'),
    'shout': ('point', 'angry'), 'clap': ('clap', 'happy'), 'jump': ('jump', 'excited'), 'hug': ('hug', 'love'), 'nod': ('nod', None),
    'agree': ('nod', 'happy'), 'shook': ('shake', None), 'refus': ('shake', 'grumpy'), 'think': ('think', 'thinking'), 'wonder': ('think', 'thinking'),
    'facepalm': ('facepalm', 'grumpy'), 'groan': ('facepalm', 'grumpy'), 'gasp': ('gasp', 'shocked'), 'shock': ('gasp', 'shocked'),
    'froze': ('stop', 'shocked'), 'scared': ('emote:scared', 'scared'), 'afraid': ('emote:scared', 'scared'), 'terrif': ('cower', 'terrified'),
    'nervous': ('emote:nervous', 'nervous'), 'shy': ('emote:shy', 'shy'), 'embarrass': ('emote:shy', 'embarrassed'),
    'proud': ('proud', 'proud'), 'won': ('emote:victory_dance', 'joy'), 'win': ('fistpump', 'excited'), 'celebrat': ('emote:celebrate', 'joy'),
    'dance': ('emote:hype_dance', 'excited'), 'salut': ('emote:salute', 'proud'), 'bow': ('nod', 'happy'), 'tremb': ('tremble', 'scared'),
    'shiver': ('shiver', 'cold'), 'whisper': ('hush', 'sneaky'), 'sneak': ('sneak', 'sneaky'), 'peek': ('peek', 'curious'), 'look': ('lookaround', 'curious'),
    'search': ('lookaround', 'curious'), 'read': ('read', None), 'held': ('hold', None), 'hold': ('hold', None), 'gave': ('present', 'happy'),
    'handed': ('present', 'happy'), 'show': ('present', 'happy'), 'reach': ('reach', None), 'grab': ('reach', None),
    'angry': ('cross', 'angry'), 'mad': ('cross', 'angry'), 'furious': ('shake', 'furious'), 'sad': ('slump', 'sad'), 'tired': ('slump', 'tired'),
    'bored': ('cross', 'bored'), 'smil': ('keep', 'happy'), 'grin': ('keep', 'smug'), 'frown': ('keep', 'grumpy'), 'stare': ('keep', 'shocked'),
    'dizzy': ('emote:dizzy', 'dizzy'), 'fell': ('fall', 'dizzy'), 'tripped': ('fall', 'dizzy'), 'confus': ('emote:confused', 'confused'),
    'surpris': ('gasp', 'surprised'), 'disappear': ('slump', 'sad'), 'beg': ('present', 'sad'), 'stop': ('stop', 'shocked'), 'high-five': ('emote:high_five', 'joy'),
}
# Dec 17: real Roblox emotes downloaded for narration acting (anims/raw) override the procedural ones where they read better
VERB.update({'angry': ('emote:angry', 'angry'), 'mad': ('emote:angry', 'angry'), 'bored': ('emote:bored', 'bored'), 'bow': ('emote:bow', 'happy'),
    'cry': ('emote:cry', 'cry'), 'cried': ('emote:cry', 'cry'), 'sob': ('emote:cry', 'cry'), 'tantrum': ('emote:tantrum', 'furious'),
    'facepalm': ('emote:facepalm', 'grumpy'), 'hug': ('emote:hug', 'love'), 'kneel': ('emote:kneel', 'sad'), 'knelt': ('emote:kneel', 'sad'),
    'yawn': ('emote:yawn', 'sleepy'), 'stretch': ('emote:stretch', 'happy'), 'tired': ('emote:tired', 'tired'), 'excited': ('emote:excited_jumping', 'excited'),
    'shock': ('emote:shocked', 'shocked'), 'shocked': ('emote:shocked', 'shocked'), 'hide': ('emote:hide', 'scared'), 'hid': ('emote:hide', 'scared'),
    'peek': ('emote:wall_peek_r', 'curious'), 'nod': ('emote:head_nod', None), 'agree': ('emote:nodding_yes', 'happy'), 'shook': ('emote:head_shake', None),
    'refus': ('emote:no', 'grumpy'), 'clap': ('emote:clap_emote', 'happy'), 'applaud': ('emote:slow_clap', 'happy'), 'goodbye': ('emote:goodbye', 'happy'),
    'determined': ('emote:determined', 'determined'), 'proud': ('emote:proud_salute', 'proud'), 'panic': ('emote:panic_run', 'panic'),
    'frustrat': ('emote:cute_frustrated_anime_rage', 'furious'), 'fist-bump': ('emote:fist_bump', 'joy'), 'cheer': ('emote:jump_and_cheer_knight_studios', 'excited'),
    'sat': ('emote:sit', None), 'shrug': ('emote:idk', 'confused'), 'look': ('emote:looking_around', 'curious'), 'search': ('emote:looking_around', 'curious')})
HERO_WORDS = ('i', "i'm", "i'd", "i'll", "i've", 'we')   # subject forms only: 'she hugged me' stays hers
NOT_VERB = {'look', 'looked'}   # 'looked at' stays a gaze change, not a gesture, unless it is 'looked around'
STEMS = {'frustrat', 'giggl', 'refus', 'terrif', 'embarrass', 'celebrat', 'salut', 'tremb', 'smil', 'confus', 'surpris'}
NEG = {"didn't", 'not', 'never', "don't", "couldn't", "wasn't", "won't", "can't", 'no', "wouldn't", 'without'}
def _verb(w):
    for k in sorted(VERB, key=len, reverse=True):
        if w == k: return VERB[k]
        if k in STEMS and w.startswith(k): return VERB[k]
        if w in (k+'s', k+'es', k+'ed', k+'d', k+'ing', k+k[-1]+'ed', k+k[-1]+'ing') and k not in ('mad', 'sad', 'won', 'held', 'gave', 'fell', 'shook', 'froze', 'cried'): return VERB[k]
    return None
def auto_beats(e, sh, W, line):
    """beats for e from the verbs of the narration whose subject is e (the last character named in the same sentence)"""
    hero = sh.get('hero', 'leo'); me = (e.get('id') or '').lower(); cast = (e.get('cast') or me).lower()
    keys = set(NAMES.get(me, [me])) | set(NAMES.get(cast, [cast])) | {me, cast}
    sents = re.split(r'(?<=[.!?])\s+', line); idx = 0; out = []; last = None
    for snt in sents:
        n = len(WORD.findall(snt)); subj = None
        for w in W[idx:idx+n]:
            ww = w[0]
            if ww in HERO_WORDS: subj = hero; continue
            if ww in keys: subj = last = me; continue
            if ww in ('he', 'she'): subj = last; continue
            if ww in ('his', 'her', 'they', 'him'): continue
            if any(ww in NAMES.get(c, [c]) for c in NAMES) or ww in ('grandpa', 'mom', 'dad', 'coach', 'sam', 'jake', 'mia', 'ash', 'blake'): subj = last = '?' + ww; continue
            v = _verb(ww); prev = W[W.index(w)-1][0] if W.index(w) > 0 else ''
            if v and subj == me and ww not in NOT_VERB and prev not in NEG: out.append((w[1], v[0], v[1], {}))
        idx += n
    return out

def plan(e, sh, W, dur, ids, seed=0):
    """-> dict(beats=[(t, action, face, opts)], faces=[(t, expr)], looks=[(t, target)], talk=[(t0,t1)], blinks=[t])"""
    rnd = random.Random(seed)
    first = OLD_POSE.get(e.get('pose', 'idle'), e.get('pose', 'idle'))
    if first not in ACTIONS: first = 'idle'
    beats = [(0.0, first, None, {})]
    for b in e.get('act', []):
        t = when(b[0], W, dur); a = b[1] if len(b) > 1 else 'idle'; f = b[2] if len(b) > 2 else None; o = b[3] if len(b) > 3 else {}
        if a and a.startswith('emote:'): o = dict(o, slug=a[6:]); a = 'emote'
        beats.append((max(0.0, min(dur, t)), a or 'keep', f, o))
    if sh.get('autoAct') and not e.get('noAuto') and not e.get('bg'):
        have = [b[0] for b in beats[1:]]
        for t, a, f, o in auto_beats(e, sh, W, sh.get('line', '')):
            if any(abs(t-h) < 0.6 for h in have): continue   # an explicit beat on that word wins
            if a.startswith('emote:'): o = dict(o, slug=a[6:]); a = 'emote'
            beats.append((max(0.0, min(dur, t-0.08)), a, f, o)); have.append(t)
    beats.sort(key=lambda b: b[0])
    # faces
    f0 = e.get('face') or ACTIONS.get(first, ('', None))[1] or 'neutral'; faces = [(0.0, f0)]
    for t, a, f, o in beats[1:]:
        ff = f or (ACTIONS.get(a, ('', None, None))[1] if a != 'keep' else None)
        if ff: faces.append((t+0.05, ff))
    for t, ff in e.get('faceAt', []): faces.append((when(t, W, dur), ff))
    faces.sort(key=lambda x: x[0])
    # gaze
    looks = [(0.0, e.get('look', 'cam'))]
    for t, a, f, o in beats:
        if o.get('look') or o.get('at'): looks.append((t, o.get('at') or o['look']))
    named = []
    me = (e.get('cast') or e.get('id') or '').lower()
    for cid in ids:
        if cid == e.get('id'): continue
        keys = NAMES.get(cid.lower(), [cid.lower()])
        for w in W:
            if w[0] in keys and w[0] not in ('he', 'his'): named.append((w[1], cid)); break
    if not e.get('lookLock'):
        for t, cid in named:
            if not any(abs(t-lt) < 0.6 for lt, _ in looks[1:]): looks.append((max(0, t-0.1), cid))
    looks.sort(key=lambda x: x[0])
    # talk windows
    tk = e.get('talk'); talk = []
    if tk is True: talk = [(W[0][1], W[-1][2])] if W else [(0, dur)]
    elif tk == 'q': talk = quoted(sh.get('line', ''), W)
    elif isinstance(tk, list): talk = [(when(a, W, dur), when(b, W, dur)) for a, b in tk]
    # life: fill holes > 2.0 s with micro beats (look switch / nod / weight shift)
    events = sorted([b[0] for b in beats] + [f[0] for f in faces] + [l[0] for l in looks])
    # Dec 10 (user: 'characters hilte hi ja rahe hain'): stillness reads as confidence. Only holes > 3.2 s get ONE
    # subtle weight shift; nobody glances around at random. A listener looks at whoever is talking in this shot.
    micro = []; prev = 0.0
    for t in events + [dur]:
        while t-prev > 3.2:
            prev += 2.4+rnd.random()*0.6; micro.append(prev)
        prev = max(prev, t)
    if sh.get('calm'): micro = []   # Dec 17: narrated long videos - no filler movement, idle breathing only
    for t in micro:
        if e.get('to') and t < e.get('toAt', 0)+e.get('toDur', 2): continue   # walking is already motion
        beats.append((t, '_shift', None, {}))
    spk = [c.get('id') for c in sh.get('chars', []) if c.get('talk') and c.get('id') != e.get('id')]
    if spk and not e.get('talk') and not e.get('look') and not any(o.get('look') or o.get('at') for _, _, _, o in beats):
        looks[0] = (0.0, spk[0])
    looks.sort(key=lambda x: x[0]); beats.sort(key=lambda b: b[0])
    # blinks: random + one on every face change
    bl = []; t = rnd.uniform(0.4, 1.6)
    while t < dur: bl.append(t); t += rnd.uniform(2.0, 4.2)
    bl += [f[0]-0.02 for f in faces[1:]]
    return dict(beats=beats, faces=faces, looks=looks, talk=talk, blinks=sorted(bl))

def at(seq, t):
    """last entry of a time-sorted [(t, ...)] list that started at or before t, and the one before it"""
    cur = seq[0]; prv = None
    for s in seq:
        if s[0] <= t: prv, cur = (cur if s is not seq[0] else None), s
        else: break
    return cur, prv

def lint(e, pl, dur, visible=True):
    """acting check for bt_check: -> list of problems (strings)"""
    if not visible: return []
    probs = []
    if e.get('_calm'): return probs
    ev = sorted([b[0] for b in pl['beats'] if b[1] != '_shift'] + [f[0] for f in pl['faces']])
    real = [b for b in pl['beats'] if b[1] not in ('_shift',)]
    if dur > 1.6 and len(real) < 2 and not e.get('to'): probs.append('only one action for the whole shot (add an act beat on a word)')
    if dur > 1.4 and len(pl['faces']) < 2: probs.append('face never changes (add a face change on a word)')
    gaps = [b-a for a, b in zip([0]+ev, ev+[dur])]
    if gaps and max(gaps) > 3.4 and not e.get('to'): probs.append(f'{max(gaps):.1f}s with no new action or face')
    return probs

def unresolved(e, W):
    """act/faceAt word specs that don't match any word of the line (the beat would silently land at 0 s)"""
    bad = []
    for b in list(e.get('act', [])) + list(e.get('faceAt', [])):
        sp = b[0]
        if isinstance(sp, str) and sp.startswith('w:'):
            m = re.match(r"w:([A-Za-z0-9']+)", sp)
            if not m or not any(w[0] == m.group(1).lower() or w[0].startswith(m.group(1).lower()) for w in W): bad.append(sp)
        if len(b) > 1 and isinstance(b[1], str) and b[1] not in ACTIONS and b[1] != 'keep' and not b[1].startswith('emote:'): bad.append('action ' + b[1])
    return bad
