import numpy as np, soundfile as sf, subprocess, os, sys
SR=48000; U=os.path.expanduser('~/pcheads_assets/user'); M=os.path.expanduser('~/pcheads_assets/sfx')
def load(p, trim=None):
    if p.endswith('.ogg'):
        w='/tmp/'+os.path.basename(p)+'.wav'; subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ar',str(SR),'-ac','1',w]); p=w
    a,sr=sf.read(p,always_2d=True); a=a.mean(1)
    if sr!=SR: a=np.interp(np.arange(0,len(a),sr/SR),np.arange(len(a)),a)
    if trim: n=int(trim*SR); a=a[:n].copy(); f=int(0.12*SR); a[-f:]*=np.linspace(1,0,f)
    return a
DUR=float(sys.argv[1]); N=int(DUR*SR); out=np.zeros(N)
def put(a,t,g):
    i=int(t*SR); a=a[:N-i]; out[i:i+len(a)]+=a*g
vo=load(sys.argv[2]); vo/=np.abs(vo).max()+1e-9
# music bed: ducked under the voice, cut dead by the record scratch
mus=load(U+'/music/sneaky_business.wav'); mus=mus[int(8*SR):][:N]
env=np.convolve(np.abs(np.pad(vo,(0,max(0,N-len(vo))))[:N]),np.ones(int(0.25*SR))/(0.25*SR),'same')
duck=np.where(env>0.02,10**(-30/20),10**(-24/20)); duck=np.convolve(duck,np.ones(int(0.15*SR))/(0.15*SR),'same')
SC=11.85; mus=mus*duck[:len(mus)]; mus[int(SC*SR):]=0; put(mus*1.6, 0, 1)
put(vo,0,1.0)
S=[(3.46,U+'/sfx/yt_xylophone_tiptoe_scale.wav',1.5,0.35),(5.95,U+'/sfx/yt_slide_whistle_rise_and_fall_01.wav',1.2,0.3),
   (7.5,U+'/sfx/yt_cartoon_boing.wav',None,0.3),(8.44,U+'/sfx/yt_cartoon_metal_thunk_01.wav',None,0.35),
   (9.6,U+'/sfx/yt_drum_roll_02.wav',1.1,0.25),(SC,U+'/sfx/record_scratch_stop.wav',None,0.5),
   (13.95,M+'/DSGNImpt_ImpactCreepyReverb_OS_01.ogg',None,0.45),(14.75,M+'/MUSCStngr_BanjoHumorous_OS_01.ogg',None,0.4)]
for t,p,tr,g in S:
    a=load(p,tr); a/=np.abs(a).max()+1e-9; put(a,t,g)
f=int(0.35*SR); out[-f:]*=np.linspace(1,0,f)
out/=np.abs(out).max()/0.95; sf.write('/tmp/mix.wav',out,SR)
