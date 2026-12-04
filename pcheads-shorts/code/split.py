import sys, json, numpy as np, soundfile as sf, subprocess
src, spans, prefix = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-ac','1','-ar','44100','_tmp.wav'],check=True)
a, sr = sf.read('_tmp.wav'); win = int(0.02*sr)
rms = np.array([np.sqrt(np.mean(a[i:i+win]**2)) for i in range(0, len(a)-win, win)])
def cut(t0, t1):  # middle of longest quiet run in [t0,t1]
    i0, i1 = int(t0/0.02), max(int(t0/0.02)+1, int(t1/0.02)); q = rms[i0:i1] < 0.01
    best=(0,i0); run=0
    for k,v in enumerate(q):
        run = run+1 if v else 0
        if run>best[0]: best=(run, i0+k-run+1)
    if best[0]==0: return (t0+t1)/2
    return (best[1]+best[0]/2)*0.02
cuts=[0.0]+[cut(spans[i][1], spans[i+1][0]+0.05) for i in range(len(spans)-1)]+[len(a)/sr]
for i in range(len(spans)):
    seg=a[int(cuts[i]*sr):int(cuts[i+1]*sr)]; sf.write(f'{prefix}{i+1}.wav', seg, sr); print(prefix+str(i+1), round(cuts[i],2), round(len(seg)/sr,2))
