import numpy as np, soundfile as sf
# (id, first tag start, last word end) from media[].words
V=[('v1',0.0,2.001),('v2',2.2,9.44),('v3',9.8,14.447),('v4',14.627,19.007),('v5',19.187,23.607),('v6',23.927,26.901),('v7',27.141,28.029),('v8',28.069,32.269)]
C=[('c1',0.0,3.36),('c2',3.72,5.602),('c3',5.882,7.562),('c4',7.902,9.603),('c5',10.202,12.242),('c6',12.762,14.647)]
JOKE={'v2','v3','c6'}
def go(src,L):
    a,sr=sf.read(src); n=len(a); fr=int(0.02*sr)
    rms=np.array([np.sqrt((a[i:i+fr]**2).mean()) for i in range(0,n-fr,fr)])
    def quiet(t0,t1):
        i0,i1=int(t0*sr/fr),max(int(t0*sr/fr)+1,int(t1*sr/fr)); return (i0+int(np.argmin(rms[i0:i1])))*fr/sr
    cuts=[0]+[quiet(L[i][2],L[i+1][1]+0.05) for i in range(len(L)-1)]+[n/sr]
    for i,(k,s,e) in enumerate(L):
        seg=a[int(cuts[i]*sr):int(cuts[i+1]*sr)]
        # trim
        r=np.array([np.sqrt((seg[j:j+fr]**2).mean()) for j in range(0,len(seg)-fr,fr)]); on=np.where(r>0.012)[0]
        seg=seg[max(0,on[0]-2)*fr:min(len(seg),(on[-1]+4)*fr)]
        r=np.array([np.sqrt((seg[j:j+fr]**2).mean()) for j in range(0,len(seg)-fr,fr)])
        MAXP=0.42 if k in JOKE else 0.14; out=[]; j=0; q=r<0.01
        while j<len(r):
            if q[j]:
                j2=j
                while j2<len(r) and q[j2]: j2+=1
                run=(j2-j)*fr
                keep=min(run,int((MAXP if run>0.25*sr else 1e9)*sr)) if run>0.25*sr else run
                out.append(seg[j*fr:j*fr+keep]); j=j2
            else: out.append(seg[j*fr:(j+1)*fr]); j+=1
        out.append(seg[len(r)*fr:])
        o=np.concatenate(out); sf.write(f'el/{k}.wav',o,sr); print(k,round(len(seg)/sr,2),'->',round(len(o)/sr,2))
go('vil.wav',V); go('cop.wav',C)
