import json, math, os, sys, subprocess, cairo, numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser('~/pcheads_ep'))
os.environ['PCHEADS_SFX']=os.path.expanduser('~/pcheads_assets/sfx')
from pcheads_lib import load, SR
import pcheads_fx as fx
U=os.path.expanduser('~/pcheads_assets/user')
TL=json.load(open('timeline.json')); FPS=TL['fps']; TOTAL=TL['total']; NF=int(round(TOTAL*FPS)); T=TL['T']; E=T['e']; Lt={l['id']:l['t'] for l in TL['lines']}
OUTNAME=os.environ.get('OUT','PC_Heads_Who_Pays_First_Date.mp4')
W,H=720,1280
FREEZE=T['FREEZE']; WHIPS=[Lt['b8']]
ORANGE=(1,0.55,0.12); TEAL=(0.2,0.92,0.84); YEL=(1,0.85,0.1)
CUTS=[Lt['x1'],Lt['b2'],Lt['x2'],T['horn'],Lt['b3'],Lt['x3'],Lt['b4'],T['buzz'],Lt['x4']+0.55,Lt['b5'],Lt['x5'],Lt['b6'],T['crick'],Lt['b7'],T['lie'],T['lie1'],T['buzz2'],T['spit'],Lt['b8'],Lt['x6'],Lt['x7'],T['drop'],T['drop']+0.45]
INS=[(T['rq'],T['rq1'],'req'),(T['ph1'],T['ph1e'],'jess'),(T['ph2'],T['ph2e'],'bread')]
in_ins=lambda t: next((i for i in INS if i[0]<=t<i[1]),None)
# ---------- captions (1-2 words, keyword colour = speaker's team) ----------
CHUNKS=[]
for L in TL['lines']:
    ws=L['txt'].split(); groups=[]; i=0
    while i<len(ws):
        n=1 if (len(ws[i])>9 or ws[i].endswith('...') or ws[i].isupper()) else 2
        if n==2 and i+1<len(ws) and (len(ws[i+1])>9 or ws[i+1].isupper()): n=1
        groups.append(ws[i:i+n]); i+=n
    tot=sum(len(' '.join(g)) for g in groups); t=L['t']
    for g in groups:
        d=L['d']*len(' '.join(g))/tot; CHUNKS.append((t,t+d+(0.15 if g is groups[-1] else 0),g,L['key'],L['who'])); t+=d
def caption(c,t,y=330):
    for t0,t1,g,key,who in CHUNKS:
        if t0<=t<t1:
            k=t-t0; s=1.18 if k<0.05 else 1+0.18*math.exp(-(k-0.05)*16)
            c.save(); c.translate(W/2,y); c.scale(s,s)
            c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
            kc=ORANGE if who=='gta' else TEAL
            parts=[(w,92 if w in key else 74,kc if w in key else (1,1,1)) for w in g]; widths=[]
            for w,sz,_ in parts: c.set_font_size(sz); widths.append(c.text_extents(w).x_advance)
            total=sum(widths)+18*(len(parts)-1); sc=min(1,600/total); c.scale(sc,sc); x=-total/2
            for (w,sz,col),wd in zip(parts,widths):
                c.set_font_size(sz); c.move_to(x,0); c.text_path(w)
                c.set_source_rgb(0,0,0); c.set_line_width(12); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill(); x+=wd+18
            c.restore(); break
def txt(c,s,x,y,sz,col,ol=10,anchor='c'):
    c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(sz); e=c.text_extents(s)
    xx=x-e.width/2-e.x_bearing if anchor=='c' else (x-e.x_bearing if anchor=='l' else x-e.width-e.x_bearing)
    c.move_to(xx,y); c.text_path(s); c.set_source_rgb(0,0,0); c.set_line_width(ol); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
