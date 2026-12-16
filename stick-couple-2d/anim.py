"""'Before marriage vs After marriage' stick-couple Short, drawn with cairo and piped to ffmpeg.
Backgrounds: bg1.png (living room), bg2.png (messy bedroom), bg3.png (sofa close-up) in this folder if present
(the user's Gemini images, cover-fitted to 1080x1920); otherwise a simple drawn room is used as a placeholder.
usage: python3 anim.py out.mp4 [--frames a b] [--stills t1,t2,...]"""
import math, os, subprocess, sys
import numpy as np
import cairocffi as cairo
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import man, woman, head, ellipse, fill_stroke, stroke, limb, INK, WHITE
from sample import room, label, caption

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
AUDIO = "/home/claude/ref2/ref_full.wav"
DUR = 21.7

# ------------------------------------------------------------------ words (from the on-screen karaoke of the reference)
WORDS = [
    (0.2, "WHAT'S"), (0.6, "YOUR"), (0.8, "NAME"), (1.6, "PRETTY"), (3.2, "WHAT'S"), (3.8, "THAT"), (5.0, "PRETTY"), (5.9, "I"),
    (6.2, "CAN"), (6.4, "BARELY"), (6.8, "HEAR"), (7.0, "YOU"), (7.2, "IS"), (7.3, "THAT"), (7.4, "HOW"), (7.6, "YOU"), (7.8, "TALK"),
    (8.8, "YEAH"), (9.4, "THAT'S"), (9.8, "HOW"), (10.6, "MY"), (10.8, "VOICE"), (11.0, "IS"), (11.2, "YOU"), (11.4, "SOUND"),
    (11.6, "LIKE"), (11.8, "YOU'RE"), (12.0, "SOFT"), (12.2, "SPOKEN"), (13.6, "I"), (13.7, "DON'T"), (13.8, "GIVE"), (14.0, "A"),
    (14.1, "DAMN"), (14.2, "WHO"), (14.4, "HAD"), (14.6, "IT"), (14.8, "I"), (15.0, "KNOW"), (15.2, "I"), (15.4, "DIDN'T"), (15.6, "I"),
    (16.0, "WANT"), (16.2, "MY"), (16.4, "HOUSE"), (16.8, "BACK"), (17.0, "I"), (17.2, "SHOULD"), (17.3, "BE"), (17.4, "THE"),
    (17.6, "ONLY"), (17.8, "ONE"), (18.2, "IN"), (18.4, "HERE"),
]
WORD_END = 19.0
# caption lines exactly as the reference groups them
LINES = [
    (0.2, ["WHAT'S", "YOUR", "NAME"]), (1.6, ["PRETTY"]), (3.2, ["WHAT'S", "THAT"]), (5.0, ["PRETTY", "I", "CAN"]),
    (6.4, ["BARELY", "HEAR", "YOU"]), (7.2, ["IS", "THAT", "HOW"]), (7.6, ["YOU", "TALK", "YEAH"]), (9.4, ["THAT'S", "HOW", "MY"]),
    (10.8, ["VOICE", "IS", "YOU"]), (11.4, ["SOUND", "LIKE", "YOU'RE"]), (12.0, ["SOFT", "SPOKEN"]), (13.6, ["I", "DON'T", "GIVE"]),
    (14.0, ["A", "DAMN", "WHO"]), (14.4, ["HAD", "IT"]), (14.8, ["I", "KNOW", "I"]), (15.4, ["DIDN'T", "I", "WANT"]),
    (16.2, ["MY", "HOUSE", "BACK"]), (17.0, ["I", "SHOULD", "BE"]), (17.4, ["THE", "ONLY", "ONE"]), (18.2, ["IN", "HERE"]),
]
# who is singing when (lip-sync gate)
HIM = [(0.15, 1.5), (3.1, 4.9), (5.85, 8.75), (11.15, 13.4)]
HER = [(1.5, 3.05), (4.95, 5.85), (8.75, 11.15), (13.5, 19.0)]
SCENES = [(0.0, "S1"), (13.5, "S2"), (16.3, "S3"), (17.35, "S4"), (18.95, "S5"), (99, "END")]


