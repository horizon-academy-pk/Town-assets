import os,sys,math,bpy,json,random,bisect
from mathutils import Vector,Quaternion
from PIL import Image,ImageDraw
from math import sin,cos,pi
V=Vector
import os,sys,math,bpy
from mathutils import Vector,Quaternion
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.join(os.environ['BT_ASSETS'],'code'))
import bt_avatar as av,bt_city as city
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(o,c):
    m=city.basic(str(c),c);o.data.materials.append(m);return o
def beam(a,b,r,c):
    a,b=Vector(a),Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=(b-a).length,location=(a+b)/2)
    o=mat(bpy.context.object,c);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def box(p,dim,c):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=mat(bpy.context.object,c);o.dimensions=dim;return o
actor=av.load('max',loc=(0,1.4,0),eyewear='forehead')
arm=actor['arm'];head=arm.pose.bones['Head']
print('HEIGHT',actor['info'],flush=True)
tower=bpy.data.collections.new('Hollowmere tower');sc.collection.children.link(tower);city.clock_tower(tower,0)
s=.12
for o in tower.objects:
    o.location=Vector((-2.7,-.9,-2.25))+o.location*s;o.scale=(s,)*3
clock=Vector((-2.7,-.9+1.9*s,-2.25+60.5*s))
# Animate the originally painted hands independently of the clock dial.
im=Image.open('/tmp/clock.png');ImageDraw.Draw(im).ellipse((60,60,452,452),fill=(230,222,200));im.save('/tmp/dial.png')
bpy.data.materials['clockface'].node_tree.nodes.get('Image Texture').image=bpy.data.images.load('/tmp/dial.png')
hands=[]
for l in (.43,.29):
    o=beam(clock,clock+Vector((0,0,l)),.022,'#241e26');hands.append((o,l))
swing=Vector((2.65,-.65,1.35))
for x in (1.8,3.5):
    for y in (-1.15,.15):beam((x,y,0),(x,-.5,3.8),.06,'#238d89')
beam((1.68,-.5,3.8),(3.62,-.5,3.8),.08,'#238d89')
for x in (2.18,3.12):beam((x,-.65,1.35),(x,-.5,3.75),.026,'#ad963f')
box(swing,(1.13,.55,.13),'#ed974b')
box((0,0,-.15),(200,200,.3),'#a29a80')
def light(pos,power,size,color):
    bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;o.rotation_euler=(Vector((0,0,2))-o.location).to_track_quat('-Z','Y').to_euler()
light((-4,-6,10),1300,7,(1,.88,.73));light((4,1,8),950,6,(.7,.84,1))
sc.world=bpy.data.worlds.new('sky');sc.world.color=(.36,.42,.48)
bpy.ops.object.camera_add(location=(0,-13,6));cam=bpy.context.object;sc.camera=cam;cam.rotation_euler=(Vector((0,0,2.9))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=14.8
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.render.resolution_x=540;sc.render.resolution_y=960;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
def ease(a,b,t):
    u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
sc.cycles.samples=4;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1;sc.render.use_persistent_data=True
sc.render.resolution_x=432;sc.render.resolution_y=768
world=sc.world;world.use_nodes=True;wn=world.node_tree;back=wn.nodes.get('Background');back.inputs[0].default_value=(.65,.43,.40,1);back.inputs[1].default_value=.65
rng=random.Random(19)
def empty(name):
 o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);return o
def uv(pos,dims,color,name,emit=0):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=pos);o=bpy.context.object;o.name=name;o.scale=dims;o.data.materials.append(city.basic(name+color,color,.55,0,color,emit));return o
# The chains and seat pivot together.
pivot=empty('swing axle');pivot.location=(2.65,-.5,3.8)
for o in list(sc.objects):
 if o.type=='MESH' and (abs(o.location.z-2.55)<.06 and abs(o.location.x-2.65)<.55 or (o.location-swing).length<.05):
  o.parent=pivot;o.location-=pivot.location
