#!/usr/bin/env python3
"""bt_post.py - audio + post for In This Town blocky (Blender) videos. story.json driven.
  python3 bt_post.py story.json --split el.mp3     # split one ElevenLabs take into audio/sNN.wav, tighten, write durs.json
  python3 bt_post.py story.json --final            # frames fr/sNN_FFFF.png -> graded, captioned, mixed <slug>.mp4 + chk.jpg
  python3 bt_post.py story.json --music-only       # mix.wav preview only
  python3 bt_post.py story.json --voicefx          # re-time already split clips with the story's voice settings (originals kept in audio/orig/)
Voice (story keys): "tempo" speed x (pitch kept, default 1.18 = quick funny TikTok delivery), "pitch" semitones (default +1),
  or "voiceFx":"natural" (tempo 1.0, pitch 0) | "funny" (1.18, +1) | "chipmunk" (1.3, +3).
Options: --frames DIR (default fr), --pattern 's%02d_%04d.png'
"""
import sys,os,json,math,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,lfilter
A=sys.argv[1:];SP=os.path.abspath(A[0]);W=os.path.dirname(SP);S=json.load(open(SP));SH=S['shots']
LAND=str(S.get('aspect','9:16')).replace(' ','') in ('16:9','landscape','wide')   # Dec 16: 16:9 videos on request
FW,FH=(1920,1080) if LAND else (1080,1920);CX=FW//2;CAPD=900 if LAND else 1300;TOPY=150 if LAND else 330
if LAND and S.get('size') and S['size'][0]<S['size'][1]:S['size']=[S['size'][1],S['size'][0]]
AUD=os.path.join(W,'audio');os.makedirs(AUD,exist_ok=True)
def opt(k,d=None):return A[A.index(k)+1] if k in A else d
def run(c,**k):subprocess.run(c,check=True,**k)

# ---------------- split ----------------
def split(mp3):
    wav=f'{AUD}/_full.wav';run(['ffmpeg','-v','error','-y','-i',mp3,'-ar','24000','-ac','1',wav])
    x,sr=sf.read(wav);w=int(0.01*sr)
    e=np.array([np.sqrt(np.mean(x[i:i+w]**2)) for i in range(0,len(x)-w,w)]);sil=e<0.008
    idx=[i for i,s in enumerate(SH) if s.get('line')]
    first=int(np.argmax(~sil));last=len(sil)-1-int(np.argmax(~sil[::-1]))
    gaps=[];i=0
    while i<len(sil):
        if sil[i]:
            j=i
            while j<len(sil) and sil[j]:j+=1
            if j-i>=12 and i>first and j<last:gaps.append((i,j))
            i=j
        else:i+=1
    exp=np.array([max(3,len(SH[k]['line'])) for k in idx],float);exp=exp/exp.sum()*(last-first)/100*0.85
    N,G=len(idx),len(gaps);assert G>=N-1,f'only {G} pauses for {N} lines'
    INF=1e18;L=lambda a,b:(b-a)/100
    if N==1:ch=[]
    else:
        dp=[[INF]*G for _ in range(N-1)];bp=[[-1]*G for _ in range(N-1)]
        for k in range(G):dp[0][k]=(L(first,gaps[k][0])-exp[0])**2-0.002*(gaps[k][1]-gaps[k][0])
        for n in range(1,N-1):
            for k in range(G):
                for p in range(k):
                    if dp[n-1][p]>=INF:continue
                    c=dp[n-1][p]+(L(gaps[p][1],gaps[k][0])-exp[n])**2-0.002*(gaps[k][1]-gaps[k][0])
                    if c<dp[n][k]:dp[n][k]=c;bp[n][k]=p
        k=min(range(G),key=lambda k:dp[N-2][k]+(L(gaps[k][1],last)-exp[N-1])**2);ch=[k]
        for n in range(N-2,0,-1):ch.append(bp[n][ch[-1]])
        ch=ch[::-1]
    st=[first]+[gaps[k][1] for k in ch];en=[gaps[k][0] for k in ch]+[last+1]
    for n,(a,b) in enumerate(zip(st,en)):
        seg=x[max(0,a*w-int(0.03*sr)):min(len(x),b*w+int(0.08*sr))];raw=f'{AUD}/_r{idx[n]:02d}.wav';sf.write(raw,seg,sr)
        run(['ffmpeg','-v','error','-y','-i',raw,'-af','silenceremove=stop_periods=-1:stop_duration=0.22:stop_threshold=-38dB'+voice_af(sr),f'{AUD}/s{idx[n]:02d}.wav']);os.remove(raw)
        print(f'{idx[n]:2d} {L(a,b):5.2f}s exp {exp[n]:5.2f}  {SH[idx[n]]["line"]}')
    os.remove(wav);durs()
VOICE={'natural':(1.0,0.0),'funny':(1.18,1.0),'chipmunk':(1.3,3.0)}
def voice_settings(sh=None):
    t,p=VOICE.get(S.get('voiceFx','funny'),VOICE['funny'])
    t,p=S.get('tempo',t),S.get('pitch',p)
    if sh:t,p=sh.get('vtempo',t),sh.get('vpitch',p)   # per-shot override (Dec 10: villain keeps a deep voice)
    return t,p
def voice_af(sr,sh=None):
    """ffmpeg filter: speed x tempo (pitch kept by atempo) and +pitch semitones (asetrate), funny TikTok delivery"""
    t,p=voice_settings(sh);f=''
    if p:r=2**(p/12);f+=f',asetrate={int(sr)}*{r:.5f},aresample={int(sr)}';t=t/r
    if abs(t-1)>1e-3:f+=f',atempo={t:.5f}'
    return f
def voicefx():
    """apply the voice settings to audio/sNN.wav that were split before (keeps originals in audio/orig/)"""
    od=f'{AUD}/orig';os.makedirs(od,exist_ok=True)
    for i in range(len(SH)):
        p=f'{AUD}/s{i:02d}.wav';o=f'{od}/s{i:02d}.wav'
        if not os.path.exists(p):continue
        if not os.path.exists(o):os.replace(p,o)
        sr=sf.info(o).samplerate;af=voice_af(sr,SH[i]).lstrip(',') or 'anull'
        run(['ffmpeg','-v','error','-y','-i',o,'-af',af,'-ar',str(sr),p])
    t,pt=voice_settings();print(f'voice tempo {t} pitch {pt:+} st');durs()
