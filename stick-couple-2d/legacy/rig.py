"""2D stick couple in the 'Before marriage vs After marriage' style (white round heads, thick black outline,
detailed expressive eyes, thin black limbs, white body for him / black dress for her, brown cap, black hair bun).
Drawn with cairo. All sizes are in px on a 1080x1920 canvas; `s` scales a whole character."""
import math
import cairocffi as cairo

INK = (0.07, 0.07, 0.08)
WHITE = (1, 1, 1)
CAP = (0.60, 0.25, 0.14)
CAP_D = (0.45, 0.17, 0.09)
LIP = (0.80, 0.45, 0.45)
RED = (0.85, 0.25, 0.25)


def stroke(g, w, col=INK):
    g.set_source_rgb(*col)
    g.set_line_width(w)
    g.set_line_cap(cairo.LINE_CAP_ROUND)
    g.set_line_join(cairo.LINE_JOIN_ROUND)
    g.stroke()


def fill_stroke(g, fill, w, col=INK):
    g.set_source_rgb(*fill)
    g.fill_preserve()
    stroke(g, w, col)


def ellipse(g, x, y, rx, ry, rot=0.0):
    g.save()
    g.translate(x, y)
    g.rotate(rot)
    g.scale(rx, ry)
    g.arc(0, 0, 1, 0, 2 * math.pi)
    g.restore()


def limb(g, pts, w):
    """smooth thin limb through 3 points (start, bend, end)"""
    (x0, y0), (x1, y1), (x2, y2) = pts
    cx, cy = 2 * x1 - (x0 + x2) / 2, 2 * y1 - (y0 + y2) / 2
    g.move_to(x0, y0)
    g.curve_to(x0 + (cx - x0) * 2 / 3, y0 + (cy - y0) * 2 / 3, x2 + (cx - x2) * 2 / 3, y2 + (cy - y2) * 2 / 3, x2, y2)
    stroke(g, w)


# ------------------------------------------------------------------ face
def eye(g, x, y, r, mode, side, look=(0, 0), lashes=False):
    """mode: calm | happy | worried | shock | angry | sleep"""
    if mode == "sleep":
        g.move_to(x - r, y)
        g.curve_to(x - r * 0.4, y + r * 0.7, x + r * 0.4, y + r * 0.7, x + r, y)
        stroke(g, r * 0.22)
        return
    if mode == "happy":
        g.move_to(x - r * 0.9, y + r * 0.2)
        g.curve_to(x - r * 0.4, y - r * 0.8, x + r * 0.4, y - r * 0.8, x + r * 0.9, y + r * 0.2)
        stroke(g, r * 0.24)
        return
    rx, ry = (r * 0.85, r * 1.0)
    if mode == "shock":
        rx, ry = r * 1.25, r * 1.3
    if mode == "angry":
        ry = r * 0.62
    ellipse(g, x, y, rx, ry)
    fill_stroke(g, WHITE, r * 0.13)
    if mode == "shock":
        # bloodshot veins
        g.set_source_rgb(*RED)
        for k in range(6):
            a = k * 1.05 + 0.3
            g.move_to(x + math.cos(a) * rx * 0.95, y + math.sin(a) * ry * 0.95)
            g.line_to(x + math.cos(a + 0.12) * rx * 0.55, y + math.sin(a + 0.12) * ry * 0.55)
        g.set_line_width(r * 0.05)
        g.stroke()
    # pupil (+ highlight)
    pr = r * (0.18 if mode == "shock" else 0.36)
    px, py = x + look[0] * rx * 0.4, y + look[1] * ry * 0.35 + (r * 0.12 if mode == "angry" else 0)
    ellipse(g, px, py, pr, pr * 1.1)
    g.set_source_rgb(*INK)
    g.fill()
    ellipse(g, px - pr * 0.35, py - pr * 0.4, pr * 0.3, pr * 0.3)
    g.set_source_rgb(*WHITE)
    g.fill()
    # upper lid line (heavier, gives the drawn look)
    g.arc(x, y, rx * 1.02, math.pi * 1.12, math.pi * 1.88) if mode != "angry" else None
    if mode != "angry":
        stroke(g, r * 0.2)
    if mode == "worried" or mode == "calm":
        # half-lid
        g.move_to(x - rx, y - ry * 0.15)
        g.curve_to(x - rx * 0.4, y - ry * 0.5, x + rx * 0.4, y - ry * 0.5, x + rx, y - ry * 0.15)
        stroke(g, r * 0.14)
    if lashes:
        for k in (-1, 0):
            ax = x + side * rx * (0.75 + 0.18 * k)
            g.move_to(ax, y - ry * (0.65 - 0.25 * k))
            g.line_to(ax + side * r * 0.38, y - ry * (0.95 - 0.25 * k))
        stroke(g, r * 0.12)
    if mode == "shock":
        # under-eye bags
        g.arc(x, y + ry * 0.25, rx * 1.05, math.pi * 0.2, math.pi * 0.8)
        stroke(g, r * 0.06, (0.35, 0.35, 0.38))