# Hollowmere building facades and garden across the schoolyard.
for j in range(9):
 o=city.building(sc.collection,-1,-10,19,2+j%3,city.PAL[j],name='Hollowmere facade')
 o.scale=(.24,)*3;o.rotation_euler.z=-pi/2;o.location=(-20+j*5,6.6+j%2,0)
for m in bpy.data.materials:
 if m.name.startswith('win_'):m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.65
for x in range(-15,17,2):
 box((x,4.7,.72),(.12,.13,1.44),'#d7c6ac')
for z in (.6,1.15):box((0,4.7,z),(32,.12,.12),'#d7c6ac')
for j in range(21):
 x=rng.uniform(-17,17);y=rng.uniform(5,8);h=rng.uniform(2.5,5)
 beam((x,y,0),(x,y,h*.80),.105,'#674538')
 for i in range(3):
  uv((x+rng.uniform(-.55,.55),y+.1*i,h+rng.uniform(-.4,.4)),(1.05,.9,1.15),rng.choice(['#a86a49','#bd8752','#87906a','#aa805c']),'leaves')
for j in range(32):
 x=-8+j*.54;z=6.4-.68*(1-(x/9)**2)
 if j: beam((x-.54,3,last),(x,3,z),.012,'#63505a')
 uv((x,3,z-.06),(.057,.057,.078),'#ffdd92','fairy light',3)
 last=z
for l in bpy.data.lights:
 if l.type=='AREA':l.energy*=1.4
def bird(idx):
 root=empty('silver bird');pieces=[];wings=[];feet=[]
 def piece(pos,dim,c,n,emit=.45):
  o=uv(pos,dim,c,n,emit);o.parent=root;pieces.append(o);return o
 piece((0,0,.19),(.22,.32,.25),'#a8dfe8','body')
 piece((0,-.20,.44),(.195,.185,.195),'#d4f1f3','head')
 for sg in [-1,1]:
  piece((sg*.131,-.327,.471),(.034,.039,.039),'#162430','eye',0)
  w=piece((sg*.22,.03,.22),(.30,.179,.058),'#97c6e2','wing');wings.append(w)
  foot=piece((sg*.089,-.06,-.022),(.04,.108,.035),'#e8bc77','foot');feet.append(foot)
 piece((0,-.42,.404),(.057,.122,.054),'#f4ba76','beak')
 tail=piece((0,.305,.22),(.112,.24,.066),'#80adc8','tail');tail.rotation_euler.x=.32
 return root,pieces,wings,feet
birds=[bird(i) for i in range(4)]
feather=uv((0,0,0),(.058,.03,.235),'#d2f5ff','silver feather',.7)
dur=json.load(open('timing.json'));starts=[0]
for D in dur:starts.append(starts[-1]+D)
def sm(x):return max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
def bone(b,axis,angle):
 pb=arm.pose.bones[b];q=pb.bone.matrix_local.to_quaternion();pb.rotation_quaternion=q.inverted()@Quaternion(axis,angle)@q
