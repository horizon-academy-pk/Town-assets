import os,sys,math,random,json
from pathlib import Path
from math import sin,cos,pi as P
import bpy as b,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'code'));os.environ['BT_ASSETS']=str(ROOT)
import bt_avatar,bt_face,bt_perform
i=int(sys.argv[1]);random.seed(401)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=4;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False;s.render.use_persistent_data=True
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.23
s.world=b.data.worlds.new('sky');s.world.use_nodes=True
nt=s.world.node_tree;bg=nt.nodes['Background'];bg.inputs[0].default_value=(.17,.29,.65,1);bg.inputs[1].default_value=.47
def light(kind,xyz,col,energy,size):
 data=b.data.lights.new(kind,kind);data.color=col;data.energy=energy
 if kind=='SUN':data.angle=size
 else:data.shadow_soft_size=size
 o=b.data.objects.new(kind,data);s.collection.objects.link(o);o.location=xyz;o.rotation_euler=(-Vector(xyz)).to_track_quat('-Z','Y').to_euler();return o
light('SUN',(-6,-4,9),(.46,.62,1),1.72,.13)
light('SUN',(4,6,5),(.49,.67,1),3.7,.22)
key=light('POINT',(2,-6,6),(1,.79,.64),580,3)
cam=b.data.objects.new('lens',b.data.cameras.new('camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.sensor_width=26;cam.data.clip_end=330;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=1.55
mats={};meshes={}
def material(c):
 if c in mats:return mats[c]
 m=b.data.materials.new(c);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF']
 rgb=[(int(c[j:j+2],16)/255)**2.2 for j in (0,2,4)]+[1]
 n.inputs[0].default_value=rgb;n.inputs['Roughness'].default_value=.42
 if len(c)>6:n.inputs['Emission Color'].default_value=rgb;n.inputs['Emission Strength'].default_value=2
 mats[c]=m;return m
def obj(mesh,xyz,rot=(0,0,0),parent=None):
 o=b.data.objects.new('part',mesh);s.collection.objects.link(o);o.parent=parent;o.location=xyz;o.rotation_euler=rot;return o
def B(c,x,y,z,a,d,h,k=0,rot=(0,0,0),q=None):
 id=(c,a,d,h,k)
 if id not in meshes:
  m=b.data.meshes.new('part');bm=bmesh.new()
  if k==-1:bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=1)
  elif k<0:bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=1,radius2=1 if k==-2 else 0,depth=2)
  else:bmesh.ops.create_cube(bm,size=2)
  bmesh.ops.scale(bm,vec=Vector((a*.5,d*.5,h*.5)),verts=list(bm.verts))
  if k>0:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(k,min(a,d,h)*.45),segments=3,affect='EDGES')
  bm.to_mesh(m);bm.free();m.materials.append(material(c));meshes[id]=m
  if k==-1:
   for f in m.polygons:f.use_smooth=True
 return obj(meshes[id],(x,y,z),rot,q)
def text(t,x,y,z,size,c):
 data=b.data.curves.new('letters','FONT');data.body=t;data.align_x='CENTER';data.align_y='CENTER';data.size=size;data.extrude=.045;data.bevel_depth=.013;data.materials.append(material(c));return obj(data,(x,y,z),(P/2,0,0))
red='ee2946';blue='168aaa';white='fff7db';gold='ffb225';pink='fc7493';ink='293052';mint='37c9ae';wood='8a4930';glass='28547a';lime='94d837';butter='ffe2a1'
# painted backdrops and billowing clouds
B('203175',0,110,35,350,2,205)
for j in range(65):
 x=random.uniform(-67,67);y=random.uniform(27,78);z=random.choice([17,32,45,56,69,81])+random.random()*5
 for k in range(3):B('949cce',x+k*4,y,z+2*(k==1),10,7,4.4+k%2*2,-1)
