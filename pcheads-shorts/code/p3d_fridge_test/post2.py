import json, math, os, sys, subprocess, cairo, numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser('~/pcheads_ep'))
os.environ['PCHEADS_SFX']=os.path.expanduser('~/pcheads_assets/sfx')
from pcheads_lib import load, SR
import pcheads_fx as fx
U=os.path.expanduser('~/pcheads_assets/user')
TL=json.load(open('timeline.json')); FPS=TL['fps']; TOTAL=TL['total']; NF=int(TOTAL*FPS)
W,H=720,1280
CUTS=[4.45,5.15,6.6,7.55,8.15,10.4,13.3]
WHIPS=[2.8,9.15,11.9]
FREEZE=13.75
# ---------- captions: 1-2 words, top, pop-in ----------
CHUNKS=[]
for L in TL['lines']:
    ws=L['txt'].split(); groups=[]; i=0
    while i<len(ws):
        n=1 if (len(ws[i])>9 or ws[i].endswith('...')) else 2
        groups.append(ws[i:i+n]); i+=n
    tot=sum(len(' '.join(g)) for g in groups); t=L['t']
    for g in groups:
        d=L['d']*len(' '.join(g))/tot; CHUNKS.append((t,t+d+(0.15 if g is groups[-1] else 0),g,L['key'])); t+=d
def caption(c,t):
    for t0,t1,g,key in CHUNKS:
        if t0<=t<t1:
            k=t-t0; s=1.18 if k<0.05 else 1+0.18*math.exp(-(k-0.05)*16)
            c.save(); c.translate(W/2,250); c.scale(s,s)
            c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
            parts=[(w,92 if w in key else 74,(1,0.85,0.1) if w in key else (1,1,1)) for w in g]
            widths=[]
            for w,sz,_ in parts: c.set_font_size(sz); widths.append(c.text_extents(w).x_advance)
            total=sum(widths)+18*(len(parts)-1); sc=min(1,600/total); c.scale(sc,sc); x=-total/2
            for (w,sz,col),wd in zip(parts,widths):
                c.set_font_size(sz); c.move_to(x,0); c.text_path(w)
                c.set_source_rgb(0,0,0); c.set_line_width(12); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill(); x+=wd+18
            c.restore()
def stamp(c,t):
    if t<1.6:
        a=min(1,t/0.15)*(1 if t<1.3 else (1.6-t)/0.3)
        c.save(); c.translate(70,1000); c.rotate(-0.05); c.rectangle(0,-46,190,62); c.set_source_rgba(0,0,0,0.75*a); c.fill()
        c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(44); c.move_to(14,2); c.set_source_rgba(0.3,1,0.45,a); c.show_text('3:00 AM'); c.restore()
os.makedirs('out2',exist_ok=True)
for n in range(NF):
    t=n/FPS
    surf=cairo.ImageSurface.create_from_png(f'fr2/{n:04d}.png'); c=cairo.Context(surf)
    tf=min(t,FREEZE)
    for t0,d,sd,cx_,cy_ in [(1.96,0.3,1,W/2,H/2-120),(7.04,0.4,3,W/2,H/2-150),(7.6,0.45,4,W/2-60,H/2-200),(11.35,0.3,5,W/2,H/2),(12.8,0.25,6,W/2,H/2-150)]:
        if t0<=tf<t0+d: fx.speed_lines(c,tf,1-(tf-t0)/d,seed=sd,cx=cx_,cy=cy_)
    for tc in WHIPS:
        if abs(t-tc)<0.1:
            amt=1-abs(t-tc)/0.1; src=cairo.ImageSurface.create_from_png(f'fr2/{n:04d}.png'); S=110*amt
            for j in range(1,9):
                c.set_source_surface(src,S*(j/8-0.5),0); c.paint_with_alpha(0.5/j**0.3*0.35)
    # vignette
    g=cairo.RadialGradient(W/2,H/2,H*0.32,W/2,H/2,H*0.75); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.55); c.set_source(g); c.paint()
    for ct in CUTS:
        if ct<=t<ct+0.04: c.set_source_rgba(1,1,1,0.35); c.paint()
    if abs(t-11.35)<0.5/FPS: fx.impact_frame(surf); c=cairo.Context(surf)
    stamp(c,t); caption(c,t)
    if t>=FREEZE: fx.freeze_label(c,t,FREEZE,"WHO'S WORSE?","COP or VILLAIN? Comment!",dur=10)
    if t>TOTAL-0.25: c.set_source_rgba(0,0,0,(t-(TOTAL-0.25))/0.25); c.paint()
    surf.write_to_png(f'out2/{n:04d}.png')
# ---------- audio ----------
N=int(TOTAL*SR); mix=np.zeros(N)
def put(a,t,g=1.0,dur=None,fade=0.05):
    a=a.copy()
    if dur: a=a[:int(dur*SR)]; f=min(len(a),int(fade*SR)); a[len(a)-f:]*=np.linspace(1,0,f)
    s=int(t*SR); e=min(N,s+len(a)); mix[s:e]+=a[:e-s]*g
