import cairo, math, os, random
import numpy as np, soundfile as sf
SFX = os.environ.get("PCHEADS_SFX", os.path.expanduser("~/pcheads_assets/sfx"))
INK = (0.07, 0.07, 0.08)
RED = (1, 0.15, 0.15); BLUE = (0.35, 0.65, 1.0); GREEN = (0.3, 1, 0.45)
SR = 44100
W, H = 720, 1280
_IDX = {f.lower(): f for f in os.listdir(SFX)} if os.path.isdir(SFX) else {}
def load(p):
    if p.startswith(SFX): p = f"{SFX}/" + _IDX[os.path.basename(p).lower()]
    a, sr = sf.read(p, always_2d=True); a = a.mean(1)
    if sr != SR: a = np.interp(np.arange(0, len(a), sr/SR), np.arange(len(a)), a)
    return a

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi)
    c.close_path()

def fs(c, col, lw=7):
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw); c.stroke()

def glow(c, paths, col, lw=8, close=False):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for width, al in ((lw*3.4, 0.14), (lw*2, 0.32), (lw, 1)):
        c.set_source_rgba(*col, al); c.set_line_width(width)
        for p in paths:
            c.move_to(*p[0])
            for q in p[1:]: c.line_to(*q)
            c.stroke()

def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)

def text(c, s, x, y, size, col=(1,1,1), outline=10, font="Poppins"):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = c.text_extents(s); c.move_to(x - e.width/2 - e.x_bearing, y); c.text_path(s)
    c.set_source_rgb(0,0,0); c.set_line_width(outline); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgb(*col); c.fill()

def face(c, who, ex, m, t, blink):
    col = RED if who == "vil" else BLUE
    P = []
    by = -40
    if ex == "angry":   P += [[(-90,by+2),(-30,by+18)], [(30,by+18),(90,by+2)]]
    elif ex == "sus":   P += [[(-90,by+10),(-30,by+10)], [(30,by-2),(90,by-14)]]
    elif ex == "smug":  P += [[(-90,by+4),(-30,by-6)], [(30,by-10),(90,by+2)]]
    elif ex == "panic": P += [[(-90,by-4),(-30,by-22)], [(30,by-22),(90,by-4)]]
    elif ex == "deadpan": P += [[(-90,by+4),(-30,by+4)], [(30,by+4),(90,by+4)]]
    if ex != "glitch":
        if blink: P += [[(-78,-6),(-42,-6)], [(42,-6),(78,-6)]]
        elif ex in ("smug", "deadpan", "sus"):
            P += [[(-80,-8),(-40,-8),(-44,2),(-76,2),(-80,-8)], [(40,-8),(80,-8),(76,2),(44,2),(40,-8)]] if ex!="sus" else [[(-80,-6),(-40,-6)], [(40,-12),(80,-12),(76,4),(44,4),(40,-12)]]
        elif ex == "panic":
            for sx in (-60, 60):
                P.append([(sx+18*math.cos(a), -6+18*math.sin(a)) for a in np.linspace(0, 2*math.pi, 14)])
        else:
            P += [[(-80,-12),(-40,-2),(-44,6),(-78,0),(-80,-12)], [(40,-2),(80,-12),(78,0),(44,6),(40,-2)]]
    o = 6 + 34*m
    if ex == "glitch":
        rnd = random.Random(int(t*24))
        for i in range(8):
            y = -70 + i*19 + rnd.uniform(-5,5); x0 = rnd.uniform(-120,-30)
            P.append([(x0,y),(x0+rnd.uniform(70,170), y-rnd.uniform(0,9))])
    elif ex == "smug":
        P.append([(-55,52),(45,40),(55,30)] if m < 0.15 else [(-55,48),(50,34),(46,34+o*0.8),(-46,48+o*0.5),(-55,48)])
    elif ex == "panic":
        P.append([(-40,40),(40,40),(46,40+o+10),(-46,40+o+10),(-40,40)])
        P.append([(-30,44),(-15,50),(0,44),(15,50),(30,44)])
    elif ex == "angry":
        P.append([(-55,46),(55,46),(48,46+o),(-48,46+o),(-55,46)])
    else:
        P.append([(-45,50),(45,50)] if m < 0.15 else [(-45,46),(45,46),(38,46+o),(-38,46+o),(-45,46)])
    glow(c, P, col)
    if who == "cop":
        glow(c, [[(-50,24),(-20,16),(0,22),(20,16),(50,24)]], BLUE, 5)