def brow(g, x, y, r, mode, side):
    # side=-1 left eye, +1 right eye; inner end is toward the face centre
    inner, outer = x - side * r * 0.8, x + side * r * 0.9
    if mode in ("worried", "shock"):
        lift_in, lift_out = (-r * 1.75, -r * 1.25) if mode == "worried" else (-r * 2.2, -r * 1.85)
    elif mode == "angry":
        lift_in, lift_out = -r * 0.85, -r * 1.65
    elif mode == "happy":
        lift_in, lift_out = -r * 1.55, -r * 1.55
    else:
        lift_in, lift_out = -r * 1.45, -r * 1.35
    g.move_to(inner, y + lift_in)
    g.curve_to(inner + (outer - inner) * 0.3, y + lift_in - r * 0.3, inner + (outer - inner) * 0.7, y + lift_out - r * 0.25, outer, y + lift_out)
    stroke(g, r * (0.24 if mode == "angry" else 0.17))


def mouth(g, x, y, r, mode, lips=False, o=0.0):
    if mode == "talk":
        if o < 0.12:
            mode = "small" if lips else "smile"
        else:
            ellipse(g, x, y + r * 0.1, r * (0.75 - 0.15 * o), r * (0.2 + 0.75 * o))
            fill_stroke(g, (0.4, 0.1, 0.12), r * 0.16)
            ellipse(g, x, y + r * (0.1 + 0.45 * o), r * 0.4, r * 0.22 * o)
            g.set_source_rgb(0.85, 0.45, 0.5)
            g.fill()
            return
    if mode == "smile":
        g.move_to(x - r * 1.2, y - r * 0.15)
        g.curve_to(x - r * 0.5, y + r * 0.55, x + r * 0.5, y + r * 0.55, x + r * 1.2, y - r * 0.2)
        stroke(g, r * 0.2)
    elif mode == "grin":
        g.move_to(x - r * 1.3, y - r * 0.2)
        g.curve_to(x - r * 0.6, y + r * 1.1, x + r * 0.6, y + r * 1.1, x + r * 1.3, y - r * 0.25)
        g.close_path()
        fill_stroke(g, WHITE, r * 0.18)
    elif mode == "small":
        g.move_to(x - r * 0.55, y)
        g.curve_to(x - r * 0.2, y + r * 0.15, x + r * 0.2, y + r * 0.15, x + r * 0.55, y - r * 0.05)
        stroke(g, r * 0.16, LIP if lips else INK)
    elif mode == "wavy":  # nervous
        g.move_to(x - r * 0.9, y)
        for k in range(4):
            g.rel_curve_to(r * 0.15, -r * 0.25 * (-1) ** k, r * 0.3, -r * 0.25 * (-1) ** k, r * 0.45, 0)
        stroke(g, r * 0.15)
    elif mode in ("scream", "shout"):
        w, h = (r * 1.9, r * 1.5) if mode == "scream" else (r * 2.3, r * 1.4)
        g.move_to(x - w / 2, y - h * 0.2)
        g.curve_to(x - w * 0.3, y - h * 0.55, x + w * 0.3, y - h * 0.55, x + w / 2, y - h * 0.2)
        g.curve_to(x + w * 0.45, y + h * 0.6, x - w * 0.45, y + h * 0.6, x - w / 2, y - h * 0.2)
        g.close_path()
        fill_stroke(g, (0.35, 0.08, 0.1), r * 0.16)
        # teeth rows
        g.save()
        g.move_to(x - w / 2, y - h * 0.2)
        g.curve_to(x - w * 0.3, y - h * 0.55, x + w * 0.3, y - h * 0.55, x + w / 2, y - h * 0.2)
        g.curve_to(x + w * 0.45, y + h * 0.6, x - w * 0.45, y + h * 0.6, x - w / 2, y - h * 0.2)
        g.clip()
        for yy, hh in ((y - h * 0.45, h * 0.32), (y + h * 0.22, h * 0.3)):
            g.rectangle(x - w / 2, yy, w, hh)
            g.set_source_rgb(*WHITE)
            g.fill()
            for k in range(1, 7):
                g.move_to(x - w / 2 + w * k / 7, yy)
                g.line_to(x - w / 2 + w * k / 7, yy + hh)
            stroke(g, r * 0.06)
        g.restore()


