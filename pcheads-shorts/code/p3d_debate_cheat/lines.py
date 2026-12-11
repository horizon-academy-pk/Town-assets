import json, subprocess, os, sys, numpy as np, soundfile as sf
FPS=30; TEMPO=float(os.environ.get('TEMPO','1.0'))
TXT=json.load(open('script.json'))
KEY={'b1':['WOMEN','FACT!'],'x1':['backup.'],'b2':["CHEATING!"],'x2':['cloud','storage.'],'b3':['LOYAL!','DOGS!'],'x3':['sniff','stranger'],
 'b4':['ONE','ONLY'],'x4':['Battery','Low?'],'b5':['mechanic!'],'x5':['three','AM?'],'b6':['emotionally.'],'b7':['COMPUTER!','HAVE','feelings!'],
 'x6':['mechanic.'],'b8':['BACKUP!'],'x7':['HER','backup.']}
D={}
for k in TXT:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'el/{k}.wav','-af',f'atempo={TEMPO}','-ac','1','-ar','44100',f'vo/{k}.wav'],check=True)
    a,sr=sf.read(f'vo/{k}.wav'); D[k]=len(a)/sr
T={}; L={}
def say(k,t): L[k]=t; return t+D[k]
e=lambda k: L[k]+D[k]
say('b1',0.1)
say('x1',e('b1')+0.1); T['pour0']=L['x1']+0.1; T['pour1']=e('x1')-0.1
say('b2',e('x1')+0.04); T['stand']=L['b2']; T['slam']=L['b2']+min(0.45,D['b2']*0.45)
say('x2',e('b2')+0.1); T['sipX']=L['x2']-0.05; T['horn']=e('x2')+0.05; T['sitB']=T['horn']+0.25
say('b3',T['horn']+0.55); T['dog']=L['b3']+D['b3']*0.6
say('x3',e('b3')+0.06); T['x3e']=e('x3')
say('b4',e('x3')+0.12); T['lean']=L['b4']; T['scream']=L['b4']+D['b4']*0.55
T['buzz']=e('b4')+0.1; T['ph1']=T['buzz']+0.35; T['ph1e']=T['ph1']+1.15
say('x4',T['ph1e']+0.05); T['flip']=L['x4']+0.25
say('b5',e('x4')+0.06); say('x5',e('b5')+0.06); say('b6',e('x5')+0.06)
T['crick']=e('b6')+0.05; T['over0']=L['b6']+0.3; T['crick1']=T['crick']+0.95
say('b7',T['crick1']+0.05); T['lie']=e('b7')+0.08; T['lie1']=T['lie']+1.15
T['buzz2']=T['lie1']+0.05; T['sipB']=T['lie1']-0.45; T['ph2']=T['buzz2']+0.3; T['ph2e']=T['ph2']+1.15
T['spit']=T['ph2e']+0.02; T['spit1']=T['spit']+0.9
say('x6',T['spit']+0.45)
say('b8',e('x6')+0.06); T['stand2']=L['b8']
say('x7',e('b8')+0.12); T['grab']=L['x7']+0.2; T['drop']=e('x7')+0.12
T['FREEZE']=T['drop']+0.75; TOTAL=round(T['FREEZE']+1.8,2)
T['e']={k:e(k) for k in L}
NF=int(TOTAL*FPS); amp={'gta':[0]*NF,'rbx':[0]*NF}; out=[]
for k,t in sorted(L.items(),key=lambda x:x[1]):
    a,sr=sf.read(f'vo/{k}.wav'); who='gta' if k[0]=='b' else 'rbx'
    for f in range(int(t*FPS), min(NF,int((t+D[k])*FPS)+1)):
        s=int((f/FPS-t)*sr); seg=a[max(0,s):s+sr//FPS]
        if len(seg): amp[who][f]=round(min(1,float(np.sqrt((seg**2).mean()))*7),3)
    out.append(dict(id=k,who=who,t=round(t,3),d=round(D[k],3),txt=TXT[k],key=KEY[k]))
json.dump(dict(lines=out,amp=amp,total=TOTAL,fps=FPS,T=T),open('timeline.json','w'))
print('TOTAL',TOTAL); print({k:round(v,2) for k,v in T.items() if k!='e'})
