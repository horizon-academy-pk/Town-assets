import json, subprocess as sp, pathlib as pl, wave,os,sys
from piper import PiperVoice
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample
lines=json.load(open('lines.json'))
out=pl.Path('audio');out.mkdir(exist_ok=True)
env={}
for role,name,pitch in [('n','en_US-ryan-medium',1.04),('l','en_US-lessac-medium',1.11),('d','en_US-ryan-medium',.94),('m','en_US-amy-medium',1.14),('g','en_US-joe-medium',.94)]:
 try:
  if not pl.Path(name+'.onnx').exists():sp.run([sys.executable,'-m','piper.download_voices',name],check=True,timeout=90)
  model=PiperVoice.load(name+'.onnx')
 except Exception:
  import traceback;traceback.print_exc()
  if role=='n':raise
  model=PiperVoice.load('en_US-ryan-medium.onnx')
 for i,(r,line) in enumerate(lines):
  if r!=role:continue
  with wave.open('v.wav','wb') as w:model.synthesize_wav(line,w)
  sr,y=wavfile.read('v.wav');y=y.astype(float);inds=np.where(abs(y)>180)[0];y=y[max(0,inds[0]-1100):inds[-1]+1800]
  length=min(2.76,len(y)/sr/pitch)
  y=resample(y,round(length*24000));y=np.tanh(y/np.std(y)*.245)
  track=np.zeros(72000);start=int(24000*(.38 if i==19 else .12));track[start:start+len(y)]=y
  e=np.mean(track.reshape(150,480)**2,axis=1)**.5
  env[i]=np.round(np.clip(e/(np.percentile(e,95)+1e-6),0,1),3).tolist()
  wavfile.write(out/f'{i:02}.wav',24000,(track*31000).astype('int16'))
  print(i,length,flush=True)
json.dump(env,open(out/'env.json','w'))
