# bt_rooms.py - interior sets for mafia / crime episodes (Don's office, Lucky's bar, the warehouse).
# usage: python3 -I bt_rooms.py            -> builds $BT_ASSETS/sets/{office,bar,warehouse}.blend (collection 'City')
# Use in a shot with "set":"office" | "bar" | "warehouse" (same loader as hollowmere). Characters stand near the origin,
# the room's open space runs x -16..16, y -26..16 (warehouse: x -22..22, y -30..24); cameras stay inside (|x|<14, y>-24, z<13).
# Practical lights are named prac_* so city() never switches them off; window materials are win_* (glow at night).
import bpy, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bt_city as C
from bt_city import MB, basic, wall, text_mat, window_mat
AS = os.environ.get('BT_ASSETS', '/home/claude/assets')

def prac(coll, name, kind, loc, energy, col=(1, 0.8, 0.55), size=0.5, rot=None, spot=0.9, shadow=False):
    L = bpy.data.lights.new('prac_'+name, kind); L.energy = energy; L.color = col; L.use_shadow = shadow
    if kind == 'SPOT': L.spot_size = spot; L.spot_blend = 0.4
    if kind in ('POINT', 'SPOT'): L.shadow_soft_size = size
    if kind == 'AREA': L.size = size
    o = bpy.data.objects.new('prac_'+name, L); o.location = loc
    if rot: o.rotation_euler = rot
    coll.objects.link(o); return o

def shell(mb, x0, x1, y0, y1, H, floor, low, up, ceil, wain=5.0):
    mb.box(((x0+x1)/2, (y0+y1)/2, -0.1), (x1-x0+2, y1-y0+2, 0.2), floor)
    mb.box(((x0+x1)/2, (y0+y1)/2, H+0.1), (x1-x0+2, y1-y0+2, 0.2), ceil)
    for (cx, cy, sx, sy) in (((x0+x1)/2, y1+0.25, x1-x0+1, 0.5), ((x0+x1)/2, y0-0.25, x1-x0+1, 0.5), (x0-0.25, (y0+y1)/2, 0.5, y1-y0+1), (x1+0.25, (y0+y1)/2, 0.5, y1-y0+1)):
        mb.box((cx, cy, wain/2), (sx, sy, wain), low); mb.box((cx, cy, wain+(H-wain)/2), (sx, sy, H-wain), up)
    trim = basic('rtrim', '#2a1a10', 0.6)
    for (cx, cy, sx, sy) in (((x0+x1)/2, y1-0.05, x1-x0, 0.3), ((x0+x1)/2, y0+0.05, x1-x0, 0.3), (x0+0.05, (y0+y1)/2, 0.3, y1-y0), (x1-0.05, (y0+y1)/2, 0.3, y1-y0)):
        mb.box((cx, cy, wain), (sx, sy, 0.25), trim); mb.box((cx, cy, 0.3), (sx, sy, 0.6), trim)

def window_blinds(mb, coll, x, y, z, w=5, h=6, axis='y', moon=True, name='w'):
    """window with lit glass + slats; a spot light outside throws striped light into the room."""
    glass = window_mat('#9ab8e0'); slat = basic('slat', '#c8bca0', 0.7); frame = basic('wframe', '#1a120c', 0.6)
    if axis == 'y':   # window in a wall facing +-X (wall at x)
        mb.box((x, y, z), (0.3, w+0.6, h+0.6), frame); mb.box((x, y, z), (0.35, w, h), glass)
        for k in range(10): mb.box((x+(0.25 if x < 0 else -0.25), y, z+h/2-0.3-k*h/10), (0.06, w, 0.22), slat)
        if moon: prac(coll, name, 'SPOT', (x-8 if x < 0 else x+8, y, z+5), 9000, (0.55, 0.7, 1.0), 0.2,
                      ((0, math.radians(65), 0) if x < 0 else (0, math.radians(-65), 0)), 0.5, shadow=True)
    else:
        mb.box((x, y, z), (w+0.6, 0.3, h+0.6), frame); mb.box((x, y, z), (w, 0.35, h), glass)
        for k in range(10): mb.box((x, y-0.25, z+h/2-0.3-k*h/10), (w, 0.06, 0.22), slat)
        if moon: prac(coll, name, 'SPOT', (x, y+8, z+5), 9000, (0.55, 0.7, 1.0), 0.2, (math.radians(-65), 0, 0), 0.5, shadow=True)

