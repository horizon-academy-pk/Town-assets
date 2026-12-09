import json, math, os, sys, subprocess, cairo, numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser('~/pcheads_ep'))
os.environ['PCHEADS_SFX']=os.path.expanduser('~/pcheads_assets/sfx')
from pcheads_lib import load, SR
import pcheads_fx as fx
U=os.path.expanduser('~/pcheads_assets/user')
TL=json.load(open('timeline.json')); FPS=TL['fps']; TOTAL=TL['total']; NF=int(TOTAL*FPS)
W,H=720,1280
CUTS=[3.3,5.25,6.1,7.6,8.6,9.65,10.85,12.9,14.0]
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
os.makedirs('out',exist_ok=True)
for n in range(NF):
    t=n/FPS
    surf=cairo.ImageSurface.create_from_png(f'fr/{n:04d}.png'); c=cairo.Context(surf)
    if 8.35<=t<8.75: fx.speed_lines(c,t,1-(t-8.35)/0.4,seed=3,cx=W/2-120,cy=H/2-150)
    if 12.0<=t<12.3: fx.speed_lines(c,t,1-(t-12.0)/0.3,seed=5)
    # vignette
    g=cairo.RadialGradient(W/2,H/2,H*0.32,W/2,H/2,H*0.75); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.55); c.set_source(g); c.paint()
    for ct in CUTS:
        if ct<=t<ct+0.04: c.set_source_rgba(1,1,1,0.35); c.paint()
    if abs(t-12.0)<0.5/FPS: fx.impact_frame(surf); c=cairo.Context(surf)
    stamp(c,t); caption(c,t)
    if t>=14.3: fx.freeze_label(c,t,14.3,"YEP. SLEEP-SNACKING.","3 AM never lies",dur=10)
    if t>TOTAL-0.25: c.set_source_rgba(0,0,0,(t-(TOTAL-0.25))/0.25); c.paint()
    surf.write_to_png(f'out/{n:04d}.png')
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
m1=load(f'{U}/music/tiptoes.wav'); m1=m1[int(6*SR):int(6*SR)+int(8.35*SR)]; m1[-200:]*=np.linspace(1,0,200)
bed=np.zeros(N); bed[:len(m1)]+=m1*0.16
m2=load(f'{U}/music/curious_kitten.wav'); m2=m2[int(12*SR):int(12*SR)+int((14.3-10.85)*SR)]; f=int(0.3*SR); m2[:f]*=np.linspace(0,1,f); m2[-300:]*=np.linspace(1,0,300)
s=int(10.85*SR); bed[s:s+len(m2)]+=m2*0.14
mix+=bed*duck
hum=SF('MACHMisc_MachineHum_LOOP_01'); hum=np.tile(hum,int(N/len(hum))+1)[:N]; mix+=hum*0.03
for t,n,g,d in [(0.05,'yt_xylophone_tiptoe_scale',0.35,1.9),(3.3,'yt_xylophone_tiptoe_scale',0.3,1.8),(2.0,'record_scratch_baby',0.0,None)]:
    if g: put(UF(n),t,g,d)
for t,n,g,d in [(1.98,'WOODFric_CreaksCreepy_OS_01',0.9,0.8),(2.08,'WHSH_WhooshSmall_OS_01',0.45,None),(2.95,'WHSH_WhooshSmall_OS_02',0.35,None),
    (5.6,'VEHDoor_CarDoorOpen_OS_01',0.45,0.8),(5.95,'MAGSpel_MagicSpell_OS_01',0.45,1.6),(7.8,'TOONBoing_BounceCartoony_OS_02',0.3,None),
    (8.18,'DOORWood_OfficeDoorClose_OS_01',0.5,0.6),(8.4,'TOONBoing_BounceCartoony_OS_04',0.35,None),(14.55,'MUSCStngr_BanjoHumorous_OS_01',0.7,None)]:
    put(SF(n),t,g,d)
for t,n,g,d in [(8.33,'record_scratch_stop',0.75,None),(12.0,'yt_cartoon_metal_thunk_01',1.0,None),(12.02,'yt_cartoon_ringing_hit_01',0.55,1.4),
    (12.08,'yt_slide_whistle_rise_and_fall_01',0.4,0.7),(12.45,'yt_cartoon_metal_thunk_02',0.55,None),(14.3,'record_scratch_baby',0.5,None),(10.3,'yt_face_stretch_02',0.25,0.6)]:
    put(UF(n),t,g,d)
for ct in CUTS:
    if ct not in (8.6,): put(SF('SWSH_Swoosh_OS_01'),ct-0.05,0.1)
mix+=voice
f=int(0.35*SR); mix[-f:]*=np.linspace(1,0,f)
mix=mix/np.abs(mix).max()*0.95
sf.write('mix.wav',mix,SR)
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i','out/%04d.png','-i','mix.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','PC_Heads_3D_Fridge_Raid_test.mp4'],check=True)
print('done')
