# placeholder test voices (Piper). Blaze = libritts-high spk 40 pitched up; Bloxy = ryan-high, slower + lower
import json, subprocess, os
A=os.path.expanduser('~/pcheads_assets'); S=json.load(open('script.json'))
for k,txt in S.items():
    if k[0]=='b': m,extra,af=f'{A}/en-us-libritts-high.onnx',['-s','40','--length_scale','0.85'],'asetrate=22050*1.22,aresample=44100,atempo=0.9'
    else: m,extra,af=f'{A}/en-us-ryan-high.onnx',['--length_scale','1.05'],'asetrate=22050*0.94,aresample=44100,atempo=1.04'
    subprocess.run(['piper','--model',m,*extra,'--output_file','_p.wav'],input=txt.encode(),check=True,capture_output=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i','_p.wav','-af',af,'-ac','1',f'el/{k}.wav'],check=True)
    print(k)
