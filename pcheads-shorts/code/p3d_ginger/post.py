import json, math, os, sys, subprocess, cairo, numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser('~/pcheads_ep'))
os.environ['PCHEADS_SFX']=os.path.expanduser('~/pcheads_assets/sfx')
from pcheads_lib import load, SR
import pcheads_fx as fx
U=os.path.expanduser('~/pcheads_assets/user')
TL=json.load(open('timeline.json')); FPS=TL['fps']; TOTAL=TL['total']; NF=int(round(TOTAL*FPS)); T=TL['T']; E=T['e']; Lt={l['id']:l['t'] for l in TL['lines']}
W,H=720,1280
FREEZE=T['FREEZE']; FB=T['FB']; AGH=T['AGH']; FBEND=Lt['c6']-0.1; WHIPS=[T['open'],T['man']]
CUTS=[T['drop']-0.45,Lt['v1'],Lt['c2'],Lt['v2'],T['gig'],Lt['c3'],Lt['v3'],T['sky'],Lt['c4'],Lt['v4'],Lt['v5'],Lt['c5'],Lt['v6'],T['man']+0.75,AGH,Lt['v8'],FBEND]
CHUNKS=[]
for L in TL['lines']:
    ws=L['txt'].split(); groups=[]; i=0
    while i<len(ws):
        n=1 if (len(ws[i])>9 or ws[i].endswith('...') or ws[i].isupper()) else 2
        if n==2 and i+1<len(ws) and (len(ws[i+1])>9 or ws[i+1].isupper()): n=1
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
            parts=[(w,92 if w in key else 74,(1,0.85,0.1) if w in key else (1,1,1)) for w in g]; widths=[]
            for w,sz,_ in parts: c.set_font_size(sz); widths.append(c.text_extents(w).x_advance)
            total=sum(widths)+18*(len(parts)-1); sc=min(1,600/total); c.scale(sc,sc); x=-total/2
            for (w,sz,col),wd in zip(parts,widths):
                c.set_font_size(sz); c.move_to(x,0); c.text_path(w)
                c.set_source_rgb(0,0,0); c.set_line_width(12); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill(); x+=wd+18
            c.restore(); break
def bigtext(c,lines,k,y0=H/2-40):
    s=1.25 if k<0.06 else 1+0.25*math.exp(-(k-0.06)*14); c.save(); c.translate(W/2,y0); c.scale(s,s)
    c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
    for txt,sz,yy,col in lines:
        c.set_font_size(sz); e=c.text_extents(txt); c.move_to(-e.width/2-e.x_bearing,yy); c.text_path(txt)
        c.set_source_rgb(0,0,0); c.set_line_width(16); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
    c.restore()
def card(c,t):
    k=t-CARD[0]; c.set_source_rgb(0.75,0.08,0.12); c.paint()
    for i in range(14):
        c.save(); c.translate(W/2,H/2); c.rotate(i*math.pi/7+k*0.6); c.move_to(0,0); c.line_to(1400,-120); c.line_to(1400,120); c.close_path()
        c.set_source_rgba(1,1,1,0.10 if i%2 else 0.03); c.fill(); c.restore()
    c.set_source_rgb(1,1,1)
    for i in range(40): c.arc((i*157)%W,((i*263)+k*160*(1+i%3))%H,3+i%4,0,7); c.fill()
    bigtext(c,[('2 HOURS',100,-10,(1,1,1)),('LATER...',100,95,(1,0.85,0.1))],k)
def sepia(surf,c,t):
    c.save(); c.set_operator(cairo.OPERATOR_HSL_SATURATION); c.set_source_rgb(0.5,0.5,0.5); c.paint(); c.restore()
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgb(1.0,0.85,0.62); c.paint(); c.restore()
    g=cairo.RadialGradient(W/2,H/2,H*0.25,W/2,H/2,H*0.7); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0.2,0.12,0.03,0.75); c.set_source(g); c.paint()
    rnd=np.random.default_rng(int(t*24)); c.set_source_rgba(0.2,0.15,0.1,0.35)
    for i in range(5): x=rnd.uniform(0,W); c.rectangle(x,0,1.5,H); c.fill()
    k=t-FB; c.save(); c.translate(W/2,1010); c.rotate(-0.04); c.rectangle(-300,-60,600,90); c.set_source_rgba(0,0,0,0.8); c.fill()
    c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(62); c.set_font_size(50); e=c.text_extents('2 MINUTES EARLIER'); c.move_to(-e.width/2-e.x_bearing,5); c.set_source_rgb(1,0.85,0.4); c.show_text('2 MINUTES EARLIER'); c.restore()

