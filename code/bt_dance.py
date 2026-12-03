# bt_dance.py - "dance party" Shorts with real Roblox avatars (studgang.tv style reference, Dec 2026):
# sunny plaza, real avatars (bt_avatar) each with its own Roblox emote (mocap), wide low cameras, a cut on every
# beat block, each dancer gets a solo where they step toward the camera, the giant gets a low hero shot.
# usage: python3 -I bt_dance.py <dance.json> [--still] [--part k/n]     frames -> <work>/fr/NNNNN.<ext>
#        python3 bt_dance.py <dance.json> --encode                       -> <work>/<slug>.mp4 (frames + music)
# dance.json: {"slug","fps":24,"music":"music/x.mp3","bpm":120,"beatsPerShot":4,
#   "cast":[{"id":"noob","avatar":"noob","emote":"late_night_shuffle","x":0,"y":0,"speed":1,"offset":0,"scale":1}],
#   "shots":[{"cam":"group"|"solo"|"giant"|"orbit"|"low","focus":"noob","beats":4}]}
import sys, os, json, math, time, subprocess, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
SP = os.path.abspath(argv[0]); WORK = os.path.dirname(SP); JS = json.load(open(SP))
ROOT = os.environ.setdefault('BT_ASSETS', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS = JS.get('fps', 24); BEAT = 60.0/JS.get('bpm', 120)
SHOTS = JS['shots']; DUR = [s.get('beats', JS.get('beatsPerShot', 4))*BEAT for s in SHOTS]; T0 = [sum(DUR[:i]) for i in range(len(DUR))]
TOTAL = sum(DUR); NF = int(round(TOTAL*FPS)); EXT = 'jpg' if os.environ.get('BT_EXT') == 'jpg' else 'png'

if '--encode' in argv:   # frames + music -> mp4 (no Blender needed)
    fr = os.path.join(WORK, 'fr'); out = os.path.join(WORK, JS['slug']+'.mp4'); mus = JS.get('music')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{fr}/%05d.{EXT}']
    if mus: cmd += ['-i', mus if os.path.isabs(mus) else os.path.join(ROOT, mus)]
    cmd += ['-vf', 'scale=1080:1920:flags=lanczos,eq=saturation=1.12:contrast=1.04,fps=30', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p']
    if mus: cmd += ['-c:a', 'aac', '-b:a', '192k', '-af', f'afade=t=out:st={max(0, TOTAL-1.2):.2f}:d=1.2', '-shortest']
    subprocess.run(cmd+[out], check=True); print('video', out); sys.exit(0)

import bpy
from mathutils import Vector, Matrix
import bt_lib, bt_avatar as BA
STILL = '--still' in argv
PART = tuple(int(v) for v in argv[argv.index('--part')+1].split('/')) if '--part' in argv else (0, 1)
OUT = os.environ.get('OUT') or os.path.join(WORK, 'stills' if STILL else 'fr'); os.makedirs(OUT, exist_ok=True)

def M(name, col, rough=0.7, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*bt_lib.hexc(col), 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*bt_lib.hexc(emit), 1); b.inputs['Emission Strength'].default_value = es
    return m
def cube(sz, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = sz; o.data.materials.append(m); return o
def cyl(r, d, loc, m, v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, vertices=v); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def sph(r, loc, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def plaza():
    """bright Roblox-style town square: blue sky with sun, brick pavers, fountain with bead ring, lamps, facades, trees"""
    s = bpy.context.scene; w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky')
    for typ in ('NISHITA', 'MULTIPLE_SCATTERING', 'HOSEK_WILKIE'):
        try: sky.sky_type = typ; break
        except Exception: pass
    for k, v in (('sun_elevation', math.radians(48)), ('sun_rotation', math.radians(200)), ('altitude', 200), ('air_density', 0.8), ('dust_density', 0.4)):
        try: setattr(sky, k, v)
        except Exception: pass
    nt.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = JS.get('skyStrength', 0.22)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(42), 0, math.radians(200))); sun = bpy.context.object
    sun.data.energy = JS.get('sun', 3.0); sun.data.angle = math.radians(0.8); sun.data.color = (1, 0.97, 0.92)
    # pavers
    g = bpy.data.materials.new('pavers'); g.use_nodes = True; gt = g.node_tree; b = gt.nodes['Principled BSDF']
    br = gt.nodes.new('ShaderNodeTexBrick'); tc = gt.nodes.new('ShaderNodeTexCoord'); mp = gt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.42, 0.42, 0.42)
    gt.links.new(tc.outputs['Object'], mp.inputs['Vector']); gt.links.new(mp.outputs[0], br.inputs['Vector'])
    br.inputs['Color1'].default_value = (*bt_lib.hexc('#c9b89c'), 1); br.inputs['Color2'].default_value = (*bt_lib.hexc('#b9a68a'), 1); br.inputs['Mortar'].default_value = (*bt_lib.hexc('#9a8a72'), 1)
    br.inputs['Mortar Size'].default_value = 0.025; br.offset = 0.5
    gt.links.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.85
    bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.data.materials.append(g)
    # fountain + bead ring (far centre, behind the dancers)
    fy = JS.get('fountainY', 26); white = M('stone', '#eeeae2', 0.5); water = M('water', '#7cc4f0', 0.08)
    cyl(6.0, 1.1, (0, fy, 0.55), white); cyl(5.4, 0.2, (0, fy, 1.05), water); cyl(0.9, 4.0, (0, fy, 2.6), white); cyl(2.2, 0.4, (0, fy, 4.4), white); cyl(1.8, 0.2, (0, fy, 4.6), water)
    cols = ['#ff5a7a', '#ffd23f', '#5ad1ff', '#9b6bff', '#6be07a', '#ff9f43']
    for k in range(40):
        a = k/40*2*math.pi; sph(0.38, (math.cos(a)*6.6, fy+math.sin(a)*6.6, 0.38), M(f'bead{k%6}', cols[k % 6], 0.35) if k < 6 else bpy.data.materials[f'bead{k%6}'])
    # lamps
    black = M('lamp', '#1e1e22', 0.4); glow = M('lampglass', '#fff4d0', 0.3, '#fff0c0', 1.5)
    for x in (-19, 19):
        for y in (-2, 16):
            cyl(0.18, 7, (x, y, 3.5), black, 12); cube((0.8, 0.8, 1.0), (x, y, 7.4), glow); cube((1.0, 1.0, 0.15), (x, y, 8.0), black)
    # facades around the square
    fac = ['#efe3c8', '#b8553c', '#d9d4cc', '#7f8fa6', '#e8c98a', '#c96f4a']
    win = M('window', '#2d3a4a', 0.1); rnd = random.Random(4)
    spots = [(-34, 50), (-12, 56), (12, 56), (34, 50), (-46, 22), (46, 22), (-46, -6), (46, -6)]
    for k, (x, y) in enumerate(spots):
        h = rnd.uniform(14, 26); wdt = rnd.uniform(16, 22); m = M(f'fac{k}', fac[k % len(fac)], 0.8)
        rot = (0, 0, 0) if abs(x) < 40 else (0, 0, math.pi/2)
        cube((wdt, 8, h), (x, y, h/2), m, rot)
        for r_ in range(int(h//4.5)):
            for c_ in range(int(wdt//4)):
                if abs(x) < 40: cube((1.6, 0.3, 2.2), (x-wdt/2+2+c_*4, y-4.05, 3+r_*4.5), win)
                else: cube((0.3, 1.6, 2.2), (x-math.copysign(4.05, x), y-wdt/2+2+c_*4, 3+r_*4.5), win)
    leaf = M('leaf', '#4f9a3c', 0.8); bark = M('bark', '#6b4a2e', 0.8)
    for x, y in ((-22, 30), (22, 30), (-28, 8), (28, 8)):
        cyl(0.4, 5, (x, y, 2.5), bark, 10); sph(3.2, (x, y, 7), leaf)

def build():
    s = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    plaza(); C = bt_lib.render_setup(JS)
    C.data.dof.use_dof = False; C.data.sensor_width = 24
    for o in bpy.data.objects:   # the camera fill spot of the story pipeline is not needed in daylight
        if o.type == 'LIGHT' and o.data.type == 'SPOT': o.data.energy = 60
    s.view_settings.exposure = JS.get('exposure', -0.25)
    s.view_settings.look = 'AgX - Punchy' if 'AgX - Punchy' in [i.identifier for i in s.view_settings.bl_rna.properties['look'].enum_items] else s.view_settings.look
    cast = {}
    for c in JS['cast']:
        av = BA.load(c['avatar'], loc=(c.get('x', 0), c.get('y', 0), 0), rz=c.get('rz', 0), scale=c.get('scale', 1.0), tag=c['id'])
        av['c'] = c; av['anim'] = BA.emote(c['emote']); cast[c['id']] = av
    return C, cast

def shot_at(t):
    i = max(k for k in range(len(SHOTS)) if T0[k] <= t+1e-6); return i, (t-T0[i])/DUR[i]

def smooth(u): u = max(0, min(1, u)); return u*u*(3-2*u)

def camera(i, u, cast):
    """camera position + look point for shot i at progress u"""
    sh = SHOTS[i]; kind = sh.get('cam', 'group'); e = smooth(u)
    ids = list(cast); cx = sum(cast[k]['c'].get('x', 0) for k in ids)/len(ids); cy = sum(cast[k]['c'].get('y', 0) for k in ids)/len(ids)
    f = cast.get(sh.get('focus')) if sh.get('focus') else None
    if f: fx, fy = f['c'].get('x', 0), f['c'].get('y', 0)+step(f, i, u); sc = f['c'].get('scale', 1.0)
    if kind == 'group':
        p = Vector((cx+math.sin(i)*2*(1-2*e), cy-17+3*e, 1.1+0.4*e)); l = Vector((cx, cy+2, 3.4)); lens = 16
    elif kind == 'orbit':
        a = math.radians(-35+70*e); r = 15; p = Vector((cx+math.sin(a)*r, cy-math.cos(a)*r, 2.0)); l = Vector((cx, cy, 3.0)); lens = 18
    elif kind == 'giant' and f:
        p = Vector((fx+4-8*e, fy-24, 0.8)); l = Vector((fx, fy, 2.9*sc)); lens = 17
    elif kind == 'low' and f:
        p = Vector((fx-2+4*e, fy-7.5*sc, 0.5)); l = Vector((fx, fy, 3.4*sc)); lens = 16
    else:   # solo: close, low, slowly arcing while the dancer steps toward the lens
        p = Vector((fx+2.0-4.0*e, fy-8.0*sc, 1.3*sc)); l = Vector((fx, fy, 3.1*sc)); lens = 18
    hh = 0.06; tt = (T0[i]+u*DUR[i])
    p += Vector((math.sin(tt*1.3)*0.25, 0, math.sin(tt*1.7)*0.15))*hh*10
    return p, l, sh.get('lens', lens)

def step(av, i, u):
    """the focus dancer steps forward (toward -Y) during their solo, back afterwards"""
    sh = SHOTS[i]
    if sh.get('focus') == av['c']['id'] and sh.get('cam', 'solo') in ('solo', 'low'):   # walk to the front line (y -3), even from the back row
        return (JS.get('frontY', -3.0)-av['c'].get('y', 0))*smooth(u*1.8)
    return 0.0

def place(t, cast):
    i, u = shot_at(t)
    for k, av in cast.items():
        c = av['c']; BA.pose(av, av['anim'], t+c.get('offset', 0), speed=c.get('speed', 1.0))
        av['arm'].location = (c.get('x', 0), c.get('y', 0)+step(av, i, u), 0)
    return i, u

if __name__ == '__main__':
    C, cast = build(); s = bpy.context.scene
    frames = [int(round((T0[i]+DUR[i]*0.55)*FPS)) for i in range(len(SHOTS))] if STILL else [f for f in range(NF) if f % PART[1] == PART[0]]
    t_start = time.time(); done = 0
    for f in frames:
        fn = f'{OUT}/{f:05d}.{EXT}' if not STILL else f'{OUT}/s{shot_at(f/FPS)[0]:02d}.{EXT}'
        if os.path.exists(fn) and not STILL: continue
        t = f/FPS; i, u = place(t, cast); p, l, lens = camera(i, u, cast)
        C.data.lens = lens; bt_lib.aim(C, p, l); bpy.context.view_layer.update()
        s.render.filepath = fn; bpy.ops.render.render(write_still=True); done += 1
        if done % 10 == 0: print(f'frame {f} {done}/{len(frames)} {(time.time()-t_start)/done:.1f}s/frame', flush=True)
    if STILL:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-pattern_type', 'glob', '-i', f'{OUT}/s*.{EXT}', '-vf',
                        f"scale=216:-1,drawtext=text='%{{n}}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=4x{-(-len(SHOTS)//4)}", f'{OUT}/sheet.jpg'])
        print('sheet', f'{OUT}/sheet.jpg')
