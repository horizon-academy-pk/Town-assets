# Spec-driven mix: python3 mix2.py spec.json out.wav
# spec = {"dur":s, "vo":path, "music":[[path, start_in_file, t0, t1, gain], ...], "sfx":[[t, path, trim|null, gain], ...]}
# Music beds are ducked under the voice, cut dead at t1 (a 30 ms fade); SFX peak-normalized then scaled by gain.
import numpy as np, soundfile as sf, subprocess, os, sys, json
SR=48000; S=json.load(open(sys.argv[1])); X=lambda p: os.path.expanduser(p)
def load(p, trim=None):
    p=X(p)
    if p.endswith('.ogg'):
        w='/tmp/'+os.path.basename(p)+'.wav'; subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ar',str(SR),'-ac','1',w]); p=w
    a,sr=sf.read(p,always_2d=True); a=a.mean(1)
    if sr!=SR: a=np.interp(np.arange(0,len(a),sr/SR),np.arange(len(a)),a)
    if trim: n=int(trim*SR); a=a[:n].copy(); f=min(len(a)-1,int(0.12*SR)); a[-f:]*=np.linspace(1,0,f)
    return a
N=int(S["dur"]*SR); out=np.zeros(N)
def put(a,t,g):
    i=int(t*SR); a=a[:N-i]; out[i:i+len(a)]+=a*g
vo=load(S["vo"]); vo/=np.abs(vo).max()+1e-9; vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
env=np.convolve(np.abs(vo),np.ones(int(0.25*SR))/(0.25*SR),'same')
duck=np.where(env>0.02,10**(-27/20),10**(-21/20)); duck=np.convolve(duck,np.ones(int(0.15*SR))/(0.15*SR),'same')
for p,st,t0,t1,g in S["music"]:
    m=load(p)[int(st*SR):]; n=int((t1-t0)*SR); m=np.pad(m,(0,max(0,n-len(m))))[:n]
    fi=int(0.03*SR); m[:fi]*=np.linspace(0,1,fi); m[-fi:]*=np.linspace(1,0,fi)
    m/=np.abs(m).max()+1e-9; i=int(t0*SR); m=m*duck[i:i+len(m)]*g*3; put(m,t0,1)
put(vo,0,1.0)
for t,p,tr,g in S["sfx"]:
    a=load(p,tr); a/=np.abs(a).max()+1e-9; put(a,t,g)
f=int(0.35*SR); out[-f:]*=np.linspace(1,0,f)
out/=np.abs(out).max()/0.95; sf.write(sys.argv[2],out,SR)
