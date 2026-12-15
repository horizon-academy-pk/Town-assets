import os,json,pathlib,subprocess,wave,urllib.request,numpy as np
ROOT=pathlib.Path(__file__).parent
RATE=48000
BEATS=json.loads((ROOT/'beats.json').read_text())
def ff(*args): subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
def read(p):
    with wave.open(str(p),'rb') as w:
        assert w.getframerate()==RATE and w.getnchannels()==1 and w.getsampwidth()==2
        return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
def write(p,a):
    with wave.open(str(p),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes((np.clip(a,-.98,.98)*32767).astype('<i2').tobytes())
def decode(src,dst,*extra): ff('-i',src,*extra,'-ac',1,'-ar',RATE,'-c:a','pcm_s16le',dst)
def norm(a,p): return a*p/max(.001,float(np.max(np.abs(a))))
mode=os.environ.get('VOICE_MODE','original')
key=os.environ.get('ELEVENLABS_API_KEY','')
if mode=='original' and not key: raise SystemExit('Set repository secret ELEVENLABS_API_KEY to use the original PC Heads voices.')
ids={'vil':'IpjVUnWI9PeQvJQWFqup','cop':'IRHApOXLvnW57QJPQH2P'}
tmp=ROOT/'voice_tmp';tmp.mkdir(exist_ok=True)
mix=np.zeros(60*RATE,np.float32);timeline=[]
for i,(loc,who,line,vex,cex,cam) in enumerate(BEATS):
    raw=tmp/f'{i}.mp3';wav=tmp/f'{i}.wav'
    if mode=='original':
        tag=('[panicking] ' if vex in ('panic','shock') else '[smug] ') if who=='vil' else ('[shouting] ' if i==0 else '[deadpan] ')
        req=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/'+ids[who]+'?output_format=mp3_44100_128',data=json.dumps({'text':tag+line,'model_id':'eleven_v3'}).encode(),headers={'xi-api-key':key,'Content-Type':'application/json','Accept':'audio/mpeg'},method='POST')
        with urllib.request.urlopen(req,timeout=90) as res: raw.write_bytes(res.read())
        decode(raw,wav)
    else:
        src=tmp/f'{i}_raw.wav'
        subprocess.run(['espeak-ng','-v','en-us','-p','75' if who=='vil' else '30','-s','175','-w',str(src),line],check=True)
        decode(src,wav)
    a=read(wav);nz=np.flatnonzero(np.abs(a)>.012)
    if len(nz): a=a[max(0,nz[0]-2400):min(len(a),nz[-1]+4800)]
    if len(a)>3.35*RATE:
        src=tmp/f'{i}_trim.wav';dst=tmp/f'{i}_fast.wav';write(src,a)
        speed=len(a)/(3.35*RATE);filters=[]
        while speed>2: filters.append('atempo=2');speed/=2
        filters.append(f'atempo={max(1,speed):.5f}');decode(src,dst,'-af',','.join(filters));a=read(dst)
    a=norm(a[:int(3.5*RATE)],.76);start=i*4+.18;ix=round(start*RATE);mix[ix:ix+len(a)]+=a
    amp=[]
    for f in range(120):
        k=round((f/30-.18)*RATE);z=a[max(0,k):min(len(a),k+1600)] if k+1600>0 and k<len(a) else []
        amp.append(round(min(1,float(np.sqrt(np.mean(np.square(z))))*7),3) if len(z) else 0)
    timeline.append(dict(loc=loc,who=who,line=line,vex=vex,cex=cex,cam=cam,duration=len(a)/RATE,amp=amp))
music=tmp/'music.wav';ff('-stream_loop','-1','-i',ROOT/'audio/music/sneaky_business.ogg','-t','60','-ac','1','-ar',RATE,'-c:a','pcm_s16le',music)
bed=norm(read(music),.15)[:len(mix)];n=len(bed);duck=np.ones(n,np.float32)
for i,b in enumerate(timeline):
    a=int((4*i+.1)*RATE);z=min(n,int((4*i+.38+b['duration'])*RATE));duck[a:z]=.37
mix[:n]+=bed*duck
for i,name,offset in [(0,'yt_cartoon_metal_thunk_01.wav',0),(4,'yt_cartoon_boing.wav',0),(6,'yt_slide_whistle_rise_and_fall_01.wav',.2),(8,'yt_cartoon_ringing_hit_01.wav',2.3),(11,'record_scratch_stop.wav',0),(14,'synth_sad_trombone.wav',3.0)]:
    p=tmp/'fx.wav';decode(ROOT/'audio/sfx'/name,p);a=norm(read(p),.18);k=int((i*4+offset)*RATE);j=min(len(a),len(mix)-k);mix[k:k+j]+=a[:j]
fade=int(.3*RATE);mix[-fade:]*=np.linspace(1,0,fade);write(ROOT/'audio.wav',mix)
(ROOT/'timeline.json').write_text(json.dumps(timeline))