def rrect(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
# ---------- LIVE POLL (share of TEAM MEN) ----------
POLL=[(0,50),(T['horn']+0.05,32),(T['x3e'],24),(T['flip'],15),(T['crick']+0.3,9),(T['lie']+0.35,4),(T['ph2e']+0.05,27),(T['spit']+0.4,44),(T['drop']+0.4,50)]
def spring(t,t0,a,b,w=18,z=0.35):
    if t<t0: return a
    k=t-t0; return b+(a-b)*math.exp(-z*w*k)*math.cos(w*math.sqrt(1-z*z)*k)
def poll(t):
    v=POLL[0][1]
    for i in range(1,len(POLL)):
        if t>=POLL[i][0]: v=spring(t,POLL[i][0],POLL[i-1][1],POLL[i][1])
    return max(2,min(98,v))
def hud(c,t,alpha=1):
    v=poll(t); x0,y0,w,h=60,168,600,44
    c.save(); rrect(c,x0-6,y0-52,w+12,h+64,18); c.set_source_rgba(0.06,0.05,0.12,0.72*alpha); c.fill()
    dot=0.5+0.5*math.sin(t*8); c.set_source_rgba(1,0.2,0.25,alpha*(0.5+0.5*dot)); c.arc(x0+14,y0-26,7,0,7); c.fill()
    c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(19); c.set_source_rgba(1,1,1,alpha); c.move_to(x0+28,y0-19); c.show_text('LIVE POLL')
    c.set_font_size(24); e=c.text_extents('WHO PAYS?'); c.move_to(x0+w-e.width-6,y0-18); c.set_source_rgba(*YEL,alpha); c.show_text('WHO PAYS?')
    rrect(c,x0,y0,w,h,h/2); c.save(); c.clip()
    c.set_source_rgba(*ORANGE,alpha); c.rectangle(x0,y0,w*v/100,h); c.fill(); c.set_source_rgba(*TEAL,alpha); c.rectangle(x0+w*v/100,y0,w*(1-v/100),h); c.fill()
    c.set_source_rgba(1,1,1,0.9*alpha); c.rectangle(x0+w*v/100-2,y0,4,h); c.fill(); c.restore()
    rrect(c,x0,y0,w,h,h/2); c.set_source_rgba(0,0,0,alpha); c.set_line_width(4); c.stroke()
    c.set_font_size(22); c.set_source_rgba(0.1,0.05,0,alpha); c.move_to(x0+16,y0+30); c.show_text(f'GUY PAYS {round(v)}%')
    s=f'{100-round(v)}% SPLIT IT'; e=c.text_extents(s); c.set_source_rgba(0,0.15,0.13,alpha); c.move_to(x0+w-16-e.width,y0+30); c.show_text(s)
    c.restore()
# ---------- VS card (slams in under the cold open) ----------
def vs_card(c,t):
    k=t-0.3
    if k<0 or k>1.45: return
    a=1 if k<1.25 else (1.45-k)/0.2; s=1.5 if k<0.06 else 1+0.5*math.exp(-(k-0.06)*12)*math.cos((k-0.06)*25)
    c.save(); c.translate(W/2,900); c.scale(s,s); c.rotate(-0.05); c.push_group()
    rrect(c,-300,-95,300,130,18); c.set_source_rgb(*ORANGE); c.fill_preserve(); c.set_source_rgb(0,0,0); c.set_line_width(8); c.stroke()
    rrect(c,0,-95,300,130,18); c.set_source_rgb(*TEAL); c.fill_preserve(); c.set_source_rgb(0,0,0); c.stroke()
    txt(c,'GUY',-165,-28,58,(1,1,1),11); txt(c,'PAYS',-165,30,52,(1,1,1),10); txt(c,'SPLIT',165,-28,58,(1,1,1),11); txt(c,'IT',165,30,52,(1,1,1),10)
    c.arc(0,-30,52,0,7); c.set_source_rgb(1,0.85,0.1); c.fill_preserve(); c.set_source_rgb(0,0,0); c.set_line_width(7); c.stroke(); txt(c,'VS',0,-10,52,(0.1,0.1,0.1),0)
    txt(c,'WHO PAYS ON A FIRST DATE?',0,92,40,YEL,11)
    c.pop_group_to_source(); c.paint_with_alpha(max(0,a)); c.restore()
# ---------- phone insert ----------
def heart(c,x,y,s):
    c.move_to(x,y+s*0.35)
    for k in range(41):
        a=k/40*2*math.pi; c.line_to(x+s*math.sin(a)**3, y-s*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/16)
    c.close_path()
def phone_insert(c,t,t0,t1,who):
    k=t-t0; col=TEAL if who=='bread' else ORANGE
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.12,0.08,0.22); g.add_color_stop_rgb(1,0.05,0.04,0.1); c.set_source(g); c.paint()
    sh=4*math.sin(k*90)*math.exp(-k*4) if k<0.6 else 0
    c.save(); c.translate(W/2+sh,H/2+40); sc=1.08 if k<0.06 else 1+0.08*math.exp(-(k-0.06)*12); c.scale(sc,sc)
    rrect(c,-230,-430,460,860,60); c.set_source_rgb(0.06,0.06,0.07); c.fill_preserve(); c.set_source_rgb(*col); c.set_line_width(10); c.stroke()
    rrect(c,-208,-408,416,816,44); g2=cairo.LinearGradient(0,-408,0,408); g2.add_color_stop_rgb(0,0.16,0.2,0.42); g2.add_color_stop_rgb(1,0.33,0.15,0.4); c.set_source(g2); c.fill()
    rrect(c,-60,-398,120,30,15); c.set_source_rgb(0,0,0); c.fill()
    txt(c,'8:42',0,-230,130,(1,1,1),0); txt(c,'PM',0,-170,40,(1,1,1),0)
    p=min(1,k/0.18); yy=-80+(1-p)*-60
    L={'req':('PayMe','Jess requested $47.50','for: your pasta'),'jess':('Jess','Hi Blaze :) still waiting.','(reminder 14)'),'bread':('PayMe','You requested $0.37','for: half a breadstick')}[who]
    c.save(); c.translate(0,yy); rrect(c,-190,-10,380,170,28); c.set_source_rgba(0.97,0.97,0.98,0.97*p); c.fill()
    c.arc(-158,28,20,0,7); c.set_source_rgb(0.18,0.8,0.44) if L[0]=='PayMe' else c.set_source_rgb(0.45,0.55,1); c.fill()
    c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(30); c.set_source_rgb(0.08,0.08,0.1); c.move_to(-126,40); c.show_text(L[0])
    c.set_font_size(18); c.set_source_rgb(0.5,0.5,0.55); c.move_to(120,30); c.show_text('now')
    for s,yy2,sz in ((L[1],96,31),(L[2],138,26)):
        c.set_font_size(sz); e=c.text_extents(s)
        if e.width>350: c.set_font_size(sz*350/e.width)
        c.set_source_rgb(0.1,0.1,0.12) if yy2==96 else c.set_source_rgb(0.4,0.4,0.45); c.move_to(-172,yy2); c.show_text(s)
    c.restore()
    # big stamp / prop under the card
    q=min(1,max(0,(k-0.35)/0.12))
    if q>0:
        c.save(); c.translate(0,250); s2=1.6-0.6*q; c.scale(s2,s2); c.rotate(-0.12)
        if who=='bread':
            c.save(); c.translate(-95,-10); c.rotate(0.5); rrect(c,-130,-22,130,44,22); c.set_source_rgb(0.86,0.6,0.28); c.fill_preserve(); c.set_source_rgb(0,0,0); c.set_line_width(6); c.stroke()
            c.set_source_rgb(0.6,0.36,0.12)
            for xx in (-105,-75,-45,-15): c.move_to(xx,-12); c.line_to(xx+12,12); c.set_line_width(5); c.stroke()
            c.set_source_rgb(1,0.85,0.1); c.set_line_width(5); c.set_dash([10,8]); c.move_to(4,-40); c.line_to(4,40); c.stroke(); c.restore()
            txt(c,'$0.37',70,25,84,YEL,12)
        else:
            col2=(1,0.2,0.25) if who=='req' else (1,0.85,0.1); s3='$47.50' if who=='req' else 'UNPAID'
            rrect(c,-170,-62,340,110,14); c.set_source_rgba(*col2,1); c.set_line_width(10); c.stroke(); txt(c,s3,0,25,84,col2,10)
        c.restore()
    c.restore()
    # whose phone
    rrect(c,W/2-210,120,420,74,20); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(0,0,0); c.set_line_width(6); c.stroke()
    txt(c,"BLOXY'S PHONE" if who=='bread' else "BLAZE'S PHONE",W/2,172,46,(1,1,1),10)
