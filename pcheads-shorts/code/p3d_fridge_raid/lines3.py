import json, subprocess, numpy as np, soundfile as sf
FPS=30; TEMPO=1.1
TXT={'v1':"Okay... everyone's asleep.",'v2':"...nobody heard that.",'v3':"Mission: midnight snack.",'v4':"Hello... gorgeous.",'v5':"Hey.",'v6':"AAAH!",
 'v7':"I was just checking... if the light turns off!",'v8':"I'm... SLEEPWALKING!",'v9':"I'm a computer... I was downloading... DESSERT.",'v10':"You said you checked TWICE!",
 'c1':"Midnight snack?",'c2':"It does. I checked. Twice.",'c3':"Download failed.",'c4':"Yeah. This is three."}
KEY={'v1':['asleep.'],'v2':['heard'],'v3':['snack.'],'v4':['gorgeous.'],'v5':['Hey.'],'v6':['AAAH!'],'v7':['light'],'v8':['SLEEPWALKING!'],'v9':['DESSERT.'],'v10':['TWICE!'],
 'c1':['snack?'],'c2':['Twice.'],'c3':['failed.'],'c4':['three.']}
D={}
for k in TXT:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'el/{k}.wav','-af',f'atempo={TEMPO}','-ac','1','-ar','44100',f'vo3/{k}.wav'],check=True)
    a,sr=sf.read(f'vo3/{k}.wav'); D[k]=len(a)/sr
T={}; L={}
def say(k,t): L[k]=t; return t+D[k]
e=lambda k: L[k]+D[k]
T['A']=0; say('v1',0.12)
T['creak']=e('v1')+0.1; say('v2',T['creak']+0.45)
T['B']=e('v2')+0.3; say('v3',T['B']+0.12)
T['C']=e('v3')+0.05
T['P']=T['C']+0.75; say('v4',T['P']+0.8)
T['D']=e('v4')+0.15; say('v5',T['D']+0.62)
T['E1']=e('v5')+0.3; say('v6',T['E1']+0.08)
T['E']=e('v6')+0.2; say('c1',T['E']+0.08)
T['F']=e('c1')+0.15; say('v7',T['F']+0.05)
T['E2']=e('v7')+0.1; say('c2',T['E2']+0.05)
T['R']=e('c2')+0.05
T['F2']=T['R']+0.6; say('v8',T['F2']+0.03)
T['G']=e('v8')+0.25; T['bonk']=T['G']+1.0
T['card']=T['bonk']+0.85
T['I1']=T['card']+0.9; say('v9',T['I1']+0.15)
T['H']=e('v9')+0.1; say('c3',T['H']+0.05); T['bite']=e('c3')+0.1
T['X']=e('c3')+0.45
T['J']=T['X']+0.7; say('v10',T['J']+0.05)
T['K']=e('v10')+0.1; say('c4',T['K']+0.1)
T['FREEZE']=e('c4')+0.15; TOTAL=round(T['FREEZE']+1.7,2)
T['e']={k:e(k) for k in L}
NF=int(TOTAL*FPS); amp={'vil':[0]*NF,'cop':[0]*NF}; out=[]
for k,t in sorted(L.items(),key=lambda x:x[1]):
    a,sr=sf.read(f'vo3/{k}.wav'); who='vil' if k[0]=='v' else 'cop'
    for f in range(int(t*FPS), min(NF,int((t+D[k])*FPS)+1)):
        s=int((f/FPS-t)*sr); seg=a[max(0,s):s+sr//FPS]
        if len(seg): amp[who][f]=round(min(1,float(np.sqrt((seg**2).mean()))*7),3)
    out.append(dict(id=k,who=who,t=round(t,3),d=round(D[k],3),txt=TXT[k],key=KEY[k],dir='vo3'))
json.dump(dict(lines=out,amp=amp,total=TOTAL,fps=FPS,T=T),open('timeline3.json','w'))
print('TOTAL',TOTAL); print({k:round(v,2) for k,v in T.items() if k!='e'})
