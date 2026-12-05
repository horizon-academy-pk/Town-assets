"""Podcast hosts Blaze (gta, pro side) and Bloxy (rbx, con side): seated monitor-heads with legs.
Upper body is drawn with the HIP at (0,0), ~540 units tall to the top of the cap. Legs come from projected 3D points."""
import sys, os, math, random
sys.path.insert(0, os.path.expanduser('~/pcheads_ep'))
import cairo, numpy as np
from pcheads_lib import rrect, fs, glow, INK

ORANGE = (1.0, 0.55, 0.12); GREEN2 = (0.3, 1.0, 0.45)
BODY = {'gta': (0.42, 0.09, 0.1), 'rbx': (0.1, 0.42, 0.52)}

def _blaze_face(c, ex, m, t, blink, fo):
    P = []
    # shades: two dark lenses with glowing rims (eyes hidden behind)
    for sx in (-62, 62):
        x0 = sx + fo
        c.move_to(x0 - 44, -40); c.line_to(x0 + 44, -40); c.line_to(x0 + 36, -2); c.line_to(x0 - 36, -2); c.close_path()
        c.set_source_rgb(0.05, 0.05, 0.06); c.fill()
        P.append([(x0 - 44, -40), (x0 + 44, -40), (x0 + 36, -2), (x0 - 36, -2), (x0 - 44, -40)])
    P.append([(-18 + fo, -36), (18 + fo, -36)])                         # bridge
    if ex in ('angry', 'shout'): P += [[(-100 + fo, -62), (-30 + fo, -48)], [(30 + fo, -48), (100 + fo, -62)]]
    elif ex == 'panic': P += [[(-100 + fo, -52), (-30 + fo, -70)], [(30 + fo, -70), (100 + fo, -52)]]
    if ex == 'panic':   # shades slipped: show wide eye circles above
        for sx in (-62, 62): P.append([(sx + fo + 14 * math.cos(a), -52 + 14 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12)])
    o = 6 + 34 * m
    if ex == 'smug' or ex == 'confident':
        P.append([(-50 + fo, 50), (40 + fo, 40), (55 + fo, 26)] if m < 0.15 else [(-50 + fo, 44), (48 + fo, 34), (42 + fo, 34 + o * 0.8), (-44 + fo, 44 + o * 0.5), (-50 + fo, 44)])
    elif ex == 'quiet':
        P.append([(-22 + fo, 52), (22 + fo, 52)] if m < 0.12 else [(-20 + fo, 48), (20 + fo, 48), (16 + fo, 48 + o * 0.5), (-16 + fo, 48 + o * 0.5), (-20 + fo, 48)])
    elif ex == 'panic':
        P.append([(-40 + fo, 40), (40 + fo, 40), (46 + fo, 50 + o), (-46 + fo, 50 + o), (-40 + fo, 40)])
    else:
        P.append([(-50 + fo, 44), (50 + fo, 44), (42 + fo, 44 + o), (-42 + fo, 44 + o), (-50 + fo, 44)])
    glow(c, P, ORANGE)

def _bloxy_face(c, ex, m, t, blink, fo):
    P = []
    ey = -26
    for sx in (-60, 60):
        x0 = sx + fo
        if blink: P.append([(x0 - 22, ey), (x0 + 22, ey)])
        elif ex == 'smug' or ex == 'deadpan':
            P.append([(x0 - 22, ey - 4), (x0 + 22, ey - 4), (x0 + 22, ey + 10), (x0 - 22, ey + 10), (x0 - 22, ey - 4)])   # half-lidded block
        else:
            P.append([(x0 - 20, ey - 20), (x0 + 20, ey - 20), (x0 + 20, ey + 20), (x0 - 20, ey + 20), (x0 - 20, ey - 20)])
            P.append([(x0 - 6, ey - 6), (x0 + 6, ey - 6), (x0 + 6, ey + 6), (x0 - 6, ey + 6), (x0 - 6, ey - 6)])
    if ex in ('deadpan', 'smug'): P += [[(-85 + fo, -60), (-35 + fo, -60)], [(35 + fo, -60 if ex == 'deadpan' else -70), (85 + fo, -60 if ex == 'deadpan' else -66)]]
    o = 4 + 30 * m
    if ex == 'smug' and m < 0.15: P.append([(-40 + fo, 52), (20 + fo, 52), (20 + fo, 42), (48 + fo, 42)])        # pixel smirk
    elif m < 0.12: P.append([(-40 + fo, 50), (40 + fo, 50)])
    else: P.append([(-40 + fo, 44), (40 + fo, 44), (40 + fo, 44 + o), (-40 + fo, 44 + o), (-40 + fo, 44)])
    glow(c, P, GREEN2)

