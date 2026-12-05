def bow(c):
    # running gag: a gift bow stuck on top of his monitor + tape on the screen corners
    c.save(); c.translate(60, -132); c.rotate(0.25)
    for s_ in (-1, 1):
        c.save(); c.scale(s_, 1)
        c.move_to(0, 0); c.curve_to(30, -48, 78, -40, 70, -6); c.curve_to(66, 18, 30, 12, 0, 0); c.close_path(); fs(c, (0.88, 0.1, 0.15), 6)
        c.move_to(4, 4); c.curve_to(20, 30, 30, 50, 44, 62); c.line_to(30, 66); c.curve_to(18, 48, 8, 28, 0, 6); c.close_path(); fs(c, (0.88, 0.1, 0.15), 5)
        c.restore()
    c.arc(0, 0, 14, 0, 7); fs(c, (0.75, 0.05, 0.1), 5); c.restore()
    for (x, y, r) in ((-140, -96, -0.6), (140, 84, -0.6)):
        c.save(); c.translate(x, y); c.rotate(r); c.rectangle(-34, -10, 68, 20); c.set_source_rgba(0.95, 0.88, 0.65, 0.75); c.fill(); c.restore()
    c.new_path()

def scr_update(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.05, 0.3, 0.65); c.fill()
    text(c, "Updating present...", 0, -40, 28, (1, 1, 1), 0)
    rrect(c, -120, -10, 240, 34, 8); c.set_source_rgb(1, 1, 1); c.set_line_width(4); c.stroke()
    rrect(c, -116, -6, 232 * 0.99, 26, 6); c.set_source_rgb(0.3, 1, 0.5); c.fill()
    text(c, "99%", 0, 62, 36, (1, 0.9, 0.2), 0)
    text(c, "Do not turn off Christmas", 0, 84, 18, (0.85, 0.9, 1), 0)
    bow(c)