def character(c, who, x, y, ex, m, t, side, extra):
    """Drawn with feet/body-bottom at (x,y); total height ~540 units. side=+1 faces right, -1 left."""
    rnd_b = math.sin(t*2.3 + (0 if who=="vil" else 2))*5
    squash = 1 + 0.05*m
    c.save(); c.translate(x, y + rnd_b)
    body = (0.14,0.14,0.16) if who=="vil" else (0.16,0.18,0.25)
    rrect(c, -95, -260, 190, 260, 24); fs(c, body, 8)
    if who == "vil":
        for i in range(2):
            rrect(c, -62, -235+i*40, 124, 28, 7); fs(c, (0.22,0.22,0.24), 5)
            c.set_source_rgb(*RED); c.arc(40, -221+i*40, 5, 0, 7); c.fill()
        fan_speed = extra.get("fan", 1.0)
        c.save(); c.translate(0, -140); c.arc(0,0,30,0,7); fs(c,(0.2,0.2,0.22),6)
        for k in range(5):
            a = t*fan_speed*8 + k*2*math.pi/5
            c.set_source_rgba(*RED, 0.9); c.set_line_width(7); c.move_to(0,0); c.line_to(26*math.cos(a), 26*math.sin(a)); c.stroke()
        c.restore()
    else:
        c.move_to(-28,-205); c.line_to(28,-205); c.line_to(28,-172); c.curve_to(28,-150,0,-142,0,-142); c.curve_to(0,-142,-28,-150,-28,-172); c.close_path(); fs(c,(0.95,0.78,0.2),5)
        c.move_to(-12,-250); c.line_to(12,-250); c.line_to(18,-120); c.line_to(0,-100); c.line_to(-18,-120); c.close_path(); fs(c,(0.12,0.2,0.45),5)
    if extra.get("body"): extra["body"](c)
    if who == "vil" and extra.get("cord"):
        c.set_source_rgb(*INK); c.set_line_width(8); c.move_to(-95,-40); c.curve_to(-220,10,-330,40,-395,-80); c.stroke()
    hand_y = -150
    for s in (-1, 1):
        if extra.get("hide_hands"):
            hx, hy = s*70, -40
        else:
            gest = math.sin(t*7 + s) * 26 * m * (1.6 if s == side else 0.5)
            hx, hy = s*(150 + gest*0.4), hand_y - gest - (extra.get("slam_up",0) if s==side else 0)
        c.set_source_rgb(*INK); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(s*88, -215); c.curve_to(s*170, -205, hx+s*20, hy-60, hx, hy); c.stroke()
        if not extra.get("hide_hands"):
            c.save(); c.translate(hx, hy); c.scale(s, 1)
            c.move_to(-16,-14); c.curve_to(-22,18,18,24,22,4); c.curve_to(26,-14,8,-26,-16,-14); fs(c,(0.93,0.93,0.95),6)
            c.restore()
    rrect(c, -20, -300, 40, 44, 7); fs(c, (0.16,0.16,0.18), 6)
    tilt = 0.05*side + (0.05*math.sin(t*40) if ex=="glitch" else 0) + (0.04*math.sin(t*3) if ex=="smug" else 0)
    c.save(); c.translate(0, -420); c.rotate(tilt); c.scale(1/squash**0.5, squash)
    rrect(c, -170, -120, 340, 230, 22); fs(c, (0.1,0.1,0.11), 10)
    rrect(c, -148, -100, 296, 190, 10); c.set_source_rgb(0.19,0.19,0.21); c.fill()
    c.set_source_rgba(1,1,1,0.05); c.move_to(60,-100); c.line_to(120,-100); c.line_to(20,90); c.line_to(-40,90); c.close_path(); c.fill()
    c.set_source_rgb(0.35,0.35,0.38); c.arc(0, -110, 4, 0, 7); c.fill()
    if who == "vil":
        c.set_source_rgba(1,1,1,0.35); c.set_line_width(2)
        c.move_to(148,-100); c.line_to(118,-72); c.line_to(126,-52); c.move_to(118,-72); c.line_to(96,-80); c.stroke()
        if ex == "panic":
            for k, (sx, sy) in enumerate([(-175,-60),(178,-30),(-170,10)]):
                yy = sy + ((t*120 + k*40) % 70)
                c.move_to(sx, yy-18); c.curve_to(sx+12, yy, sx+10, yy+12, sx, yy+12); c.curve_to(sx-10, yy+12, sx-12, yy, sx, yy-18)
                fs(c, (0.55,0.85,1), 4)
    if who == "cop":
        c.move_to(-130,-120); c.line_to(-112,-190); c.curve_to(-50,-215,50,-215,112,-190); c.line_to(130,-120); c.close_path(); fs(c,(0.12,0.15,0.28),9)
        rrect(c, -150, -132, 300, 22, 8); fs(c,(0.08,0.09,0.15),7)
        c.save(); c.translate(0,-165); c.move_to(0,-18); c.line_to(16,-4); c.line_to(10,16); c.line_to(-10,16); c.line_to(-16,-4); c.close_path(); fs(c,(0.95,0.78,0.2),4); c.restore()
        if extra.get("charger_out", 0) > 0:
            k = extra["charger_out"]
            c.save(); c.translate(150 + 40*k, -130 + 20*k); rrect(c,-28,-20,56,40,8); fs(c,(0.92,0.92,0.92),5)
            c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(28,0); c.curve_to(70,10,60,80,110,120); c.stroke(); c.restore()
    if extra.get("screen"):
        extra["screen"](c)
    else:
        face(c, who, ex, m, t, extra.get("blink", False))
        if extra.get("overlay"): extra["overlay"](c)
    c.restore(); c.restore()