# ---------- live chat bubbles ----------
CHAT=[(T['horn']+0.3,'paid ATTENTION lmao',TEAL),(T['x3e']-0.5,'the card machine part',TEAL),(T['ph1e']+0.1,'STILL WAITING',TEAL),(T['crick']+0.15,'lots of Blazes LOL',(1,1,1)),
      (T['lie']+0.5,'BLAZE IS BROKE',TEAL),(T['ph2e']+0.6,'37 CENTS?!',ORANGE),(Lt['x7']+0.5,'BOTH broke',(1,1,1))]
def chat(c,t):
    n=0
    for t0,s,col in CHAT:
        k=t-t0
        if 0<=k<1.3:
            a=min(1,k/0.08) if k<1.1 else (1.3-k)/0.2; p=1.25 if k<0.05 else 1+0.25*math.exp(-(k-0.05)*14)
            c.save(); c.translate(40,900+n*70); c.scale(p,p)
            c.select_font_face('Poppins',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(28); e=c.text_extents(s)
            rrect(c,0,-34,e.x_advance+90,52,24); c.set_source_rgba(0.05,0.05,0.1,0.8*a); c.fill()
            c.arc(26,-8,15,0,7); c.set_source_rgba(*col,a); c.fill(); c.set_source_rgba(1,1,1,a); c.move_to(52,1); c.show_text(s); c.restore(); n+=1
# ---------- frames ----------
os.makedirs('out',exist_ok=True)
for n in range(NF):
    t=n/FPS; tf=min(t,FREEZE)
    ins=in_ins(t)
    if ins:
        surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(surf); phone_insert(c,t,*ins)
    else:
        surf=cairo.ImageSurface.create_from_png(f'fr/{n:04d}.png'); c=cairo.Context(surf)
        for t0,d,sd,cx_,cy_ in [(T['slam'],0.35,1,W/2,H/2-150),(T['dog'],0.35,2,W/2,H/2-200),(T['cl'],0.35,7,W/2,H/2-200),(T['scream'],0.4,3,W/2,H/2-200),(T['lie'],0.45,4,W/2,H/2),(T['spit'],0.4,5,W/2,H/2-150),(T['drop']+0.38,0.3,6,W/2,H/2)]:
            if t0<=tf<t0+d: fx.speed_lines(c,tf,1-(tf-t0)/d,seed=sd,cx=cx_,cy=cy_)
        for tc in WHIPS:
            if abs(t-tc)<0.1:
                amt=1-abs(t-tc)/0.1; src=cairo.ImageSurface.create_from_png(f'fr/{n:04d}.png'); S=110*amt
                for j in range(1,9): c.set_source_surface(src,S*(j/8-0.5),0); c.paint_with_alpha(0.5/j**0.3*0.35)
        if T['lie']<=tf<T['lie1']+0.4 and int(tf*8)%2==0: c.set_source_rgba(1,0,0,0.12); c.paint()
        g=cairo.RadialGradient(W/2,H/2,H*0.38,W/2,H/2,H*0.8); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.3); c.set_source(g); c.paint()
    for ct in CUTS+[i[0] for i in INS]+[i[1] for i in INS]:
        if ct<=t<ct+0.04: c.set_source_rgba(1,1,1,0.3); c.paint()
    if abs(t-T['slam'])<0.5/FPS: fx.impact_frame(surf); c=cairo.Context(surf)
    if not ins: hud(c,tf)
    vs_card(c,t)
    if t<FREEZE and not ins: caption(c,t)
    if not ins: chat(c,t)
    if t>=FREEZE: fx.freeze_label(c,t,FREEZE,"WHO SHOULD PAY?","TEAM GUY PAYS or TEAM SPLIT?",dur=10)
    if t>TOTAL-0.25: c.set_source_rgba(0,0,0,(t-(TOTAL-0.25))/0.25); c.paint()
    surf.write_to_png(f'out/{n:04d}.png')
