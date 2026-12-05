def halo(c):
    # running gag: a fake halo held up by a bent wire taped to the back of his monitor
    c.set_source_rgb(0.25, 0.25, 0.27); c.set_line_width(5); c.move_to(150, -60); c.curve_to(200, -120, 160, -190, 40, -200); c.stroke()
    c.save(); c.translate(150, -60); c.rotate(-0.7); c.rectangle(-22, -8, 44, 16); c.set_source_rgba(0.95, 0.88, 0.65, 0.9); c.fill(); c.restore()
    c.save(); c.translate(0, -200); c.scale(1, 0.28)
    for w_, a_ in ((26, 0.15), (16, 0.35), (9, 1)):
        c.arc(0, 0, 95, 0, 7); c.set_source_rgba(1, 0.88, 0.25, a_); c.set_line_width(w_); c.stroke()
    c.restore(); c.new_path()

def scr_wifi(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.04, 0.1, 0.2); c.fill()
    for r in (70, 48, 26):
        c.arc(0, 20, r, math.pi * 1.25, math.pi * 1.75); c.set_source_rgb(0.4, 0.8, 1); c.set_line_width(10); c.stroke()
    c.arc(0, 20, 7, 0, 7); c.fill()
    text(c, "POLICE_WIFI", 0, 60, 30, (1, 1, 1), 0); text(c, "connected (stolen)", 0, 84, 18, (1, 0.5, 0.5), 0)
    halo(c)
def scr_bank(c):
    c.rectangle(-148, -100, 296, 190); c.set_source_rgb(0.95, 0.95, 0.97); c.fill()
    text(c, "BALANCE:", 0, -30, 30, (0.2, 0.2, 0.25), 0); text(c, "3 cookies", 0, 30, 46, (0.85, 0.1, 0.1), 0)
    for x in (-60, 0, 60):
        c.arc(x, 68, 14, 0, 7); c.set_source_rgb(0.8, 0.55, 0.25); c.fill()
    halo(c)
V = dict(overlay=halo); VW = dict(screen=scr_wifi); VB = dict(screen=scr_bank)
U_CRICK = 'synth_crickets'; U_TROMB = 'synth_sad_trombone'

