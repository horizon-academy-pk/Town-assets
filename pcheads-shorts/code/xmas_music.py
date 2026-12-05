"""Synth 'Jingle Bells' (public-domain melody) comedy bed: plucked celesta + bass + sleigh bells. -> jingle_bells_bed.wav (~48 s)"""
import numpy as np, soundfile as sf, os
SR = 44100; Q = 0.36
N = {'C4':261.63,'D4':293.66,'E4':329.63,'F4':349.23,'G4':392.0,'A4':440.0,'B4':493.88,'C5':523.25,'D5':587.33,'E5':659.25,'F5':698.46,'G5':783.99,'G3':196.0,'C3':130.81,'F3':174.61,'D3':146.83,'A3':220.0}
A = [('E5',1),('E5',1),('E5',2),('E5',1),('E5',1),('E5',2),('E5',1),('G5',1),('C5',1.5),('D5',.5),('E5',4),
     ('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5),('E5',1),('D5',1),('D5',1),('E5',1),('D5',2),('G5',2)]
B = A[:16] + [('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5),('G5',1),('G5',1),('F5',1),('D5',1),('C5',4)]
mel = (A + B) * 3
BASS = ['C3','G3','C3','G3','F3','C3','D3','G3','C3','G3','C3','G3','F3','C3','G3','C3']
def pluck(f, d, amp=0.3):
    t = np.arange(int(d*SR))/SR; env = np.exp(-t*5.5)*(1-np.exp(-t*400))
    return amp*env*(np.sin(2*np.pi*f*t)+0.35*np.sin(4*np.pi*f*t)+0.12*np.sin(6*np.pi*f*t)+0.05*np.sin(8.01*np.pi*f*t))
tot = sum(d for _,d in mel)*Q + 2; out = np.zeros(int(tot*SR)); t0 = 0
for n,d in mel:
    s = pluck(N[n], max(d*Q, 0.5)); i = int(t0*SR); out[i:i+len(s)] += s[:len(out)-i]; t0 += d*Q
bar = 4*Q; rng = np.random.default_rng(1)
for k in range(int(tot/bar)):
    for b in (0, 2):
        s = pluck(N[BASS[k % 16]]/1, 0.6, 0.35); i = int((k*bar+b*Q)*SR); out[i:i+len(s)] += s[:len(out)-i]
    for e in range(8):   # sleigh bells on every eighth
        L = int(0.09*SR); nz = rng.normal(0,1,L); nz = np.diff(np.diff(nz, prepend=0), prepend=0)
        env = np.exp(-np.arange(L)/SR*45); i = int((k*bar+e*Q/2)*SR); out[i:i+L] += nz[:len(out)-i]*env[:len(out)-i]*(0.05 if e%2 else 0.08)
out = out/np.abs(out).max()*0.8
sf.write(os.path.expanduser('~/pcheads_assets/user/music/jingle_bells_bed.wav'), out, SR); print(len(out)/SR)