SF=lambda n: load(f"{os.environ['PCHEADS_SFX']}/{n}.ogg")
UF=lambda n: load(f"{U}/sfx/{n}.wav")
voice=np.zeros(N)
for L in TL['lines']:
    a,sr=sf.read(f"vo/{L['id']}.wav"); a=a/ (np.abs(a).max()+1e-9)*0.8; s=int(L['t']*SR); voice[s:s+len(a)]+=a[:N-s]
# music beds, ducked under voices
env=np.convolve((np.abs(voice)>0.02).astype(float),np.ones(int(0.25*SR))/int(0.25*SR),'same'); duck=1-0.6*np.clip(env*3,0,1)
m1=load(f'{U}/music/tiptoes.wav'); m1=m1[int(6*SR):int(6*SR)+int(7.03*SR)]; m1[-200:]*=np.linspace(1,0,200)
bed=np.zeros(N); bed[:len(m1)]+=m1*0.16
m2=load(f'{U}/music/nutty_comedy.wav'); m2=m2[int(20*SR):int(20*SR)+int((FREEZE-9.15)*SR)]; f=int(0.15*SR); m2[:f]*=np.linspace(0,1,f); m2[-300:]*=np.linspace(1,0,300)
s0=int(9.15*SR); bed[s0:s0+len(m2)]+=m2*0.11
mix+=bed*duck
hum=SF('MACHMisc_MachineHum_LOOP_01'); hum=np.tile(hum,int(N/len(hum))+1)[:N]; mix+=hum*0.03
fan=SF('MACHFan_Fan_LOOP_01'); fan=np.tile(fan,4)[:int(2.4*SR)]; f=int(0.2*SR); fan[:f]*=np.linspace(0,1,f); fan[-f:]*=np.linspace(1,0,f); put(fan,7.7,0.18)
rng=np.random.default_rng(3)
def munch():
    out=np.zeros(int(0.5*SR))
    for j in range(4):
        L=int(0.05*SR); nz=rng.standard_normal(L); nz=np.diff(nz,prepend=0)*np.exp(-np.linspace(0,6,L)); s=int(j*0.11*SR); out[s:s+L]+=nz*0.5
    return out
def snore():
    L=int(0.75*SR); tt=np.arange(L)/SR; nz=rng.standard_normal(L); nz=np.convolve(nz,np.ones(40)/40,'same')
    return (nz*4+0.4*np.sign(np.sin(2*np.pi*70*tt)))*np.sin(np.pi*tt/tt[-1])**2*0.4
for t,n,g,d in [(0.05,'yt_xylophone_tiptoe_scale',0.35,1.85),(2.85,'yt_xylophone_tiptoe_scale',0.3,1.55)]: put(UF(n),t,g,d)
for t,n,g,d in [(1.92,'WOODFric_CreaksCreepy_OS_01',0.9,0.7),(1.97,'TOONBoing_BounceCartoony_OS_01',0.35,None),(2.0,'WHSH_WhooshSmall_OS_01',0.45,None),(2.6,'WHSH_WhooshSmall_OS_02',0.35,None),
    (2.72,'WHSH_WhooshMedium_OS_01',0.5,None),(4.8,'VEHDoor_CarDoorOpen_OS_01',0.45,0.8),(4.92,'MAGSpel_MagicSpell_OS_01',0.45,1.6),(4.98,'UIClick_MagicalConfirm_OS_01',0.25,None),
    (6.78,'TOONBoing_BounceCartoony_OS_02',0.3,None),(6.86,'DOORWood_OfficeDoorClose_OS_01',0.65,0.6),(7.1,'UIClick_MagicalBack_OS_01',0.2,None),
    (7.6,'TOONBoing_BounceCartoony_OS_04',0.45,None),(7.58,'WHSH_WhooshSmall_OS_03',0.35,None),(9.07,'WHSH_WhooshMedium_OS_02',0.5,None),
    (11.4,'WHSH_WhooshSmall_OS_03',0.4,None),(11.85,'UIClick_MagicalConfirm_OS_01',0.3,None),(11.82,'WHSH_WhooshMedium_OS_03',0.45,None),
    (13.95,'MUSCStngr_BanjoHumorous_OS_02',0.7,None)]:
    put(SF(n),t,g,d)
for t,n,g,d in [(6.88,'yt_cartoon_metal_thunk_03',0.25,None),(7.02,'record_scratch_stop',0.75,None),(7.6,'yt_face_stretch_01',0.55,0.7),
    (11.35,'yt_cartoon_metal_thunk_01',1.0,None),(11.37,'yt_cartoon_ringing_hit_01',0.55,1.4),(11.4,'yt_slide_whistle_rise_and_fall_01',0.4,0.5),
    (11.62,'yt_cartoon_metal_thunk_02',0.55,None),(FREEZE,'record_scratch_baby',0.5,None)]:
    put(UF(n),t,g,d)
put(snore(),10.55,0.35); put(munch(),12.82,0.7); put(munch(),13.2,0.4)
for ct in CUTS: put(SF('SWSH_Swoosh_OS_01'),ct-0.05,0.1)
mix+=voice
f=int(0.35*SR); mix[-f:]*=np.linspace(1,0,f)
mix=mix/np.abs(mix).max()*0.95
sf.write('mix.wav',mix,SR)
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i','out2/%04d.png','-i','mix.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','PC_Heads_3D_Fridge_Raid_v2.mp4'],check=True)
print('done')
