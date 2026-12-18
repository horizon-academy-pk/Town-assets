from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np,random,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
assert sorted(int(x.stem) for x in Path("raw").glob("*.jpg"))==list(range(600,3390))
print("Verified all 2790 frames")
Path("treated").mkdir(exist_ok=True)
captions="""20.32 THE MISSION BEGAN|MONTHS EARLIER
22.23 U.S. INTELLIGENCE|OFFICERS
23.93 STUDIED PRESIDENT|NICOLÁS MADURO’S
25.93 DAILY ROUTINE
27.22 WHERE HE LIVED
28.19 WHERE HE TRAVELED
29.21 EVEN WHAT HE ATE
30.26 ELITE AMERICAN|SOLDIERS
31.92 SECRETLY REHEARSED|THE OPERATION
33.62 INSIDE A REPLICA
34.74 OF HIS HEAVILY GUARDED|RESIDENCE
36.43 BY EARLY DECEMBER
37.49 THE TEAM WAS READY
38.77 ONE PROBLEM
40.1 THE WEATHER
41.02 FOR DAYS, COMMANDERS|WAITED
42.72 FOR THE RIGHT|CONDITIONS
43.95 THE NIGHT OF|JANUARY 2
45.78 THE ORDER|FINALLY CAME
47.14
47.93 AIRCRAFT LAUNCHED|FROM 20 LOCATIONS
50.35 FIGHTER JETS
51.04 BOMBERS
51.65 SURVEILLANCE AIRCRAFT
52.79 MILITARY HELICOPTERS
54.02 FILLED THE NIGHT SKY
55.09 BELOW THEM
55.94 HELICOPTERS CARRYING|U.S. SPECIAL FORCES
57.86 CROSSED THE|CARIBBEAN SEA
59.58 AS THEY APPROACHED|VENEZUELA
60.92 EXPLOSIONS SHOOK|THE CAPITAL
62.26 PARTS OF CARACAS|WENT DARK
63.8
64.55 AROUND 2 A.M.
66.19 U.S. FORCES REACHED|MADURO’S COMPOUND
68.28 SUDDENLY, THEY CAME|UNDER FIRE
69.85 ONE HELICOPTER|WAS HIT
71.1 IT REMAINED|AIRBORNE
72.6 INSIDE THE COMPOUND
73.7 U.S. FORCES ENTERED
74.87 THE PRESIDENTIAL|RESIDENCE
76.22 ACCORDING TO|U.S. OFFICIALS
77.58 MADURO TRIED TO REACH|A SAFE ROOM
79.67 HE COULDN’T|SECURE THE DOOR
81.73 MOMENTS LATER
82.68 MADURO AND HIS WIFE
83.91 SURRENDERED
85.07
85.73 THE MISSION|WASN’T OVER
87.04 U.S. FORCES STILL HAD TO|LEAVE VENEZUELA
89.34 AS HELICOPTERS|DEPARTED
90.66 MORE RESISTANCE
91.99 EVENTUALLY, THEY REACHED|THE OPEN OCEAN
94.6 WAITING FOR THEM
95.41 AN AMERICAN WARSHIP
96.4 USS IWO JIMA
97.83
98.6 BY SUNRISE
99.91 THE WORLD WOKE UP
100.98 TO AN EXTRAORDINARY|ANNOUNCEMENT
102.67 VENEZUELA’S PRESIDENT
103.97 WAS IN|AMERICAN CUSTODY
105.46
106.14 MONTHS OF PREPARATION
107.45 HUNDREDS OF AIRCRAFT|AND PERSONNEL
109.05 ONE NIGHT THAT CHANGED|VENEZUELA’S HISTORY
111.0 OPERATION|ABSOLUTE RESOLVE"""
cues=[(float(q.partition(' ')[0]),q.partition(' ')[2]) for q in captions.splitlines()]
@lru_cache(None)
def ft(n):return ImageFont.truetype("type.ttf",n)
y,x=np.mgrid[-1:1:480j,-1:1:270j]
shade=Image.fromarray((255-39*x*x-27*y*y-59*np.exp(-((y-.48)/.25)**2)).clip(0,255).astype('uint8')).resize((1080,1920)).convert('RGB')
def process(f):
 t=f/30
 raw=Image.open("raw/%04d.jpg"%f).convert("RGB")
 assert raw.size==(720,1280)
 im=raw.resize((1080,1920),Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(1.05,48,4))
 if 38<t<44 or 53<t<95:im=im.point([int(255*(v/255)**.93) for v in range(256)]*3)
 if 97.87<=t<100.24:
  u=(t-97.87)/2.37;u=.46*u+.54*u*u*(3-2*u)
  y,x=np.mgrid[246:785,0:1080]
  h=y-(960+960*(8-54-8*u)/np.hypot(53+9*u,79-11*u)+(x-540)*(-.02)*(1-2*u))
  px=np.array(im.crop((0,246,1080,785)),dtype=np.float32)
  fade=np.clip((h-2)/110,0,1)[:,:,None]
  mask=np.exp(-((h-62)/99)**4)[:,:,None]
  col=np.array([254,208,173])*(1-fade)+np.array([171,148,157])*fade
  mask*=1-.89*(np.clip((px[:,:,0]-189)/48,0,1)*np.clip((px[:,:,1]-188)/47,0,1))[:,:,None]
  im.paste(Image.fromarray(((1-mask)*px+mask*col).astype('uint8')),(0,246))
 gl=im.resize((270,480)).point([int(max(0,v-146)*.75) for v in range(256)]*3).filter(ImageFilter.GaussianBlur(4))
 im=ImageChops.multiply(shade,ImageChops.screen(im,gl.resize(im.size)))
 dr=ImageDraw.Draw(im,'RGBA')
 if 38.14<=t<43.6:
  rd=random.Random(927)
  for i in range(585):
   speed=rd.uniform(1.1,2.9);x=(rd.uniform(0,1310)-f*12*speed)%1310-100;y=(rd.uniform(0,2110)+f*68*speed)%2110-90
   dr.line((x,y,x-4*speed,y+24*speed),(170,207,251,rd.randint(25,85)),int(speed))
 ink='#061129';G='#FFCF49';C='#8BE9FF'
 for l,r,a,b in [(20,22,'MONTHS EARLIER','MISSION PLANNING'),(25.46,28.85,'CARACAS','VENEZUELA'),(30.44,33.62,'REHEARSAL','3D RECONSTRUCTION'),(38.14,39.94,'WEATHER DELAY','STANDBY'),(47.34,49.55,'JANUARY 2','NIGHTFALL'),(55.1,56.91,'CARIBBEAN SEA','JANUARY 3, 2026'),(64.5,67.1,'CARACAS','02:00  LOCAL'),(76.22,78.61,'U.S. ACCOUNT','RECONSTRUCTION'),(95.34,98.6,'USS IWO JIMA','LHD  7'),(102.3,104.45,'CARACAS','JANUARY 3, 2026')]:
  if l<=t<r:
   dr.rectangle((60,157,128+max(ft(44).getlength(a),ft(28).getlength(b)),258),ink)
   dr.rectangle((60,157,68,258),G)
   dr.text((86,159),a,'white',font=ft(44));dr.text((88,218),b,C,font=ft(28))
 def title(txt,y,n,col):
  while ft(n).getlength(txt)>915:n-=2
  dr.text((542,y+6),txt,'black',anchor='mm',font=ft(n),stroke_width=8,stroke_fill='black')
  dr.text((540,y),txt,col,anchor='mm',font=ft(n),stroke_width=6,stroke_fill=ink)
 st,a=max([(q,c) for q,c in cues if t>=q]+[(20,'')])
 if 84.25<=t<85.4 or 104.45<=t<106.15:
  dr.rectangle((102,783,978,979),ink,outline=C,width=3)
  title('MISSION  /  UPDATE',833,38,C);title('SURRENDER REPORTED' if t<90 else 'IN U.S. CUSTODY',915,75,G)
 elif a:
  first,_,last=a.partition('|');y=1352+int(21*max(0,1-(t-st)*11)**2)
  title(first,y,87,'white' if last else G)
  if last:title(last,y+106,105,G)
 if t<20.22 or t>112.61:im=im.point([int(v*min(1,(t-19.99)/.22,(113-t)/.39)) for v in range(256)]*3)
 im.save('treated/%04d.jpg'%f,quality=98,subsampling=0)