def clip(i):
    p=f'{AUD}/s{i:02d}.wav'
    if not os.path.exists(p):return 0
    f=sf.info(p);return f.frames/f.samplerate
def durs():
    d=[]
    for i,s in enumerate(SH):
        v=s.get('dur') or (clip(i)+s.get('pad',S.get('pad',0.4)) if s.get('line') else 1.5)
        d.append(round(v,3))
    d[-1]=round(d[-1]+0.8,3);json.dump(d,open(f'{W}/durs.json','w'));print('durs',d,'total',round(sum(d),2));return d

# ---------------- audio ----------------
SR=48000;rng=np.random.default_rng(7)
def lp(x,f):b,a=butter(2,f/(SR/2));return lfilter(b,a,x)
def hp(x,f):b,a=butter(2,f/(SR/2),'high');return lfilter(b,a,x)
def env(n,a=0.01,r=0.2):
    e=np.ones(n);na=max(1,int(a*SR));nr=max(1,min(n-na,int(r*SR)));e[:na]=np.linspace(0,1,na);e[-nr:]=np.linspace(1,0,nr);return e
mid=lambda n:440*2**((n-69)/12)
def put(buf,x,t,g=1):
    i=int(t*SR)
    if i<0 or i>=len(buf):return
    x=x[:len(buf)-i];buf[i:i+len(x)]+=x*g
def tone(f,d,dec=6):n=int(d*SR);tt=np.arange(n)/SR;return np.sin(2*np.pi*f*tt)*np.exp(-tt*dec)*env(n,0.004,0.03)
# music beds
def m_horror(b,t0,t1):
    n=int((t1-t0)*SR);t=np.arange(n)/SR
    w=sum(np.sin(2*np.pi*f*t*(1+0.004*np.sin(2*np.pi*0.13*t))) for f in(mid(33),mid(40),mid(45.3)))
    put(b,lp(w+0.3*rng.standard_normal(n),300)*env(n,0.6,0.4),t0,0.35)
    for k in np.arange(t0,t1-0.5,0.85):
        m=int(0.14*SR);tt=np.arange(m)/SR;hb=np.sin(2*np.pi*np.linspace(70,40,m)*tt)*np.exp(-tt*25);put(b,hb,k,0.9);put(b,hb,k+0.22,0.6)
    for k in np.arange(t0+0.4,t1,1.7):
        m=int(1.4*SR);tt=np.arange(m)/SR;f=mid([81,80,76,77][int(k)%4])*0.995
        put(b,(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*6))*np.exp(-tt*2.5),k,0.12)