def scr_404(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
    text(c, "404", 0, 10, 96, RED, 0); text(c, "EXCUSE NOT FOUND", 0, 64, 26, (1, 1, 1), 0)
    bow(c)
V = dict(overlay=bow)
VU = dict(screen=scr_update); V404 = dict(screen=scr_404)
U_CRICK = 'synth_crickets'; U_TROMB = 'synth_sad_trombone'

BEATS = [
 dict(sp='cop', a='c1', txt="WHO. OPENED. THE PRESENTS?!", key=['WHO.', 'OPENED.', 'PRESENTS?!'], ex='angry', cam=OPEN, slam=0.05, extra_vil=V, lst='shock',
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9), (0.02, U('yt_cartoon_metal_thunk_02'), 0.5)], icons=[(0.3, 'cop', 'anger')]),
 dict(sp='vil', a='v1', txt="Not me. I was ASLEEP.", key=['ASLEEP.'], ex='smug', cam=VIL_CU, extra_vil=V, lst='sus'),
 dict(sp='cop', a='c2', txt="There's a BOW on your head.", key=['BOW', 'head.'], ex='deadpan', cam=COP_LOW, extra_vil=V, zoom=0.5, lst='smug'),
 dict(sp='vil', a='v2', txt="That's... a HAT. It's FASHION!", key=['HAT.', 'FASHION!'], ex='sus', cam=VIL_LOWR, extra_vil=V, icons=[(0.1, 'vil', 'sweat')], lst='deadpan'),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.7, cam=REACT_COP, extra_vil=V, sfx=[(0.05, U(U_CRICK), 0.6)]),
 dict(sp='cop', a='c3', txt="The tag says... do not open.", key=['DO', 'NOT', 'open.'], ex='deadpan', cam=COP_CU, extra_vil=V, lst='sus'),
 dict(sp='vil', a='v3', txt="I didn't OPEN it! I just... PREVIEWED it!", key=['OPEN', 'PREVIEWED', 'it!'], ex='smug', cam=VIL_HI, extra_vil=V, icons=[(0.1, 'vil', 'excl')], lst='deadpan'),
 dict(act='preview', d=1.6, sfx=[(0.25, S('UIClick_CasualMusicalConfirm_OS_01'), 0.5), (0.9, U('yt_cartoon_boing'), 0.35)]),
 dict(sp='cop', a='c4', txt="Then why is it unwrapped?", key=['unwrapped?'], ex='deadpan', cam=TWO, extra_vil=V, lst='sus'),
 dict(sp='vil', a='v4', txt="Because it needed... an UPDATE!", key=['UPDATE!'], ex='panic', cam=VIL_CU, extra_vil=VU, zoom=0.55, speed=(0.5, 0.85), lst='deadpan',
      sfx=[(0.5, S('UIAlert_SciFiHighTechError_OS_01'), 0.3)]),
 dict(sp='cop', a='c5', txt="And Santa's cookies?", key=['cookies?'], ex='sus', cam=COP_LOW, extra_vil=V, lst='panic'),
 dict(sp='vil', a='v5', txt="Santa said I could have them!", key=['Santa', 'them!'], ex='smug', cam=VIL_LOWR, extra_vil=V, extra=dict(fan=3), lst='deadpan',
      icons=[(0.2, 'vil', 'quest')]),
 dict(act='text', d=1.8, sfx=[(0.1, S('UIClick_CasualMusicalConfirm_OS_01'), 0.4), (1.1, U('yt_face_stretch_01'), 0.4)]),
 dict(sp='cop', a='c6', txt="Santa texted you... from YOUR phone.", key=['YOUR', 'phone.'], ex='deadpan', cam=COP_CU, extra_vil=V, zoom=0.9, lst='panic'),
 dict(act='react', who='vil', ex='panic', icon='sweat', d=0.7, cam=VIL_HI, extra_vil=V404, sfx=[(0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.45)]),
 dict(sp='vil', a='v6', txt="...he BORROWED it?", key=['BORROWED'], ex='panic', cam=VIL_CU, extra_vil=V, extra=dict(fan=7), lst='deadpan'),
 dict(act='prn', d=0.5, cam=PRN_SH, sfx=[(0.0, S('UIClick_CasualMusicalConfirm_OS_01'), 0.4), (0.1, S('MACHMisc_MachineGeneric_LOOP_01'), 0.35)]),
 dict(act='evid', d=1.8, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.25, U('yt_slapping_three_faces'), 0.7), (1.3, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='vil', a='v7', txt="AGH- wait-wait- I can expl-", key=['AGH-'], ex='glitch', cam=VIL_HI, extra_vil=V, glitch=True, extra=dict(fan=12), impact=0.05, lst='deadpan',
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.5), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5), (0.05, S('FGHTImpt_PunchHarder_OS_02'), 0.5)]),
 dict(sp='cop', a='c7', txt="Nice try.", key=['Nice', 'try.'], ex='smug', cam=COP_LOW, extra_vil=V, zoom=0.15, lst='panic', sfx=[(0.5, S('MUSCStngr_SnareCrash_OS_01'), 0.3)]),
 dict(act='gift', d=2.0, sfx=[(0.0, U('yt_drum_roll_02'), 0.35), (0.6, U('yt_cartoon_boing'), 0.5), (1.1, U('record_scratch_baby'), 0.5)]),
 dict(sp='cop', a='c8', txt="...You previewed MY gift too?", key=['MY', 'gift'], ex='sus', cam=COP_CU, extra_vil=V, icons=[(0.15, 'cop', 'anger')], lst='smug'),
 dict(sp='vil', a='v8', txt="It was SOCKS! HAHAHA-", key=['SOCKS!', 'HAHAHA-'], ex='smug', cam=VIL_LOWR, extra_vil=V, extra=dict(fan=8), zoom=0.4, lst='angry'),
 dict(act='freeze', d=1.9, title="OPEN EARLY or WAIT?", sub="comment: TEAM EARLY or TEAM WAIT",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.35, S('MUSCStngr_BanjoHumorous_OS_01'), 0.5)]),
]