for j in range(24):
 x=random.uniform(-60,60);y=random.uniform(31,66);h=random.uniform(14,32)
 B('79b7bf',x,y,h*.5,15,18,h,-3)
 B('fff4de',x,y,h*.87,4,4.8,h*.27,-3)
# buildings with contrasting tile roofs
def house(x,y,w,h,c,roof):
 B(c,x,y+4,h/2,w,8,h,.09)
 for m in [0,h-.4,h*.52]:
  B(white,x,y-.17,m,w+.36,.38,.32,.05)
 for t in [-1,1]:
  B(roof,x+t*w*.256,y+4,h+1.05,w*.65,9.4,.48,.07,(0,t*.47,0))
  for z in [h*.29,h*.75]:
   u=x+t*w*.228;B(white,u,y-.2,z,w*.27,.24,2.9,.03);B(glass,u,y-.36,z,w*.22,.12,2.53)
   B(white,u,y-.45,z,.13,.08,2.5);B(white,u,y-.45,z+.32,w*.22,.1,.12);B(white,u,y-.54,z-1.41,w*.31,.64,.17,.03)
 B(roof,x+w*.21,y+5,h+2,1.1,1.1,3)
for j in range(-5,6):house(j*11,18+abs(j%2)*2,10.8,random.choice([11,15,19,21]),[pink,blue,butter,mint][j%4],[red,blue,ink][j%3])
for x in (-19,19):house(x,2,10,14,butter,red)
# clock tower
tx=5.9;ty=10
B('ffc06b',tx,ty,15,6,6,30,.15)
for j in range(5):
 B(white,tx,ty,5*j+5,6.4,6.5,.45,.06)
 for a in [-1.65,0,1.65]:
  B(ink,tx+a,ty-3.07,5*j+2.6,.85,.22,3,.095)
  B('ffb1442',tx+a,ty-3.21,5*j+2.9,.56,.12,2,.04)
for z in [24.8,30.1]:B(red,tx,ty,z,7,7,.63,.1)
for r,y,c in [(5.34,6.9,ink),(5,6.68,gold),(4.63,6.49,white)]:B(c,tx,y,27.5,r,r,.24,-2,(P/2,0,0))
for j in range(12):
 a=j*P/6;B(ink,tx+1.94*sin(a),6.32,27.5+1.94*cos(a),.12,.12,.36,.025,(0,a,0))
for a,l in [(1.08,1.8),(-.69,1.46)]:B(ink,tx+l*.5*sin(a),6.22,27.5+l*.5*cos(a),.158,.15,l,.035,(0,a,0))
B(blue,tx,ty,34.3,9,9,8.1,-3);B(gold,tx,ty,38.5,1,1,1,-1)
# patisserie
B('ff906d',-6,8,5.2,15,7,10.4,.16)
for x in (-10,-6,-2):
 B(ink,x,4.48,3.34,3.7,.28,6.45,.1)
 B('ffad526',x,4.29,3.48,3.35,.15,5.9)
 B(white,x,4.17,4.2,3.48,.11,.12)
 B(white,x,4.17,3.1,.11,.14,6.1)
for j in range(17):
 x=-13.2+.9*j;c=white if j%2 else red
 B(c,x,3.49,7.12,.91,2.93,.19,.055,(.32,0,0));B(c,x,2.12,6.55,.91,.21,.81,.099)
B(red,-6,4.14,9,13.9,.6,2.38,.22);text('CHERRY  BAKERY',-6,3.8,9,1.29,'ffe9a52')
B(white,-6,7.95,10.44,15.5,7.4,.45,.08)
for j in range(5):B('aa3554',-6,7.9,10.95+j*.64,15.5,7.6-j*1.41,.85,.085)
B('ffd396',0,0,-.31,98,88,.55)
for j in range(-6,8):
 for k in range(-5,5):B(random.choice(['867e8d','77789a','7b7390']),k*3.1+(j%2)*1.55,j*2,-.095,3.075,1.98,.19,.02)
