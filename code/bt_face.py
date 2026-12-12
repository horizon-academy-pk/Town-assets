# bt_face.py - expressive cartoon faces for Roblox avatars (Dec 5 2026).
# Why: real Roblox avatars carried one fixed face texture, so mailbox01 had 0 expressions, 0 blinks, no lip
# movement (user: "voice ke mutabik koi expression nahi"). Now the avatar's own face is wiped to plain skin and a
# decal on the front of the head shows a drawn face (big eyes, brows, mouth) that changes every frame:
#   expression (EXPR below) + blink + gaze (pupils look at a target) + mouth open (lip flap when talking).
# Drawing = PIL (no assets needed, same on Kaggle); images are cached per state in <work>/facecache/.
#   style per character (cast "facekit"): iris, lashes, brow, freckles, blush, eyes(scale), mouthY, eyeY
import os, math, hashlib
from PIL import Image, ImageDraw

N = 768            # face texture size (HD, Dec 9) (the decal spans the whole head front: 1.2 x 1.2 units)
SS = 3             # supersampling for smooth lines

# expression = (eyes, brows, mouth, extras)
EXPR = {
    'neutral':   ('open', 'neutral', 'smile', ()),
    'calm':      ('open', 'neutral', 'flat', ()),
    'happy':     ('open', 'up', 'bigsmile', ('blush',)),
    'joy':       ('sparkle', 'up', 'bigsmile', ('blush',)),
    'excited':   ('sparkle', 'up', 'laugh', ('blush',)),
    'laugh':     ('happy', 'up', 'laugh', ('blush',)),
    'giggle':    ('happy', 'neutral', 'grin', ('blush',)),
    'proud':     ('happy', 'neutral', 'smirk', ()),
    'love':      ('happy', 'up', 'smile', ('blush',)),
    'surprised': ('wide', 'up', 'o', ()),
    'shocked':   ('wide', 'up', 'O', ()),
    'scared':    ('wide', 'worried', 'wavy', ('sweat',)),
    'terrified': ('wide', 'worried', 'teeth', ('sweat',)),
    'nervous':   ('open', 'worried', 'teeth', ('sweat',)),
    'worried':   ('open', 'worried', 'wavy', ()),
    'sad':       ('sad', 'sad', 'frown', ()),
    'cry':       ('sadclosed', 'sad', 'cryopen', ('tears',)),
    'teary':     ('sad', 'sad', 'wavy', ('tear',)),
    'angry':     ('angry', 'angry', 'teeth', ()),
    'grumpy':    ('half', 'angry', 'frown', ()),
    'confused':  ('open', 'skeptic', 'side', ()),
    'curious':   ('open', 'up1', 'o', ()),
    'thinking':  ('look_up', 'up1', 'side', ()),
    'smug':      ('half', 'skeptic', 'smirk', ()),
    'sneaky':    ('squint', 'angry', 'smirk', ()),
    'determined':('open', 'angry', 'flat', ()),
    'sleepy':    ('half', 'neutral', 'o', ()),
    'cold':      ('squint', 'worried', 'teeth', ('nose',)),
    'awe':       ('sparkle', 'up', 'O', ()),
    'shy':       ('open', 'sad', 'smile', ('blush',)),
    'bored':     ('half', 'neutral', 'flat', ()),
    'squeeze':   ('sadclosed', 'worried', 'teeth', ('sweat',)),   # eyes squeezed shut in fear (cycle01)
    # Dec 10 (user: 'facial expressions koi khas achy nahi'): exaggerated cartoon reactions like the big Roblox story channels
    'panic':     ('pin', 'worried', 'scream', ('bigsweat', 'gloom')),
    'gasp':      ('pin', 'up', 'O', ('shock',)),
    'rage':      ('angry', 'angry', 'scream', ('vein',)),
    'furious':   ('angry', 'angry', 'teeth', ('vein', 'bigsweat')),
    'ko':        ('x', 'worried', 'wavy', ('stars',)),
    'dizzy':     ('swirl', 'worried', 'wavy', ('stars',)),
    'deadpan':   ('dot', 'neutral', 'flat', ('gloom',)),
    'embarrassed': ('open', 'worried', 'wavy', ('bigblush', 'sweat')),
    'smugcat':   ('half', 'skeptic', 'cat', ('blush',)),
    'hurt':      ('sadclosed', 'angry', 'teeth', ('bigsweat',)),
    'relieved':  ('happy', 'sad', 'smile', ('sweat',)),
    'evil':      ('squint', 'angry', 'grin', ('vein',)),
    'starstruck':('star', 'up', 'laugh', ('blush',)),
    'troll':     ('squint', 'skeptic', 'troll', ()),        # reference (Dec 10): huge toothy meme grin for the creepy/funny reveal
    'stare':     ('pin', 'neutral', 'flat', ()),            # blank wide stare, tiny pupils (unsettling)
    'cringe':    ('squint', 'worried', 'teeth', ('sweat',)),
    'wink':      ('wink', 'skeptic', 'smirk', ('blush',)),   # Dec 12: complicit wink to the camera
}
OPEN_FOR = {   # mouth shapes used while talking (lip flap), by the expression's closed mouth
    'smile': ('smallopen', 'open'), 'bigsmile': ('open', 'laugh'), 'laugh': ('open', 'laugh'), 'grin': ('open', 'laugh'),
    'flat': ('smallopen', 'open'), 'frown': ('smallopen', 'cryopen'), 'wavy': ('o', 'O'), 'teeth': ('teethopen', 'O'),
    'o': ('o', 'O'), 'O': ('o', 'O'), 'scream': ('O', 'scream'), 'cat': ('smallopen', 'open'), 'troll': ('open', 'laugh'), 'smirk': ('smallopen', 'open'), 'side': ('smallopen', 'open'), 'cryopen': ('cryopen', 'cryopen'),
}
INK = (34, 24, 22, 255)