def books(mb, x0, x1, y, z0, rows=5, step=2.0, rnd=None):
    rnd = rnd or random.Random(3); wood = basic('shelfwood', '#3a2414', 0.7)
    cols = ['#6a1a14', '#1a3a5a', '#2a4a2a', '#7a5a20', '#3a2a40', '#8a7a60', '#1a1a1a']
    mb.box(((x0+x1)/2, y+0.2, z0+rows*step/2), (x1-x0+0.4, 1.4, rows*step+0.4), wood)
    for r in range(rows):
        z = z0 + r*step; mb.box(((x0+x1)/2, y-0.4, z), (x1-x0, 1.2, 0.15), wood); x = x0+0.2
        while x < x1-0.4:
            w = rnd.uniform(0.2, 0.45); hh = rnd.uniform(1.1, 1.7)
            if rnd.random() < 0.88: mb.box((x+w/2, y-0.4, z+0.08+hh/2), (w, 0.9, hh), basic('book'+cols[int(x*7) % len(cols)], cols[int(x*7) % len(cols)], 0.7))
            x += w+0.03

def office(coll):
    mb = MB('office'); rnd = random.Random(1)
    shell(mb, -16, 16, -26, 16, 15, wall('wood', '#4a2e1c', 'z'), wall('wood', '#3a2214', 'x'), wall('plaster', '#2f3f34', 'x'), basic('ceil', '#1e1a16', 0.9))
    rug = basic('rug', '#5a1414', 0.95); mb.box((0, 4, 0.03), (16, 13, 0.06), rug); mb.box((0, 4, 0.04), (14.4, 11.4, 0.07), basic('rug2', '#7a2018', 0.95))
    dw = wall('wood', '#2e1a0e', 'x'); top = basic('desktop', '#1a0e08', 0.25)
    mb.box((0, 8, 1.3), (9, 3.4, 2.6), dw); mb.box((0, 8, 2.65), (9.4, 3.8, 0.2), top)                      # desk
    mb.box((-3.2, 7.6, 3.1), (0.6, 0.6, 0.7), basic('lampbase', '#c8a050', 0.25, 1)); mb.box((-3.2, 7.6, 3.75), (1.4, 0.7, 0.5), basic('bankerglass', '#1e6a3a', 0.2, 0, '#40ff90', 1.5))
    prac(coll, 'desklamp', 'POINT', (-3.2, 7.2, 3.6), 600, (1, 0.85, 0.55), 0.3)
    mb.cyl((2.5, 7.8, 2.75), 0.32, 1.4, basic('whisky', '#7a3a08', 0.1, 0, '#a05010', 0.3), 12); mb.cyl((1.7, 7.4, 2.75), 0.2, 0.45, basic('glass', '#c8d8e0', 0.05, 0.1), 10)
    mb.box((0.4, 7.4, 2.78), (1.6, 1.1, 0.06), basic('papers', '#e8e0c8', 0.8))
    lth = C.basic('leather', '#3a120e', 0.35)
    mb.box((0, 11.2, 1.4), (3.4, 3.0, 0.6), lth); mb.box((0, 12.6, 3.4), (3.4, 0.7, 4.6), lth); mb.box((0, 11.2, 0.5), (0.4, 0.4, 1.0), basic('iron', '#16181a', 0.35, 0.8))
    for sx in (-1, 1):                                                                                       # guest chairs + bookshelves
        mb.box((sx*6.2, 3.5, 1.2), (2.6, 2.6, 0.5), lth); mb.box((sx*6.2, 4.7, 2.6), (2.6, 0.5, 2.8), lth)
        books(mb, sx*4.5 if sx > 0 else -14.5, 14.5 if sx > 0 else -4.5, 15.2, 0.4, 6, 2.0, rnd)
    pm = text_mat('THE FAMILY', '#2a1a10', '#d8b060', 1024, 600, 0.2)                                          # portrait over the desk
    mb.box((0, 15.6, 9.0), (6.4, 0.3, 4.2), basic('frame', '#b08a40', 0.3, 0.8)); mb.quad([(-2.9, 15.35, 7.1), (2.9, 15.35, 7.1), (2.9, 15.35, 10.9), (-2.9, 15.35, 10.9)], pm)
    window_blinds(mb, coll, -15.9, 2, 8, 6, 6, 'y', True, 'officewin')
    mb.box((15.8, -6, 4.2), (0.3, 4, 8.4), basic('door', '#2a160c', 0.6)); mb.box((15.6, -7.4, 4.2), (0.3, 0.4, 0.4), basic('knob', '#c8a050', 0.2, 1))
    mb.cyl((13, 10, 0), 1.2, 0.3, basic('globestand', '#3a2414', 0.6), 12); mb.cyl((13, 10, 0.3), 0.15, 2.4, basic('globestand', '#3a2414', 0.6), 8)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(13, 10, 3.4)); g = bpy.context.object; g.data.materials.append(basic('globe', '#c8a868', 0.4))
    for cl in g.users_collection: cl.objects.unlink(g)
    coll.objects.link(g)
    mb.cyl((0, 2, 14.2), 0.08, 0.8, basic('iron', '#16181a', 0.35, 0.8)); mb.cyl((0, 2, 13.2), 1.0, 0.7, basic('shade', '#c8a050', 0.3, 0.8), 16)
    prac(coll, 'ceiling', 'SPOT', (0, 2, 13.0), 2600, (1, 0.82, 0.55), 0.6, (0, 0, 0), 1.6, shadow=True)
    prac(coll, 'fill', 'AREA', (0, -18, 10), 900, (0.9, 0.8, 0.7), 10, (math.radians(60), 0, 0))
    mb.build(coll)