def scene_at(t):
    for i in range(len(SCENES) - 1):
        if SCENES[i][0] <= t < SCENES[i + 1][0]:
            return SCENES[i][1], t - SCENES[i][0]
    return "S5", t - SCENES[-2][0]


def gate(t, spans):
    return any(a <= t < b for a, b in spans)


def sm(a, b, t):
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ voice envelope -> mouth open
def envelope():
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", AUDIO, "-af", "highpass=f=250,lowpass=f=3500", "-ac", "1", "-ar", "12000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    hop = 12000 // FPS
    n = len(x) // hop
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    e = e / (np.percentile(e, 95) + 1e-6)
    e = np.clip((e - 0.25) / 0.75, 0, 1)
    # syllable chop so the mouth flaps instead of hanging open
    out = np.zeros_like(e)
    for i in range(n):
        out[i] = e[i] * (0.55 + 0.45 * abs(math.sin(i * 1.9)))
    return out


ENV = envelope()


def mouth_open(t, who):
    i = min(len(ENV) - 1, int(t * FPS))
    return float(ENV[i]) if gate(t, HIM if who == "him" else HER) else 0.0


def blink(t, seed):
    ph = (t + seed) % 3.7
    return 1.0 if ph < 0.12 else 0.0


# ------------------------------------------------------------------ backgrounds
_bg = {}


def bg_surface(key):
    if key in _bg:
        return _bg[key]
    path = os.path.join(HERE, f"{key}.png")
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    g = cairo.Context(surf)
    if os.path.exists(path) or os.path.exists(path[:-3] + "jpg"):
        p = path if os.path.exists(path) else path[:-3] + "jpg"
        im = Image.open(p).convert("RGB")
        k = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x0, y0 = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((x0, y0, x0 + W, y0 + H))
        tmp = f"/tmp/_bg_{key}.png"
        im.save(tmp)
        src = cairo.ImageSurface.create_from_png(tmp)
        g.set_source_surface(src, 0, 0)
        g.paint()
    else:
        room(g, bed=(key == "bg2"))
    _bg[key] = surf
    return surf


# ------------------------------------------------------------------ layout (tuned to the background images)
L = {
    "S1": {"her": (430, 905), "him": (650, 895), "s": 1.32},
    "S2": {"her": (520, 760), "s": 1.5},
    "S3": {"head": (330, 1180)},
}


def cam(g, zoom, cx, cy, shake=(0, 0)):
    g.translate(W / 2 + shake[0], H / 2 + shake[1])
    g.scale(zoom, zoom)
    g.translate(-cx, -cy)


def caption_at(g, t):
    if t >= WORD_END:
        return
    line = None
    for st, ws in LINES:
        if t >= st:
            line = (st, ws)
    if not line:
        return
    st, ws = line
    # which word of the line is being sung
    cur = 0
    k = [i for i, (wt, _) in enumerate(WORDS) if wt >= st - 1e-6]
    first = k[0] if k else 0
    for j in range(len(ws)):
        if first + j < len(WORDS) and t >= WORDS[first + j][0]:
            cur = j
    caption(g, ws, cur, y=1560)