for t in [-1,1]:
 for y in [-2,6,15]:
  x=12*t;B(wood,x,y,3,.65,.65,6,-2)
  for k in range(6):B([lime,'4fbd63','73d94e'][k%3],x+1.7*sin(k),y+1.7*cos(k),6+1.5*sin(3*k),4.4,4.4,4.6,-1)
 for z in [0,1]:
  x=t*(7.7+z*2);y=-.5+3*z
  B(mint,x,y,.66,3.5,2.3,1.35,.15)
  for j in range(16):B(random.choice([red,gold,white,pink]),x+random.uniform(-1.62,1.62),y+random.uniform(-1,1),1.5+random.random()*.25,.48,.48,.45,-1)
for j in range(-11,12):
 B([gold,red,mint,blue,pink][j%5],j,1,15.9+.019*j*j,1,.11,1.42,-3,(P,0,0))
 B(ink,j,1,16.57+.019*j*j,1.05,.07,.076,0,(0,-.038*j,0))
for c in ['867e8d','77789a','7b7390']:material(c).node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.22
for x in [-10,-2,7]:
 light('POINT',(x,2.8,5.5),(1,.37,.105),850,1.7)
for x in [-9,9]:
 B(ink,x,1,4,.19,.19,8,-2);B('ffcf632',x,1,8,1,1,1.5,-2);B(ink,x,1,9,1.7,1.7,.72,-3);light('POINT',(x,1,8),(1,.49,.15),580,.8)
for j in range(41):
 x=(j-20)*.6
 B('ffce632',x,1,11.7+.018*x*x,.17,.17,.2,-1);B(ink,x,1,11.88+.018*x*x,.64,.04,.046,0,(0,-.036*x,0))
for j in range(85):
 B('fffbe52',random.uniform(-58,58),65,random.uniform(25,104),.16,.14,.16,-1)
B('ffebca2',-11,52,53,8,8,8,-1)
# floating lanterns and high clouds
for j in range(22):
 x=random.choice([-1,1])*random.uniform(5,21);z=random.uniform(12,72);y=random.uniform(4,18)
 B('ff79373',x,y,z,.81,.81,1.15,.16);B(gold,x,y,z-.56,.65,.65,.11)
for j in range(38):
 B('c5d8ff',random.uniform(-30,30),random.uniform(4,26),random.uniform(38,42),11,9,5,-1)
if i in [1,2,3,4,5,6]:
 for u in [-1,1]:
  for j,c in enumerate([red,blue,gold,pink]):
   x=u*(5.7+sin(j*4));z=5+.8*j
   B(c,x,1.7,z,1.22,1.15,1.53,-1);B(white,x,1.7,z*.5,.025,.025,z)
if i in [1,2,3,4]:
 B(wood,0,-2.1,1.13,.68,.68,2.26,-2);B(wood,0,-2.1,.16,2.8,2.8,.32,-2)
 B(white,0,-2.1,2.32,4.56,4.56,.24,-2);B(gold,0,-2.1,2.46,3.91,3.91,.11,-2)
 for z,r in [(2.91,3.28),(3.62,2.57)]:
  B(pink,0,-2.1,z,r,r,.81,-2);B(white,0,-2.1,z+.32,r+.05,r+.05,.22,-2)
  for j in range(28):
   a=j*P/14;B(white,.48*r*sin(a),-2.1+.48*r*cos(a),z+.21,.26,.26,.39+.13*sin(j*2),-1)
 text('8',0,-2.11,4.67,1.43,'ffbd223')
 if i!=3:
  for j in range(8):
   a=j*P/4;x=1.01*sin(a);y=-2.1+1.01*cos(a);B('d20b27',x,y,4.19,.42,.42,.42,-1)
   B('42832e',x+.04,y,4.51,.042,.04,.32,0,(0,.32,0))
 else:
  for j in range(8):B('c93959',sin(j*P/4),-2.1+cos(j*P/4),4.055,.18,.17,.02,-1)