def m_beat(b,t0,t1,bpm=118):
    bt=60/bpm;k=0;t=t0
    while t<t1:
        m=int(0.25*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(120,45,m)*tt)*np.exp(-tt*14),t,1.0)
        if k%2:put(b,hp(rng.standard_normal(int(0.12*SR)),1500)*np.exp(-np.arange(int(0.12*SR))/SR*30),t,0.35)
        put(b,hp(rng.standard_normal(int(0.03*SR)),6000)*0.5,t+bt/2,0.3)
        ch=[45,41,48,43][(k//4)%4];m2=int(bt*0.9*SR);tt=np.arange(m2)/SR
        put(b,lp(np.sign(np.sin(2*np.pi*mid(ch)*tt)),900)*np.exp(-tt*4),t,0.22)
        if k%2==0:put(b,np.sin(2*np.pi*mid(ch+36)*tt)*np.exp(-tt*5),t+bt/2,0.08)
        t+=bt;k+=1
def drum(b,t,f=55,g=1,d=0.6):m=int(d*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(f*1.7,f,m)*tt)*np.exp(-tt*6)+lp(rng.standard_normal(m),300)*np.exp(-tt*14)*0.5,t,g)
def m_epic(b,t0,t1):
    bt=60/90;HJ=[62,63,66,67,69,70,72,74];k=0;t=t0
    while t<t1:
        drum(b,t,48,0.7 if k%4==0 else 0.35)
        if k%4==3:drum(b,t+bt/2,70,0.3)
        if k%2==0:m=int(0.9*SR);tt=np.arange(m)/SR;f=mid(HJ[(k*3)%8]);put(b,(np.sign(np.sin(2*np.pi*f*tt))*0.4+np.sin(2*np.pi*f*tt))*np.exp(-tt*5),t,0.12)
        if k%4==0:m=int(bt*4*SR);tt=np.arange(m)/SR;put(b,lp(np.sin(2*np.pi*mid(38)*tt)+0.5*np.sin(2*np.pi*mid(45)*tt),400)*np.minimum(1,tt*2)*np.exp(-tt*0.4)*0.25,t)
        t+=bt;k+=1
def m_musicbox(b,t0,t1):
    bt=60/117/2;ch=[57,53,52,57];mel=[69,0,72,71,0,68,0,64,69,0,72,74,0,75,74,0];t=t0;i=0
    while t<t1-0.02:
        c=ch[(i//8)%4]
        if i%8==0:n=int(min(bt*8.2,t1-t+0.3)*SR);tt=np.arange(n)/SR;put(b,lp(np.sin(2*np.pi*mid(c-24)*tt)+np.sin(2*np.pi*mid(c-12)*tt),700)/2*env(n,0.3,0.4),t,0.5)
        if mel[i%16]:m=int(1.2*SR);tt=np.arange(m)/SR;f=mid(mel[i%16]+12);put(b,(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*6))*np.exp(-tt*2.8),t,0.3)
        t+=bt;i+=1
MUS={'horror':m_horror,'beat':m_beat,'epic':m_epic,'musicbox':m_musicbox}
# sfx
SFXF={}
def sfxfile(k):
    import glob,random as R
    fs=sorted(glob.glob(os.environ.get('BT_ASSETS','/home/claude/assets')+f'/sfx/{k}*.mp3'))
    if not fs:return None
    p=fs[R.randrange(len(fs))]
    if p not in SFXF:
        tw=f'{AUD}/_sfx_{os.path.basename(p)}.wav';run(['ffmpeg','-v','error','-y','-i',p,'-ar',str(SR),'-ac','1',tw]);x,_=sf.read(tw);SFXF[p]=x/(np.max(np.abs(x))+1e-9)
    return SFXF[p]
def X(b,k,t,d=1.0):
    g=1.0
    if ':' in k:k,g=k.split(':');g=float(g)
    if k not in ('gunshot','machinegun','glass','engine'):   # real downloaded files first (sfx/<k>*.mp3, sfx/army/<k>_N.mp3, e.g. radio_squelch, helicopter, train_pass)
        x=sfxfile(k) if '/' in k else (sfxfile('army/'+k+'_') if os.path.isdir(os.environ.get('BT_ASSETS','/home/claude/assets')+'/sfx/army') else None)
        if x is not None:
            n=min(len(x),int(max(d,0.3)*SR));x=x[:n].copy();fo=min(n,int(0.25*SR));x[n-fo:]*=np.linspace(1,0,fo);put(b,x,t,0.6*g);return
    x=sfxfile(k) if k in ('gunshot','machinegun','glass','engine') else None
    if x is not None:
        if k=='engine':x=x[:int(d*SR)]*np.minimum(1,np.arange(min(len(x),int(d*SR)))/(0.4*SR))
        put(b,x,t,{'gunshot':1.0,'machinegun':0.9,'glass':0.7,'engine':0.5}[k]);return
    if k=='groan':
        m=int(1.1*SR);tt=np.arange(m)/SR;f0=np.linspace(95,70,m)+6*np.sin(2*np.pi*5*tt)
        w=np.sign(np.sin(2*np.pi*np.cumsum(f0)/SR))*0.5+0.3*rng.standard_normal(m);put(b,lp(w,700)*env(m,0.15,0.4),t,0.45)
    elif k=='boom':m=int(1.2*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(80,28,m)*tt)*np.exp(-tt*3)+lp(rng.standard_normal(m),400)*np.exp(-tt*5),t,0.9)
    elif k=='whoosh':m=int(0.35*SR);put(b,lp(hp(rng.standard_normal(m),600),3000)*np.sin(np.linspace(0,np.pi,m))**2,t,0.3)
    elif k=='steps':
        for q in np.arange(t,t+d,0.2):m=int(0.05*SR);put(b,lp(rng.standard_normal(m),800)*env(m,0.002,0.04),q,0.5)
    elif k=='thud':m=int(0.5*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(110,40,m)*tt)*np.exp(-tt*9)+lp(rng.standard_normal(m),500)*np.exp(-tt*12)*0.7,t,0.9)
    elif k=='clang':
        m=int(1.1*SR);tt=np.arange(m)/SR;x=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*dd) for f,dd in((1870,5),(2960,7),(4310,9),(830,4)))/4
        put(b,x+hp(rng.standard_normal(m),3000)*np.exp(-tt*40),t,0.9)
    elif k=='scratch':m=int(0.4*SR);put(b,hp(rng.standard_normal(m),900)*np.sin(np.cumsum(np.linspace(900,60,m))/SR*6)*env(m,0.005,0.1),t,0.5)
    elif k=='rumble':m=int(d*SR);tt=np.arange(m)/SR;put(b,lp(rng.standard_normal(m),160)*(0.6+0.4*np.sin(2*np.pi*6*tt))*np.minimum(1,tt*2)*np.minimum(1,(d-tt)*2),t,0.6)
    elif k=='wind':m=int(d*SR);tt=np.arange(m)/SR;put(b,lp(hp(rng.standard_normal(m),200),900)*(0.6+0.4*np.sin(2*np.pi*0.25*tt)),t,0.25)
    elif k=='sparks':
        for q in range(6):put(b,tone(2400+q*500,0.15,25),t+q*0.03,0.15)
    elif k=='pop':put(b,tone(700,0.09,20),t,0.5)
    elif k=='heartbeat':
        for q in(0,0.22):m=int(0.14*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(90,45,m)*tt)*np.exp(-tt*14),t+q,1.0)
    elif k=='bell':
        m=int(3.0*SR);tt=np.arange(m)/SR;x=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*dd) for f,a,dd in((220,1,0.9),(440*1.19,0.5,1.4),(660*1.02,0.35,2),(1108,0.2,3)))
        put(b,x/2,t,0.8)
    elif k=='laugh':  # 'ha-ha-ha' formant bursts
        for q in range(5):
            m=int(0.13*SR);tt=np.arange(m)/SR;f0=180-q*8;src=np.sign(np.sin(2*np.pi*f0*tt))+0.3*rng.standard_normal(m)
            v=lp(hp(src,500),1400)*np.sin(np.linspace(0,np.pi,m))**0.6;put(b,v,t+q*0.17,0.5)
    elif k=='zlaugh':
        for q in range(4):
            m=int(0.2*SR);tt=np.arange(m)/SR;f0=95-q*4;src=np.sign(np.sin(2*np.pi*f0*tt))+0.5*rng.standard_normal(m)
            v=lp(src,800)*np.sin(np.linspace(0,np.pi,m));put(b,v,t+q*0.24,0.5)
    elif k=='buzz':m=int(d*SR);tt=np.arange(m)/SR;put(b,hp(np.sign(np.sin(2*np.pi*120*tt)),2000)*(rng.random(m)<0.0+1)*(0.5+0.5*np.sign(np.sin(2*np.pi*7*tt))),t,0.06)
    elif k=='gunshot':
        m=int(1.6*SR);tt=np.arange(m)/SR;crack=hp(rng.standard_normal(m),1200)*np.exp(-tt*60);body=lp(rng.standard_normal(m),900)*np.exp(-tt*14);low=np.sin(2*np.pi*np.linspace(90,35,m)*tt)*np.exp(-tt*10)
        tail=lp(rng.standard_normal(m),500)*np.exp(-tt*2.2)*0.18;x=crack*1.2+body+low*0.9+tail;put(b,x,t,1.0);put(b,lp(x,700)*0.35,t+0.18,1.0)
    elif k=='glass':
        m=int(1.2*SR);tt=np.arange(m)/SR;x=hp(rng.standard_normal(m),2500)*np.exp(-tt*9)
        for q in range(18):x+=np.sin(2*np.pi*rng.uniform(2500,7000)*tt)*np.exp(-np.maximum(0,tt-rng.uniform(0,0.4))*25)*(tt>rng.uniform(0,0.4))*0.25
        put(b,x,t,0.7)
    elif k=='engine':m=int(d*SR);tt=np.arange(m)/SR;f=38+6*np.sin(2*np.pi*0.3*tt);w=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR));put(b,lp(w*0.6+rng.standard_normal(m)*0.3,260)*np.minimum(1,tt/0.8)*np.minimum(1,(d-tt)*2),t,0.5)
    elif k=='knock':
        for q in(0,0.32):mm=int(0.18*SR);tt=np.arange(mm)/SR;put(b,lp(rng.standard_normal(mm),700)*np.exp(-tt*35)+np.sin(2*np.pi*140*tt)*np.exp(-tt*30),t+q,1.0)
    elif k=='powerdown':m=int(1.2*SR);tt=np.arange(m)/SR;f=np.linspace(220,30,m);put(b,lp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),1200)*np.exp(-tt*1.5)*0.6+hp(rng.standard_normal(m),2000)*np.exp(-tt*30)*0.4,t,0.7)
    elif k=='phonedie':
        for q,f in enumerate((880,660,440)):m=int(0.16*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*f*tt)*env(m,0.005,0.05),t+q*0.18,0.35)
    elif k=='sob':
        for q in range(4):
            m=int(0.35*SR);tt=np.arange(m)/SR;f0=np.linspace(260,190,m)*(1+0.04*np.sin(2*np.pi*9*tt));w=np.sign(np.sin(2*np.pi*np.cumsum(f0)/SR))*0.4+0.6*rng.standard_normal(m)
            put(b,lp(hp(w,250),1600)*np.sin(np.linspace(0,np.pi,m))**1.5,t+q*0.42+rng.uniform(0,0.1),0.35)
    elif k=='hum':
        n=int(d*SR);tt=np.arange(n)/SR;mel=[57,60,62,64,62,60,57,55];f=np.array([mid(mel[int(x/0.6)%8]) for x in tt]);w=np.sin(2*np.pi*np.cumsum(f)/SR)+0.4*np.sin(4*np.pi*np.cumsum(f)/SR)
        put(b,lp(w,900)*env(n,0.2,0.4)*0.5,t,0.5)
    elif k=='door':m=int(0.6*SR);tt=np.arange(m)/SR;put(b,np.sin(2*np.pi*np.linspace(90,50,m)*tt)*np.exp(-tt*12)+lp(rng.standard_normal(m),600)*np.exp(-tt*20),t,0.8)
    elif k=='riser':m=int(1.0*SR);put(b,hp(rng.standard_normal(m),1500)*np.linspace(0,1,m)**2,t,0.3)
