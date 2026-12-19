import json,subprocess,math,wave,struct
from pathlib import Path
from array import array
D=json.loads("{\"shots\":[[\"class\",\"I skipped ten seconds of my math class.\",\"remote\",\"hold\",\"bored\"],[\"class\",\"When I opened my eyes, the entire school was empty.\",\"empty\",\"gasp\",\"shocked\"],[\"class\",\"In our town, everyone gets a remote that lets them skip boring moments.\",\"rule\",\"present\",\"confident\"],[\"home\",\"I'd used mine to skip homework,\",\"desk\",\"read\",\"bored\"],[\"class\",\"lectures,\",\"lecture\",\"slump\",\"bored\"],[\"home\",\"and even Dad's terrible jokes.\",\"dad\",\"laugh\",\"happy\"],[\"class\",\"But this time, something was different.\",\"remote\",\"think\",\"worried\"],[\"class\",\"My classroom was empty.\",\"empty\",\"lookaround\",\"shocked\"],[\"hall\",\"The cafeteria was closed.\",\"closed\",\"reach\",\"worried\"],[\"hall\",\"And my phone had seventeen missed calls from Sam.\",\"phone\",\"gasp\",\"shocked\"],[\"hall\",\"Then I noticed something on the wall.\",\"poster\",\"point\",\"curious\"],[\"hall\",\"A poster congratulating Sam for winning the school talent show.\",\"posterDetail\",\"read\",\"surprised\"],[\"hall\",\"But the talent show wasn't supposed to happen until tonight.\",\"clock\",\"handshead\",\"panic\"],[\"hall\",\"I ran to the security office\",\"run\",\"lookaround\",\"worried\"],[\"office\",\"and checked the recordings.\",\"screen\",\"type\",\"worried\"],[\"hall\",\"There I was, walking through the hallway.\",\"recordWalk\",\"wave\",\"happy\"],[\"lunch\",\"Eating lunch.\",\"recordLunch\",\"hold\",\"happy\"],[\"hall\",\"Talking to my friends.\",\"recordFriends\",\"wave\",\"happy\"],[\"stage\",\"Even sitting in the audience during Sam's performance.\",\"recordStage\",\"clap\",\"happy\"],[\"office\",\"But I couldn't remember any of it.\",\"reaction\",\"handshead\",\"shocked\"],[\"office\",\"Then I looked at my remote.\",\"remote\",\"hold\",\"worried\"],[\"office\",\"I'd accidentally switched it from seconds to hours.\",\"hours\",\"gasp\",\"shocked\"],[\"office\",\"The remote didn't skip time.\",\"reaction\",\"think\",\"worried\"],[\"office\",\"It skipped my memories.\",\"reaction\",\"slump\",\"sad\"],[\"yard\",\"I found Sam sitting outside the school, holding his trophy.\",\"sam\",\"wave\",\"sad\"],[\"yard\",\"He looked at me and said,\",\"samClose\",\"present\",\"happy\"],[\"yard\",\"Did you like my performance?\",\"samClose\",\"shrug\",\"hopeful\"],[\"yard\",\"I didn't know what to say.\",\"reaction\",\"sigh\",\"sad\"],[\"stage\",\"He'd practiced for months,\",\"practice\",\"hold\",\"worried\"],[\"stage\",\"and I'd promised to watch him.\",\"recordStage\",\"clap\",\"happy\"],[\"yard\",\"Technically, I was there.\",\"reaction\",\"think\",\"sad\"],[\"yard\",\"But I'd missed everything.\",\"reaction\",\"slump\",\"sad\"],[\"office\",\"I handed my remote to the school office.\",\"handoff\",\"reach\",\"determined\"],[\"yard\",\"Then I asked Sam to perform one more time.\",\"pair\",\"beckon\",\"happy\"],[\"yard\",\"Just for me.\",\"samClose\",\"nod\",\"happy\"],[\"yard\",\"He smiled, stood on a bench, and started singing.\",\"sing\",\"present\",\"joy\"],[\"yard\",\"For the first time, I didn't want to skip a single second.\",\"ending\",\"clap\",\"joy\"]],\"cuts\":[0,115,254,427,519,552,632,723,791,859,986,1090,1228,1367,1458,1526,1630,1674,1742,1858,1961,2052,2168,2247,2315,2454,2546,2625,2717,2785,2877,2945,3013,3128,3255,3311,3438,3600]}")
shots=D['shots']; cuts=D['cuts']; sr=24000; fps=30; total=120*sr
def run(*a):subprocess.run(a,check=True)
def stamp(sec):
 h=int(sec//3600);m=int(sec//60)%60;s=int(sec)%60;cs=int(round((sec%1)*100))
 if cs==100:s+=1;cs=0
 return f'{h}:{m:02d}:{s:02d}.{cs:02d}'
def wav(path,vals):
 with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(vals.tobytes())
def read(p):
 with wave.open(str(p),'rb') as w:return array('h',w.readframes(w.getnframes()))
Path('audio').mkdir(exist_ok=True)
out=array('h',[0])*total
ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 360','PlayResY: 640','[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding','Style: Default,DejaVu Sans,22,&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,2,16,16,90,1','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for i,shot in enumerate(shots):
 a,b=cuts[i]/fps,cuts[i+1]/fps; text=shot[1]
 raw=f'audio/{i}.wav';converted=f'audio/{i}-fit.wav'
 run('espeak-ng','-v','en-us','-s','156','-w',raw,text)
 with wave.open(raw) as r:duration=r.getnframes()/r.getframerate()
 tempo=max(.51,min(2.0,duration/max(.15,b-a-.1)))
 run('ffmpeg','-loglevel','error','-y','-i',raw,'-af',f'atempo={tempo},aresample={sr}','-ac','1','-ar',str(sr),converted)
 v=read(converted);start=round(a*sr);limit=min(round((b-a)*sr),len(v))
 out[start:start+limit]=v[:limit]
 ass.append(f'Dialogue: 0,{stamp(a)},{stamp(b)},Default,,0,0,0,,{text}')
 if shot[2].startswith('record'):ass.append(f'Dialogue: 1,{stamp(a)},{stamp(b)},Default,,0,0,500,,CCTV PLAYBACK')
wav('audio/voice.wav',out)
# Original understated score with a low pulsing minor motif and a warmer final chord.
music=array('h')
for n in range(total):
 t=n/sr; beat=int(t/2)%4; freq=[110,130.81,146.83,98][beat] if t<103 else [130.81,164.81,196,174.61][beat]
 fade=min(1,t/1.2,(120-t)/2)
 quiet=.20 if 73<t<78 else 1
 value=fade*quiet*(430*math.sin(2*math.pi*freq*t)+220*math.sin(2*math.pi*freq*1.5*t))*(.7+.3*math.sin(math.pi*t))
 for cue in (3.8,31.2,68.4,75.0):
  dt=t-cue
  if 0<=dt<.35:value+=1000*math.exp(-10*dt)*math.sin(2*math.pi*(520-700*dt)*dt)
 music.append(int(max(-32767,min(32767,value))))
wav('audio/music.wav',music)
Path('captions.ass').write_text('\n'.join(ass)+'\n')
frames=list(Path('out').glob('*.jpg'))
assert len(frames)==3600, f'expected 3600 frames, got {len(frames)}'
assert all(Path(f'out/{i:05d}.jpg').is_file() for i in range(3600))
run('ffmpeg','-loglevel','warning','-y','-framerate','30','-i','out/%05d.jpg','-i','audio/voice.wav','-i','audio/music.wav','-vf','ass=captions.ass','-filter_complex','[1:a][2:a]amix=inputs=2:normalize=0[a]','-map','0:v','-map','[a]','-c:v','libx264','-preset','fast','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-t','120','Bloxy_Skip_Preview_v1.mp4')
run('ffmpeg','-v','error','-i','Bloxy_Skip_Preview_v1.mp4','-f','null','-')