def bar(coll):
    mb = MB('bar'); rnd = random.Random(2)
    shell(mb, -16, 16, -26, 16, 14, wall('wood', '#3a2212', 'z'), wall('wood', '#3a1e10', 'x'), wall('brick', '#5a2a20', 'x'), basic('ceil', '#141210', 0.9), 4.5)
    dw = wall('wood', '#4a2412', 'x'); brass = basic('brass', '#c89a40', 0.2, 1)
    mb.box((0, 9.5, 1.9), (22, 2.4, 3.8), dw); mb.box((0, 9.4, 3.9), (22.6, 3.0, 0.25), basic('bartop', '#1a0c06', 0.2))   # counter
    mb.box((0, 8.1, 0.6), (22, 0.15, 0.15), brass)
    for k in range(7):                                                                                     # stools
        x = -9+k*3; mb.cyl((x, 6.2, 0), 0.12, 2.4, brass, 8); mb.cyl((x, 6.2, 2.4), 0.75, 0.3, basic('stool', '#6a1010', 0.4), 14)
    mb.box((0, 15.6, 7.0), (24, 0.4, 6.0), basic('backbar', '#1a0e08', 0.4))
    glow = basic('shelfglow', '#ffb060', 0.3, 0, '#ffa040', 4); mb.box((0, 15.3, 4.6), (23, 0.1, 0.12), glow); mb.box((0, 15.3, 7.1), (23, 0.1, 0.12), glow)
    cols = ['#2a6a2a', '#8a3a08', '#c8c0a0', '#5a1010', '#1a3a6a', '#a07a20']
    for row, z in enumerate((4.8, 7.3)):
        for k in range(26):
            c = cols[rnd.randrange(len(cols))]; h = rnd.uniform(1.0, 1.7); mb.cyl((-11.5+k*0.9, 15.0, z), 0.22, h, basic('bottle'+c, c, 0.08, 0, c, 0.4), 10)
    nm = text_mat("LUCKY'S", '#0a0a0e', '#ff3a8a', 1024, 260, 4.0); mb.quad([(-5, 15.35, 10.2), (5, 15.35, 10.2), (5, 15.35, 12.6), (-5, 15.35, 12.6)], nm)
    prac(coll, 'neon', 'AREA', (0, 13.5, 11.4), 1400, (1, 0.25, 0.55), 8, (math.radians(-90), 0, 0))
    prac(coll, 'backbar', 'AREA', (0, 13.5, 6.0), 1200, (1, 0.7, 0.4), 18, (math.radians(-90), 0, 0))
    felt = basic('felt', '#0e5a2a', 0.9)                                                                     # pool table + lamp
    mb.box((-9, -8, 2.6), (5.4, 9.4, 0.5), dw); mb.box((-9, -8, 2.9), (4.6, 8.6, 0.12), felt)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.box((-9+sx*2.3, -8+sy*4.3, 1.2), (0.6, 0.6, 2.4), dw)
    for i, c in enumerate(('#d81010', '#f0d020', '#101010', '#1040c0', '#f0f0e8')): mb.cyl((-9.6+i*0.45, -6+(i % 2)*0.5, 3.0), 0.2, 0.3, basic('ball'+c, c, 0.15), 10)
    mb.box((-9, -8, 9.4), (1.2, 6.0, 0.8), basic('pooltable_lamp', '#0e3a1a', 0.4, 0.2)); prac(coll, 'pool', 'SPOT', (-9, -8, 9.0), 3500, (1, 0.9, 0.7), 0.5, (0, 0, 0), 1.2, shadow=True)
    for y in (-18, -10, -2):                                                                                 # booths on the right
        lth = basic('booth', '#5a0e0e', 0.4); mb.box((14, y, 1.2), (3.6, 4.6, 2.4), lth); mb.box((15.4, y, 3.6), (0.8, 4.6, 3.0), lth)
        mb.box((11.2, y, 2.4), (2.0, 3.4, 0.2), dw); mb.cyl((11.2, y, 0), 0.2, 2.4, dw, 8)
        mb.cyl((11.2, y, 2.5), 0.25, 0.5, basic('candle', '#ffd080', 0.3, 0, '#ffb040', 6), 10); prac(coll, f'candle{y}', 'POINT', (11.2, y, 3.3), 150, (1, 0.7, 0.35), 0.2)
    mb.box((-14.6, 6, 3.2), (2.2, 3.0, 6.4), basic('jukebox', '#6a1a40', 0.3, 0, '#ff6aa0', 1.2))
    prac(coll, 'fill', 'AREA', (0, -18, 9), 700, (0.9, 0.75, 0.65), 10, (math.radians(60), 0, 0))
    mb.build(coll)