def hx(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def _ell(d, cx, cy, rx, ry, **kw): d.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], **kw)

def _mix(c, k):   # k < 1 darker, k > 1 lighter
    return tuple(int(max(0, min(255, (v*k if k <= 1 else v+(255-v)*(k-1))))) for v in c[:3]) + (255,)

def _hd_eye(im, cx, ey, rx, ry, px, py, pr, eyes, st, lw):
    """premium HD eye (Dec 9 2026): white, gradient iris with ring, pupil, two highlights, soft lid shadow, thick upper lash line"""
    from PIL import ImageChops, ImageFilter
    S = im.size[0]; ink = INK; base = hx(st['iris'])
    em = Image.new('L', (S, S), 0); _ell(ImageDraw.Draw(em), cx, ey, rx, ry, fill=255)
    lay = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    _ell(d, cx, ey, rx, ry, fill=(255, 255, 255, 255))
    irx, iry = pr*1.08, pr*1.22
    grad = Image.new('RGBA', (S, S), (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
    top, bot = _mix(base, 0.35), _mix(base, 1.45); y0, y1 = int(py-iry), int(py+iry)
    for y in range(y0, y1+1):
        u = (y-y0)/max(1, y1-y0); u = u**1.4
        gd.line([(px-irx, y), (px+irx, y)], fill=tuple(int(top[i]+(bot[i]-top[i])*u) for i in range(3))+(255,))
    im_mask = Image.new('L', (S, S), 0); _ell(ImageDraw.Draw(im_mask), px, py, irx, iry, fill=255)
    lay.paste(grad, (0, 0), im_mask); d = ImageDraw.Draw(lay)
    _ell(d, px, py, irx, iry, outline=_mix(base, 0.25), width=max(2, int(lw*0.55)))
    if eyes != 'wide': _ell(d, px, py+iry*0.05, irx*0.45, iry*0.45, fill=(14, 10, 12, 255))
    else: _ell(d, px, py, irx*0.3, iry*0.3, fill=(14, 10, 12, 255))
    _ell(d, px, py+iry*0.55, irx*0.55, iry*0.22, fill=_mix(base, 1.75)[:3]+(120,))   # bottom glow
    _ell(d, px-irx*0.36, py-iry*0.42, irx*0.36, iry*0.27, fill=(255, 255, 255, 255))   # main catch light
    _ell(d, px+irx*0.38, py+iry*0.3, irx*0.13, irx*0.13, fill=(255, 255, 255, 235))
    if eyes == 'sparkle':
        for ox, oy, r in ((-0.05, 0.42, 0.12), (0.42, -0.35, 0.09)): _ell(d, px+irx*ox, py+iry*oy, irx*r, irx*r, fill=(255, 255, 255, 230))
    sh = Image.new('L', (S, S), 0); _ell(ImageDraw.Draw(sh), cx, ey-ry*0.85, rx*1.1, ry*0.45, fill=70)   # lid shadow on the white
    sh = sh.filter(ImageFilter.GaussianBlur(S/180)); lay.paste(Image.new('RGBA', (S, S), (90, 60, 70, 255)), (0, 0), sh)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0)); out.paste(lay, (0, 0), ImageChops.multiply(em, lay.split()[3]))
    im.alpha_composite(out); d = ImageDraw.Draw(im)
    d.arc([cx-rx, ey-ry, cx+rx, ey+ry], 15, 165, fill=_mix(ink, 1.6)[:3]+(200,), width=max(2, int(lw*0.55)))   # soft lower line

