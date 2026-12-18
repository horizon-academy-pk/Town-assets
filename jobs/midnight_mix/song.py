import numpy as np,subprocess as sp
from scipy.io import wavfile
from scipy import signal
np.random.seed(43)
sr=44100
mix=np.zeros(20*sr)
def add(b,y):
 n=round(sr*b/2)
 if n<len(mix):mix[n:n+len(y)]+=y[:len(mix)-n]
def t(d):return np.arange(int(sr*d))/sr
def osc(n,x):return np.sin(2*np.pi*n*x)
def freq(k):return 440*2**((k-69)/12)
def noise(x):return np.random.randn(len(x))
for b in range(38):
 if 20<=b<24:continue
 x=t(.44)
 add(b,.74*osc(1,52*x-1.85*np.exp(-86*x))*np.exp(-8*x))
 if b%2:
  for j in [0,.021,.046]:add(b+j,.21*signal.lfilter([1,-.65],[1],noise(x))*np.exp(-25*x))
  add(b,.22*osc(189,x)*np.exp(-23*x))
 for l in ([.5,.78] if b>=24 else [.5]):add(b+l,.078*np.diff(noise(x))*np.exp(-34*x[1:]))
 root=[38,34,41,36][(b//4)%4]
 for off,n in [(0,root),(.72,root+12)]:
  if off and b%2:continue
  x=t(.32 if not off else .115);p=x*freq(n)
  add(b+off,.36*np.tanh(1.5*osc(1,p)+.32*osc(2,p)+.19*osc(3,p))*np.minimum(1,19*x)*np.minimum(1,(x[-1]-x)*41))
 if b%2==0 or b>=24:
  x=t(.48)
  for k in [12,15 if root==38 else 16,19,26]:
   p=freq(root+k)*x
   add(b+.48,.092*(osc(1,p+.14*osc(2,p)*np.exp(-9*x))+.42*osc(1.005,p))*np.exp(-8*x))
 if b>=24 or b%4==3:
  for j in range(2):
   k=[74,77,81,84,81,77,76,72,74,77,79,81,72,76,79,76][(b*2+j)%16]
   x=t(.32);p=freq(k)*x
   y=.101*(osc(1,p)+.34*osc(2,p)+.2*osc(3,p))*np.exp(-8*x)*np.minimum(x*170,1)
   add(b+j*.5,y);add(b+j*.5+.75,y*.23)
x=t(1.92);add(20,.09*signal.lfilter([.5,.5],[1],noise(x))*(x/2)**3)
for b in [4,8,12,16,24,32]:
 x=t(.26);add(b-.34,.044*noise(x)*np.sin(np.pi*x/.26)**3)
lines=['Just one beat','Then I sleep','Turn it down','Turn it down','Wait a minute','I like that sound','Get my phone','Pass it round','Who said down','Who said down','Turn it','Up','Up up up','Shake the floor','Up up up','Give me more','One more beat','One more song','All night long','What have I done']
for i,line in enumerate(lines):
 v=['kal16','slt','rms','slt','awb','awb','slt','kal16','slt','kal16'][i//2]
 a=sp.check_output(['ffmpeg','-loglevel','error','-f','lavfi','-i',f"flite=text='{line}':voice={v}",'-ar',str(sr),'-f','f32le','-'])
 y=np.frombuffer(a,'<f4');w=np.where(abs(y)>.009)[0];y=y[max(w[0]-760,0):w[-1]+1200];y=signal.resample(y,int(sr*min(.91,len(y)/sr*(1.17 if v=='awb' else .97))))
 y=np.tanh(y/(np.std(y)*3.6))
 # musical vocoder layer
 x=np.arange(len(y))/sr;f=freq([62,65,69,67,65,60,64,67,50,53,55,57,62,65,69,67,65,69,72,62][i])
 carrier=signal.sawtooth(6.283*f*x)+.65*signal.sawtooth(6.283*f*1.505*x)
 z=0
 for l,h in zip(np.geomspace(95,8400,23),np.geomspace(95,8400,23)[1:]):
  sos=signal.butter(2,[l,h],fs=sr,btype='band',output='sos')
  env=signal.sosfilt(signal.butter(2,42,fs=sr,output='sos'),abs(signal.sosfilt(sos,y)))
  z+=env*signal.sosfilt(sos,carrier)
 track=.56*y+.26*np.tanh(z/(np.std(z)*2))
 add(i*2+.055,track);add(i*2+.54,track*.119)
mix[-3100:]*=np.linspace(1,0,3100)
wavfile.write('mix.wav',sr,(np.tanh(mix*1.29)*30500).astype('int16'))