# Camera target, relative position, and vertical field size for every narrated beat.
views=['tower','face','dial','swing','feet','bird','flock','birdface','dial','maxbird','chain','push','bird','push','birdface','flock','flight','return','scarf','wide','scarf']
def stage(t):
 idx=min(20,bisect.bisect_right(starts,t)-1);p=(t-starts[idx])/dur[idx];step=sm(p)
 amp=.015 if idx<3 else .085 if idx<11 else .30 if idx<=14 else .10
 pivot.rotation_euler.x=amp*sin(t*2.2)
 accu=0 if idx<4 else sm(p) if idx==4 else 1
 arm.location=(.15+.91*accu,1.15-.37*accu,.035*abs(sin(t*4))*int(idx==4))
 if idx in (11,12,13):arm.location.x+=.2*sm(p)*sin(pi*p)
 base=arm.location+actor['J']['Head']
 bpy.context.view_layer.update();seat=pivot.matrix_world@V((0,-.15,-2.45));home=seat+V((0,0,.11))
 flock=V((2.5+1.4*sin(t*.37),4.2,6.5+.4*sin(t*.85)))
 hero=home.copy()
 scarf=arm.location+V((0,-.58,3.61))
 if idx==16:hero=home.lerp(flock,step);hero.z+=1.0*sin(pi*p)
 if idx==17:hero=flock.lerp(scarf+V((.46,-.18,.17)),step);hero.z+=.55*sin(pi*p)
 if idx==18:hero=(scarf+V((.46,-.18,.17))).lerp(V((6,4,9)),step)
 gaze=clock if idx in (0,1,8,9) else flock if idx in (6,15) else hero
 if idx==0:gaze=base+V((0,-5,0)).lerp(clock-base,sm(p*2))
 if idx==2:gaze=clock.lerp(home,sm((p-.55)*3))
 if idx in (18,19,20):gaze=clock if idx==18 and p>.5 else seat if idx==19 else base+V((.5,-4,-1.9))
 d=(gaze-base).normalized();yaw=math.atan2(d.x,-d.y);arm.rotation_euler.z=yaw*.65
 rest=head.bone.matrix_local.to_quaternion();local=arm.rotation_euler.to_quaternion().inverted()@d
 head.rotation_quaternion=rest.inverted()@V((0,-1,0)).rotation_difference(local)@rest
 for side,sg in [('Left',1),('Right',-1)]:
  lift=.09+.028*sin(2*t+sg)
  if idx in (4,5,7,15,17):lift+=.18*sin(pi*p)**2
  if idx in (11,12,13) and sg==1:lift+=.7*abs(sin(t*1.1))
  bone(side+'UpperArm',V((0,1,0)),sg*lift)
  bone(side+'UpperLeg',V((1,0,0)),sg*.21*sin(t*5)*int(idx==4)*sin(pi*p))
  if idx in (11,12,13) and sg==1:bone(side+'LowerArm',V((1,0,0)),.62*sin(t*2.2))
  else:bone(side+'LowerArm',V((1,0,0)),.08)
 bpy.context.view_layer.update()
 if idx in (1,3,7,15):
  forward=(arm.matrix_world.to_quaternion()@head.matrix.to_quaternion()@rest.inverted()@V((0,-1,0))).normalized()
  assert math.degrees(forward.angle((gaze-arm.matrix_world@head.head).normalized()))<2
 feather.hide_render=idx<18;feather.location=arm.matrix_world@V((.32,-.65,3.64));feather.rotation_euler.y=.55
 for n,(b,parts,ws,feet) in enumerate(birds):
  for o in parts:o.hide_render= (idx<4 or idx==4 and (p<.28 or o not in feet) or idx>=19) if n==0 else idx not in (6,15,16,17)
  b.location=hero if n==0 else flock+V(((n-2)*1.04,.4*n,.3*(-1)**n))
  if idx==17 and n:b.location.x+=p*7
  b.rotation_euler.z=(-.4+.35*sin(t*1.5)) if not n else -.9
  for k,w in enumerate(ws):
   sg=2*k-1;flap=sin(t*(9 if n or idx>=15 else 3)+n);w.rotation_euler.y=sg*(.42+.68*flap)
   w.location.x=sg*(.21+.05*cos(t*4));w.location.z=.25+.028*sin(t*7)
 for k,(o,l) in enumerate(hands):
  a0=(pi/2 if k==0 else 1.70);angle=math.atan2(seat.x-clock.x,seat.z-clock.z)
  blend=0 if idx<2 else sm(p*2) if idx==2 else 1-sm(p) if idx==18 else 0 if idx>18 else 1
  a=a0*(1-blend)+angle*blend+(.09*sin(t*11) if idx in (8,9,11,12,13) else 0)+(.1 if idx>=19 and k==0 else 0)
  vec=V((sin(a),0,cos(a)));o.location=clock+V((0,-.055-k*.035,0))+vec*l/2;o.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
 face=arm.location+V((0,0,4.53));v=views[idx]
 table={'tower':(clock+V((.36,0,-.20)),(1,-9,-.8),5.4),'face':(face,(-2.5,-7,-.65),3.15),'dial':(clock,(.15,-8,.1),2.7),'swing':(seat+V((0,0,.68)),(-1.4,-8,.8),5.0),'feet':(home+V((0,0,.13)),(1,-6,.34),2),'bird':(hero+V((0,0,.33)),(.8,-7,.4),2.35),'flock':(flock,(0,-8,-1.8),6.4),'birdface':(hero+V((0,0,.3)),(.8,-6,.18),1.7),'maxbird':(face.lerp(hero,.49),(.45,-8,-.25),6.9),'chain':(seat+V((.25,0,1.18)),(-.7,-7,.3),3.9),'push':(seat.lerp(face,.50),(2,-8,-1.45),6.4),'flight':(hero+V((0,0,.2)),(0,-8,-.75),5.7),'return':(hero+V((0,0,.2)),(1,-8,-.4),4.0),'scarf':(scarf+V((0,0,.43)),(1,-6,-.42),3.15),'wide':(V((.55,.1,3.0)),(-.3,-10,.3),13.4)}
 target,offset,zoom=table[v]
 if idx==2 and p>.55:target=clock.lerp(seat,sm((p-.55)/.45));zoom=2.7+2*sm((p-.55)/.45)
 if idx==0 and p>.55:target=target.lerp(face,sm((p-.55)/.45));zoom=5.4-1.1*sm((p-.55)/.45)
 cam.location=target+V(offset)+V((.38*(p-.5),0,.12*sin(pi*p)));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=zoom*(1-.08*step)
 return idx