def host(c, who, ex, m, t, d, extra=None):
    """who 'gta'|'rbx'; d=+1 faces right (toward +x), -1 faces left. Hip at (0,0)."""
    extra = extra or {}
    bx = 0.72; fo = 38 * d
    bob = math.sin(t * 2.1 + (0 if who == 'gta' else 2)) * 4 + (math.sin(t * 9) * 3 * m)
    c.save(); c.translate(0, bob)
    col = BODY[who]
    # torso (hip at 0)
    w = 190 * bx
    rrect(c, -w / 2, -215, w, 225, 22); fs(c, col, 8)
    if who == 'gta':   # gold chain + pendant
        c.set_source_rgb(0.95, 0.78, 0.2); c.set_line_width(9); c.arc(0, -200, 50, 0.35, math.pi - 0.35); c.stroke()
        c.arc(0, -148, 13, 0, 7); fs(c, (0.95, 0.78, 0.2), 4)
    else:              # square badge
        rrect(c, -22, -165, 44, 44, 6); fs(c, (0.2, 0.9, 0.5), 5)
        rrect(c, -10, -153, 20, 20, 3); c.set_source_rgb(0.05, 0.3, 0.2); c.fill()
    # arms (gesture with voice amplitude)
    for s in (-1, 1):
        g = math.sin(t * 7 + s) * 26 * m * (1.6 if s == d else 0.6)
        if extra.get('slam') and s == d: g = extra['slam']
        hx, hy = s * (120 + g * 0.4), -100 - g
        if extra.get('shrug'): hx, hy = s * 135, -235
        if extra.get('phone') and s == -d: hx, hy = s * 222, -318
        c.set_source_rgb(*INK); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(s * (w / 2 - 6), -190); c.curve_to(s * 130, -180, hx + s * 20, hy - 50, hx, hy); c.stroke()
        c.save(); c.translate(hx, hy); c.scale(s, 1)
        c.move_to(-16, -14); c.curve_to(-22, 18, 18, 24, 22, 4); c.curve_to(26, -14, 8, -26, -16, -14); fs(c, (0.93, 0.93, 0.95), 6); c.restore()
    # neck + monitor head
    rrect(c, -18, -255, 36, 42, 7); fs(c, (0.16, 0.16, 0.18), 6)
    tilt = 0.06 * d + (0.05 * math.sin(t * 40) if ex == 'glitch' else 0)
    c.save(); c.translate(0, -370); c.rotate(tilt)
    rrect(c, -170, -115, 340, 220, 22); fs(c, (0.1, 0.1, 0.11), 10)
    rrect(c, -148, -95, 296, 180, 10); c.set_source_rgb(0.18, 0.18, 0.21); c.fill()
    c.set_source_rgba(1, 1, 1, 0.05); c.move_to(60, -95); c.line_to(120, -95); c.line_to(20, 85); c.line_to(-40, 85); c.close_path(); c.fill()
    c.save(); rrect(c, -148, -95, 296, 180, 10); c.clip()
    if extra.get('screen'): extra['screen'](c)
    elif ex == 'glitch':
        rnd = random.Random(int(t * 24)); P = []
        for i in range(8):
            y = -70 + i * 19 + rnd.uniform(-5, 5); x0 = rnd.uniform(-120, -30); P.append([(x0, y), (x0 + rnd.uniform(70, 170), y - rnd.uniform(0, 9))])
        glow(c, P, ORANGE if who == 'gta' else GREEN2)
    elif who == 'gta': _blaze_face(c, ex, m, t, extra.get('blink'), fo * 0.5)
    else: _bloxy_face(c, ex, m, t, extra.get('blink'), fo * 0.5)
    c.restore(); c.new_path()   # screen gags leave a current point; clear it before the headphone arc
    # headphones (band over the top, cups at the sides)
    c.set_source_rgb(0.08, 0.08, 0.09); c.set_line_width(16); c.arc(0, -40, 185, math.pi * 1.12, math.pi * 1.88); c.stroke()
    for s in (-1, 1):
        rrect(c, s * 172 - 22, -55, 44, 90, 16); fs(c, (0.15, 0.15, 0.17), 6)
        rrect(c, s * 172 - 10, -40, 20, 60, 8); c.set_source_rgb(*(ORANGE if who == 'gta' else GREEN2)); c.fill()
    if extra.get('phone'):   # running gag: he is CALLING Bloxy the whole debate
        s = -d; px = s * 222
        c.save(); c.translate(px, -15); c.rotate(-s * 0.12)
        rrect(c, -30, -70, 60, 120, 12); fs(c, (0.12, 0.13, 0.16), 6)
        rrect(c, -22, -60, 44, 96, 6); c.set_source_rgb(0.25, 0.82, 0.48); c.fill()
        pulse = 0.5 + 0.5 * math.sin(t * 10)
        c.arc(0, -15, 12, 0, 7); c.set_source_rgba(1, 1, 1, 0.6 + 0.4 * pulse); c.fill()
        c.set_source_rgba(1, 0.86, 0.2, pulse); c.set_line_width(6)
        for r in (48, 66):
            c.new_sub_path()
            if s > 0: c.arc(0, -15, r, -0.6, 0.6)
            else: c.arc(0, -15, r, math.pi - 0.6, math.pi + 0.6)
        c.stroke(); c.restore()
        c.save(); c.translate(px, 52); c.scale(-s, 1)
        c.move_to(-16, -14); c.curve_to(-22, 18, 18, 24, 22, 4); c.curve_to(26, -14, 8, -26, -16, -14); fs(c, (0.93, 0.93, 0.95), 6); c.restore()
    if who == 'gta' and extra.get('nightcap'):   # running gag: he never took off his NIGHTCAP
        c.save(); c.scale(d, 1)   # local frame: -x = behind him
        def capath():
            c.move_to(132, -108); c.curve_to(128, -195, 25, -240, -60, -218)
            c.curve_to(-175, -192, -245, -95, -242, 18)
            c.curve_to(-208, -60, -172, -98, -132, -108); c.close_path()
        capath(); c.save(); c.clip(); c.set_source_rgb(0.22, 0.32, 0.85); c.paint()
        c.set_source_rgb(0.96, 0.96, 1.0); c.set_line_width(18)
        for k in range(-8, 8): c.move_to(k * 48 - 80, -260); c.line_to(k * 48 + 60, 60)
        c.stroke(); c.restore()
        capath(); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
        rrect(c, -140, -124, 280, 30, 13); fs(c, (0.97, 0.97, 1.0), 6)
        c.arc(-242, 30, 27, 0, 7); fs(c, (1, 1, 1), 6)
        c.restore()
    elif who == 'gta':   # backwards red cap: dome on top, brim sticking out BEHIND (away from the other host)
        c.move_to(-125, -112); c.curve_to(-115, -190, 115, -190, 125, -112); c.close_path(); fs(c, (0.85, 0.12, 0.12), 8)
        c.move_to(-d * 110, -120); c.line_to(-d * 215, -112); c.line_to(-d * 205, -98); c.line_to(-d * 105, -104); c.close_path(); fs(c, (0.7, 0.08, 0.08), 6)
        c.set_source_rgb(1, 1, 1); c.arc(0, -150, 7, 0, 7); c.fill()
    c.restore(); c.restore()

def legs(c, hip, knee, foot, ppu, d):
    """Screen-space stick legs + white sneakers. hip/knee/foot are (x,y) screen points."""
    lw = max(3, ppu * 0.03)
    for k, off in enumerate((-0.05, 0.05)):           # two legs, slightly apart in screen x
        dx = off * ppu
        c.set_source_rgb(*INK); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(hip[0] + dx, hip[1]); c.line_to(knee[0] + dx, knee[1]); c.line_to(foot[0] + dx, foot[1] - 0.03 * ppu); c.stroke()
        sw = 0.13 * ppu; sh = 0.065 * ppu; fx = foot[0] + dx + d * sw * 0.3; fy = foot[1] - sh / 2
        c.save(); c.translate(fx, fy); c.scale(sw / 2, sh / 2); c.arc(0, 0, 1, 0, 7); c.restore()
        c.set_source_rgb(0.97, 0.97, 0.97); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(max(2, lw * 0.5)); c.stroke()
        c.set_source_rgb(0.75, 0.75, 0.78); c.rectangle(fx - sw / 2, fy + sh * 0.25, sw, sh * 0.2); c.fill()