names={'l':'pov_kid','d':'pov_dad','g':'pov_grandpa','m':'pov_sister'}
styles={'l':dict(iris='#3a7ad0',freckles=True),'m':dict(iris='#6a4a2a',lashes=True,freckles=True),'d':dict(iris='#5a3a20',brow='#1a1410'),'g':dict(iris='#5a4a3a')}
env=json.load(open('env.json'))[str(i)];speaker=json.load(open('lines.json'))[i][0]
F=bt_face.FaceCache('cache');actors={}
def actor(w,x,y,actions,look='cam',yaw=0):
 av=bt_avatar.load(names[w],tag=w)
 bt_face.FACESTYLES[w]=styles[w]
 fc=bt_avatar.add_face(av,F.folder,w)
 acts=[[a[0],a[1],a[2]] for a in actions]
 e=dict(id=w,cast=w,act=acts,look=look,talk=w==speaker,face=acts[0][2])
 perf=bt_perform.Performer(dict(av=av,face=fc),e,dict(line='',chars=[e]),i,[],3,list(names),(env,50),F,w,seed=i*7+len(actors))
 actors[w]=(av['arm'],perf,x,y,yaw)
up=[0,-7,15];down=[0,-7,-5]
if i==0:actor('m',0,0,[(0,'shrug','smug'),(.57,'gasp','shocked'),(1.28,'float','panic')])
if i==1:actor('m',2.08,.5,[(0,'clap','joy'),(1.5,'cheer','excited')])
if i==2:actor('d',0,.55,[(0,'present','proud'),(1.7,'nod','happy')])
if i==3:actor('d',0,.55,[(0,'think','thinking'),(.83,'gasp','shocked'),(1.94,'handshead','panic')])
if i==4:actor('d',-2.58,0,[(0,'hips','grumpy'),(.41,'point','angry'),(2,'cross','thinking')],[3,-4,4],.41)
if i==5:actor('l',0,0,[(0,'shake','shocked'),(.63,'shrug','confused'),(1.38,'point','smug'),(2.36,'hips','proud')])
if i==6:actor('m',0,0,[(0,'cross','grumpy'),(1.3,'shake','smug'),(2.32,'flinch','worried')])
if i==7:actor('m',0,0,[(0,'gasp','shocked'),(.82,'float','panic'),(2.2,'handshead','scared')],down)
if i==8:actor('m',0,0,[(0,'stop','worried'),(1.05,'shake','nervous'),(2.3,'gasp','shocked')])
if i==9:actor('m',2,0,[(0,'float','panic'),(1.3,'handshead','scared'),(2.27,'float','shocked')])
if i in (10,13,16,18):actor('l',0,0,{10:[(0,'gasp','worried'),(.44,'point','angry'),(1.84,'beckon','worried')],13:[(0,'think','thinking'),(1,'shrug','confused'),(2,'gasp','shocked')],16:[(0,'gasp','shocked'),(.7,'armsup','confused'),(2,'shrug','worried')],18:[(0,'think','thinking'),(.58,'shrug','confused'),(1.77,'cross','smug')]}[i],up)
if i==11:actor('m',2,0,[(0,'handshead','cry'),(.93,'shrug','scared'),(1.88,'stop','worried')])
if i==12:
 actor('m',1.9,0,[(0,'float','scared'),(1.94,'gasp','shocked'),(2.5,'shrug','confused')])
 actor('l',-2.1,-.17,[(0,'point','happy'),(1.9,'think','thinking')],[2,0,9],.54)
if i in (14,15,17,19):
 actor('g',0,0,{14:[(0,'hush','nervous'),(.77,'wave','wink'),(1.82,'shrug','smug')],15:[(0,'wave','joy'),(1.7,'float','happy')],17:[(0,'scratch','nervous'),(.9,'shrug','worried'),(2.21,'facepalm','deadpan')],19:[(0,'proud','smug'),(.52,'nod','wink'),(1.12,'gasp','shocked'),(1.65,'float','panic')]}[i])