# ---------------- audio ----------------
N=int(TOTAL*SR); mix=np.zeros(N)
def put(a,t,g=1.0,dur=None,fade=0.05):
    a=a.copy()
    if dur: a=a[:int(dur*SR)]; f=min(len(a),int(fade*SR)); a[len(a)-f:]*=np.linspace(1,0,f)
    s=int(t*SR); e=min(N,s+len(a));
    if e>s: mix[s:e]+=a[:e-s]*g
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
music('nutty_comedy',0,T['crick'],12,0.13,0.01)
music('sneaky_business',T['crick1'],T['ph2'],20,0.12,0.2)
music('nutty_comedy',T['spit']+0.3,FREEZE,30,0.12,0.2)
mix+=bed*duck
rng=np.random.default_rng(3); tt=lambda d: np.arange(int(d*SR))/SR
def airhorn(d=0.85):
    x=tt(d); s=sum(np.sign(np.sin(2*np.pi*f*x+0.3*np.sin(2*np.pi*5*x)))*a for f,a in [(415,0.5),(523,0.4),(622,0.35)])
    env=np.minimum(1,x/0.02)*np.where(x>d-0.12,(d-x)/0.12,1); return s*env*0.5
def squeak(d=0.35):
    x=tt(d); f=900+500*np.sin(2*np.pi*3*x); ph=np.cumsum(2*np.pi*f/SR); return np.sin(ph)*np.sin(np.pi*x/d)*0.4*(1+0.3*np.sign(np.sin(2*np.pi*40*x)))