import subprocess
from pathlib import Path
out = Path('/kaggle/working')
prefs=bpy.context.preferences.addons['cycles'].preferences
for backend in ('OPTIX','CUDA'):
    prefs.compute_device_type=backend
    prefs.refresh_devices()
    devices=[device for device in prefs.devices if device.type==backend]
    if devices:
        for device in prefs.devices: device.use=device.type==backend
        break
else:
    raise RuntimeError('Blender could not find an active Kaggle GPU')
sc.cycles.device='GPU'
sc.cycles.samples=24
sc.render.resolution_x=720
sc.render.resolution_y=1280
sc.cycles.use_denoising=True
fps=24
times=[(a+b)/2 for a,b in zip(starts,starts[1:])]
proof=[]
for i,t in enumerate(times):
    stage(t)
    sc.render.resolution_percentage=40
    sc.render.filepath=os.path.abspath(f'proof-{i:02}.jpg')
    bpy.ops.render.render(write_still=True)
    proof.append(sc.render.filepath)
sheet=Image.new('RGB',(7*144,3*256))
for i,path in enumerate(proof):
    with Image.open(path) as im: sheet.paste(im.resize((144,256)),((i%7)*144,(i//7)*256))
sheet.save(out/'chk.jpg',quality=90)
sc.render.resolution_percentage=100
Path('frames').mkdir(exist_ok=True)
for frame in range(round(starts[-1]*fps)):
    shot=stage(frame/fps)
    sc.render.filepath=os.path.abspath(f'frames/{frame:05}.jpg')
    bpy.ops.render.render(write_still=True)
    if frame%120==0: print('Shot',shot+1,'frame',frame,flush=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(fps),'-i','frames/%05d.jpg','-i','sound.m4a','-vf','ass=words.ass','-c:v','libx264','-pix_fmt','yuv420p','-crf','21','-c:a','copy','-shortest','-movflags','+faststart',str(out/'The_Thirteenth_Bell.mp4')],check=True)