def head(g, x, y, R, eyes="calm", brows=None, mth="smile", look=(0, 0), girl=False, cap=False, tilt=0.0, o=0.0, blink=0.0):
    g.save()
    g.translate(x, y)
    g.rotate(tilt)
    if girl:
        # bun + hair cap (behind / over the head)
        ellipse(g, -R * 0.55, -R * 0.75, R * 0.42, R * 0.4)
        g.set_source_rgb(*INK)
        g.fill()
    ellipse(g, 0, 0, R, R * 1.02)
    fill_stroke(g, WHITE, R * 0.085)
    if girl:
        g.move_to(-R * 1.02, R * 0.15)
        g.curve_to(-R * 1.15, -R * 0.9, -R * 0.3, -R * 1.22, R * 0.45, -R * 0.95)
        g.curve_to(R * 0.2, -R * 0.55, -R * 0.35, -R * 0.45, -R * 0.62, -R * 0.2)
        g.curve_to(-R * 0.8, 0, -R * 0.9, R * 0.15, -R * 1.02, R * 0.15)
        g.set_source_rgb(*INK)
        g.fill()
    er = R * 0.25
    for side in (-1, 1):
        ex = side * R * 0.38
        eye(g, ex, -R * 0.04, er, 'sleep' if blink > 0.5 and eyes in ('calm', 'worried', 'happy') else eyes, side, look, lashes=girl)
        brow(g, ex, -R * 0.04, er, brows or eyes, side)
    mouth(g, 0, R * (0.55 if mth in ('scream', 'shout') else 0.5), R * (0.34 if mth in ('scream', 'shout') else 0.22), mth, lips=girl, o=o)
    if girl and mth in ("small", "smile"):
        pass
    if cap:
        # baseball cap: crown + brim pointing to the side-front
        g.move_to(-R * 1.0, -R * 0.35)
        g.curve_to(-R * 1.0, -R * 1.3, R * 0.9, -R * 1.35, R * 0.98, -R * 0.38)
        g.close_path()
        fill_stroke(g, CAP, R * 0.075)
        g.move_to(R * 0.2, -R * 0.42)
        g.curve_to(R * 0.8, -R * 0.62, R * 1.4, -R * 0.55, R * 1.55, -R * 0.36)
        g.curve_to(R * 1.2, -R * 0.24, R * 0.6, -R * 0.24, R * 0.2, -R * 0.42)
        g.close_path()
        fill_stroke(g, CAP_D, R * 0.07)
        g.move_to(-R * 0.1, -R * 1.07)
        g.curve_to(-R * 0.05, -R * 0.8, R * 0.0, -R * 0.6, R * 0.05, -R * 0.42)
        stroke(g, R * 0.04)
    g.restore()