def spitfx(d=0.5):
    x=tt(d); n=rng.standard_normal(len(x)); b=np.convolve(n,np.ones(6)/6,'same'); env=np.exp(-x*7)*np.minimum(1,x/0.01)
    drops=np.zeros(len(x))
    for i in range(14): s=int(rng.uniform(0.08,0.45)*SR); L=int(0.03*SR); drops[s:s+L]+=np.sin(2*np.pi*rng.uniform(900,2200)*np.arange(L)/SR)*np.exp(-np.arange(L)/SR*90)*0.5
    return b*env*1.4+drops
def slurp(d=0.6):
    x=tt(d); n=rng.standard_normal(len(x)); out=np.zeros(len(x)); f=400+1600*x/d
    for i in range(0,len(x),256):
        seg=n[i:i+256]; out[i:i+256]=np.convolve(seg,np.hanning(max(3,int(SR/f[i]/2))),'same')
    return out/np.abs(out).max()*0.6*np.sin(np.pi*x/d)*(0.6+0.4*np.sign(np.sin(2*np.pi*14*x)))
def feedback(d=0.9):
    x=tt(d); return np.sin(2*np.pi*(2600+400*x)*x)*np.minimum(1,x/0.3)*np.where(x>d-0.1,(d-x)/0.1,1)*0.35
def liedet(d=1.2):
    x=tt(d); return np.sign(np.sin(2*np.pi*880*x))*(np.sin(2*np.pi*4*x)>0)*0.25
def flatline(d=0.9):
    x=tt(d); return np.sin(2*np.pi*1000*x)*np.minimum(1,x/0.01)*np.where(x>d-0.1,(d-x)/0.1,1)*0.3
def tapbeep():
    x=tt(0.18); return np.sin(2*np.pi*1760*x)*np.where(x>0.15,(0.18-x)/0.03,1)*0.35
def pour(d):
    a=SF('WATRPlmb_FaucetWaterRun_LOOP_01'); a=a[:int(d*SR)]; f=int(0.08*SR); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f); return a