if __name__!='__main__':raise SystemExit
import multiprocessing
with multiprocessing.get_context('fork').Pool(4) as p:p.map(process,range(600,3390))
S=48000
m=np.zeros((113*S,2));rng=np.random.default_rng(6)
def put(t,a,p=0):
 i=int(t*S);a=a[:len(m)-i];m[i:i+len(a)]+=np.stack((a*(1-p),a*(1+p)),axis=1)
def sin(x):return np.sin(2*np.pi*x)
def hit(t):
 a=np.arange(S)/S;put(t,.113*np.exp(-6*a)*sin(48*a-2*np.exp(-32*a))+.031*rng.normal(size=S)*np.exp(-24*a))
for i in range(20,113,2):
 f=[73.42,58.27,65.4,55,73.42,87.31,65.4,58.27][(i//2)%8]
 a=np.arange(120000)/S
 for j in [1,2,3,4,6]:
  put(i,.019*(1-np.exp(-4*a))*np.minimum(1,(2.5-a)*2)*(sin(j*f*a)+.32*sin(2*j*f*a)+.21*sin(3*j*f*a)),(-1)**j*.36)
 for j in range(8):
  t=i+.25*j
  if t>112.6:break
  if j%4==0:hit(t)
  if j%2 and (t<30 or 38<t<47 or 77<t<85 or t>94):continue
  u=a[:19000];h=f*[2,3,4,6,2,3,6,4][j]
  put(t,.023*np.minimum(1,42*u)*np.exp(-4*u)*(sin(h*u)+.58*sin(2*h*u)),.36*(-1)**j)
def fx(n,t,offset,d,g):
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','sfx/army/'+n+'.mp3','-ar','48000','-ac','1','-f','s16le','-']),dtype='<i2').astype(float)
 a=a[int(offset*S):int((offset+d)*S)]
 u=np.arange(len(a))/S
 put(t,g*a/max(1,max(abs(a)))*np.minimum(1,u*26)*np.minimum(1,(len(a)/S-u)*10))
for t in [20.35,25.5,30.45,38.7,40.15,45.8,47.86,53.17,60.4,61.95,63.92,67.23,69.96,72.53,76.24,81.76,84.1,85.69,89.45,92,94.72,98.68,104.13,106.18,109.09,110.99]:
 hit(t);a=np.arange(S)/S;put(t-1,.017*a*a*rng.normal(size=S))
for t in [21.69,24.03,43.9,82.12,104.4]:fx('keyboard_typing_1',t,.19,1.18,.09)
for t in [26.95,36.73,46.97,67.28,84.38,92.13,105.25]:fx('radio_beep_1',t,.13,.56,.039)
for t in [30.5,33.51,66.98,73.21,107.47]:fx('footsteps_concrete_1',t,.08,2.51,.125)
for t in [37.74,57.08,68.52,72.26,78.59,79.6,81.35]:fx('metal_click_g1',t,.47,.37,.133)
for t in [35.46,75.77,81.06]:fx('door_slam_1',t,0,.74,.12)
fx('rain_heavy_g1',38.12,.57,5.39,.077);fx('thunder_1',39.11,0,4.8,.25)
for t in [47.29,49.52,51.4,108.4]:fx('plane_flyby_1',t,11.91,2.83,.171)
for t,d in [(39.9,1.67),(53.16,10.37),(66.12,7.11),(85.54,10.19),(96,5.8),(110,2.68)]:
 fx('helicopter_rotor_1',t,1.8,d,.16)
 a=np.arange(int(d*S))/S;put(t,.043*(1+.65*sin(18*a))*sin(55*a+sin(3*a)))
for t in [60.61,61.98,68.99,70.72,89.65,90.51]:fx('explosion_1',t,.03,2.52,.21)
fx('alarm_siren_1',61.15,1,3.36,.049)
m[-24000:]*=np.linspace(1,0,24000)[:,None]
wavfile.write('Score.wav',S,(np.tanh(m*.89)*32100).astype('int16'))
