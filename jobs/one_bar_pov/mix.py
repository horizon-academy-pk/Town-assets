import subprocess as sp
B=.5803
tracks=[('song',4.8574,19.7334,0,1),('phone_buzz_1',0,.7,3.7*B,.27),('whoosh_2',.1,.45,3.78*B,.28),('pop_g1',.36,.22,8.46*B,.55),('phone_buzz_1',0,.88,11.64*B,.32),('boing_g1',0,1.32,16*B,.84),('whoosh_2',.05,.5,17.64*B,.57),('whoosh_2',.05,.46,21.65*B,.32),('pop_g1',.36,.22,28.54*B,.87),('radio_beep_1',.09,.6,28.95*B,.29),('boing_g1',0,1.25,29.13*B,.73)]
args=['ffmpeg','-v','error','-y']; filt=''
for i,(name,ss,dur,t,vol) in enumerate(tracks):
 args.extend(['-ss',str(ss),'-t',str(dur),'-i',name+'.mp3'])
 filt+=f'[{i}:a]aresample=48000,afade=t=in:d=.01,afade=t=out:st={dur-.07}:d=0.07,volume={vol},adelay={round(t*1000)}:all=1[a{i}];'
filt+=''.join(f'[a{i}]' for i in range(len(tracks)))+f'amix=inputs={len(tracks)}:normalize=0,afade=t=out:st=19.25:d=0.47,loudnorm=I=-14:TP=-1.3:LRA=8,aresample=48000'
sp.run(args+['-filter_complex',filt.replace('d=.01','d=0.01'),'-ac','2','mix.wav'],check=True)
