import json, math, os, sys, subprocess, cairo, numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser('~/pcheads_ep'))
os.environ['PCHEADS_SFX']=os.path.expanduser('~/pcheads_assets/sfx')
from pcheads_lib import load, SR
import pcheads_fx as fx
U=os.path.expanduser('~/pcheads_assets/user')
TL=json.load(open('timeline3.json')); FPS=TL['fps']; TOTAL=TL['total']; NF=int(round(TOTAL*FPS)); T=TL['T']; E=T['e']; Lt={l['id']:l['t'] for l in TL['lines']}
W,H=720,1280
FREEZE=T['FREEZE']; WHIPS=[T['B'],T['F2'],T['H']]
CUTS=[T[k] for k in ['C','P','D','E1','E','F','E2','R','G','I1','X','J','K']]
CARD=(T['card'],T['I1'])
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
def stamp(c,t):
    if t<1.8:
        a=min(1,t/0.15)*(1 if t<1.5 else (1.8-t)/0.3)
        c.save(); c.translate(70,1000); c.rotate(-0.05); c.rectangle(0,-46,190,62); c.set_source_rgba(0,0,0,0.75*a); c.fill()
        c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(44); c.move_to(14,2); c.set_source_rgba(0.3,1,0.45,a); c.show_text('3:00 AM'); c.restore()
def card(c,t):
    k=t-CARD[0]; c.set_source_rgb(0.05,0.05,0.07); c.paint()
    for i in range(14):
        c.save(); c.translate(W/2,H/2); c.rotate(i*math.pi/7+k*0.6); c.move_to(0,0); c.line_to(1400,-120); c.line_to(1400,120); c.close_path()
        c.set_source_rgba(0.95,0.75,0.1,0.10 if i%2 else 0.04); c.fill(); c.restore()
    s=1.25 if k<0.06 else 1+0.25*math.exp(-(k-0.06)*14); c.save(); c.translate(W/2+3*math.sin(t*70)*math.exp(-k*6),H/2-40); c.scale(s,s)
    c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
    for txt,sz,yy,col in (('3 SECONDS',96,-10,(1,1,1)),('LATER...',96,90,(1,0.85,0.1))):
        c.set_font_size(sz); e=c.text_extents(txt); c.move_to(-e.width/2-e.x_bearing,yy); c.text_path(txt)
        c.set_source_rgb(0,0,0); c.set_line_width(16); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
    c.restore()
os.makedirs('out3',exist_ok=True)
for n in range(NF):
    t=n/FPS; tf=min(t,FREEZE)
    if os.path.exists(f'out3/{n:04d}.png') and os.environ.get('SKIP'): continue
    surf=cairo.ImageSurface.create_from_png(f'fr3/{n:04d}.png'); c=cairo.Context(surf)
    for t0,d,sd,cx_,cy_ in [(T['creak'],0.3,1,W/2,H/2-120),(T['D']+0.44,0.4,3,W/2,H/2-150),(T['E1']+0.05,0.45,4,W/2-60,H/2-200),(T['bonk'],0.3,5,W/2,H/2),(T['bite'],0.25,6,W/2,H/2-150),(T['X'],0.3,7,W/2,H/2-100)]:
        if t0<=tf<t0+d: fx.speed_lines(c,tf,1-(tf-t0)/d,seed=sd,cx=cx_,cy=cy_)
    for tc in WHIPS:
        if abs(t-tc)<0.1:
            amt=1-abs(t-tc)/0.1; src=cairo.ImageSurface.create_from_png(f'fr3/{n:04d}.png'); S=110*amt
            for j in range(1,9): c.set_source_surface(src,S*(j/8-0.5),0); c.paint_with_alpha(0.5/j**0.3*0.35)
    g=cairo.RadialGradient(W/2,H/2,H*0.32,W/2,H/2,H*0.75); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.5); c.set_source(g); c.paint()
    for ct in CUTS:
        if ct<=t<ct+0.04: c.set_source_rgba(1,1,1,0.3); c.paint()
    if abs(t-T['bonk'])<0.5/FPS: fx.impact_frame(surf); c=cairo.Context(surf)
    if CARD[0]<=t<CARD[1]: card(c,t)
    stamp(c,t); caption(c,t)
    if t>=FREEZE: fx.freeze_label(c,t,FREEZE,"WHO'S WORSE?","COP or VILLAIN? Comment!",dur=10)
    if t>TOTAL-0.25: c.set_source_rgba(0,0,0,(t-(TOTAL-0.25))/0.25); c.paint()
    surf.write_to_png(f'out3/{n:04d}.png')