def draw_s1(g, t, lt):
    # couple on the sofa, she is shy, he is curious and charming
    a = L["S1"]
    s = a["s"]
    zoom = 1.0 + 0.05 * sm(0, 13.5, t)
    cam(g, zoom, W / 2, 1000)
    g.set_source_surface(bg_surface("bg1"), 0, 0)
    g.paint()
    oh, oe = mouth_open(t, "him"), mouth_open(t, "her")
    sit = {"kl": (-80, 262), "kr": (80, 262), "fl": (-62, 440), "fr": (62, 440)}
    # her: hands together on her lap/chest, shy, looking at him sometimes
    talkH = gate(t, HER)
    lookH = (0.6, 0.15) if (talkH or (int(t * 0.7) % 2)) else (0.1, 0.35)
    browH = "worried"
    eyesH = "worried"
    mthH = "talk" if oe > 0 else ("small" if t < 11.2 else "smile")
    hx, hy = a["her"]
    bob = 3 * math.sin(t * 2.1)
    woman(g, hx, hy + bob, s, pose={**sit, "hl": (-6, 150), "hr": (14, 145), "el": (-48, 95), "er": (42, 100)}, eyes=eyesH, brows=browH, mth=mthH, o=oe, look=lookH, tilt=0.07 + 0.04 * math.sin(t * 1.3), blink=blink(t, 0.7))
    # him: arm around her shoulders, leans toward her when he talks
    lean = 0.05 * (1 if gate(t, HIM) else 0.3)
    mx, my = a["him"]
    eyesM = "calm"
    browsM = "happy"
    if 3.1 <= t < 4.9 or 5.85 <= t < 8.75:
        browsM = "worried"  # 'what's that?' / 'I can barely hear you'
    if t >= 11.15:
        eyesM, browsM = "calm", "happy"
    mthM = "talk" if oh > 0 else ("grin" if t >= 12.6 else "smile")
    if t >= 12.6:
        eyesM = "happy"
    g.save()
    g.translate(mx, my + 200 * s)
    g.rotate(-lean)
    g.translate(-mx, -(my + 200 * s))
    man(g, mx, my - 2 * math.sin(t * 2.3 + 1), s, pose={**sit, "hl": (-200, 10), "el": (-120, -15), "hr": (70, 215), "er": (62, 115)}, eyes=eyesM, brows=browsM, mth=mthM, o=oh, look=(-0.6, 0.1), tilt=-0.08 - 0.05 * math.sin(t * 1.1), blink=blink(t, 2.1))
    g.restore()
    label_top(g, "BEFORE MARRIAGE VS...")


def label_top(g, text):
    g.identity_matrix()
    label(g, text, y=110)


def draw_s2(g, t, lt):
    # bedroom, she has had it: shouting, pointing, stomping
    a = L["S2"]
    s = a["s"]
    hit = mouth_open(t, "her")
    shake = (6 * hit * math.sin(t * 47), 5 * hit * math.sin(t * 39))
    cam(g, 1.0 + 0.04 * sm(0, 2.8, lt), W / 2, 960, shake)
    g.set_source_surface(bg_surface("bg2"), 0, 0)
    g.paint()
    x, y = a["her"]
    stomp = abs(math.sin(t * 6.5)) * 10
    arm = math.sin(t * 7)
    pose = {"hr": (230, 20 + 50 * arm), "er": (120, 30), "hl": (-40, 125), "el": (-95, 70), "fl": (-50, 400), "fr": (45, 400 - stomp), "kl": (-40, 300), "kr": (40, 295 - stomp)}
    if 14.8 <= t < 15.6:  # both fists up
        pose.update({"hr": (120, -120), "er": (110, -10), "hl": (-120, -120), "el": (-110, -10)})
    woman(g, x, y - stomp * 0.3, s, pose=pose, eyes="angry", mth="shout" if hit > 0.15 else "talk", o=hit, look=(0.3, 0.1), tilt=-0.12 + 0.06 * math.sin(t * 9))
    label_top(g, "AFTER MARRIAGE")


def blanket(g, x, y, w, h):
    g.move_to(x - w / 2, y + h / 2)
    g.curve_to(x - w / 2 - 20, y - h * 0.2, x - w * 0.2, y - h / 2 - 25, x + w * 0.1, y - h / 2)
    g.curve_to(x + w * 0.4, y - h / 2 + 15, x + w / 2 + 10, y - h * 0.1, x + w / 2, y + h / 2)
    g.close_path()
    fill_stroke(g, (0.97, 0.97, 0.96), 5, (0.75, 0.75, 0.74))
    g.set_source_rgba(0.6, 0.6, 0.6, 0.5)
    g.set_line_width(4)
    for k in range(4):
        g.move_to(x - w * 0.35 + k * w * 0.2, y - h * 0.25)
        g.curve_to(x - w * 0.3 + k * w * 0.2, y, x - w * 0.38 + k * w * 0.2, y + h * 0.2, x - w * 0.3 + k * w * 0.2, y + h * 0.4)
    g.stroke()