def warehouse(coll):
    mb = MB('warehouse'); rnd = random.Random(4)
    conc = C.wall('stone', '#55555a', 'z'); corr = wall('wood', '#4a4e52', 'x')
    shell(mb, -22, 22, -30, 24, 22, conc, wall('brick', '#4a3a30', 'x'), corr, basic('roofin', '#1a1c1e', 0.8), 6)
    crate = wall('wood', '#7a5a38', 'x'); barrel = basic('barrel', '#7a2a14', 0.5, 0.4); pal = basic('pallet', '#8a6a44', 0.9)
    for (x, y, n) in ((-15, 12, 3), (-15, 6, 2), (-9, 16, 2), (12, 14, 3), (16, 6, 2), (15, -10, 1), (-16, -12, 2)):
        for k in range(n): mb.box((x, y, 1.6+k*3.0), (3.0, 3.0, 3.0), crate)
        mb.box((x, y, 0.15), (3.4, 3.4, 0.3), pal)
    for (x, y) in ((8, 18), (9.4, 18), (8.7, 19.3), (-18, -2), (-18, -3.6), (17, -2)): mb.cyl((x, y, 0), 0.7, 2.4, barrel, 14)
    door = basic('rolldoor', '#3a3e42', 0.5, 0.5)
    for k in range(12): mb.box((0, 23.7, 0.6+k*1.1), (14, 0.3, 0.9), door)
    dm = text_mat('DOCK 7', '#d8a020', '#101010', 1024, 260); mb.quad([(-4, 23.4, 14.2), (4, 23.4, 14.2), (4, 23.4, 16.2), (-4, 23.4, 16.2)], dm)
    mb.box((0, 4, 1.0), (1.6, 1.6, 0.3), basic('chairseat', '#2a2a2a', 0.5, 0.5)); mb.box((0, 4.75, 2.2), (1.6, 0.2, 2.4), basic('chairseat', '#2a2a2a', 0.5, 0.5))
    for sx in (-1, 1):
        for sy in (-1, 1): mb.cyl((sx*0.7, 4+sy*0.7, 0), 0.08, 1.0, basic('iron', '#16181a', 0.35, 0.8), 6)
    lampm = basic('indlamp', '#2a3a2a', 0.4, 0.6); bulb = basic('indbulb', '#fff0c8', 0.2, 0, '#fff0c0', 10)
    for i, (x, y) in enumerate(((0, 4), (-12, 12), (12, 10), (0, -14))):
        mb.cyl((x, y, 16.5), 0.05, 5.5, basic('iron', '#16181a', 0.35, 0.8), 6)
        bpy.ops.mesh.primitive_cone_add(radius1=1.4, radius2=0.25, depth=1.0, vertices=16, location=(x, y, 16.0)); o = bpy.context.object; o.data.materials.append(lampm)
        for cl in o.users_collection: cl.objects.unlink(o)
        coll.objects.link(o); mb.box((x, y, 15.5), (0.5, 0.5, 0.3), bulb)
        prac(coll, f'ind{i}', 'SPOT', (x, y, 15.3), 7000 if i == 0 else 3500, (1, 0.9, 0.7), 0.4, (0, 0, 0), 1.1, shadow=(i == 0))
    for k in range(5): mb.box((-21.7, -20+k*9, 15), (0.3, 6, 3), window_mat('#9ab8e0'))
    prac(coll, 'fill', 'AREA', (0, -24, 12), 900, (0.75, 0.82, 0.95), 14, (math.radians(60), 0, 0))
    mb.build(coll)

def build(name, fn):
    bpy.ops.wm.read_factory_settings(use_empty=True); C.MATS.clear()
    coll = bpy.data.collections.new('City'); bpy.context.scene.collection.children.link(coll)
    fn(coll); out = f'{AS}/sets/{name}.blend'; os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('saved', out, len(coll.objects), 'objects')

if __name__ == '__main__':
    for n, f in (('office', office), ('bar', bar), ('warehouse', warehouse)):
        if len(sys.argv) < 2 or n in sys.argv[1:]: build(n, f)