os.makedirs('out',exist_ok=True)
SL=[(T['freeze1'],0.35,1,W/2,H/2-150),(T['sky'],0.4,2,W/2,H/2-250),(T['man']+0.85,0.35,3,W/2,H/2-150),(AGH,0.35,4,W/2,H/2-150),(T['back'],0.4,5,W/2,H/2),(T['open'],0.3,6,W/2,H/2)]
for n in range(NF):
    t=n/FPS; tf=min(t,FREEZE)
    surf=cairo.ImageSurface.create_from_png(f'fr/{min(n,int(FREEZE*FPS)):04d}.png'); c=cairo.Context(surf)
    for t0,d,sd,cx_,cy_ in SL:
        if t0<=tf<t0+d: fx.speed_lines(c,tf,1-(tf-t0)/d,seed=sd,cx=cx_,cy=cy_)
    for tc in WHIPS:
        if abs(t-tc)<0.1:
            amt=1-abs(t-tc)/0.1; src=cairo.ImageSurface.create_from_png(f'fr/{n:04d}.png'); S=110*amt
            for j in range(1,9): c.set_source_surface(src,S*(j/8-0.5),0); c.paint_with_alpha(0.5/j**0.3*0.35)
    if FB<=t<FBEND: sepia(surf,c,t)
    else:
        g=cairo.RadialGradient(W/2,H/2,H*0.36,W/2,H/2,H*0.8); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.3); c.set_source(g); c.paint()
    for ct in CUTS+[FB]:
        if ct<=t<ct+0.04: c.set_source_rgba(1,1,1,0.3); c.paint()
    if abs(t-AGH)<0.5/FPS or abs(t-T['bite2'])<0.5/FPS: fx.impact_frame(surf); c=cairo.Context(surf)
    if t<FREEZE: caption(c,t)
    if t>=FREEZE: fx.freeze_label(c,t,FREEZE,"WHO'S WORSE?","TEAM ROOF or TEAM WALL?",dur=10)
    if t>TOTAL-0.25: c.set_source_rgba(0,0,0,(t-(TOTAL-0.25))/0.25); c.paint()
    surf.write_to_png(f'out/{n:04d}.png')
# ---------------- audio ----------------
N=int(TOTAL*SR); mix=np.zeros(N)
def put(a,t,g=1.0,dur=None,fade=0.05):
    a=a.copy()
    if dur: a=a[:int(dur*SR)]; f=min(len(a),int(fade*SR)); a[len(a)-f:]*=np.linspace(1,0,f)
    s=max(0,int(t*SR)); e=min(N,s+len(a)); mix[s:e]+=a[:e-s]*g
SF=lambda n: load(f"{os.environ['PCHEADS_SFX']}/{n}.ogg")
UF=lambda n: load(f"{U}/sfx/{n}.wav")
voice=np.zeros(N)
for L in TL['lines']:
    a,sr=sf.read(f"vo/{L['id']}.wav"); r=np.sqrt((a**2).mean())+1e-9; a=a*min(0.12/r, 0.95/(np.abs(a).max()+1e-9)); s=int(L['t']*SR); voice[s:s+len(a)]+=a[:N-s]
env=np.convolve((np.abs(voice)>0.02).astype(float),np.ones(int(0.25*SR))/int(0.25*SR),'same'); duck=1-0.6*np.clip(env*3,0,1)
bed=np.zeros(N)
def music(name,t0,t1,start,g,fin=0.15,fout=0.02):
    m=load(f'{U}/music/{name}.wav'); need=int((t1-t0)*SR)
    if len(m)<int(start*SR)+need: m=np.tile(m,3)
    m=m[int(start*SR):int(start*SR)+need]; f=int(fin*SR); m[:f]*=np.linspace(0,1,f); f=max(50,int(fout*SR)); m[-f:]*=np.linspace(1,0,f)
    s=int(t0*SR); bed[s:s+len(m)]+=m*g
music('jingle_bells_bed',0,T['freeze1']+0.05,4,0.2,0.01)
music('sneaky_business',Lt['v1']+0.1,T['man'],12,0.13,0.2)
music('nutty_comedy',AGH+0.3,FB,22,0.12)
music('jingle_bells_bed',FB,FBEND,8,0.14,0.1)
music('curious_kitten',FBEND+0.05,FREEZE,14,0.1,0.2)
mix+=bed*duck
rng=np.random.default_rng(5)
def crunch(d=0.3,amt=1.0):
    L=int(d*SR); a=np.zeros(L)
    for i in range(int(40*amt)):
        p=rng.integers(0,L-400); w=rng.integers(60,400); b=rng.standard_normal(w)*np.exp(-np.arange(w)/(w/4)); a[p:p+w]+=b*rng.uniform(0.3,1)
    a=np.convolve(a,np.ones(3)/3,'same'); return a/np.abs(a).max()
