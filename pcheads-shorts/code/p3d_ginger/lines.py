import json, subprocess, numpy as np, soundfile as sf
FPS=30; TEMPO=1.22
TXT={'c1':"DROP. THE. ROOF.",'v1':"Wait-wait-wait, I can explain-",'c2':"You ate the roof.",'v2':"I didn't EAT it... I RENOVATED it! It's OPEN-PLAN!",
 'c3':"And the chimney?",'v3':"Santa needs a... SKYLIGHT!",'c4':"You have icing on your face.",'v4':"That's SNOW. It's a winter THEME.",
 'v5':"It was a VIRUS! It ate it from the INSIDE!",'c5':"You're still chewing.",'v6':"...that's the ANTIVIRUS.",'v7':"AGH-",
 'v8':"WAIT... who ate the BACK wall?!",'c6':"...It's open-plan."}
KEY={'c1':['DROP.','ROOF.'],'v1':['explain-'],'c2':['roof.'],'v2':['EAT','RENOVATED','OPEN-PLAN!'],'c3':['chimney?'],'v3':['SKYLIGHT!'],'c4':['icing'],
 'v4':['SNOW.','THEME.'],'v5':['VIRUS!','INSIDE!'],'c5':['chewing.'],'v6':['ANTIVIRUS.'],'v7':['AGH-'],'v8':['BACK','wall?!'],'c6':['open-plan.']}
# word fractions inside a line: (first word start, last end) from ElevenLabs timings
SPAN={'v2':(2.54,9.44),'v3':(10.76,14.447),'v4':(15.063,19.007),'v5':(19.5,23.607),'v8':(28.069,32.269),'c1':(0.464,3.36)}
D={}
for k in TXT:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'el/{k}.wav','-af',f'atempo={TEMPO}','-ac','1','-ar','44100',f'vo/{k}.wav'],check=True)
    a,sr=sf.read(f'vo/{k}.wav'); D[k]=len(a)/sr
T={}; L={}
def say(k,t): L[k]=t; return t+D[k]
e=lambda k: L[k]+D[k]
def at(k,w): s0,s1=SPAN[k]; return L[k]+D[k]*(w-s0)/(s1-s0)
say('c1',0.12); T['freeze1']=at('c1',0.6); T['drop']=e('c1')-0.12
say('v1',e('c1')+0.04); say('c2',e('v1')+0.04)
say('v2',e('c2')+0.06); T['reno']=at('v2',5.0); T['open']=at('v2',7.25); T['gig']=at('v2',8.6)
say('c3',e('v2')+0.05); say('v3',e('c3')+0.04); T['sky']=at('v3',12.85)
say('c4',e('v3')+0.04); say('v4',e('c4')+0.05); T['snow']=at('v4',15.45)
say('v5',e('v4')+0.06); T['virus']=at('v5',20.0); T['inside']=at('v5',22.3)
say('c5',e('v5')+0.05); say('v6',e('c5')+0.04)
T['man']=e('v6')+0.1; say('v7',T['man']+1.35); T['AGH']=L['v7']
say('v8',e('v7')+0.3); T['back']=at('v8',30.8)
T['FB']=e('v8')+0.12; T['bite2']=T['FB']+0.85; say('c6',T['FB']+1.65)
T['FREEZE']=e('c6')+0.35; TOTAL=round(T['FREEZE']+1.7,2)
T['e']={k:e(k) for k in L}
NF=int(TOTAL*FPS); amp={'vil':[0]*NF,'cop':[0]*NF}; out=[]
for k,t in sorted(L.items(),key=lambda x:x[1]):
    a,sr=sf.read(f'vo/{k}.wav'); who='vil' if k[0]=='v' else 'cop'
    for f in range(int(t*FPS), min(NF,int((t+D[k])*FPS)+1)):
        s=int((f/FPS-t)*sr); seg=a[max(0,s):s+sr//FPS]
        if len(seg): amp[who][f]=round(min(1,float(np.sqrt((seg**2).mean()))*7),3)
    out.append(dict(id=k,who=who,t=round(t,3),d=round(D[k],3),txt=TXT[k],key=KEY[k]))
json.dump(dict(lines=out,amp=amp,total=TOTAL,fps=FPS,T=T),open('timeline.json','w'))
print('TOTAL',TOTAL); print({k:round(v,2) for k,v in T.items() if k!='e'}); print({k:round(v,2) for k,v in L.items()})