put(SF('FGHTImpt_PunchHardest_OS_01'),0.05,0.3); put(SF('WHSH_WhooshMedium_OS_01'),0.22,0.45); put(SF('FGHTImpt_PunchHarder_OS_02'),0.32,0.5)
put(pour(T['pour1']-T['pour0']),T['pour0']+0.1,0.35)
put(squeak(),T['stand']+0.05,0.35); put(UF('yt_slapping_three_faces'),T['slam'],0.55); put(SF('FGHTImpt_PunchHardest_OS_01'),T['slam'],0.4); put(SF('CERMImpt_CeramicSmallImpact_OS_01'),T['slam']+0.05,0.4)
put(slurp(0.55),T['sipX']+0.15,0.3); put(airhorn(),T['horn'],0.5); put(UF('yt_cartoon_boing'),T['sitB']+0.1,0.35); put(squeak(0.25),T['sitB'],0.3)
put(SF('TOONBoing_BounceCartoony_OS_02'),T['dog'],0.3); put(flatline(),T['dog']+0.5,0.3); put(UF('yt_face_stretch_01'),T['x3e']-0.3,0.35,0.6)
put(UF('yt_drum_roll_02'),T['scream']-0.05,0.0); put(SF('FGHTImpt_PunchHarder_OS_02'),T['scream'],0.35)
put(UF('synth_phone_buzz'),T['buzz'],0.6,0.6); put(SF('UIClick_CasualMusicalConfirm_OS_01'),T['ph1']+0.03,0.5); put(SF('UIClick_CasualMusicalConfirm_OS_01'),T['rq']+0.03,0.5); put(UF('yt_cartoon_boing'),T['rq']+0.25,0.25)
put(SF('OBJBook_BookClose_OS_01'),T['flip']+0.28,0.5); put(tapbeep(),T['cl']+0.05,0.35); put(UF('yt_slide_whistle_rise_and_fall_02'),T['scream']+0.3,0.18,0.9)
put(UF('synth_crickets'),T['crick'],0.55,1.1); put(pour(T['crick1']-T['over0']),T['over0']+0.1,0.3); put(SF('WATRLap_WaterLapping_LOOP_01')[:int(1.2*SR)],T['over0']+0.7,0.25)
put(UF('yt_siren_whistle'),T['lie'],0.35,1.0); put(liedet(1.2),T['lie']+0.05,0.35); put(SF('MACHMisc_MachineGeneric_LOOP_01')[:int(1.0*SR)],T['lie']+0.15,0.3)
put(slurp(0.5),T['sipB']+0.2,0.3)
put(UF('synth_phone_buzz'),T['buzz2'],0.6,T['ph2']-T['buzz2']+0.2); put(UF('record_scratch_stop'),T['ph2']-0.05,0.5)
put(spitfx(),T['spit'],0.7); put(UF('yt_slide_whistle_rise_and_fall_01'),T['spit']+0.2,0.25,0.7)
put(UF('yt_cartoon_boing'),Lt['b8']-0.05,0.3); put(SF('WHSH_WhooshMedium_OS_02'),Lt['b8']-0.08,0.5)
put(SF('METLImpt_MetalImpactLight_OS_01') if os.path.exists(f"{os.environ['PCHEADS_SFX']}/METLImpt_MetalImpactLight_OS_01.ogg") else UF('yt_cartoon_metal_thunk_01'),T['drop']+0.38,0.6)
put(UF('yt_cartoon_metal_thunk_02'),T['drop']+0.38,0.5); put(feedback(),T['drop']+0.42,0.5)
put(UF('record_scratch_stop'),FREEZE,0.6); put(SF('MUSCStngr_BanjoHumorous_OS_02'),FREEZE+0.3,0.7)
for ct in CUTS: put(SF('SWSH_Swoosh_OS_01'),ct-0.05,0.08)
mix+=voice
f=int(0.35*SR); mix[-f:]*=np.linspace(1,0,f)
mix=mix/np.abs(mix).max()*0.95
sf.write('mix.wav',mix,SR)
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i','out/%04d.png','-i','mix.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUTNAME],check=True)
print('done',OUTNAME)
