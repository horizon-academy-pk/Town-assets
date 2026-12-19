import sys,json,subprocess,numpy as np,os
SFX=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx')]
SR=48000;J=json.load(open(sys.argv[1]));N=J['frames'];out=np.zeros((int(N/30*SR)+SR,2),np.float32)
def load(n):
    for d in SFX:
        p=f'{d}/{n}.mp3'
        if os.path.exists(p):
            b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
            return np.frombuffer(b,np.float32).reshape(-1,2).copy()
    raise SystemExit('missing sfx '+n)
for c in J['cues']:
    f,n=c[0],c[1];g=c[2] if len(c)>2 else 1;st=c[3] if len(c)>3 else 0;du=c[4] if len(c)>4 else None;pan=c[5] if len(c)>5 else 0;loop=len(c)>6
    if g<=0:continue
    a=load(n)[int(st*SR):]
    if loop: a=np.tile(a,(int((du or N/30)*SR)//len(a)+1,1))
    if du:a=a[:int(du*SR)]
    fl=min(len(a)//3,int(.03*SR if not loop else .6*SR));a[:fl]*=np.linspace(0,1,fl)[:,None];a[-fl:]*=np.linspace(1,0,fl)[:,None]
    a[:,0]*=g*min(1,1-pan);a[:,1]*=g*min(1,1+pan)
    i=int(f/30*SR);j=min(len(out),i+len(a));out[i:j]+=a[:j-i]
out=out[:int(N/30*SR)];pk=np.abs(out).max();out*=.89/pk
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',sys.argv[2]],input=out.tobytes())
