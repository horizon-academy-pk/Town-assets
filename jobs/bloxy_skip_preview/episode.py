import os, sys, json, math, bisect
from pathlib import Path
import bpy as b
from mathutils import Vector as V
ROOT=Path.cwd(); sys.path.insert(0,str(ROOT/'code')); os.environ['BT_ASSETS']=str(ROOT)
import bt_avatar,bt_face,bt_perform
D=json.loads("{\"shots\":[[\"class\",\"I skipped ten seconds of my math class.\",\"remote\",\"hold\",\"bored\"],[\"class\",\"When I opened my eyes, the entire school was empty.\",\"empty\",\"gasp\",\"shocked\"],[\"class\",\"In our town, everyone gets a remote that lets them skip boring moments.\",\"rule\",\"present\",\"confident\"],[\"home\",\"I'd used mine to skip homework,\",\"desk\",\"read\",\"bored\"],[\"class\",\"lectures,\",\"lecture\",\"slump\",\"bored\"],[\"home\",\"and even Dad's terrible jokes.\",\"dad\",\"laugh\",\"happy\"],[\"class\",\"But this time, something was different.\",\"remote\",\"think\",\"worried\"],[\"class\",\"My classroom was empty.\",\"empty\",\"lookaround\",\"shocked\"],[\"hall\",\"The cafeteria was closed.\",\"closed\",\"reach\",\"worried\"],[\"hall\",\"And my phone had seventeen missed calls from Sam.\",\"phone\",\"gasp\",\"shocked\"],[\"hall\",\"Then I noticed something on the wall.\",\"poster\",\"point\",\"curious\"],[\"hall\",\"A poster congratulating Sam for winning the school talent show.\",\"posterDetail\",\"read\",\"surprised\"],[\"hall\",\"But the talent show wasn't supposed to happen until tonight.\",\"clock\",\"handshead\",\"panic\"],[\"hall\",\"I ran to the security office\",\"run\",\"lookaround\",\"worried\"],[\"office\",\"and checked the recordings.\",\"screen\",\"type\",\"worried\"],[\"hall\",\"There I was, walking through the hallway.\",\"recordWalk\",\"wave\",\"happy\"],[\"lunch\",\"Eating lunch.\",\"recordLunch\",\"hold\",\"happy\"],[\"hall\",\"Talking to my friends.\",\"recordFriends\",\"wave\",\"happy\"],[\"stage\",\"Even sitting in the audience during Sam's performance.\",\"recordStage\",\"clap\",\"happy\"],[\"office\",\"But I couldn't remember any of it.\",\"reaction\",\"handshead\",\"shocked\"],[\"office\",\"Then I looked at my remote.\",\"remote\",\"hold\",\"worried\"],[\"office\",\"I'd accidentally switched it from seconds to hours.\",\"hours\",\"gasp\",\"shocked\"],[\"office\",\"The remote didn't skip time.\",\"reaction\",\"think\",\"worried\"],[\"office\",\"It skipped my memories.\",\"reaction\",\"slump\",\"sad\"],[\"yard\",\"I found Sam sitting outside the school, holding his trophy.\",\"sam\",\"wave\",\"sad\"],[\"yard\",\"He looked at me and said,\",\"samClose\",\"present\",\"happy\"],[\"yard\",\"Did you like my performance?\",\"samClose\",\"shrug\",\"hopeful\"],[\"yard\",\"I didn't know what to say.\",\"reaction\",\"sigh\",\"sad\"],[\"stage\",\"He'd practiced for months,\",\"practice\",\"hold\",\"worried\"],[\"stage\",\"and I'd promised to watch him.\",\"recordStage\",\"clap\",\"happy\"],[\"yard\",\"Technically, I was there.\",\"reaction\",\"think\",\"sad\"],[\"yard\",\"But I'd missed everything.\",\"reaction\",\"slump\",\"sad\"],[\"office\",\"I handed my remote to the school office.\",\"handoff\",\"reach\",\"determined\"],[\"yard\",\"Then I asked Sam to perform one more time.\",\"pair\",\"beckon\",\"happy\"],[\"yard\",\"Just for me.\",\"samClose\",\"nod\",\"happy\"],[\"yard\",\"He smiled, stood on a bench, and started singing.\",\"sing\",\"present\",\"joy\"],[\"yard\",\"For the first time, I didn't want to skip a single second.\",\"ending\",\"clap\",\"joy\"]],\"cuts\":[0,115,254,427,519,552,632,723,791,859,986,1090,1228,1367,1458,1526,1630,1674,1742,1858,1961,2052,2168,2247,2315,2454,2546,2625,2717,2785,2877,2945,3013,3128,3255,3311,3438,3600]}")
SHOTS=D['shots']; CUTS=D['cuts']; FPS=30
OUT=ROOT/'out'; OUT.mkdir(exist_ok=True)
def mat(c,glow=0):
 k=c+str(glow)
 if k in mats:return mats[k]
 m=b.data.materials.new(k);m.use_nodes=True
 q=m.node_tree.nodes['Principled BSDF'];col=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,)
 q.inputs['Base Color'].default_value=col;q.inputs['Roughness'].default_value=.54
 q.inputs['Emission Color'].default_value=col;q.inputs['Emission Strength'].default_value=glow
 mats[k]=m;return m