BEATS = [
 dict(sp='cop', a='c1', txt="WHY is your name on the NICE list?!", key=['WHY', 'NICE', 'list?!'], ex='angry', cam=OPEN, slam=0.05, extra_vil=V, lst='shock',
      sfx=[(0.0, S('FGHTImpt_PunchHardest_OS_01'), 0.9), (0.02, U('yt_cartoon_metal_thunk_02'), 0.5)], icons=[(0.3, 'cop', 'anger')]),
 dict(sp='vil', a='v1', txt="Because I've been GOOD. All. Year.", key=['GOOD.', 'Year.'], ex='smug', cam=VIL_CU, extra_vil=V, lst='sus'),
 dict(sp='cop', a='c2', txt="Your halo is on a STICK.", key=['halo', 'STICK.'], ex='deadpan', cam=COP_LOW, extra_vil=V, zoom=0.5, lst='smug'),
 dict(sp='vil', a='v2', txt="...it's a HOLY stick.", key=['HOLY'], ex='sus', cam=VIL_LOWR, extra_vil=V, icons=[(0.1, 'vil', 'sweat')], lst='deadpan'),
 dict(act='react', who='cop', ex='deadpan', icon='dots', d=0.7, cam=REACT_COP, extra_vil=V, sfx=[(0.05, U(U_CRICK), 0.6)]),
 dict(sp='cop', a='c3', txt="You stole my donut in March.", key=['donut', 'March.'], ex='deadpan', cam=COP_CU, extra_vil=V, lst='sus'),
 dict(sp='vil', a='v3', txt="That was a GIFT... to MYSELF!", key=['GIFT...', 'MYSELF!'], ex='smug', cam=VIL_HI, extra_vil=V, icons=[(0.1, 'vil', 'excl')], lst='deadpan'),
 dict(sp='cop', a='c4', txt="You stole my Wi-Fi in June.", key=['Wi-Fi', 'June.'], ex='deadpan', cam=TWO, extra_vil=V, lst='sus'),
 dict(sp='vil', a='v4', txt="That was SHARING! Sharing is CARING!", key=['SHARING!', 'CARING!'], ex='panic', cam=VIL_CU, extra_vil=VW, zoom=0.4, lst='deadpan',
      sfx=[(0.05, S('UIClick_CasualMusicalConfirm_OS_01'), 0.35)]),
 dict(sp='cop', a='c5', txt="So how are you NICE?", key=['NICE?'], ex='sus', cam=COP_LOW, extra_vil=V, lst='smug'),
 dict(sp='vil', a='v5', txt="I didn't hack it... I just used FIND and REPLACE!", key=['FIND', 'REPLACE!'], ex='smug', cam=VIL_LOWR, extra_vil=V, lst='deadpan',
      icons=[(1.2, 'vil', 'excl')], speed=(1.1, 1.5)),
 dict(act='replace', d=2.0, sfx=[(0.15, S('UIClick_CasualMusicalConfirm_OS_01'), 0.4), (0.8, S('UIClick_CasualMusicalConfirm_OS_01'), 0.5),
      (1.0, U('yt_slide_whistle_rise_and_fall_01'), 0.35), (1.45, U('yt_cartoon_boing'), 0.4)]),
 dict(sp='cop', a='c6', txt="...you clicked Replace ALL.", key=['ALL.'], ex='deadpan', cam=COP_CU, extra_vil=V, zoom=0.8, lst='smug'),
 dict(sp='vil', a='v6', txt="So EVERYONE is nice! I'm a HERO!", key=['EVERYONE', 'HERO!'], ex='smug', cam=VIL_HI, extra_vil=V, extra=dict(fan=6), lst='deadpan',
      speed=(0.0, 0.4)),
 dict(sp='cop', a='c7', txt="Now Santa owes EIGHT BILLION presents.", key=['EIGHT', 'BILLION', 'presents.'], ex='deadpan', cam=TWO, extra_vil=V, lst='shock'),
 dict(act='evid', d=1.7, sfx=[(0.0, S('MACHMisc_MachineGeneric_LOOP_01'), 0.3), (1.25, U('yt_slapping_three_faces'), 0.7), (1.3, S('DSGNImpt_ImpactCreepyReverb_OS_01'), 0.4)]),
 dict(sp='vil', a='v7', txt="AGH- EIGHT BILLION DOLLARS?!", key=['AGH-', 'DOLLARS?!'], ex='glitch', cam=VIL_HI, extra_vil=V, glitch=True, extra=dict(fan=12), impact=0.05, lst='deadpan',
      sfx=[(0.0, S('METLHndl_ElectricBoxOpen_OS_01'), 0.5), (0.05, S('UIAlert_SciFiHighTechError_OS_01'), 0.5), (0.05, S('FGHTImpt_PunchHarder_OS_02'), 0.5)]),
 dict(sp='vil', a='v8', txt="...can I pay in COOKIES?", key=['COOKIES?'], ex='panic', cam=VIL_CU, extra_vil=VB, lst='deadpan', icons=[(0.1, 'vil', 'sweat')]),
 dict(sp='cop', a='c8', txt="Nice try.", key=['Nice', 'try.'], ex='smug', cam=COP_LOW, extra_vil=V, zoom=0.15, lst='panic', sfx=[(0.5, S('MUSCStngr_SnareCrash_OS_01'), 0.3)]),
 dict(act='freeze', d=1.7, title="NAUGHTY or NICE?", sub="comment: is RED naughty or nice?",
      sfx=[(0.0, U('record_scratch_stop'), 0.9), (0.35, S('MUSCStngr_BanjoHumorous_OS_01'), 0.5)]),
]

