import json, subprocess, numpy as np, soundfile as sf
FPS=30; TEMPO=1.15
TXT={'v1':"Untangling Christmas lights? Two minutes. EASY.",'v2':"...okay. Small problem.",'v3':"I'm not wrapped. I'm... DECORATED.",'v4':"NO-NO-NO-WAIT-",
 'v5':"Wait... RGB?! I'm a GAMING PC now!",'v6':"Even better... I'm the TREE this year! Saves MONEY!",'v7':"...that one's the BACKUP.",'v8':"WHO packed these lights last year?!",'v9':"HOW?!",
 'c1':"...Why are you wrapped in lights?",'c2':"Uh huh. So if I plug this in...",'c3':"We HAVE a tree.",'c4':"...Me.",'c5':"Two seconds. EASY."}
KEY={'v1':['EASY.'],'v2':['problem.'],'v3':['DECORATED.'],'v4':['NO-NO-NO-WAIT-'],'v5':['RGB?!','GAMING'],'v6':['TREE','MONEY!'],'v7':['BACKUP.'],'v8':['WHO'],'v9':['HOW?!'],
 'c1':['lights?'],'c2':['plug'],'c3':['HAVE'],'c4':['...Me.'],'c5':['EASY.']}
D={}
for k in TXT:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'el/{k}.wav','-af',f'atempo={TEMPO}','-ac','1','-ar','44100',f'vo/{k}.wav'],check=True)
    a,sr=sf.read(f'vo/{k}.wav'); D[k]=len(a)/sr
T={}; L={}
def say(k,t): L[k]=t; return t+D[k]
e=lambda k: L[k]+D[k]
say('v1',0.1); T['yank']=e('v1')+0.02; T['card']=T['yank']+0.85; T['B']=T['card']+0.85
say('v2',T['B']+0.35); T['C']=e('v2')+0.1; say('c1',T['C']+0.75)
say('v3',e('c1')+0.08); say('c2',e('v3')+0.05); say('v4',e('c2')+0.02)
T['zap']=e('v4')-0.08; say('v5',T['zap']+1.15)
say('v6',e('v5')+0.08); T['star']=L['v6']+D['v6']*0.43
say('c3',e('v6')+0.08); T['tree']=e('c3')-0.2; T['crick']=e('c3')+0.05; T['dots']=T['crick']+0.6
say('v7',T['dots']+0.65); say('v8',e('v7')+0.1); T['sip']=e('v8')+0.05; say('c4',T['sip']+0.35)
say('v9',e('c4')+0.08); T['FB']=e('v9')+0.12; say('c5',T['FB']+0.3); T['slam']=L['c5']+D['c5']*0.55
T['AGH']=e('c5')+0.12; T['FREEZE']=T['AGH']+0.85; TOTAL=round(T["FREEZE"]+1.7,2)
T['e']={k:e(k) for k in L}
NF=int(TOTAL*FPS); amp={'vil':[0]*NF,'cop':[0]*NF}; out=[]
for k,t in sorted(L.items(),key=lambda x:x[1]):
    a,sr=sf.read(f'vo/{k}.wav'); who='vil' if k[0]=='v' else 'cop'
    for f in range(int(t*FPS), min(NF,int((t+D[k])*FPS)+1)):
        s=int((f/FPS-t)*sr); seg=a[max(0,s):s+sr//FPS]
        if len(seg): amp[who][f]=round(min(1,float(np.sqrt((seg**2).mean()))*7),3)
    out.append(dict(id=k,who=who,t=round(t,3),d=round(D[k],3),txt=TXT[k],key=KEY[k],dir='vo'))
json.dump(dict(lines=out,amp=amp,total=TOTAL,fps=FPS,T=T),open('timeline.json','w'))
print('TOTAL',TOTAL); print({k:round(v,2) for k,v in T.items() if k!='e'})