def zap(d=0.7):
    L=int(d*SR); tt=np.arange(L)/SR; buzz=np.sign(np.sin(2*np.pi*120*tt))*0.4+np.sign(np.sin(2*np.pi*180*tt+rng.uniform()))*0.2
    cr=rng.standard_normal(L)*(rng.uniform(size=L)<0.02)*3; nz=rng.standard_normal(L)*0.3
    a=(buzz+cr+nz)*np.exp(-tt*2.5)*(0.6+0.4*np.sign(np.sin(2*np.pi*13*tt))); return a/np.abs(a).max()
def squeak(d=0.25):
    tt=np.arange(int(d*SR))/SR; f=1400+900*np.sin(np.pi*tt/d); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.sin(np.pi*tt/d)*0.6
for t0 in (0.0,0.18):
    put(crunch(0.16),t0,0.35)
for t,n,g,d in [(T['drop']+0.3,'WOODImpt_LargeWoodDrop_OS_01',0.35,0.6),(T['reno'],'TOONBoing_BounceCartoony_OS_02',0.35,None),
    (T['open']-0.08,'WHSH_WhooshMedium_OS_01',0.45,None),(T['gig']+0.35,'UIClick_CasualMusicalConfirm_OS_01',0.5,None),
    (Lt['v3']-0.02,'WHSH_WhooshSmall_OS_01',0.3,None),(T['sky'],'TOONBoing_BounceCartoony_OS_04',0.45,None),(T['snow'],'MAGSpel_MagicSpell_OS_01',0.35,1.4),
    (T['inside'],'UIAlert_CasualPopsError_OS_01',0.45,None),(T['inside']+0.4,'UIClick_CasualPopsConfirm_OS_01',0.3,None),(T['inside']+0.75,'UIAlert_MagicalError_OS_01',0.35,None),
    (T['man']+0.75,'WHSH_WhooshMedium_OS_02',0.45,None),(AGH,'UIAlert_ScifiHightechError_OS_01',0.45,None),(AGH+0.05,'METLHndl_ElectricBoxOpen_OS_01',0.4,None),
    (FB-0.08,'WHSH_WhooshMedium_OS_03',0.4,None),(T['bite2']+0.25,'MUSCStngr_SnareCrash_OS_01',0.3,None),(FREEZE+0.3,'MUSCStngr_BanjoHumorous_OS_02',0.7,None)]:
    put(SF(n),t,g,d)
for tc in WHIPS: put(SF('WHSH_WhooshMedium_OS_02'),tc-0.08,0.45)
for ct in CUTS: put(SF('SWSH_Swoosh_OS_01'),ct-0.05,0.07)
for t,n,g,d in [(0.12,'yt_slapping_three_faces',0.35,0.5),(T['freeze1'],'record_scratch_baby',0.5,None),(T['freeze1']+0.05,'yt_face_stretch_01',0.45,0.6),
    (T['sky']+0.05,'yt_face_stretch_03',0.4,0.6),(T['man'],'synth_crickets',0.55,0.8),(T['man']+0.85,'yt_face_stretch_02',0.45,0.6),
    (T['back'],'record_scratch_stop',0.5,None),(T['back']+0.05,'yt_face_stretch_04',0.4,0.6),(FREEZE,'record_scratch_stop',0.6,None)]:
    put(UF(n),t,g,d)
put(squeak(),T['man']+0.78,0.35); put(squeak(0.18),T['man']+0.3,0.2)
put(zap(0.6),AGH,0.35); put(crunch(0.35,1.6),T['bite2']-0.02,0.6)
for t0 in np.arange(Lt['c5'],Lt['v6']+1.5,0.33): put(crunch(0.1,0.4),t0,0.12)
for t0 in np.arange(Lt['c6'],FREEZE,0.33): put(crunch(0.1,0.4),t0,0.12)
mix+=voice
f=int(0.35*SR); mix[-f:]*=np.linspace(1,0,f)
mix=mix/np.abs(mix).max()*0.95
sf.write('mix.wav',mix,SR)
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i','out/%04d.png','-i','mix.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','PC_Heads_Gingerbread_House.mp4'],check=True)
print('done')