def draw_s3(g, t, lt):
    # he sleeps peacefully on the sofa, head on the arm rest, one arm sticking out of the blanket
    cam(g, 1.0 + 0.04 * sm(0, 1.0, lt), W / 2, 960)
    g.set_source_surface(bg_surface("bg3"), 0, 0)
    g.paint()
    hx, hy = L["S3"]["head"]
    breath = 4 * math.sin(lt * 3.2)
    # arm out
    limb(g, [(hx + 260, hy + 70), (hx + 330, hy - 10 + breath), (hx + 360, hy - 110 + breath)], 9)
    ellipse(g, hx + 360, hy - 112 + breath, 12, 12)
    g.set_source_rgb(*INK)
    g.fill()
    blanket(g, hx + 430, hy + 120 + breath, 640, 300)
    head(g, hx, hy, 120, eyes="sleep", brows="happy", mth="smile", cap=True, tilt=-0.55)
    # zzz
    g.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for k in range(3):
        u = (lt * 0.9 + k / 3) % 1
        g.set_font_size(40 + 20 * k)
        g.set_source_rgba(0.1, 0.1, 0.1, 1 - u)
        g.move_to(hx + 100 + 40 * k + 30 * u, hy - 170 - 60 * k - 80 * u)
        g.show_text("z")
    label_top(g, "AFTER MARRIAGE")


def draw_s4(g, t, lt):
    # extreme close-up: wakes up in horror, bloodshot eyes, teeth, trembling
    tr = 7 * math.sin(lt * 61)
    cam(g, 1.0 + 0.06 * sm(0, 1.5, lt), W / 2, 960, (tr, 0.6 * tr))
    g.set_source_surface(bg_surface("bg3"), 0, 0)
    g.paint()
    g.save()
    g.translate(W / 2, 1000)
    g.scale(1.06, 1.06)
    g.translate(-W / 2, -1000)
    # shoulders peeking
    limb(g, [(330, 1500), (250, 1700), (120, 1990)], 22)
    limb(g, [(760, 1500), (840, 1700), (990, 1990)], 22)
    g.rectangle(470, 1330, 150, 700)
    fill_stroke(g, WHITE, 20)
    head(g, 545, 930, 390, eyes="shock", brows="shock", mth="scream", cap=True, tilt=0.12 + 0.03 * math.sin(lt * 17), look=(0.1 * math.sin(lt * 5), 0))
    g.restore()
    label_top(g, "AFTER MARRIAGE")


def draw_s5(g, t, lt):
    # jumps up, panics, looks around, trips on the cushions and goes down
    cam(g, 1.0, W / 2, 960)
    g.set_source_surface(bg_surface("bg3"), 0, 0)
    g.paint()
    up = sm(0, 0.35, lt)
    x = 560 + 40 * math.sin(lt * 3)
    y = 1100 - 260 * up + 40 * abs(math.sin(lt * 9)) * up
    flail = math.sin(lt * 14)
    trip = sm(1.6, 2.1, lt)
    pose = {
        "hl": (-150 - 40 * flail, -60 + 60 * flail), "el": (-110, 30), "hr": (150 + 40 * flail, -60 - 60 * flail), "er": (110, 30),
        "kl": (-80, 300), "kr": (80, 300), "fl": (-70, 420), "fr": (70, 420),
    }
    g.save()
    g.translate(x, y + 400)
    g.rotate(0.7 * trip * math.sin(1.0))
    g.translate(-x, -(y + 400))
    man(g, x, y + 120 * trip, 1.35, pose=pose, eyes="shock", brows="shock", mth="scream", look=(math.sin(lt * 6), 0), tilt=0.25 * math.sin(lt * 7))
    g.restore()
    label_top(g, "AFTER MARRIAGE")


DRAW = {"S1": draw_s1, "S2": draw_s2, "S3": draw_s3, "S4": draw_s4, "S5": draw_s5}


def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    g = cairo.Context(surf)
    sc, lt = scene_at(t)
    g.save()
    DRAW[sc](g, t, lt)
    g.restore()
    g.identity_matrix()
    caption_at(g, t)
    return surf


def main():
    out = sys.argv[1]
    if "--stills" in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        ims = []
        for t in ts:
            frame(t).write_to_png("/tmp/_st.png")
            ims.append(Image.open("/tmp/_st.png").convert("RGB").resize((270, 480)))
        c = Image.new("RGB", (270 * len(ims), 480), "white")
        for i, im in enumerate(ims):
            c.paste(im, (i * 270, 0))
        c.save(out, quality=88)
        return
    n = int(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUDIO,
                           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        s = frame(i / FPS)
        ff.stdin.write(bytes(s.get_data()))
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
