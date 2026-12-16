import math, sys
import cairocffi as cairo
sys.path.insert(0, "/home/claude/stick2d")
from rig import man, woman, head, INK, WHITE, ellipse, fill_stroke, stroke

W, H = 1080, 1920


def room(g, bed=False):
    # pale blue-grey slatted wall, white trim, warm wood floor, white sofa / bed (simple, soft colours)
    gr = cairo.LinearGradient(0, 0, 0, 1300)
    gr.add_color_stop_rgb(0, 0.80, 0.85, 0.87)
    gr.add_color_stop_rgb(1, 0.74, 0.80, 0.83)
    g.set_source(gr)
    g.rectangle(0, 0, W, 1300)
    g.fill()
    g.set_source_rgba(1, 1, 1, 0.45)
    for x in range(20, 520, 46):
        g.rectangle(x, 0, 6, 1300)
    g.fill()
    # window with light
    g.set_source_rgb(0.97, 0.98, 0.98)
    g.rectangle(700, 180, 330, 700)
    g.fill()
    g.set_source_rgb(0.86, 0.92, 0.88)
    g.rectangle(720, 200, 290, 660)
    g.fill()
    g.set_source_rgb(0.97, 0.98, 0.98)
    g.rectangle(860, 200, 10, 660)
    g.rectangle(720, 520, 290, 10)
    g.fill()
    g.set_source_rgba(1, 1, 1, 0.75)  # curtain
    g.rectangle(660, 140, 110, 1160)
    g.fill()
    # frame on the wall
    g.set_source_rgb(0.15, 0.15, 0.16)
    g.rectangle(360, 230, 150, 190)
    g.fill()
    g.set_source_rgb(0.86, 0.9, 0.92)
    g.rectangle(374, 244, 122, 162)
    g.fill()
    # floor
    gr = cairo.LinearGradient(0, 1300, 0, H)
    gr.add_color_stop_rgb(0, 0.78, 0.6, 0.43)
    gr.add_color_stop_rgb(1, 0.86, 0.7, 0.54)
    g.set_source(gr)
    g.rectangle(0, 1300, W, H - 1300)
    g.fill()
    g.set_source_rgba(0.55, 0.38, 0.25, 0.35)
    for y in (1380, 1480, 1600, 1740, 1890):
        g.rectangle(0, y, W, 3)
    g.fill()
    g.set_source_rgb(0.96, 0.95, 0.92)  # skirting
    g.rectangle(0, 1290, W, 18)
    g.fill()
    g.set_source_rgba(0.95, 0.93, 0.89, 0.95)  # rug
    ellipse(g, 520, 1700, 520, 170)
    g.fill()
    if bed:
        g.set_source_rgb(0.32, 0.33, 0.35)
        g.rectangle(40, 820, 560, 420)
        g.fill()
        g.set_source_rgb(0.96, 0.95, 0.93)
        g.rectangle(10, 1030, 640, 300)
        g.fill()
        g.set_source_rgb(0.88, 0.84, 0.8)
        for k in range(5):
            ellipse(g, 80 + k * 130, 1060 + (k % 2) * 30, 90, 40, 0.3 * (k - 2))
            g.fill()
    else:
        g.set_source_rgb(0.95, 0.95, 0.94)
        g.rectangle(30, 980, 640, 330)  # sofa back + seat
        g.fill()
        g.set_source_rgb(0.9, 0.9, 0.89)
        g.rectangle(30, 1120, 640, 40)
        g.fill()
        g.set_source_rgb(0.97, 0.97, 0.96)
        for x in (0, 620):
            g.rectangle(x, 1040, 80, 270)  # arms
        g.fill()


def label(g, text, y=110):
    g.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    g.set_font_size(62)
    ext = g.text_extents(text)
    w = ext[4] + 60
    g.set_source_rgba(0.05, 0.05, 0.05, 0.9)
    x0 = (W - w) / 2
    g.new_path()
    r = 14
    g.arc(x0 + r, y + r, r, math.pi, 1.5 * math.pi)
    g.arc(x0 + w - r, y + r, r, 1.5 * math.pi, 2 * math.pi)
    g.arc(x0 + w - r, y + 90 - r, r, 0, 0.5 * math.pi)
    g.arc(x0 + r, y + 90 - r, r, 0.5 * math.pi, math.pi)
    g.fill()
    g.set_source_rgb(1, 1, 1)
    g.move_to(x0 + 30, y + 67)
    g.show_text(text)


def caption(g, words, hi, y=1560):
    g.select_font_face("Anton", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    g.set_font_size(86)
    full = " ".join(words)
    x = (W - g.text_extents(full)[4]) / 2
    for i, wd in enumerate(words):
        g.move_to(x, y)
        g.text_path(wd)
        g.set_source_rgb(0, 0, 0)
        g.set_line_width(12)
        g.set_line_join(cairo.LINE_JOIN_ROUND)
        g.stroke_preserve()
        g.set_source_rgb(*((1.0, 0.42, 0.07) if i == hi else (1, 1, 1)))
        g.fill()
        x += g.text_extents(wd + " ")[4]


def panel(name, draw):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    g = cairo.Context(surf)
    draw(g)
    surf.write_to_png(f"/home/claude/stick2d/{name}.png")


def p1(g):
    room(g)
    # shy girl (hands together), boy with his arm around her, both slightly tilted toward each other
    woman(g, 330, 760, 1.3, pose={"hl": (-8, 150), "hr": (12, 150), "el": (-50, 95), "er": (45, 100)}, eyes="worried", mth="small", look=(0.5, 0.1), tilt=0.08)
    man(g, 650, 750, 1.3, pose={"hl": (-230, 30), "el": (-130, -10), "hr": (75, 210), "er": (60, 110)}, eyes="calm", brows="happy", mth="smile", look=(-0.6, 0.1), tilt=-0.08)
    label(g, "BEFORE MARRIAGE VS...")
    caption(g, ["SOFT", "SPOKEN"], 1)


def p2(g):
    room(g, bed=True)
    woman(g, 480, 720, 1.45, pose={"hr": (230, 40), "er": (120, 40), "hl": (-40, 120), "el": (-80, 60)}, eyes="angry", mth="shout", look=(0.4, 0), tilt=-0.1)
    label(g, "AFTER MARRIAGE")
    caption(g, ["I", "DON'T", "GIVE"], 1)


def p3(g):
    room(g)
    # extreme close-up: bloodshot shocked eyes, screaming teeth
    man(g, 560, 1330, 3.2, pose={"hl": (-160, 160), "hr": (160, 160)}, eyes="shock", mth="scream", look=(0, 0), tilt=0.12)
    label(g, "AFTER MARRIAGE")
    caption(g, ["THE", "ONLY", "ONE"], 1)


if __name__ == '__main__':
    panel("p1", p1)
    panel("p2", p2)
    panel("p3", p3)
    from PIL import Image
    ims = [Image.open(f"/home/claude/stick2d/p{i}.png").resize((540, 960)) for i in (1, 2, 3)]
    c = Image.new("RGB", (540 * 3 + 40, 960), "white")
    for i, im in enumerate(ims):
        c.paste(im, (i * 560, 0))
    c.save("/home/claude/stick2d/sheet.jpg", quality=90)