# ---------------- audio ----------------
N=int(TOTAL*SR); mix=np.zeros(N)
def put(a,t,g=1.0,dur=None,fade=0.05):
    a=a.copy()
    if dur: a=a[:int(dur*SR)]; f=min(len(a),int(fade*SR)); a[len(a)-f:]*=np.linspace(1,0,f)
    s=int(t*SR); e=min(N,s+len(a)); mix[s:e]+=a[:e-s]*g
SF=lambda n: load(f"{os.environ['PCHEADS_SFX']}/{n}.ogg")
UF=lambda n: load(f"{U}/sfx/{n}.wav")
voice=np.zeros(N)
for L in TL['lines']:
    a,sr=sf.read(f"vo3/{L['id']}.wav"); r=np.sqrt((a**2).mean())+1e-9; a=a*min(0.12/r, 0.95/(np.abs(a).max()+1e-9)); s=int(L['t']*SR); voice[s:s+len(a)]+=a[:N-s]
env=np.convolve((np.abs(voice)>0.02).astype(float),np.ones(int(0.25*SR))/int(0.25*SR),'same'); duck=1-0.62*np.clip(env*3,0,1)
bed=np.zeros(N)
def music(name,t0,t1,start,g,fin=0.15,fout=0.02):
    m=load(f'{U}/music/{name}.wav'); m=m[int(start*SR):int(start*SR)+int((t1-t0)*SR)]; f=int(fin*SR); m[:f]*=np.linspace(0,1,f); f=max(50,int(fout*SR)); m[-f:]*=np.linspace(1,0,f)
    s=int(t0*SR); bed[s:s+len(m)]+=m*g
music('tiptoes',0,T['D']+0.42,6,0.16,0.01)
music('nutty_comedy',T['F'],T['bonk'],20,0.11)
music('curious_kitten',T['I1'],FREEZE,14,0.11,0.3)
mix+=bed*duck
hum=SF('MACHMisc_MachineHum_LOOP_01'); hum=np.tile(hum,int(N/len(hum))+1)[:N]; mix+=hum*0.03
fan=SF('MACHFan_Fan_LOOP_01'); fan=np.tile(fan,8)[:int((T['G']-T['E1'])*SR)]; f=int(0.2*SR); fan[:f]*=np.linspace(0,1,f); fan[-f:]*=np.linspace(1,0,f); put(fan,T['E1']+0.15,0.14)
rng=np.random.default_rng(3)
def munch():
    out=np.zeros(int(0.5*SR))
    for j in range(4):
        L=int(0.05*SR); nz=rng.standard_normal(L); nz=np.diff(nz,prepend=0)*np.exp(-np.linspace(0,6,L)); s=int(j*0.11*SR); out[s:s+L]+=nz*0.5
    return out
def snore():
    L=int(0.75*SR); tt=np.arange(L)/SR; nz=rng.standard_normal(L); nz=np.convolve(nz,np.ones(40)/40,'same')
    return (nz*4+0.4*np.sign(np.sin(2*np.pi*70*tt)))*np.sin(np.pi*tt/tt[-1])**2*0.4