def sm(a):
 a=min(1,max(0,a));return a*a*(3-2*a)
def frame(f):
 t=f/24;u=sm(f/71)
 z={0:9*sm((t-.55)/2.2),7:10*u,8:10+.86*sm((t-2.4)/.55),9:10.86+23*u,11:33.86-1.3*sm((t-2.2)/.8),12:32.56-30.2*sm(t/1.98)}.get(i,0)
 if i in (14,15,17,19):z=48+(24*sm((t-1.16)/1.72) if i==19 else 0)
 if z>.1:z+=sin(t*4)*.139
 def shot(x,d,h,a,lens=25,pan=0,y=0,roll=0):
  cam.location=(x+pan,y-d,h);v=Vector((x,y,a))-cam.location;cam.rotation_euler=v.to_track_quat('-Z','Y').to_euler();cam.rotation_euler.rotate_axis('Z',roll)
  cam.data.lens=lens;cam.data.dof.focus_distance=v.length;key.location=(x+2,y-4,a+2.8)
 if i==0:shot(0,7.7+7*u,4.6+z*.68,3.75+z-.92*u,24,2-4*u)
 if i==1:shot(1,19-6*u,9-3*u,4.1,24,-4+6*u)
 if i==2:shot(0,8.7-1.6*u,9.85-.75*u,3.76,24,2.4-4.8*u,-2.1)
 if i==3:
  if t<1.13:shot(0,5.9-1.15*t,7.1,4.13,26,-1,-2.1)
  else:shot(0,6.45-1.05*u,5.57,4.49,27,-1.34+.7*u,.55)
 if i==4:shot(-2.58,8-2*u,5.13,4.32,25,-1.64+1.6*u)
 if i==5:
  if t<1.32:shot(0,6.8-.96*t,4.92,4.24,27,-1)
  else:shot(0,10.5-1.3*u,2.04,2.91,25,2)
 if i==6:shot(0,8.3-2.4*u,4.62,4.13,26,1.95-3.56*u)
 if i==7:shot(0,13+3*u,4+z*.8,z+2.94,23,3-4*u)
 if i==8:shot(0,7.64-1.35*u,5.6+z,z+4,26,-1.96+3*u)
 if i==9:shot(3.4,17.4+3*u,z+3.5,z+3.1,23,3-5*u)
 if i in (10,16):shot(0,6.8+2*u,8.3,3.65,25,-1+3*u)
 if i==11:shot(2,7.7-1.36*u,z+4.6,z+4.02,26,2.4-3*u)
 if i==12:shot(0,16,6.1+z*.84,3+z*.77,21,-2+3*u)
 if i in (13,18):shot(0,7.8-1.94*u,5.83,4.11,26,1.4-2*u)
 if i==14:shot(0,10-4*u,z+3,z+3.93,26,-2+3*u)
 if i==15:shot(0,11+13*u,z+3+7*u,z+2.88,24,3-7*u)
 if i==17:shot(0,8.33-1.65*u,z+4.5,z+4.08,26,-2+3*u)
 if i==19:
  if t<1.16:shot(0,6.24-.71*t,z+4.46,z+4.16,26,1.04)
  else:shot(0,14+5*u,50+u*3,51+(z-48)*.38,21,-1.75)
 for w,(arm,perf,x,y,yaw) in actors.items():
  h=z if w in 'mg' else 0
  arm.location=(x+.22*sin(t*2.3)*(h>.2),y,h);arm.rotation_euler=(0,0,yaw+.07*sin(3*t))
  perf.frame(t,dict(pose='idle',ts=1),list(cam.location),{})
  if h>.25:arm.rotation_euler.y+=.112*sin(t*3)
 s.render.filepath=os.path.abspath('fr/%04d.jpg'%f)
 b.context.view_layer.update();b.ops.render.render(write_still=True)
os.makedirs('fr',exist_ok=True)
for f in [36]+[x for x in range(72) if x!=36]:frame(f)