# ---------------- episode inserts ----------------
def draw_preview(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    window(c, 40, 330, 640, 700, "present.gift - Preview")
    # opened box + console
    p = ease(min(1, k / 0.35))
    rrect(c, 150, 640, 420, 260, 10); fs(c, (0.85, 0.1, 0.15), 8)
    c.rectangle(310, 640, 100, 260); c.set_source_rgb(1, 0.82, 0.2); c.fill()
    c.save(); c.translate(360, 640 - 140 * p); c.rotate(-0.5 * p); rrect(c, -230, -40, 460, 50, 8); fs(c, (0.9, 0.12, 0.18), 7); c.restore()
    rrect(c, 230, 520 - 60 * p, 260, 150, 14); fs(c, (0.15, 0.15, 0.18), 7)
    text(c, "GAME", 360, 580 - 60 * p, 44, (1, 1, 1), 6); text(c, "CONSOLE", 360, 630 - 60 * p, 40, (0.4, 0.8, 1), 6)
    text(c, "Opened: 3:07 AM", 360, 960, 40, (0.1, 0.1, 0.12), 0)
    if k > 0.25: mitten(c, 560, 1000 - 40 * min(1, (k - 0.25) / 0.2), -0.4, 1.8)
    stamp(c, "100% UNWRAPPED", 360, 440, k - 0.9, -0.1, 50)

def draw_text(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    rrect(c, 110, 260, 500, 860, 50); fs(c, (0.08, 0.08, 0.09), 12)
    rrect(c, 130, 300, 460, 790, 30); c.set_source_rgb(0.95, 0.95, 0.97); c.fill()
    c.save(); rrect(c, 130, 300, 460, 120, 30); c.clip(); c.set_source_rgb(0.85, 0.1, 0.15); c.paint(); c.restore()
    c.arc(200, 360, 32, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()
    c.move_to(176, 352); c.line_to(200, 322); c.line_to(224, 352); c.close_path(); c.set_source_rgb(0.85, 0.1, 0.15); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(36); c.set_source_rgb(1, 1, 1)
    c.move_to(250, 372); c.show_text("SANTA (real)")
    if k > 0.15:
        rrect(c, 160, 470, 380, 210, 26); c.set_source_rgb(0.85, 0.87, 0.9); c.fill()
        c.set_font_size(32); c.set_source_rgb(0.1, 0.1, 0.12)
        for i, ln in enumerate(["Ho ho ho! RED can", "eat ALL the cookies.", "- Santa, North Pole"]):
            c.move_to(185, 525 + i * 52); c.show_text(ln)
    if k > 0.9:
        rrect(c, 150, 760, 420, 130, 16); c.set_source_rgb(1, 0.92, 0.3); c.fill()
        text(c, "Sent from:", 360, 810, 34, (0.1, 0.1, 0.12), 0); text(c, "RED'S PHONE", 360, 862, 46, (0.85, 0.1, 0.1), 0)
    stamp(c, "FAKE", 360, 1000, k - 1.15, -0.15, 80)

def draw_evid(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1060); c.scale(2.4, 2.4); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 0.9)); top = 1060 - 140 * 2.4 + 30 - 560 * slide
    c.save(); c.rectangle(130, top, 460, 560 * slide + 10); c.clip()
    c.rectangle(130, top, 460, 570); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    c.rectangle(155, top + 25, 410, 380); c.set_source_rgb(0.30, 0.28, 0.27); c.fill()
    # fireplace
    c.rectangle(380, top + 210, 170, 190); c.set_source_rgb(0.55, 0.3, 0.25); c.fill()
    c.rectangle(405, top + 270, 120, 130); c.set_source_rgb(0.1, 0.08, 0.08); c.fill()
    for fx_, col in ((0, (1, 0.5, 0.1)), (12, (1, 0.85, 0.2))):
        c.move_to(425 + fx_, top + 400); c.curve_to(430 + fx_, top + 330, 465, top + 350, 465, top + 300); c.curve_to(480, top + 350, 505 - fx_, top + 340, 505 - fx_, top + 400)
        c.close_path(); c.set_source_rgb(*col); c.fill()
    # torn paper + empty plate
    rnd = random.Random(3)
    for i in range(14):
        c.save(); c.translate(170 + rnd.uniform(0, 220), top + 360 + rnd.uniform(0, 35)); c.rotate(rnd.uniform(0, 3))
        c.rectangle(-14, -8, 28, 16); c.set_source_rgb(*((0.85, 0.1, 0.15) if i % 2 else (0.2, 0.6, 0.3))); c.fill(); c.restore()
    c.save(); c.scale(1, 0.4); c.arc(480, (top + 205) / 0.4, 42, 0, 7); c.set_source_rgb(0.95, 0.95, 0.95); c.fill(); c.restore()
    c.save(); c.translate(270, top + 380); c.scale(0.45, 0.45)
    t_ = k * 3; character(c, 'vil', 0, 0, 'smug', 0.3 + 0.3 * math.sin(t_ * 4), t_, 1, dict(hide_hands=True, overlay=bow)); c.restore()
    for i in range(200):
        c.set_source_rgba(1, 1, 1, 0.12); c.rectangle(155 + rnd.uniform(0, 405), top + 25 + rnd.uniform(0, 375), 3, 3); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24)
    c.set_source_rgb(1, 0.2, 0.2); c.arc(178, top + 52, 8, 0, 7); c.fill(); c.move_to(195, top + 61); c.show_text("REC  FIREPLACE CAM")
    c.set_source_rgb(1, 1, 1); c.move_to(420, top + 100); c.show_text("3:07 AM")
    c.set_font_size(30); c.set_source_rgb(0.1, 0.1, 0.1); c.move_to(160, top + 455); c.show_text("Presents opened: 14")
    c.set_source_rgb(0.8, 0.1, 0.1); c.move_to(160, top + 505); c.show_text("Cookies eaten: ALL")
    c.restore()
    stamp(c, "EVIDENCE", 360, 470, k - 1.25, -0.2, 70, (0.85, 0.1, 0.1))