def draw_replace(c, k):
    c.set_source_rgb(0.11, 0.11, 0.13); c.paint()
    window(c, 40, 300, 640, 760, "SANTA_LIST.xlsx")
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    names = ["Emma", "Ben", "Chloe", "RED", "You"]
    for i, nm in enumerate(names):
        y = 390 + i * 62
        rrect(c, 60, y, 600, 54, 6); c.set_source_rgb(0.96, 0.98, 0.96) if i % 2 else c.set_source_rgb(1, 1, 1); c.fill()
        c.set_font_size(28); c.set_source_rgb(0.15, 0.15, 0.2); c.move_to(85, y + 38); c.show_text(nm)
        nice = k > 1.0 or nm != "RED"
        if nm == "RED" and k < 1.0: nice = False
        col = (0.15, 0.6, 0.25) if (k > 1.0 or nm != "RED") else (0.85, 0.1, 0.1)
        c.set_source_rgb(*col); c.move_to(420, y + 38); c.show_text("NICE" if (k > 1.0 or nm != "RED") else "NAUGHTY")
    # find & replace dialog
    rrect(c, 90, 720, 540, 230, 12); fs(c, (0.93, 0.94, 0.97), 6)
    c.set_font_size(26); c.set_source_rgb(0.1, 0.1, 0.12)
    c.move_to(115, 775); c.show_text("Find:  NAUGHTY"); c.move_to(115, 825); c.show_text("Replace:  NICE")
    rrect(c, 380, 860, 220, 64, 10); fs(c, (0.25, 0.5, 0.95) if k < 0.8 else (0.15, 0.35, 0.8), 5)
    text(c, "Replace ALL", 490, 903, 28, (1, 1, 1), 0)
    if k < 0.95: mitten(c, 560, 1080 - 150 * ease(min(1, k / 0.75)), -0.4, 1.8)
    if k > 1.0:
        p = ease(min(1, (k - 1.0) / 0.15))
        c.save(); c.translate(360, 640); c.scale(p, p); rrect(c, -290, -90, 580, 180, 16); fs(c, (1, 0.95, 0.4), 8)
        text(c, "8,000,000,000", 0, -6, 64, (0.85, 0.1, 0.1), 0); text(c, "replaced", 0, 52, 34, (0.1, 0.1, 0.12), 0); c.restore()

def draw_evid(c, k):
    c.set_source_rgb(0.13, 0.14, 0.15); c.paint()
    c.save(); c.translate(360, 1060); c.scale(2.4, 2.4); printer(c, 0, 0, k, 1); c.restore()
    slide = ease(min(1, k / 0.9)); top = 1060 - 140 * 2.4 + 30 - 560 * slide
    c.save(); c.rectangle(130, top, 460, 560 * slide + 10); c.clip()
    c.rectangle(130, top, 460, 570); c.set_source_rgb(0.98, 0.98, 0.96); c.fill()
    c.rectangle(130, top, 460, 90); c.set_source_rgb(0.8, 0.1, 0.15); c.fill()
    text(c, "NORTH POLE", 360, top + 42, 38, (1, 1, 1), 0); text(c, "INVOICE", 360, top + 78, 26, (1, 0.9, 0.5), 0)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30); c.set_source_rgb(0.1, 0.1, 0.1)
    for i, ln in enumerate(["Bill to: RED", "Presents: 8,000,000,000", "Wrapping: extra", "Reindeer overtime: yes"]):
        c.move_to(160, top + 150 + i * 56); c.show_text(ln)
    c.set_source_rgb(0.1, 0.1, 0.1); c.rectangle(160, top + 380, 400, 4); c.fill()
    c.set_font_size(36); c.set_source_rgb(0.85, 0.1, 0.1); c.move_to(160, top + 440); c.show_text("TOTAL: $8 BILLION")
    c.restore()
    stamp(c, "PAY NOW", 360, 470, k - 1.25, -0.2, 70, (0.85, 0.1, 0.1))

INSERTS = dict(replace=draw_replace, evid=draw_evid)