def box(n,p,d,c,bev=.035):
 b.ops.mesh.primitive_cube_add(size=1,location=p);o=b.context.object;o.name=n;o.dimensions=d;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat(c))
 if bev:
  m=o.modifiers.new('round edges','BEVEL');m.width=bev;m.segments=2
 return o
def txt(t,p,size=.48,c='24354c',rot=(math.pi/2,0,0)):
 d=b.data.curves.new(t,'FONT');d.body=t;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.004
 o=b.data.objects.new(t,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=rot;d.materials.append(mat(c,.12));return o
def light(p,target,power,size,color):
 d=b.data.lights.new('softbox','AREA');o=b.data.objects.new('softbox',d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler();d.energy=power;d.size=size;d.color=color
def table(x,y):
 box('laminated tabletop',(x,y,2.7),(4,2.3,.23),'ad956e')
 for dx in [-1.7,1.7]:
  for dy in [-.8,.8]:box('steel leg',(x+dx,y+dy,1.29),(.18,.18,2.55),'435565')
def chair(x,y):
 box('seat',(x,y,1.62),(1.75,1.6,.22),'3b8a9c');box('back',(x,y+.7,2.52),(1.75,.18,1.65),'3b8a9c')
 for dx in [-.7,.7]:
  for dy in [-.6,.6]:box('leg',(x+dx,y+dy,.75),(.13,.13,1.5),'566475')
def screen(title,p,sub='',width=5):
 x,y,z=p;box('screen housing',p,(width,.30,width*.60),'182433');box('screen',(x,y-.18,z),(width-.25,.05,width*.60-.25),'425c76')
 txt(title,(x,y-.22,z+.36),width*.115,'ffffff')
 txt(sub,(x,y-.22,z-.45),width*.08,'97eaf7')
def avatar(key,asset,act,face,second='keep',look='cam',sit=False):
 av=bt_avatar.load(asset,tag=key);bt_face.FACESTYLES[key]=dict(iris='#3a7ad0' if key=='leo' else '#604225',freckles=key=='leo')
 fc=bt_avatar.add_face(av,cache.folder,key); e=dict(id=key,cast=key,act=[(0,act,face),(1.2,second,face)],face=face,talk=False,look=look,sit=sit)
 perf=bt_perform.Performer(dict(av=av,face=fc),e,dict(line='',chars=[e]),1,[],8,[key],([0]*1360,50),cache,key,seed=7)
 assert av['arm'].type=='ARMATURE' and fc
 return av['arm'],perf
def place(a,p,angle,t,walk=False):
 arm,perf=a;arm.location=p;arm.rotation_euler=(0,0,angle);b.context.view_layer.update();perf.frame(t,dict(pose='walk' if walk else 'idle',ts=1),list(cam.location),{})
def hand(a):
 arm=a[0];h=arm.pose.bones['RightHand'];return arm.matrix_world@((h.head+h.tail)*.5)
def trophy(p):
 x,y,z=p;box('trophy base',(x,y,z),(.85,.65,.28),'422c20')
 b.ops.mesh.primitive_cone_add(vertices=32,radius1=.20,radius2=.54,depth=.8,location=(x,y,z+.52));b.context.object.data.materials.append(mat('f8c14f'))
def setup(i):
 global s,cam,mats,cache,leo,sam,dad,extra,remote,phone,scene,mode,holder
 scene,line,mode,act,face=SHOTS[i]; b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;mats={};cache=bt_face.FaceCache(str(ROOT/'face_cache'))
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=2;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1
 s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100;s.render.fps=30;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.use_persistent_data=True
 s.world=b.data.worlds.new('World');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.48,.62,.8,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
 cam=b.data.objects.new('Camera',b.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.lens=26;cam.data.clip_end=150
 box('floor',(0,0,-.15),(30,33,.3),'b2a991' if scene=='yard' else 'a8b4b8')
 if scene!='yard':
  box('back wall',(0,12,5.5),(30,.35,11),'e1d8bf')
  box('left wall',(-14,0,5.5),(.35,24,11),'c2d2db')
  box('right wall',(14,0,5.5),(.35,24,11),'d5e3e4')
  for x in [-10,-4,2,8]:
   box('wall trim',(x,11.76,.35),(6,.12,.6),'517284')
  for x in [-8,1,10]:
   box('window frame',(x,11.75,6.9),(4.6,.28,4.6),'f2f4ea');box('sky pane',(x,11.54,6.9),(4.05,.05,4.04),'8bbbd7')
   for dx in [-1,1]:box('window mullion',(x+dx,11.48,6.9),(.1,.09,4),'f7f7ef')
  for x in [-8,0,8]:
   for y in [-7,1,9]:box('tile seam',(x,y,.015),(7.9,.045,.02),'82949b',0)
 else:
  box('school facade',(0,12,5.5),(29,1,11),'c4a381')
  for x in [-10,-5,5,10]:
   box('window',(x,11.4,6.6),(3.8,.2,4.3),'557b9a')
   box('sill',(x,11.2,4.45),(4.1,.7,.2),'f3e3ca')
  box('entrance',(0,11.33,2.8),(5,.3,5.6),'35536a');txt('WESTWOOD SCHOOL',(0,11.25,8.8),.8)
  for x in [-12,12]:
   box('planter',(x,6,.45),(3,3,.9),'ae6942')
   for dx in [-.7,0,.7]:
    b.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1,location=(x+dx,6,1.6+abs(dx)));b.context.object.data.materials.append(mat('60824c'))
  box('bench',(2,2,1.6),(5,1.7,.24),'a76d3a')
  for x in [.1,3.9]:box('bench post',(x,2,.75),(.25,1.2,1.5),'47525b')
 if scene=='class':
  box('chalkboard',(0,10.9,5.9),(13,.2,4),'28534b');txt('MATH  /  10 × 10 = ?', (0,10.75,6.0),.7,'ffffff')
  for x in [-7,0,7]:
   for y in [1,7]:
    table(x,y);chair(x,y+1.8)
    if mode not in ('empty','rule'):box('notebook',(x,y,2.86),(1.3,.9,.09),'527cba')
 elif scene in ('home','lunch'):
  for x in [-7,0,7]:
   table(x,4);chair(x,5.8)
   box('tray',(x,4,2.85),(1.8,1.2,.1),'f3d6af')
  txt('CAFETERIA' if scene=='lunch' else 'HOME',(0,11.42,9.6),.72)
 elif scene=='hall':
  for x in [-10,-7,-4,4,7,10]:
   box('locker',(x,10.8,3.2),(2.3,1.5,6.4),'5194ab');box('locker handle',(x+.7,9.98,3.3),(.18,.14,.6),'e6eced')
  box('cafeteria shutters',(0,11,3),(4.6,.5,6),'61717c')
  for z in range(1,6):box('shutter rail',(0,10.7,z),(4.6,.14,.08),'b1bdc4')
  txt('CAFETERIA CLOSED',(0,10.65,6.8),.46)
  box('poster',(0,6,4.9),(4,.12,3.3),'ffefc0');txt('TALENT SHOW',(0,5.9,5.8),.43);txt('WINNER: SAM',(0,5.9,4.9),.45,'256379');txt('TONIGHT  7 PM',(0,5.9,3.98),.32)
 elif scene=='office':
  table(0,6);chair(0,8)
  screen('SECURITY CAM 03',(0,5.7,4.6),'19:42  PLAYBACK')
  screen('CAMERA 01',(-5,8,5.1),'SCHOOL HALL',5)
  box('keyboard',(0,4.7,2.85),(2.7,.8,.1),'202c3c')
 elif scene=='stage':
  box('platform',(0,5,.75),(14,8,1.5),'915b3d');box('curtain',(0,11,5.8),(15,.3,10),'883d58')
  for x in [-6,-4,4,6]:box('curtain fold',(x,10.8,5.8),(.4,.5,9.7),'ad5360')
  txt('TALENT SHOW',(0,10.55,8.7),.82,'f6df9b')
  for x in [-5,5]:chair(x,-3)
  trophy((3,5,2.0))
 key=(.90,.75,.53) if scene=='yard' else (.85,.93,1)
 light((3,-6,12),(0,3,3),2200,9,key);light((-8,5,8),(0,1,3),1700,7,(.68,.82,1));light((3,10,10),(0,0,3),2300,8,(1,.78,.52))
 leo=avatar('leo','pov_kid',act if mode not in ('samClose','sing','practice') else 'hold',face if face not in ('hopeful','curious','confident') else 'happy','lookaround' if scene=='hall' else 'nod')
 sam=avatar('sam','pov_sam','present' if mode in ('samClose','sing','practice','recordStage') else 'wave','happy','nod') if mode in ('sam','samClose','sing','practice','pair','ending','recordStage','recordFriends') else None
 dad=avatar('dad','pov_dad','laugh','happy','shrug') if mode=='dad' else None
 extra=avatar('extra','pov_newgirl','read','bored','nod') if mode in ('lecture','recordLunch','recordFriends','rule','handoff') else None
 remote=box('Remote',(0,0,-10),(.65,.22,1.1),'24354a',.09)
 # screen and controls are attached to remote using local coordinates
 for n,p,d,c in [('display',(0,-.13,.22),(.49,.055,.34),'4be6ce'),('skip',(0,-.15,-.23),(.30,.06,.28),'f4bb42')]:
  o=box(n,(0,0,0),d,c);o.parent=remote;o.location=p
 o=txt('10H' if mode=='hours' else '10S',(0,0,0),.19,'102435');o.parent=remote;o.location=(0,-.167,.23)
 phone=box('phone',(0,0,-10),(.88,.14,1.6),'162531',.08)
 o=box('phone display',(0,0,0),(.76,.035,1.46),'88a8d3');o.parent=phone;o.location=(0,-.09,0)
 o=txt('17 MISSED\nCALLS',(0,0,0),.16,'ffffff');o.parent=phone;o.location=(0,-.12,.15)
def frame(f,i):
 t=(f-CUTS[i])/30;dur=(CUTS[i+1]-CUTS[i])/30;u=t/dur; smooth=u*u*(3-2*u)
 # Camera targets and physical action positions
 a=V((0,0,0));sp=V((3.2,2,0));angle=0
 if mode=='run' or mode=='recordWalk':a=V((-3+6*smooth,-1+2*smooth,0));angle=-math.pi/2
 if mode in ('recordStage','practice'):sp=V((0,5,1.5));a=V((-2,-2,0))
 if mode=='sing':sp=V((2,2,1.8));a=V((-2,0,0))
 if mode in ('sam','pair','ending','samClose'):sp=V((2.3,2,0));a=V((-1.9,0,0));angle=-.55
 if mode=='handoff':a=V((-1.8,0,0))
 if mode=='screen':a=V((-2.8,3,0));angle=2.65
 if mode=='desk':a=V((-2,1.5,0));angle=2.7
 target=a+V((0,0,4.0));wide=mode in ('empty','rule','lecture','run','recordWalk','recordStage','recordFriends','recordLunch','pair','ending','dad','sam','sing')
 if wide:target=(a+sp)*.5+V((0,0,3.4)) if sam else a+V((0,1.8,3.6))
 if mode in ('samClose','practice'):target=sp+V((0,0,4.3))
 if mode=='sing':target=sp+V((0,0,3.65))
 if mode in ('poster','posterDetail'):target=V((0,5.9,4.9))
 if mode=='closed':target=V((0,10.8,4))
 if mode=='clock':target=a+V((0,0,4.3))
 if mode=='screen':target=V((0,5.55,4.7))
 if mode in ('remote','hours','phone'):target=a+V((.8,-.9,3))
 lens=18 if wide else 26
 dist=13 if wide else 7.6
 if mode in ('posterDetail','screen','hours','phone'):dist=5.6;lens=30
 if mode=='closed':dist=11
 side=(-1 if i%2 else 1)
 eye=target+V((side*(3.4-1.5*smooth),-dist+1.35*smooth,2 if wide else .6))
 cam.location=eye;cam.data.lens=lens;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
 place(leo,a,angle,t,mode in ('run','recordWalk'))
 if sam:place(sam,sp,.2,t)
 if dad:place(dad,(3,2,0),.1,t)
 if extra:place(extra,(-3.6,3.1,0),-.15,t)
 if mode in ('remote','hours','rule','handoff'):
  remote.location=hand(leo)+V((0,-.15,.2));remote.rotation_euler=(0,0,.08)
  if mode=='hours':target=remote.location;cam.location=target+V((.1,-3.5,.55));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 if mode=='phone':
  phone.location=hand(leo)+V((0,-.18,.18));target=phone.location;cam.location=target+V((.2,-4.5,.4));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 # Visible playback treatment for flashback evidence is composited in assembly.
 b.context.view_layer.update();s.render.filepath=str(OUT/f'{f:05d}.jpg');b.ops.render.render(write_still=True)
 print('FRAME',f,flush=True)
if __name__=='__main__':
 part=int(sys.argv[-1]); frames=range(3600*part//20,3600*(part+1)//20) if part>=0 else [30,300,850,1500,2100,2800,3500]
 last=-1
 for f in frames:
  i=bisect.bisect_right(CUTS,f)-1
  if i!=last:setup(i);last=i
  frame(f,i)