def draw_gift(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    text(c, "COP'S GIFT", 360, 360, 66, (1, 0.86, 0.1), 12)
    lift = ease(min(1, max(0, k - 0.55) / 0.25))
    rrect(c, 170, 700, 380, 300, 12); fs(c, (0.18, 0.5, 0.95), 9)
    c.rectangle(330, 700, 60, 300); c.set_source_rgb(1, 1, 1); c.fill()
    c.save(); c.translate(360, 700 - 300 * lift); c.rotate(0.6 * lift)
    rrect(c, -210, -60, 420, 70, 10); fs(c, (0.2, 0.55, 1), 9); c.rectangle(-30, -60, 60, 70); c.set_source_rgb(1, 1, 1); c.fill(); c.restore()
    # tag
    c.save(); c.translate(520, 760); c.rotate(0.2); rrect(c, -10, -10, 170, 90, 10); fs(c, (1, 0.97, 0.85), 5)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24); c.set_source_rgb(0.1, 0.1, 0.1)
    c.move_to(6, 22); c.show_text("To: COP"); c.move_to(6, 58); c.show_text("From: RED"); c.restore()
    if k > 0.75:
        up = ease(min(1, (k - 0.75) / 0.3))
        c.save(); c.translate(360, 720 - 230 * up); c.rotate(-0.05)
        rrect(c, -190, -110, 380, 220, 10); fs(c, (1, 1, 0.94), 6)
        text(c, "PREVIEWED", 0, -40, 54, (0.15, 0.6, 0.25), 0)
        text(c, "It was socks.", 0, 22, 42, (0.1, 0.1, 0.12), 0); text(c, "- Red", 60, 80, 34, (0.85, 0.1, 0.1), 0)
        c.restore()
    stamp(c, "ALREADY OPENED", 360, 1110, k - 1.2, -0.08, 48)

INSERTS = dict(preview=draw_preview, text=draw_text, evid=draw_evid, gift=draw_gift)