def beeps(n=2,f=1400):
    out=np.zeros(int(0.5*SR)); 
    for j in range(n):
        L=int(0.07*SR); tt=np.arange(L)/SR; s=int(j*0.14*SR); out[s:s+L]+=np.sin(2*np.pi*f*tt)*np.hanning(L)*0.5
    return out
for t,n,g,d in [(0.05,'yt_xylophone_tiptoe_scale',0.33,1.9),(T['B']+0.1,'yt_xylophone_tiptoe_scale',0.28,2.0)]: put(UF(n),t,g,d)
S=[(T['creak']-0.03,'WOODFric_CreaksCreepy_OS_01',0.9,0.7),(T['creak']+0.02,'TOONBoing_BounceCartoony_OS_01',0.35,None),(T['creak']+0.05,'WHSH_WhooshSmall_OS_01',0.45,None),(E['v2']+0.03,'WHSH_WhooshSmall_OS_02',0.35,None),
   (T['C']+0.28,'VEHDoor_CarDoorOpen_OS_01',0.45,0.8),(T['C']+0.4,'MAGSpel_MagicSpell_OS_01',0.45,1.6),
   (T['D']+0.18,'TOONBoing_BounceCartoony_OS_02',0.3,None),(T['D']+0.26,'DOORWood_OfficeDoorClose_OS_01',0.65,0.6),(T['D']+0.58,'UIClick_MagicalBack_OS_01',0.2,None),
   (T['E1']+0.05,'TOONBoing_BounceCartoony_OS_04',0.45,None),(T['E1']+0.03,'WHSH_WhooshSmall_OS_03',0.35,None),
   (Lt['v7']+1.6,'WHSH_WhooshSmall_OS_01',0.3,None),(T['bonk']+0.05,'WHSH_WhooshSmall_OS_03',0.4,None),(T['bonk']+0.5,'UIClick_MagicalConfirm_OS_01',0.3,None),
   (T['card']-0.05,'WHSH_WhooshMedium_OS_01',0.4,None),(Lt['v9']+1.35,'UIClick_MagicalOpen_OS_01',0.3,None),
   (T['X']+0.02,'UIAlert_MagicalError_OS_01',0.45,None),(FREEZE+0.2,'MUSCStngr_BanjoHumorous_OS_02',0.7,None)]
for tc in WHIPS: S.append((tc-0.08,'WHSH_WhooshMedium_OS_02',0.5,None))
for t,n,g,d in S: put(SF(n),t,g,d)
for t,n,g,d in [(T['D']+0.28,'yt_cartoon_metal_thunk_03',0.25,None),(T['D']+0.42,'record_scratch_stop',0.75,None),(T['E1']+0.05,'yt_face_stretch_01',0.55,0.7),
    (T['R'],'synth_crickets',0.5,0.6),(T['bonk'],'yt_cartoon_metal_thunk_01',1.0,None),(T['bonk']+0.02,'yt_cartoon_ringing_hit_01',0.55,1.4),(T['bonk']+0.05,'yt_slide_whistle_rise_and_fall_01',0.4,0.5),
    (T['bonk']+0.27,'yt_cartoon_metal_thunk_02',0.55,None),(T['X']+0.15,'synth_sad_trombone',0.5,None),(FREEZE,'record_scratch_baby',0.5,None)]:
    put(UF(n),t,g,d)
put(beeps(3),T['P']+0.1,0.35); put(snore(),E['v8']+0.1,0.35); put(munch(),T['bite']+0.1,0.7); put(munch(),T['bite']+0.45,0.35); put(munch(),T['K']+0.05,0.25)
for ct in CUTS: put(SF('SWSH_Swoosh_OS_01'),ct-0.05,0.1)
mix+=voice
f=int(0.35*SR); mix[-f:]*=np.linspace(1,0,f)
mix=mix/np.abs(mix).max()*0.95
sf.write('mix3.wav',mix,SR)
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i','out3/%04d.png','-i','mix3.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','PC_Heads_Midnight_Fridge_Raid.mp4'],check=True)
print('done')
