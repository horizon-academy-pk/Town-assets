import json, numpy as np, soundfile as sf
FPS=30; TOTAL=15.3
LINES=[('v1',0.15,"Okay... everyone's asleep.",['asleep.']),
 ('v2',3.0,"Midnight snack time.",['snack']),
 ('v3',5.35,"Hello, gorgeous.",['gorgeous.']),
 ('c1',8.25,"Midnight snack?",['snack?']),
 ('v4',9.25,"I'm... SLEEPWALKING!",['SLEEPWALKING!']),
 ('c2',12.05,"Nice try.",['try.'])]
NF=int(TOTAL*FPS); amp={'vil':[0]*NF,'cop':[0]*NF}; out=[]
for n,t,txt,key in LINES:
    a,sr=sf.read(f'vo/{n}.wav'); d=len(a)/sr; who='vil' if n[0]=='v' else 'cop'
    for f in range(int(t*FPS), min(NF,int((t+d)*FPS)+1)):
        s=int((f/FPS-t)*sr); seg=a[max(0,s):s+sr//FPS]
        if len(seg): amp[who][f]=round(min(1,float(np.sqrt((seg**2).mean()))*8),3)
    out.append(dict(id=n,who=who,t=t,d=round(d,3),txt=txt,key=key))
json.dump(dict(lines=out,amp=amp,total=TOTAL,fps=FPS),open('timeline.json','w'))
print([(o['id'],o['t'],round(o['t']+o['d'],2)) for o in out])
