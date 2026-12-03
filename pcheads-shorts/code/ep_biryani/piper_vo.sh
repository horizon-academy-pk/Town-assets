A=/root/pcheads_assets
python3 - <<'P'
import subprocess, os, sys
sys.path.insert(0,'.'); from lines import COP, VIL
A=os.path.expanduser('/root/pcheads_assets')
def gen(txt, out, model, spk, ls, pitch):
    t = txt.lower() if txt.isupper() else txt
    t = t.replace('c-c-can expl...', 'c, c, can explai')
    args = ['piper','-m',f'{A}/{model}.onnx','--length_scale',str(ls),'-f','/tmp/p.wav'] + (['-s',str(spk)] if spk is not None else [])
    subprocess.run(args, input=t.encode(), check=True, capture_output=True)
    sr = 22050
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/p.wav','-af',f'asetrate={int(sr*pitch)},aresample=44100,atempo={1/pitch:.4f}','-ac','1',out], check=True)
for i,t in enumerate(COP): gen(t, f'vo/c{i+1}.wav', 'en-us-ryan-high', None, 0.9, 0.97)
for i,t in enumerate(VIL): gen(t, f'vo/v{i+1}.wav', 'en-us-libritts-high', 40, 0.9, 1.2)
P