# ------------------------------------------------------------------ bodies
def man(g, x, y, s=1.0, pose=None, **face):
    """x,y = neck point. pose: dict with hands/feet points relative to neck (unscaled)."""
    p = {"hl": (-70, 200), "hr": (70, 200), "el": (-55, 110), "er": (55, 110), "fl": (-40, 400), "fr": (40, 400), "kl": (-40, 300), "kr": (40, 300)}
    p.update(pose or {})
    P = lambda k: (x + p[k][0] * s, y + p[k][1] * s)
    W = 7 * s
    hip = (x, y + 200 * s)
    for side in ("l", "r"):
        o = -1 if side == "l" else 1
        limb(g, [(x + o * 20 * s, y + 190 * s), P("k" + side), P("f" + side)], W)
        ellipse(g, *P("f" + side), 14 * s, 7 * s)
        g.set_source_rgb(*INK)
        g.fill()
    # torso: narrow white rounded block
    g.rounded = None
    tw, th = 56 * s, 205 * s
    g.move_to(x - tw / 2, y + 10 * s)
    g.curve_to(x - tw / 2, y - 6 * s, x + tw / 2, y - 6 * s, x + tw / 2, y + 10 * s)
    g.line_to(x + tw / 2 + 2 * s, y + th)
    g.line_to(x - tw / 2 - 2 * s, y + th)
    g.close_path()
    fill_stroke(g, WHITE, W * 0.95)
    for side in ("l", "r"):
        o = -1 if side == "l" else 1
        limb(g, [(x + o * 26 * s, y + 18 * s), P("e" + side), P("h" + side)], W)
        ellipse(g, *P("h" + side), 9 * s, 9 * s)
        g.set_source_rgb(*INK)
        g.fill()
    head(g, x, y - 92 * s, 96 * s, cap=True, **face)


def woman(g, x, y, s=1.0, pose=None, **face):
    p = {"hl": (-70, 200), "hr": (70, 200), "el": (-55, 110), "er": (55, 110), "fl": (-35, 400), "fr": (35, 400), "kl": (-35, 300), "kr": (35, 300)}
    p.update(pose or {})
    P = lambda k: (x + p[k][0] * s, y + p[k][1] * s)
    W = 7 * s
    for side in ("l", "r"):
        o = -1 if side == "l" else 1
        limb(g, [(x + o * 18 * s, y + 210 * s), P("k" + side), P("f" + side)], W)
        ellipse(g, *P("f" + side), 14 * s, 7 * s)
        g.set_source_rgb(*INK)
        g.fill()
    # black dress
    g.move_to(x - 24 * s, y + 4 * s)
    g.curve_to(x - 34 * s, y + 80 * s, x - 30 * s, y + 140 * s, x - 62 * s, y + 245 * s)
    g.line_to(x + 62 * s, y + 245 * s)
    g.curve_to(x + 30 * s, y + 140 * s, x + 34 * s, y + 80 * s, x + 24 * s, y + 4 * s)
    g.close_path()
    g.set_source_rgb(*INK)
    g.fill()
    for side in ("l", "r"):
        o = -1 if side == "l" else 1
        limb(g, [(x + o * 24 * s, y + 18 * s), P("e" + side), P("h" + side)], W)
        ellipse(g, *P("h" + side), 9 * s, 9 * s)
        g.set_source_rgb(*INK)
        g.fill()
    head(g, x, y - 90 * s, 92 * s, girl=True, **face)
