import subprocess, os, soundfile as sf
A=os.path.expanduser('~/pcheads_assets')
L=[('v1',"Okay... everyone's asleep.",'v',1.0),
   ('v2',"Midnight snack time.",'v',0.95),
   ('v3',"Hello, gorgeous.",'v',1.0),
   ('c1',"Midnight snack?",'c',1.0),
   ('v4',"I'm... SLEEPWALKING!",'v',0.9),
   ('c2',"Nice try.",'c',1.05)]
for name,txt,who,ls in L:
    t = txt.replace('SLEEPWALKING','sleepwalking')
    if who=='v': args=['piper','-m',f'{A}/en-us-libritts-high.onnx','-s','40']; pitch=1.2
    else: args=['piper','-m',f'{A}/en-us-ryan-high.onnx']; pitch=0.97
    subprocess.run(args+['--length_scale',str(ls),'-f','/tmp/p.wav'],input=t.encode(),check=True,capture_output=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/p.wav','-af',f'asetrate={int(22050*pitch)},aresample=44100,atempo={1/pitch:.4f},silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1',f'vo/{name}.wav'],check=True)
    a,sr=sf.read(f'vo/{name}.wav'); print(name, round(len(a)/sr,2))