def printer(c, x, y, t, printing=0):
    """Bottom-centre at (x,y); 190 wide x 140 tall."""
    c.save(); c.translate(x, y)
    rrect(c, -95, -110, 190, 110, 14); fs(c,(0.85,0.86,0.86),7)
    rrect(c, -70, -140, 140, 36, 6); fs(c,(0.95,0.95,0.95),5)
    rrect(c, -60, -90, 70, 36, 5); c.set_source_rgb(0.15,0.2,0.18); c.fill()
    glow(c, [[(-44,-74),(-36,-74)], [(-14,-74),(-6,-74)], [(-38,-62),(-12,-62)]], GREEN, 3)
    c.set_source_rgb(0.2,0.9,0.4 if int(t*2)%2 else 0.2); c.arc(60,-70,6,0,7); c.fill()
    c.restore()

def insert_bg(c, col):
    c.set_source_rgb(0.1,0.1,0.11); c.paint()
    rrect(c, 30, 230, W-60, 820, 30); fs(c,(0.19,0.19,0.21),14)
    c.set_source_rgba(1,1,1,0.05); c.move_to(450,230); c.line_to(560,230); c.line_to(250,1050); c.line_to(140,1050); c.close_path(); c.fill()

def battery(c, cx, cy, frac, col, scale=1):
    c.save(); c.translate(cx, cy); c.scale(scale, scale)
    glow(c, [[(-120,-60),(120,-60),(120,60),(-120,60),(-120,-60)], [(120,-25),(145,-25),(145,25),(120,25)]], col, 10)
    c.set_source_rgba(*col, 0.9); c.rectangle(-104,-44, 208*frac, 88); c.fill()
    c.restore()