def mix(D,T,DUR):
    N=int((DUR+1)*SR);mus=np.zeros(N);sfx=np.zeros(N);vo=np.zeros(N)
    modes=[S.get('music','horror')]*len(SH)
    for c in S.get('musicChanges',[]):
        for i in range(c['shot'],len(SH)):modes[i]=c['music']
    if S.get('musicFile'):
        mp=os.path.join(W,S['musicFile']);tw=f'{AUD}/_m.wav';run(['ffmpeg','-v','error','-y','-i',mp,'-ar',str(SR),'-ac','1',tw])
        m,_=sf.read(tw);m=m/(np.max(np.abs(m))+1e-9);m=m[int(S.get('musicStart',0)*SR):];mus[:]=np.tile(m,int(N/len(m))+1)[:N]*0.8
    else:
        i=0
        while i<len(SH):
            j=i
            while j<len(SH) and modes[j]==modes[i] and not SH[j].get('silence'):j+=1
            if j==i:i+=1;continue
            if str(modes[i]).startswith('file:'):
                mp=modes[i][5:];mp=mp if os.path.isabs(mp) else os.path.join(os.environ.get('BT_ASSETS','/home/claude/assets'),mp)
                tw=f'{AUD}/_mf.wav';run(['ffmpeg','-v','error','-y','-i',mp,'-ar',str(SR),'-ac','1',tw]);m,_=sf.read(tw);m=m/(np.max(np.abs(m))+1e-9)
                n=int((T[j]-T[i])*SR);seg=np.tile(m,n//len(m)+1)[:n]*env(n,0.05,0.4)*0.9;put(mus,seg,T[i]);i=j;continue
            f=MUS.get(modes[i]);
            if f:f(mus,T[i],T[j])
            i=j
    for i,s in enumerate(SH):  # silence = cut music hard for that shot
        if s.get('silence'):mus[int(T[i]*SR):int(T[i+1]*SR)]=0
    # sfx: explicit + auto
    for i,s in enumerate(SH):
        for x in s.get('sfx',[]):
            k,_,o=x.partition('@');X(sfx,k,T[i]+(float(o) if o else 0.05),D[i])
        for c in s.get('chars',[]):
            p=c.get('pose','')
            if p=='run':X(sfx,'steps',T[i],min(D[i],2.5))
        for f in s.get('fx',[]):
            if f['type']=='sparks':X(sfx,'clang',T[i]+f.get('t',0));X(sfx,'sparks',T[i]+f.get('t',0))
            if f['type']=='flash':X(sfx,'boom',T[i]+f.get('t',0))
            if f['type']=='muzzle':
                for q in f['times']:X(sfx,'gunshot',T[i]+q/s.get('slow',1.0))
            if f['type']=='impact':
                for q in f['times']:X(sfx,'glass' if f.get('glass') else 'clang',T[i]+q/s.get('slow',1.0))
    if S.get('look')=='horror' or S.get('wind'):X(sfx,'wind',0,DUR)
    for i,s in enumerate(SH):
        p=f'{AUD}/s{i:02d}.wav'
        if s.get('line') and os.path.exists(p):
            x,sr=sf.read(p)
            if x.ndim>1:x=x.mean(1)
            x=resample_poly(x,SR,sr);x=x/(np.max(np.abs(x))+1e-9)*0.85
            if s.get('radio'):   # voice heard over the radio / walkie-talkie
                x=hp(lp(x,3400),300);x=np.tanh(x*3.0)/np.tanh(3.0);x+=0.012*hp(rng.standard_normal(len(x)),2000);x=x/(np.max(np.abs(x))+1e-9)*0.8
                X(sfx,'radio_squelch',T[i]-0.02,0.4);X(sfx,'radio_squelch',T[i]+0.05+len(x)/SR,0.4)
            put(vo,x,T[i]+0.05)
    e=lp(np.abs(vo),6);duck=1-0.5*np.clip(e/0.12,0,1)
    out=vo+mus*S.get('musicVol',0.32)*duck+sfx*S.get('sfxVol',0.32);out=out[:int(DUR*SR)]
    out=np.tanh(out*1.2);out=out/(np.max(np.abs(out))+1e-9)*0.84   # peak ~ -1.5 dB
    f=np.ones(len(out));nf=int(S.get('fadeOut',0.4)*SR);f[-nf:]=np.linspace(1,0,nf);out*=f
    sf.write(f'{W}/mix.wav',np.stack([out,out],1),SR)

# ---------------- captions ----------------
def ts(t):return f'0:{int(t//60):02d}:{t%60:05.2f}'
def ass(D,T,DUR):
    L=['[Script Info]','ScriptType: v4.00+',f'PlayResX: {FW}',f'PlayResY: {FH}','ScaledBorderAndShadow: yes','','[V4+ Styles]',
    'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
    'Style: W,Poppins,190,&H0000E1FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,10,4,5,40,40,0,1',
    'Style: T,Poppins,140,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,2,0,1,9,2,5,40,40,0,1',
    'Style: B,Poppins,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H000020D0,-1,0,0,0,100,100,0,0,3,18,0,7,40,40,0,1',
    'Style: C,Poppins,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,9,3,5,40,40,0,1',
    'Style: R,Poppins,92,&H00FFFFFF,&H00FFFFFF,&H00202020,&H8A000000,-1,0,0,0,100,100,0,0,1,2.5,4,5,40,40,0,1',
    'Style: P,Poppins,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5,2.5,5,40,40,0,1',
    'Style: Q,Poppins,34,&H00E8E8E8,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,2,1,4,40,40,0,1',
    'Style: H,Poppins,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,0,8,40,40,60,1','','[Events]',
    'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    cy=S.get('capY',CAPD);hc=S.get('hotColor','&H004A4AFF&');CLEAN=S.get('capStyle')=='clean'
    for i,s in enumerate(SH):
        if not s.get('line') or s.get('caption') is False:continue
        cy=s.get('capY',S.get('capY',CAPD))   # per-shot caption height (keep it off the faces)
        dd=clip(i) or D[i]*0.8;ws=s['line'].split();tot=sum(len(w)+2 for w in ws);t=T[i]+0.05
        hot={h.lower() for h in s.get('hot',[])}
        for j,w in enumerate(ws):
            d=dd*(len(w)+2)/tot;e=min(T[i+1],t+d+(0.3 if j==len(ws)-1 else 0));ww=w.strip('.,!?;:"').lower()
            if S.get('capStyle')=='ref':   # Dec 9 reference (levels world + army): hard swap per word, small, thin outline, soft shadow, as spoken
                c=hc if (ww in hot and S.get('hotColor')) else '&H00FFFFFF&'
                txt=w.strip('.,;:"');yy=s.get('capY',S.get('capY',CAPD-10))
                L.append(f'Dialogue: 1,{ts(t)},{ts(e)},R,,0,0,0,,{{\\pos({CX},{yy})\\c{c}\\blur0.6}}{txt}');t+=d;continue
            if CLEAN:   # reference look: one word, white, as spoken, small pop
                c=hc if (ww in hot and S.get('hotColor')) else '&H00FFFFFF&';txt=w.strip('.,;:"')
                L.append(f'Dialogue: 1,{ts(t)},{ts(e)},C,,0,0,0,,{{\\pos({CX},{cy})\\c{c}\\fscx88\\fscy88\\t(0,70,\\fscx100\\fscy100)}}{txt}');t+=d;continue
            c=hc if ww in hot else '&H0000E1FF&'
            txt=w.strip('.,;:"').upper()
            L.append(f'Dialogue: 1,{ts(t)},{ts(e)},W,,0,0,0,,{{\\pos({CX},{cy})\\c{c}\\fscx70\\fscy70\\t(0,90,\\fscx100\\fscy100)}}{txt}');t+=d
    for i,s in enumerate(SH):
        if s.get('text'):L.append(f'Dialogue: 2,{ts(T[i]+0.1)},{ts(T[i+1]-0.05)},T,,0,0,0,,{{\\pos({CX},{TOPY})\\c&H2A2AE8&\\fscx40\\fscy40\\t(0,180,\\fscx100\\fscy100)}}{s["text"]}')
        if s.get('badge'):L.append(f'Dialogue: 2,{ts(T[i]+0.4)},{ts(T[i+1])},B,,0,0,0,,{{\\pos(70,150)\\c&H3030FF&}}{s["badge"]}')
    if S.get('header'):L.append(f'Dialogue: 0,{ts(0)},{ts(DUR)},H,,0,0,0,,{S["header"]}')
    pv=S.get('povText')   # Dec 11 POV Shorts: 2-line hook fixed on top the whole video; 'hot' words turn red at hotAt; 'pov' word yellow
    if pv:
        y=pv.get('y',TOPY);hot=[w.lower() for w in pv.get('hot',[])];ha=pv.get('hotAt',DUR)
        def fmt(on):
            out=[]
            for li in pv['lines']:
                ws=[]
                for w_ in li.split(' '):
                    c='&H0AD6FF&' if w_.rstrip(':').upper()=='POV' else ('&H3A3AEE&' if on and w_.lower().strip(',.!?') in hot else '&HFFFFFF&')
                    ws.append('{\\c'+c+'}'+w_)
                out.append(' '.join(ws))
            return '\\N'.join(out)
        L.append(f'Dialogue: 1,{ts(0)},{ts(ha)},P,,0,0,0,,{{\\pos({CX},{y})}}'+fmt(False))
        L.append(f'Dialogue: 1,{ts(ha)},{ts(DUR)},P,,0,0,0,,{{\\pos({CX},{y})}}'+fmt(True))
        if pv.get('handle'):L.append(f'Dialogue: 1,{ts(0)},{ts(DUR)},Q,,0,0,0,,{{\\pos(80,{y-112})}}'+pv['handle'])
    for i,s in enumerate(SH):   # Dec 17 (YourNoobDude refs): speaker/segment label, big bold white, LEFT aligned at ~23% height, cut with the shot
        lb=s.get('label')
        if lb:L.append(f'Dialogue: 3,{ts(T[i])},{ts(T[i+1])},P,,0,0,0,,{{\\an7\\pos({int(FW*0.06)},{int(FH*0.205)})\\fs{int(FW*0.085)}\\bord5\\shad3}}'+lb)
    open(f'{W}/cap.ass','w').write('\n'.join(L))
GLOW='split[ga][gb];[gb]curves=all=0/0 0.72/0 1/1,gblur=sigma=16[gc];[ga][gc]blend=all_mode=screen:all_opacity=0.45'   # bloom on lamps, neon, muzzle flashes
GRADE={'horror':'eq=saturation=0.74:contrast=1.15:gamma=1.03,colorbalance=bs=0.08:gs=0.03:rs=-0.05:rh=0.03,'+GLOW+',vignette=PI/4.6,noise=alls=4:allf=t',
       'night':'eq=saturation=0.85:contrast=1.1:gamma=1.02,colorbalance=bs=0.1:rs=-0.04,'+GLOW+',vignette=PI/4.8',
       'mafia':'eq=saturation=0.8:contrast=1.16:gamma=1.0,colorbalance=rs=0.05:gs=0.01:bs=-0.03:rh=0.04:bh=-0.03,'+GLOW+',vignette=PI/4.6,noise=alls=3:allf=t',
       'sunset':'colorbalance=rs=0.12:gs=0.02:bs=-0.12:rm=0.1:bm=-0.08,eq=saturation=1.15:gamma=0.97,'+GLOW+',vignette=PI/5',
       'day':'eq=saturation=1.1:contrast=1.07,vignette=PI/5.5','none':'null',
       'winter_night':'eq=saturation=1.18:contrast=1.07:gamma=1.06,colorbalance=bs=0.0:rh=0.05:gh=0.02:rm=0.03,'+GLOW.replace('0.45','0.35')+',vignette=PI/5',
       'winter_day':'eq=saturation=1.12:contrast=1.05,colorbalance=bs=0.03,vignette=PI/6',
       'rail_night':'eq=saturation=0.95:contrast=1.1:gamma=1.05,colorbalance=bs=0.06:rh=0.05:gh=0.02,'+GLOW.replace('0.45','0.4')+',vignette=PI/4.8',
       'rail_dawn':'eq=saturation=1.05:contrast=1.06:gamma=1.03,colorbalance=bs=0.05:rh=0.04,'+GLOW.replace('0.45','0.3')+',vignette=PI/5.5',
       # Dec 10 (user: 'zyada dark, andhera andhera'): bright, saturated teal-orange film looks like the big Roblox story channels
       'army_golden':'eq=saturation=1.22:contrast=1.08:brightness=0.0:gamma=1.0,colorbalance=rs=-0.03:bs=0.05:rh=0.07:gh=0.03:bh=-0.04,'+GLOW.replace('0.45','0.28')+',vignette=PI/6.5',
       'tiny_day':'eq=saturation=1.2:contrast=1.06:brightness=0.02:gamma=1.03,colorbalance=rh=0.04:gh=0.015:bs=0.03,'+GLOW.replace('0.45','0.25')+',vignette=PI/6.5',
       'army_day':'eq=saturation=1.28:contrast=1.05:brightness=0.03:gamma=1.04,colorbalance=bs=0.04:rh=0.04:bh=-0.02,'+GLOW.replace('0.45','0.2')+',vignette=PI/7',
       # Dec 11 POV Shorts: cold rainy blues -> warm golden flip (reference @rostoryofficial)
       'pov_cold':'eq=saturation=0.82:contrast=1.06:brightness=0.01:gamma=1.06,colorbalance=bs=0.09:bm=0.05:rh=-0.03,'+GLOW.replace('0.45','0.3')+',vignette=PI/5.5',
       'pov_warm':'eq=saturation=1.26:contrast=1.06:brightness=0.03:gamma=1.04,colorbalance=rs=0.02:rh=0.08:gh=0.04:bh=-0.05:bs=-0.02,'+GLOW.replace('0.45','0.38')+',vignette=PI/6.5',
       # Dec 16 long videos: the POV warm scheme outdoors (bright sun / golden dawn)
       'pov_sun':'eq=saturation=1.24:contrast=1.06:brightness=0.03:gamma=1.04,colorbalance=rs=0.015:rh=0.06:gh=0.03:bh=-0.04:bs=0.02,'+GLOW.replace('0.45','0.3')+',vignette=PI/6.5',
       'jungle_day':'eq=saturation=1.28:contrast=1.07:brightness=0.03:gamma=1.05,colorbalance=rs=0.01:rh=0.05:gm=0.02:gh=0.02:bh=-0.04,'+GLOW.replace('0.45','0.3')+',vignette=PI/6.5',
       'jungle_dawn':'eq=saturation=1.26:contrast=1.06:brightness=0.03:gamma=1.05,colorbalance=rs=0.03:rh=0.09:gh=0.04:bh=-0.06:bs=0.03,'+GLOW.replace('0.45','0.38')+',vignette=PI/6.5',
       'jungle_storm':'eq=saturation=1.12:contrast=1.08:brightness=0.04:gamma=1.08,colorbalance=bs=0.04:bm=0.03:rh=-0.01,vignette=PI/6',
       'pov_dawn':'eq=saturation=1.26:contrast=1.06:brightness=0.03:gamma=1.05,colorbalance=rs=0.03:rh=0.09:gh=0.04:bh=-0.06:bs=0.03,'+GLOW.replace('0.45','0.38')+',vignette=PI/6.5',
       'army_blue':'eq=saturation=1.15:contrast=1.06:brightness=0.035:gamma=1.14,colorbalance=bs=0.07:rh=0.04,'+GLOW.replace('0.45','0.35')+',vignette=PI/6'}
_PREP=[False]
def _anchor(o,sh,t,D):
    """'on': '<char id>' -> screen x,y of a point above that character's head (same camera math as bt_check)"""
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    import bt_cam,bt_orient as O
    if not _PREP[0]:S.setdefault('_work',W);bt_cam.prepare(S);_PREP[0]=True
    if isinstance(o['on'],list):x,y,z=o['on']   # a world point (a clue on the ground, a bomb)
    else:
        e=next((c for c in sh.get('chars',[]) if c.get('id')==o['on']),None)
        if not e:return None
        x,y,*_=O.travel(e,t*sh.get('slow',1.0));z=o.get('z',6.6 if o['type']=='alert' else 3.6)
    p,l=O.cam_at(sh['cam'],max(0,min(1,t/max(D,0.01))))
    pr=O.project(p,l,sh['cam'].get('lens',30),[x,y,z])
    if not pr:return None
    return (pr[0]+1)/2,(1-pr[1])/2
def overlays(im,ov,t,sh=None,D=1.0):
    """Dec 10 (reference study): bold graphic storytelling on top of the frame. x,y = 0..1 of the frame.
    alert   {t,dur,x,y}      red '!' that pops above a head (someone NOTICES)
    xmark   {t,dur,x,y,r}    red scribbled X drawn on (dead / wrong / crossed out)
    redcard {t,dur}          red frame with the scene as a black silhouette (a kill / shock beat, 2-5 frames)
    ring    {t,dur,x,y,r}    red circle that draws on (look here)
    arrow   {t,dur,x,y,dx,dy} red arrow pointing at x,y from the direction dx,dy"""
    from PIL import Image,ImageDraw,ImageFont
    w,h=im.size;dr=ImageDraw.Draw(im);q=min(w,h)/1080
    for o in ov:
        u=t-o.get('t',0);D=o.get('dur',0.8)
        if u<0 or u>D:continue
        if o.get('on') and sh is not None:
            a=_anchor(o,sh,t,D)
            if a:o=dict(o,x=a[0],y=a[1])
        x,y=o.get('x',0.5)*w,o.get('y',0.4)*h;ty=o['type']
        if ty=='alert':
            k=min(1,u/0.12);s=(1.35-0.35*k)*q*o.get('s',1.0);bob=math.sin(u*9)*6*q
            f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',int(320*s))
            dr.text((x,y+bob),'!',font=f,fill=(235,25,30),anchor='mm',stroke_width=int(10*s),stroke_fill=(255,255,255))
        elif ty in ('xmark','ring'):
            r=o.get('r',0.12)*w;k=min(1,u/0.25);lw=int(16*q)
            if ty=='ring':dr.arc([x-r,y-r,x+r,y+r],-90,-90+360*k,fill=(235,30,30),width=lw);continue
            for a,(p0,p1) in enumerate((((-1,-1),(1,1)),((1,-1),(-1,1)))):
                kk=max(0,min(1,k*2-a))
                if kk<=0:continue
                xa,ya=x+p0[0]*r,y+p0[1]*r;xb,yb=xa+(p1[0]-p0[0])*r*kk,ya+(p1[1]-p0[1])*r*kk
                dr.line([(xa,ya),(xb,yb)],fill=(225,25,30),width=lw);dr.line([(xa+lw*0.4,ya+lw*0.6),(xb+lw*0.4,yb+lw*0.6)],fill=(190,10,20),width=max(2,lw//2))
        elif ty=='redcard':
            from PIL import ImageFilter
            g=im.convert('L').filter(ImageFilter.GaussianBlur(3*q)).point(lambda v:255 if v>o.get('thr',105) else 0).filter(ImageFilter.ModeFilter(7))
            card=Image.new('RGB',im.size,(215,20,24));card.paste((10,8,8),(0,0),Image.eval(g,lambda v:255-v));im=card;dr=ImageDraw.Draw(im)
        elif ty=='title':   # thumb-stopping hook text in the first second: big, bold, pops in, slight shake
            k=min(1,u/0.14);sc=(1.25-0.25*k)*q*o.get('s',1.0);jx=math.sin(u*31)*4*q*(1-k)
            lines=o.get('text','').split('|');fs_=int(o.get('size',120)*sc)
            while fs_>30:
                f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',fs_)
                if max(dr.textlength(l,font=f) for l in lines)<=w*0.9:break
                fs_=int(fs_*0.92)
            sc=sc*fs_/max(1,int(o.get('size',120)*sc))
            for j,line in enumerate(lines):
                col=tuple(o.get('color',[255,214,10])) if j==0 else (255,255,255)
                dr.text((w/2+jx,y+j*o.get('size',120)*1.1*sc),line,font=f,fill=col,anchor='mm',stroke_width=int(12*sc),stroke_fill=(0,0,0))
        elif ty=='arrow':
            dx,dy=o.get('dx',-1),o.get('dy',-1);L=math.hypot(dx,dy) or 1;dx,dy=dx/L,dy/L;ln=0.16*w*min(1,u/0.15)
            xa,ya=x+dx*(ln+30*q),y+dy*(ln+30*q);xb,yb=x+dx*30*q,y+dy*30*q;lw=int(18*q)
            dr.line([(xa,ya),(xb,yb)],fill=(235,30,30),width=lw);px,py=-dy,dx
            dr.polygon([(x,y),(xb+px*40*q+dx*20*q,yb+py*40*q+dy*20*q),(xb-px*40*q+dx*20*q,yb-py*40*q+dy*20*q)],fill=(235,30,30))
    return im

def prep(i,FR,pat,fps,n):
    """freeze-frame callout + white flash done on the frames themselves (keeps shot timing). returns (dir, pattern)."""
    sh=SH[i];fz=sh.get('freeze');fl=[f['t'] for f in sh.get('fx',[]) if f['type']=='flash'];ov=sh.get('overlays',[])
    fin=sh.get('flashIn');fout=sh.get('flashOut')   # Dec 17 (YourNoobDude ref): white-flash transition for a jump in time/mind (flashback in/out)
    if not fz and not fl and not ov and not fin and not fout:return FR,pat
    from PIL import Image,ImageDraw,ImageFont
    d=os.path.join(W,'pf',f'{i:02d}');os.makedirs(d,exist_ok=True);src=lambda k:os.path.join(FR,pat%(i,k)) if pat.count('%')==2 else os.path.join(FR,pat%k)
    ks=sorted(int(x.split('_')[-1][:4]) for x in os.listdir(FR) if x.startswith(f's{i:02d}_'));last=ks[-1] if ks else 0
    a=round(fz['t']*fps) if fz else -1;m=round(fz.get('dur',0.6)*fps) if fz else 0
    for k in range(n):
        sk=min(a,last) if (fz and a<=k<a+m) else min(k,last)
        im=Image.open(src(sk)).convert('RGB')
        if fz and a<=k<a+m:
            j=k-a;z=1+0.08*j/max(1,m-1);w,h=im.size;cw,ch=int(w/z),int(h/z);q_=w/S.get('size',[w])[0]   # cx/cy/r are written in story 'size' pixels; scale them to the real frame (1080 on GPU)
            cx,cy=int(fz.get('cx',S.get('size',[w])[0]//2)*q_),int(fz.get('cy',S.get('size',[w,h])[1]//2)*q_)
            x0=max(0,min(w-cw,cx-cw//2));y0=max(0,min(h-ch,cy-ch//2));im=im.crop((x0,y0,x0+cw,y0+ch)).resize((w,h),Image.LANCZOS)
            im=Image.blend(im,Image.new('RGB',im.size,(0,0,0)),0.25) if j>0 else Image.blend(im,Image.new('RGB',im.size,(255,255,255)),0.6)
            dr=ImageDraw.Draw(im);r=fz.get('r',95)*q_;px=(cx-x0)*w/cw;py=(cy-y0)*h/ch
            dr.ellipse([px-r,py-r,px+r,py+r],outline=(235,30,30),width=max(9,int(9*q_)))
            f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',int(fz.get('size',64)*q_));ly=py+r+50*q_ if py<h*0.55 else py-r-60*q_
            dr.text((w/2,ly),fz.get('label','!?'),font=f,fill=(255,40,40),anchor='mm',stroke_width=6,stroke_fill=(255,255,255))
        for t in fl:
            q=k-round(t*fps)
            if 0<=q<3:im=Image.blend(im,Image.new('RGB',im.size,(255,255,255)),[0.85,0.5,0.2][q])
        a_=0.0;tt=k/fps;dd=n/fps
        if fout and tt>dd-0.24:a_=max(a_,min(1,(tt-(dd-0.24))/0.18)**1.6)
        if fin and tt<0.34:a_=max(a_,1.0 if tt<0.06 else max(0,1-(tt-0.06)/0.28)**1.4)
        if a_>0:
            from PIL import ImageEnhance
            im=ImageEnhance.Brightness(im).enhance(1+0.6*a_);im=Image.blend(im,Image.new('RGB',im.size,(255,255,255)),a_)
        if ov:im=overlays(im,ov,k/fps,sh,n/fps)
        im.save(os.path.join(d,f'{k:04d}.png'))
    return d,'%04d.png'

def final():
    D=json.load(open(f'{W}/durs.json')) if os.path.exists(f'{W}/durs.json') else durs()
    T=[0]
    for d in D:T.append(T[-1]+d)
    DUR=T[-1];fps=S.get('fps',12);FR=os.path.join(W,opt('--frames','fr'));pat=opt('--pattern','s%02d_%04d.jpg' if os.environ.get('BT_EXT')=='jpg' else 's%02d_%04d.png')
    mix(D,T,DUR)
    if '--music-only' in A:ass(D,T,DUR);print('mix.wav + cap.ass',DUR);return   # Dec 17: animatics need the captions too
    ass(D,T,DUR);lst=open(f'{W}/vl.txt','w')
    for i,d in enumerate(D):
        n=round(d*fps);g=GRADE.get(SH[i].get('look',S.get('look','day')),'null')
        fd,fp=prep(i,FR,pat,fps,n);ip=os.path.join(fd,fp.replace('%02d',f'{i:02d}').replace('%d',str(i)) if fd==FR else fp)
        if SH[i].get('bino'):   # binocular POV: two round lenses, black outside (army inserts)
            m="lt(hypot(X-W*0.31,Y-H*0.5),W*0.3)+lt(hypot(X-W*0.69,Y-H*0.5),W*0.3)"
            g=f"format=yuv444p,geq=lum='lum(X,Y)*gt({m},0)':cb='128+(cb(X,Y)-128)*gt({m},0)':cr='128+(cr(X,Y)-128)*gt({m},0)',"+g
        if SH[i].get('dipin'):g+=',fade=in:st=0:d=0.3'
        if SH[i].get('dipout'):g+=f',fade=out:st={max(0,d-0.35):.2f}:d=0.35'
        run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-start_number','0','-i',ip,
             '-vf',f'trim=end_frame={n},setpts=PTS-STARTPTS,{g},fps=30,scale={FW}:{FH}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2','-t',f'{d:.3f}',
             '-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',f'{W}/v{i:02d}.mp4'])
        lst.write(f"file '{W}/v{i:02d}.mp4'\n")
    lst.close()
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{W}/vl.txt','-c','copy',f'{W}/raw.mp4'])
    out=f'{W}/{S.get("slug","out")}.mp4'
    AF=['-af',f'loudnorm=I={S["lufs"]}:TP=-1:LRA=7'] if S.get('lufs') else []
    def enc(crf):run(['ffmpeg','-v','error','-y','-i',f'{W}/raw.mp4','-i',f'{W}/mix.wav','-vf','subtitles=cap.ass']+AF+['-map','0:v','-map','1:a','-c:v','libx264','-crf',str(crf),'-preset','medium','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],cwd=W)
    enc(21)
    if os.path.getsize(out)>200e6:enc(26)
    run(['ffmpeg','-v','error','-y','-i',out,'-vf',f'fps=1,scale=180:-1,tile=9x{-(-int(DUR)//9)}','-frames:v','1',f'{W}/chk.jpg'])
    r=subprocess.run(['ffmpeg','-i',out,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    print([l.split('] ')[-1] for l in r.splitlines() if 'max_volume' in l or 'mean_volume' in l]);print('OUT',out,round(DUR,2),'s',round(os.path.getsize(out)/1e6,1),'MB')
if '--split' in A:split(os.path.abspath(opt('--split')))
if '--voicefx' in A:voicefx()
elif '--durs' in A:durs()
elif '--final' in A or '--music-only' in A:final()
else:print(__doc__)
