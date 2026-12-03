import cairo, math, random
W, H = 720, 1280
INK = (0.07, 0.07, 0.08)

def _pop(t, t0, dur=0.6):
    k = t - t0
    if k < 0 or k > dur: return None
    s = 1.35 * math.sin(min(k / 0.12, 1) * math.pi / 2) if k < 0.12 else 1 + 0.35 * math.exp(-(k - 0.12) * 14) * math.cos((k - 0.12) * 30)
    a = 1 if k < dur - 0.15 else max(0, (dur - k) / 0.15)
    return s, a

def react(c, kind, x, y, t, t0, size=1.0, dur=0.7):
    """Cartoon reaction icon popping beside a head at screen (x,y). kind: sweat|excl|quest|anger|shock|dots|skull"""
    p = _pop(t, t0, dur)
    if not p: return
    s, a = p; s = max(s, 0.05)   # never scale by 0 (cairo: invalid matrix)
    c.save(); c.translate(x, y); c.scale(s * size, s * size); c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == 'sweat':
        yy = (t - t0) * 40
        c.move_to(0, -40 + yy); c.curve_to(26, -2 + yy, 22, 30 + yy, 0, 30 + yy); c.curve_to(-22, 30 + yy, -26, -2 + yy, 0, -40 + yy)
        c.set_source_rgb(0.55, 0.85, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.set_source_rgba(1, 1, 1, 0.8); c.arc(-7, 12 + yy, 6, 0, 7); c.fill()
    elif kind in ('excl', 'quest'):
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(120)
        ch = '!' if kind == 'excl' else '?'
        e = c.text_extents(ch); c.move_to(-e.width / 2 - e.x_bearing, e.height / 2); c.text_path(ch)
        c.set_source_rgb(*INK); c.set_line_width(14); c.stroke_preserve()
        c.set_source_rgb(1, 0.85, 0.1) if kind == 'excl' else c.set_source_rgb(1, 1, 1); c.fill()
    elif kind == 'anger':
        for ang in (0, 90, 180, 270):
            c.save(); c.rotate(math.radians(ang + 45)); c.move_to(10, -10); c.curve_to(14, -30, 34, -30, 38, -12)
            c.set_source_rgb(*INK); c.set_line_width(20); c.stroke_preserve(); c.set_source_rgb(1, 0.18, 0.18); c.set_line_width(11); c.stroke(); c.restore()
    elif kind == 'shock':
        for i in range(8):
            ang = i * math.pi / 4 + 0.2
            c.move_to(50 * math.cos(ang), 50 * math.sin(ang)); c.line_to(95 * math.cos(ang), 95 * math.sin(ang))
        c.set_source_rgb(*INK); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.stroke()
    elif kind == 'dots':
        for i in range(min(3, int((t - t0) / 0.15) + 1)):
            c.arc(-50 + i * 50, 0, 13, 0, 7); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    elif kind == 'skull':
        c.arc(0, -10, 40, 0, 7); c.set_source_rgb(0.95, 0.95, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        c.rectangle(-22, 20, 44, 26); c.set_source_rgb(0.95, 0.95, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
        for sx in (-15, 15): c.arc(sx, -10, 10, 0, 7); c.set_source_rgb(*INK); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def speed_lines(c, t, strength=1.0, seed=0, cx=W / 2, cy=H / 2 - 100):
    """Anime focus lines converging on (cx,cy) for 0.3-0.5 s on realisations."""
    rnd = random.Random(seed * 1000 + int(t * 24)); c.save(); c.set_source_rgba(1, 1, 1, 0.55 * strength)
    for i in range(46):
        ang = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(330, 430); w = rnd.uniform(0.006, 0.018)
        c.move_to(cx + 1200 * math.cos(ang - w), cy + 1200 * math.sin(ang - w)); c.line_to(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang))
        c.line_to(cx + 1200 * math.cos(ang + w), cy + 1200 * math.sin(ang + w)); c.close_path()
    c.fill(); c.restore()

def impact_frame(surf, kind='invert'):
    """1-2 frame impact frame on the exact hit frame of a slam/punch/zap (max 3 per episode)."""
    c = cairo.Context(surf)
    if kind == 'invert': c.set_operator(cairo.OPERATOR_DIFFERENCE); c.set_source_rgb(1, 1, 1); c.paint()
    else: c.set_source_rgba(1, 1, 1, 0.85); c.paint()

def snap_zoom(t, t0, amount=0.14, attack=0.08, hold=0.5, release=0.25):
    """Editor 'zoom punch' on the punchline word -> scale factor >= 1."""
    k = t - t0
    if k < 0: return 1.0
    if k < attack: return 1 + amount * (k / attack)
    if k < attack + hold: return 1 + amount
    if k < attack + hold + release:
        x = (k - attack - hold) / release; return 1 + amount * (1 - x * x * (3 - 2 * x))
    return 1.0

def apply_zoom(surf, z, fx=W / 2, fy=H / 2 - 120):
    """Scale the finished frame around the speaker's head (fx,fy)."""
    if z <= 1.0001: return surf
    out = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(out)
    c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy); c.set_source_surface(surf, 0, 0); c.paint()
    return out

def squash(t, t0, amt=0.18, dur=0.35):
    """Squash & stretch spring after a slam/landing -> (sx, sy); wrap the character draw with c.scale(sx, sy) at its feet."""
    k = t - t0
    if k < 0 or k > dur: return 1.0, 1.0
    v = amt * math.exp(-k * 12) * math.cos(k * 38)
    return 1 + v, 1 - v

def freeze_label(c, t, t0, title, sub, dur=1.4, y=880):
    """Freeze-frame meme card (repeat the same frame for dur, record-scratch SFX)."""
    k = t - t0
    if k < 0 or k > dur: return
    c.set_source_rgba(0.15, 0.1, 0.05, 0.35); c.paint(); a = min(1, k / 0.1)
    c.save(); c.translate(W / 2, y); c.rotate(-0.04)
    c.rectangle(-300, -70, 600, 140); c.set_source_rgba(0.05, 0.05, 0.06, 0.88 * a); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for txt, sz, yy, col in ((title, 60, -6, (1, 0.85, 0.1)), (sub, 34, 46, (1, 1, 1))):
        c.set_font_size(sz); e = c.text_extents(txt)
        if e.width > 560: sz = sz * 560 / e.width; c.set_font_size(sz); e = c.text_extents(txt)   # auto-fit inside the card
        c.move_to(-e.width / 2 - e.x_bearing, yy); c.set_source_rgba(*col, a); c.show_text(txt)
    c.restore()

def safe_zone_check(boxes):
    """Shorts UI covers the bottom ~260 px and right ~110 px. boxes=[(x0,y0,x1,y1,label)] -> labels that intrude."""
    return [b[4] for b in boxes if b[3] > H - 260 or b[2] > W - 110]