def _hd_lash(d, cx, ey, rx, ry, sx, lw, lashes):
    d.arc([cx-rx*1.04, ey-ry*1.04, cx+rx*1.04, ey+ry*1.04], 195, 345, fill=INK, width=int(lw*2.1))
    wx, wy = cx+sx*rx*0.98, ey-ry*0.32   # little outer wing
    d.polygon([(wx, wy-lw*1.2), (wx+sx*rx*0.32, wy-ry*0.26), (wx+sx*rx*0.05, wy+lw*0.6)], fill=INK)
    if lashes:
        for a in (205, 222, 240) if sx < 0 else (335, 318, 300):
            t = math.radians(a); bx, by = cx+rx*math.cos(t), ey+ry*math.sin(t)
            d.line([(bx, by), (bx+math.cos(t)*rx*0.28, by+math.sin(t)*ry*0.26)], fill=INK, width=int(lw*0.9))

def draw(expr='neutral', blink=0.0, gaze=(0, 0), mouth=None, style=None, skin='#eab892'):
    """-> RGBA PIL image (N x N) of the whole face. blink 0..1 (1 = closed), gaze (-1..1, -1..1) in screen
    terms (+x = screen right, +y = up), mouth = None (expression's own) | 'smallopen' | 'open' | 'laugh' | 'O' | 'o'..."""
    st = dict(iris='#3b2716', lashes=False, brow='#3a2414', freckles=False, blush=True, eyes=1.22, eyeY=0.56, mouthY=0.285, sep=0.215, mouth=1.3, hd=True)
    st.update(style or {})
    eyes, brows, mth, extras = EXPR.get(expr, EXPR['neutral'])
    if mouth: mth = mouth
    S = N*SS; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    U = lambda v: v*S                           # canvas fraction -> px
    ey = U(1-st['eyeY']); my = U(1-st['mouthY']); sep = U(st['sep']); k = st['eyes']
    erx, ery = U(0.085)*k, U(0.115)*k; lw = int(U(0.016))
    skinc = hx(skin)
    gx, gy = gaze
    if eyes == 'look_up': gy = 0.8; gx = 0.5; eyes = 'open'
    # ---- extras behind the eyes
    if st.get('hd') and st.get('blush', True):   # soft blush always (stronger on the blush expressions)
        from PIL import ImageFilter
        bl = Image.new('L', (S, S), 0); bd = ImageDraw.Draw(bl); a = 120 if 'blush' in extras else 55
        for sx in (-1, 1): _ell(bd, U(0.5)+sx*sep*1.3, ey+U(0.14), U(0.075), U(0.04), fill=a)
        im.paste(Image.new('RGBA', (S, S), (255, 105, 120, 255)), (0, 0), bl.filter(ImageFilter.GaussianBlur(S/90))); d = ImageDraw.Draw(im)
    elif 'blush' in extras and st.get('blush', True):
        for sx in (-1, 1): _ell(d, U(0.5)+sx*sep*1.25, ey+U(0.13), U(0.07), U(0.035), fill=(255, 110, 120, 110))
    if 'nose' in extras:
        _ell(d, U(0.5), ey+U(0.1), U(0.04), U(0.03), fill=(230, 80, 80, 170))
        for sx in (-1, 1): _ell(d, U(0.5)+sx*sep*1.25, ey+U(0.13), U(0.075), U(0.04), fill=(255, 90, 100, 120))
    if st.get('freckles'):
        for sx in (-1, 1):
            for j, (ox, oy) in enumerate(((0.0, 0.0), (0.035, 0.02), (-0.03, 0.025), (0.012, 0.045))):
                _ell(d, U(0.5)+sx*(sep*1.2+U(ox)), ey+U(0.12+oy), U(0.008), U(0.008), fill=(150, 80, 50, 190))
    # ---- eyes
    for sx in (-1, 1):
        cx = U(0.5)+sx*sep
        if eyes == 'wink' and sx == 1:    # Dec 12: wink (screen-right eye closed in a happy arc, the other eye open)
            d.arc([cx-erx, ey-ery*0.55, cx+erx, ey+ery*0.95], 200, 340, fill=INK, width=int(lw*1.8)); continue
        if eyes in ('happy',):            # closed happy arcs ^ ^
            d.arc([cx-erx, ey-ery*0.55, cx+erx, ey+ery*0.95], 200, 340, fill=INK, width=int(lw*1.6)); continue
        if eyes == 'sadclosed':           # squeezed shut, tears
            d.arc([cx-erx, ey-ery*0.9, cx+erx, ey+ery*0.4], 20, 160, fill=INK, width=int(lw*1.6)); continue
        if eyes == 'x':                   # knocked out: X X
            for a, b in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
                d.line([(cx+a[0]*erx*0.8, ey+a[1]*ery*0.6), (cx+b[0]*erx*0.8, ey+b[1]*ery*0.6)], fill=INK, width=int(lw*2.2))
            continue
        if eyes == 'swirl':               # dizzy spiral
            pts = [(cx+math.cos(a*0.35)*erx*0.95*a/40, ey+math.sin(a*0.35)*ery*0.95*a/40) for a in range(41)]
            _ell(d, cx, ey, erx*1.05, ery*1.05, fill=(255, 255, 255, 255), outline=INK, width=lw); d.line(pts, fill=INK, width=int(lw*1.3), joint='curve'); continue
        if eyes == 'dot':                 # deadpan: small black dots, no whites
            _ell(d, cx, ey, erx*0.22, erx*0.22, fill=INK); continue
        if eyes == 'pin':                 # shock: big white eyes, tiny pupils
            _ell(d, cx, ey, erx*1.3, ery*1.3, fill=(255, 255, 255, 255), outline=INK, width=int(lw*1.6))
            _ell(d, cx+gx*erx*0.3, ey-gy*ery*0.3, erx*0.16, erx*0.16, fill=INK); continue
        if eyes == 'star':                # star-struck
            for k2 in range(2):
                r1, r2 = erx*(1.15-0.45*k2), erx*(0.5-0.2*k2)
                pts = [(cx+(r1 if j % 2 == 0 else r2)*math.sin(j*math.pi/5), ey-(r1 if j % 2 == 0 else r2)*math.cos(j*math.pi/5)) for j in range(10)]
                d.polygon(pts, fill=(255, 205, 40, 255) if k2 == 0 else (255, 250, 200, 255), outline=INK if k2 == 0 else None)
            continue
        rx, ry = erx, ery
        if eyes == 'wide': rx, ry = erx*1.18, ery*1.22
        if eyes == 'sparkle': rx, ry = erx*1.08, ery*1.1
        pr = rx*(0.42 if eyes == 'wide' else 0.62 if eyes == 'sparkle' else 0.55)
        if st.get('hd'): pr = rx*(0.5 if eyes == 'wide' else 0.7 if eyes == 'sparkle' else 0.64)
        px = cx+gx*(rx-pr)*0.8; py = ey-gy*(ry-pr)*0.7
        if st.get('hd'):
            _hd_eye(im, cx, ey, rx, ry, px, py, pr, eyes, st, lw); d = ImageDraw.Draw(im)
        else: _ell(d, cx, ey, rx, ry, fill=(255, 255, 255, 255), outline=INK, width=lw)
        if st.get('hd'): pass
        elif eyes != 'wide':
            _ell(d, px, py, pr, pr*1.08, fill=hx(st['iris']))
            _ell(d, px, py, pr*0.58, pr*0.62, fill=(12, 8, 8, 255))
        else:
            _ell(d, px, py, pr, pr, fill=(12, 8, 8, 255))
        if not st.get('hd'):
            _ell(d, px-pr*0.35, py-pr*0.4, pr*0.32, pr*0.32, fill=(255, 255, 255, 255))   # catch light
            _ell(d, px+pr*0.3, py+pr*0.32, pr*0.14, pr*0.14, fill=(255, 255, 255, 235))
        if eyes == 'sparkle' and not st.get('hd'):
            for (ox, oy, r) in ((-0.1, 0.35, 0.16),):
                _ell(d, px+pr*ox, py+pr*oy, pr*r, pr*r, fill=(255, 255, 255, 220))
        # eyelids (skin) - shape by eye type + blink
        top = {'half': 0.5, 'squint': 0.42, 'angry': 0.3, 'sad': 0.28}.get(eyes, 0.0)
        top = max(top, blink)
        bot = {'squint': 0.3}.get(eyes, 0.0)
        if st.get('hd') and top <= 0.01: _hd_lash(d, cx, ey, rx, ry, sx, lw, st.get('lashes'))
        if top > 0.01:
            yb = ey-ry+2*ry*top
            if eyes == 'angry':     # slanted: inner corner lower
                pts = [(cx-rx*1.3, ey-ry*1.4), (cx+rx*1.3, ey-ry*1.4), (cx+rx*1.3, yb+(ry*0.55*(1 if sx < 0 else -1))), (cx-rx*1.3, yb+(ry*0.55*(-1 if sx < 0 else 1)))]
            elif eyes == 'sad':     # slanted: outer corner lower
                pts = [(cx-rx*1.3, ey-ry*1.4), (cx+rx*1.3, ey-ry*1.4), (cx+rx*1.3, yb+(ry*0.5*(-1 if sx < 0 else 1))), (cx-rx*1.3, yb+(ry*0.5*(1 if sx < 0 else -1)))]
            else:
                pts = [(cx-rx*1.3, ey-ry*1.4), (cx+rx*1.3, ey-ry*1.4), (cx+rx*1.3, yb), (cx-rx*1.3, yb)]
            lid = Image.new('L', (S, S), 0); ImageDraw.Draw(lid).polygon(pts, fill=255)
            eyem = Image.new('L', (S, S), 0); _ell(ImageDraw.Draw(eyem), cx, ey, rx+lw*(2.2 if st.get('hd') else 1), ry+lw*(2.2 if st.get('hd') else 1), fill=255)
            from PIL import ImageChops
            m = ImageChops.multiply(lid, eyem); im.paste(Image.new('RGBA', (S, S), skinc), (0, 0), m); d = ImageDraw.Draw(im)
            if top < 0.97:   # lid edge line
                a, b = pts[3], pts[2]; d.line([a, b], fill=INK, width=lw) if False else None
                # draw the lid line clipped to the eye width
                line = Image.new('L', (S, S), 0); ImageDraw.Draw(line).line([pts[3], pts[2]], fill=255, width=int(lw*(2.0 if st.get('hd') else 1)))
                im.paste(Image.new('RGBA', (S, S), INK), (0, 0), ImageChops.multiply(line, eyem)); d = ImageDraw.Draw(im)
            else:
                d.arc([cx-rx, ey-ry*0.4, cx+rx, ey+ry*0.5], 20, 160, fill=INK, width=int(lw*1.4))
        if bot > 0.01:
            yb = ey+ry-2*ry*bot
            low = Image.new('L', (S, S), 0); ImageDraw.Draw(low).rectangle([cx-rx*1.3, yb, cx+rx*1.3, ey+ry*1.4], fill=255)
            eyem = Image.new('L', (S, S), 0); _ell(ImageDraw.Draw(eyem), cx, ey, rx+lw, ry+lw, fill=255)
            from PIL import ImageChops
            im.paste(Image.new('RGBA', (S, S), skinc), (0, 0), ImageChops.multiply(low, eyem)); d = ImageDraw.Draw(im)
        if st.get('lashes') and not st.get('hd') and top < 0.2 and eyes not in ('angry', 'sad'):
            for j, a in enumerate((25, 45, 65)):
                ang = math.radians(a); bx = cx+sx*rx*math.cos(ang*0.9); by_ = ey-ry*math.sin(ang*0.9)
                d.line([(bx, by_), (bx+sx*U(0.03)*math.cos(ang*0.6), by_-U(0.03)*math.sin(ang*0.6)-U(0.006))], fill=INK, width=int(lw*0.9))
    # ---- brows
    bc = hx(st['brow']); bw = int(U(0.026 if st.get('hd') else 0.03)); by = ey-ery*(1.62 if st.get('hd') else 1.55)
    for sx in (-1, 1):
        cx = U(0.5)+sx*sep; inner = cx-sx*erx*0.95; outer = cx+sx*erx*1.05
        if brows == 'none': continue
        if brows == 'neutral': p = [(inner, by), (cx, by-U(0.012)), (outer, by+U(0.004))]
        elif brows == 'up': p = [(inner, by-U(0.03)), (cx, by-U(0.055)), (outer, by-U(0.03))]
        elif brows == 'angry': p = [(inner, by+U(0.05)), (cx, by+U(0.005)), (outer, by-U(0.04))]
        elif brows in ('sad', 'worried'): p = [(inner, by-U(0.055)), (cx, by-U(0.025)), (outer, by+U(0.025))]
        elif brows == 'skeptic':
            p = [(inner, by-U(0.04)), (cx, by-U(0.06)), (outer, by-U(0.035))] if sx > 0 else [(inner, by+U(0.015)), (cx, by+U(0.01)), (outer, by+U(0.015))]
        elif brows == 'up1':
            p = [(inner, by-U(0.035)), (cx, by-U(0.055)), (outer, by-U(0.03))] if sx < 0 else [(inner, by), (cx, by-U(0.012)), (outer, by)]
        else: p = [(inner, by), (outer, by)]
        d.line(p, fill=bc, width=bw, joint='curve')
        for q in (p[0], p[-1]): _ell(d, q[0], q[1], bw/2, bw/2, fill=bc)
    # ---- mouth
    mx = U(0.5); mw = U(0.12)*st.get('mouth', 1.0); mo = (120, 30, 40, 255); tongue = (235, 100, 110, 255); teeth = (255, 255, 255, 255)
    if mth == 'smile': d.arc([mx-mw, my-U(0.07), mx+mw, my+U(0.045)], 20, 160, fill=INK, width=int(lw*1.3))
    elif mth == 'flat': d.line([(mx-mw*0.6, my), (mx+mw*0.6, my)], fill=INK, width=int(lw*1.3))
    elif mth == 'frown': d.arc([mx-mw*0.8, my-U(0.005), mx+mw*0.8, my+U(0.09)], 200, 340, fill=INK, width=int(lw*1.3))
    elif mth == 'smirk': d.arc([mx-mw*0.5, my-U(0.06), mx+mw*1.1, my+U(0.03)], 15, 120, fill=INK, width=int(lw*1.3))
    elif mth == 'side': d.line([(mx-mw*0.35, my+U(0.008)), (mx+mw*0.55, my-U(0.012))], fill=INK, width=int(lw*1.3))
    elif mth == 'wavy':
        pts = [(mx-mw*0.8+i*mw*1.6/8, my+math.sin(i*math.pi/2)*U(0.012)) for i in range(9)]; d.line(pts, fill=INK, width=int(lw*1.2), joint='curve')
    elif mth == 'o': _ell(d, mx, my+U(0.01), U(0.035), U(0.042), fill=mo, outline=INK, width=lw)
    elif mth == 'scream':   # huge open scream (cartoon panic / rage)
        _ell(d, mx, my+U(0.05), U(0.1), U(0.12), fill=mo, outline=INK, width=int(lw*1.3))
        d.rectangle([mx-U(0.075), my-U(0.06), mx+U(0.075), my-U(0.035)], fill=teeth); _ell(d, mx, my+U(0.12), U(0.06), U(0.035), fill=tongue)
    elif mth == 'troll':    # giant grin: wide curved mouth full of teeth
        w = U(0.28); h = U(0.16)
        lay = Image.new('L', (S, S), 0); ImageDraw.Draw(lay).chord([mx-w, my-h*1.3, mx+w, my+h], 0, 180, fill=255)
        im.paste(Image.new('RGBA', (S, S), teeth), (0, 0), lay); d = ImageDraw.Draw(im)
        d.chord([mx-w, my-h*1.3, mx+w, my+h], 0, 180, outline=INK, width=int(lw*1.4))
        for j in range(-4, 5): d.line([(mx+j*w*0.21, my-h*0.15), (mx+j*w*0.19, my+h*(0.95-0.07*abs(j)))], fill=INK, width=max(2, lw//2))
        d.line([(mx-w*0.97, my-h*0.15), (mx+w*0.97, my-h*0.15)], fill=INK, width=max(2, lw//2))
    elif mth == 'cat':      # :3
        for sx in (-1, 1): d.arc([mx+(sx-1)*U(0.035), my-U(0.03), mx+(sx+1)*U(0.035), my+U(0.03)], 0, 180, fill=INK, width=int(lw*1.3))
    elif mth == 'O':
        _ell(d, mx, my+U(0.035), U(0.075), U(0.1), fill=mo, outline=INK, width=int(lw*1.2)); _ell(d, mx, my+U(0.095), U(0.045), U(0.026), fill=tongue)
    elif mth in ('bigsmile', 'laugh', 'open', 'smallopen', 'cryopen'):
        h = {'bigsmile': 0.075, 'laugh': 0.12, 'open': 0.085, 'smallopen': 0.05, 'cryopen': 0.07}[mth]
        w = {'bigsmile': mw*1.05, 'laugh': mw*1.25, 'open': mw*0.8, 'smallopen': mw*0.6, 'cryopen': mw*0.85}[mth]
        lay = Image.new('L', (S, S), 0); ld = ImageDraw.Draw(lay)
        if mth == 'cryopen': ld.chord([mx-w, my-U(0.0), mx+w, my+U(h)*2], 180, 360, fill=255)
        elif mth in ('open', 'smallopen'): _ell(ld, mx, my+U(h)*0.45, w, U(h)*0.7, fill=255)
        else: ld.chord([mx-w, my-U(h), mx+w, my+U(h)], 0, 180, fill=255)
        im.paste(Image.new('RGBA', (S, S), mo), (0, 0), lay)
        tl = Image.new('L', (S, S), 0); _ell(ImageDraw.Draw(tl), mx, my+U(h)*0.95, w*0.6, U(h)*0.45, fill=255)
        from PIL import ImageChops
        im.paste(Image.new('RGBA', (S, S), tongue), (0, 0), ImageChops.multiply(tl, lay))
        if mth in ('bigsmile', 'laugh'):
            tt = Image.new('L', (S, S), 0); ImageDraw.Draw(tt).rectangle([mx-w, my-U(h), mx+w, my+U(h)*0.18], fill=255)
            im.paste(Image.new('RGBA', (S, S), teeth), (0, 0), ImageChops.multiply(tt, lay))
        # outline
        ol = lay.filter(__import__('PIL.ImageFilter', fromlist=['MaxFilter']).MaxFilter(int(lw) | 1))
        edge = ImageChops.subtract(ol, lay); im.paste(Image.new('RGBA', (S, S), INK), (0, 0), edge)
        d = ImageDraw.Draw(im)
    elif mth in ('teeth', 'teethopen'):
        h = U(0.035 if mth == 'teeth' else 0.055); w = mw*0.85
        d.rounded_rectangle([mx-w, my-h, mx+w, my+h], radius=h*0.9, fill=teeth, outline=INK, width=lw)
        d.line([(mx-w*0.92, my), (mx+w*0.92, my)], fill=INK, width=max(2, lw//2))
        for j in (-2, -1, 0, 1, 2): d.line([(mx+j*w*0.33, my-h*0.85), (mx+j*w*0.33, my+h*0.85)], fill=INK, width=max(2, lw//3))
    # ---- extras on top
    if 'sweat' in extras:
        x0, y0 = U(0.5)+sep*1.65, ey-ery*1.6
        d.polygon([(x0, y0-U(0.05)), (x0-U(0.028), y0+U(0.01)), (x0+U(0.028), y0+U(0.01))], fill=(140, 200, 255, 235)); _ell(d, x0, y0+U(0.012), U(0.029), U(0.03), fill=(140, 200, 255, 235))
    if 'tear' in extras or 'tears' in extras:
        for sx in ((1,) if 'tear' in extras else (-1, 1)):
            x0 = U(0.5)+sx*sep*1.05; y0 = ey+ery*0.9
            d.polygon([(x0, y0), (x0-U(0.02), y0+U(0.05)), (x0+U(0.02), y0+U(0.05))], fill=(120, 190, 255, 240)); _ell(d, x0, y0+U(0.055), U(0.021), U(0.024), fill=(120, 190, 255, 240))
    if 'bigsweat' in extras:
        for sx, sc in ((1, 1.0), (-1, 0.6)):
            x0, y0 = U(0.5)+sx*sep*1.7, ey-ery*1.5
            d.polygon([(x0, y0-U(0.09)*sc), (x0-U(0.045)*sc, y0+U(0.02)*sc), (x0+U(0.045)*sc, y0+U(0.02)*sc)], fill=(140, 200, 255, 240))
            _ell(d, x0, y0+U(0.02)*sc, U(0.046)*sc, U(0.05)*sc, fill=(140, 200, 255, 240), outline=(60, 120, 200, 255), width=max(2, lw//2))
    if 'vein' in extras:      # anger cross vein on the forehead
        x0, y0, r = U(0.5)+sep*1.2, ey-ery*2.5, U(0.075)
        for a in range(4):
            ang = a*math.pi/2+math.pi/4; ox, oy = math.cos(ang)*r*0.55, math.sin(ang)*r*0.55
            d.arc([x0+ox-r*0.6, y0+oy-r*0.6, x0+ox+r*0.6, y0+oy+r*0.6], math.degrees(ang)+100, math.degrees(ang)+260, fill=(215, 30, 40, 255), width=int(lw*1.4))
    if 'gloom' in extras:     # blue vertical gloom lines on the forehead
        for j in range(5):
            x0 = U(0.5)+(j-2)*sep*0.42; d.line([(x0, U(0.04)), (x0, ey-ery*1.9-((j % 2)*U(0.03)))], fill=(90, 110, 200, 170), width=int(lw*0.9))
    if 'shock' in extras:     # surprise lines around the head
        for a in (-60, -35, -10, 190, 215, 240):
            ang = math.radians(a); c0 = (U(0.5)+math.cos(ang)*U(0.44), ey-ery*1.2+math.sin(ang)*U(0.3))
            d.line([c0, (c0[0]+math.cos(ang)*U(0.06), c0[1]+math.sin(ang)*U(0.06))], fill=INK, width=int(lw*1.2))
    if 'stars' in extras:     # cartoon stars circling (KO / dizzy)
        for j in range(3):
            x0 = U(0.3)+j*U(0.2); y0 = ey-ery*2.4+(j % 2)*U(0.03); r1 = U(0.048)
            pts = [(x0+(r1 if q % 2 == 0 else r1*0.45)*math.sin(q*math.pi/5), y0-(r1 if q % 2 == 0 else r1*0.45)*math.cos(q*math.pi/5)) for q in range(10)]
            d.polygon(pts, fill=(255, 215, 40, 255), outline=INK)
    if 'bigblush' in extras:
        for sx in (-1, 1):
            _ell(d, U(0.5)+sx*sep*1.15, ey+U(0.12), U(0.1), U(0.05), fill=(255, 80, 95, 150))
            for j in range(3): d.line([(U(0.5)+sx*sep*1.15+(j-1)*U(0.03)-U(0.01), ey+U(0.1)), (U(0.5)+sx*sep*1.15+(j-1)*U(0.03)+U(0.01), ey+U(0.14))], fill=(200, 40, 60, 200), width=max(2, lw//2))
    return im.resize((N, N), Image.LANCZOS)

class FaceCache:
    """cached face PNGs on disk + Blender images, keyed by the drawn state"""
    def __init__(self, folder):
        self.folder = folder; os.makedirs(folder, exist_ok=True); self.imgs = {}
    def get(self, key_style, skin, expr, blink, gaze, mouth):
        b = 0 if blink < 0.25 else (2 if blink > 0.75 else 1)
        gq = (max(-2, min(2, round(gaze[0]*2))), max(-1, min(1, round(gaze[1]*1.2))))
        key = (key_style, expr, b, gq, mouth or '')
        if key in self.imgs: return self.imgs[key]
        import bpy
        h = hashlib.md5(repr(key).encode()).hexdigest()[:12]; p = f'{self.folder}/{h}.png'
        if not os.path.exists(p):
            st = FACESTYLES.get(key_style, {})
            im = draw(expr, (0, 0.5, 1.0)[b], (gq[0]/2, gq[1]), mouth, st, skin); bg = Image.new('RGBA', (N, N), hx(skin)); bg.alpha_composite(im)
            tmp = f'{p}.{os.getpid()}.png'; bg.save(tmp); os.replace(tmp, p)   # opaque on skin (no alpha sorting); atomic: 2 GPU processes share the cache
        img = bpy.data.images.load(p, check_existing=True); self.imgs[key] = img; return img

FACESTYLES = {}   # filled by bt_avatar.add_face(): style key -> style dict

if __name__ == '__main__':   # contact sheet of every expression: python3 bt_face.py out.png
    import sys
    names = list(EXPR); cols = 6; rows = -(-len(names)//cols); T = 200
    sheet = Image.new('RGB', (cols*T, rows*(T+24)), (60, 60, 70)); dd = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        bg = Image.new('RGBA', (N, N), hx('#eab892')); bg.alpha_composite(draw(n, style={'lashes': i % 2 == 1, 'freckles': i % 3 == 0}))
        r, c = divmod(i, cols); sheet.paste(bg.convert('RGB').resize((T, T)), (c*T, r*(T+24))); dd.text((c*T+6, r*(T+24)+T+4), n, fill=(255, 255, 0))
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/faces.png')
