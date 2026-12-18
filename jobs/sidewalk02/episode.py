import os,sys,math,urllib.request,hashlib,random,time
from math import *
from pathlib import Path
root=Path.cwd()
sys.path.insert(0,str(root/'code'));os.environ['BT_ASSETS']=str(root)
import bpy as b,bmesh,numpy as np
from mathutils import Vector as V,Matrix as M
import bt_avatar,bt_perform,bt_face
part=int(sys.argv[1]);preview=part<0
os.makedirs('out',exist_ok=True)
for name,sha in zip(['SchoolBus.fbx','sedan.glb','police.glb','suv.glb','Textures/colormap.png'],['08f74525747edde923baa2f6a13567c87476800c38161b800afb5c54d059fe71','f21b5f04b2f6139ab2a7ccb7a4e6381b19cd38c7943ef7a00d0e0f708e4f5af3','8fe5a07b051843072d2f06e0d7dc1d52abcde38992d7d92333b10820e71892ba','cc195543e412a3c6b7c94dee3313c9998522efc18a0a95a9438a4b476754ff4f','f3622a03a20c6696065cae9cbe391351be873508af190c2ebd1d420c055787a5']):
 p=root/'veh'/name;p.parent.mkdir(exist_ok=True,parents=True)
 url='https://raw.githubusercontent.com/'+('beep2bleep/FreeAssetsByKenneyNLandQuaternius/HEAD/FreeModels%20by%20Quaternius%5BPatreon%5D/Vehicles/Public%20Transport%20Pack%20-%20Feb%202017/FBX/' if name.endswith('fbx') else 'Arslan12216775/kenney_car-kit/HEAD/Models/GLB%20format/')+name
 if not p.exists():urllib.request.urlretrieve(url,p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
def obj(n,d=None):
 o=b.data.objects.new(n,d);s.collection.objects.link(o);return o
def material(c,metal=0,glow=0):
 if c in mats:return mats[c]
 m=b.data.materials.new(c);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];col=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,)
 bs.inputs['Base Color'].default_value=col;bs.inputs['Roughness'].default_value=.34;bs.inputs['Metallic'].default_value=metal;bs.inputs['Emission Color'].default_value=col;bs.inputs['Emission Strength'].default_value=glow
 mats[c]=m;return m
def prop(o,c,pos,par,bevel):
 o.data.materials.append(material(c));o.parent=par;o.location=pos
 if bevel:
  m=o.modifiers.new('Soft edges','BEVEL');m.width=bevel;m.segments=3;m.harden_normals=True
 return o
def box(c,pos,d,par=None,bev=.04):
 b.ops.mesh.primitive_cube_add(size=1);o=b.context.object;o.data.transform(M.Diagonal((*d,1)));return prop(o,c,pos,par,bev)
def cyl(c,pos,r,h,par=None,seg=32):
 b.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=h);return prop(b.context.object,c,pos,par,min(.02,h*.1))
def text(t,c,pos,w,par=None,h=.75):
 d=b.data.curves.new('letters','FONT');d.body=t;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.008;d.bevel_depth=.003;d.offset=.006
 o=obj('type',d);prop(o,c,pos,par,0);o.rotation_euler.x=pi/2;b.context.view_layer.update()
 k=min(h/o.dimensions.y,w/o.dimensions.x);o.scale=(k,)*3;return o
def light(p,tar,w,size,col):
 d=b.data.lights.new('soft','AREA');o=obj('light',d);o.location=p;o.rotation_euler=(V(tar)-V(p)).to_track_quat('-Z','Y').to_euler();d.energy=w;d.shape='DISK';d.size=size;d.color=col;return o
def vehicle(n):
 b.ops.object.select_all(action='DESELECT')
 path=str(root/'veh'/n)
 if n.endswith('fbx'):b.ops.import_scene.fbx(filepath=path)
 else:b.ops.import_scene.gltf(filepath=path)
 ls=list(b.context.selected_objects);par=obj(n)
 for o in ls:
  if not o.parent:o.parent=par
  if n=='SchoolBus.fbx':
   for slot in o.material_slots:
    slot.material={'Yellow':material('ffb510',.17),'Wheel':material('181923'),'Windows':material('234366',.55),'Bumper':material('343944',.48),'Lights':material('ffeebd',0,1.4),'Details':material('242335')}[slot.material.name]
  if n=='sedan.glb' and o.name.startswith('body'):
   bm=bmesh.new();bm.from_mesh(o.data);uv=bm.loops.layers.uv.active
   glass=[f for f in bm.faces if f.loops[0][uv].uv.x<.14 and (o.matrix_local@f.calc_center_median()).z>.77]
   bmesh.ops.delete(bm,geom=glass,context='FACES');bm.to_mesh(o.data);bm.free()
 return par
def cast(key,asset,acts,look='cam',**kw):
 av=bt_avatar.load(asset,tag=key)
 bt_face.FACESTYLES[key]=dict(iris='#386185' if key=='w' else '#60371e',lashes=key=='w')
 fc=bt_avatar.add_face(av,cache.folder,key);e=dict(id=key,cast=key,act=acts,face=acts[0][2],talk=False,look=look,idleAnim='stylish_idle',**kw)
 perf=bt_perform.Performer(dict(av=av,face=fc),e,dict(line='',chars=[e]),1,[],27,[key],([0]*1360,50),cache,key,seed=5)
 assert av['arm'].type=='ARMATURE' and len(av['arm'].pose.bones)>=15 and fc
 return av['arm'],perf
def pose(pair,pos,ang,t,k=1):
 a,p=pair;a.location=pos;a.rotation_euler=(0,0,ang);a.scale=(k,)*3;b.context.view_layer.update()
 p.frame(t,dict(pose='idle',ts=1),list(cam.location),{})
def hand(pair):
 b.context.view_layer.update();a=pair[0];h=a.pose.bones['RightHand'];return a.matrix_world@((h.head+h.tail)*.5)
def steering(t,a,c):return {'RUA':(56,18,0),'RLA':(45,0,0),'LUA':(56,-18,0),'LLA':(45,0,0),'Head':(0,9*sin(t*3),-4*sin(t*4))}
def holdsign(t,a,c):return {'RUA':(39,-18,19),'RLA':(65,0,0),'LUA':(8,0,-5),'Head':(-5+3*cos(t*2),12*sin(t*2.7),4*cos(t*2.5))}
def hammer(t,a,c):
 q=sin(pi*min(1,max(0,(t-14.36)/.76)))
 return {'RUA':(43+28*q,0,0),'RLA':(30+43*q,0,0),'Head':(-9+15*q,0,0)}
bt_perform.G.update(drive=steering,placard=holdsign,hammer=hammer)
def setup(kind):
 global s,cam,mats,cache,w,d,p,j,board,car,bus,cop,passer,gavel,card,blue,red,fill
 room=kind=='court'
 b.ops.wm.open_mainfile(filepath=str(root/'sets'/('office.blend' if room else 'hollowmere.blend')),load_ui=False)
 s=b.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=(2 if preview else int(os.getenv('SAMPLES','7')));s.cycles.use_denoising=True
 s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.transparent_max_bounces=6;s.cycles.sample_clamp_indirect=2;s.cycles.use_adaptive_sampling=False
 s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=35 if preview else 100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97;s.render.use_persistent_data=True;s.render.fps=24
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.19 if room else .02
 mats={};cache=bt_face.FaceCache('faces_temp')
 s.world=b.data.worlds.new('Sky');s.world.use_nodes=True;nt=s.world.node_tree;bg=nt.nodes['Background']
 if room:bg.inputs[0].default_value=(.5,.34,.21,1);bg.inputs[1].default_value=.26
 else:
  tex=nt.nodes.new('ShaderNodeTexEnvironment');tex.image=b.data.images.load(str(root/'hdr/roof.exr'));nt.links.new(tex.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.15
  for o in list(s.objects):
   if o.type=='LIGHT':o.hide_render=True
   elif o.type=='MESH':
    if o.name=='streets':
     for v in o.data.vertices:
      if v.co.x< -7.15:v.co.x-=min(5,max(0,(-7.15-v.co.x)*1.51))
    elif o.name.startswith(('car2','lamppost14','lamppost16')):o.hide_render=True
    else:
     a=np.array([o.matrix_world@V(c) for c in o.bound_box])
     if a[:,0].max()<0:o.location.x-=5
     elif a[:,0].min()< -6:
      for v in o.data.vertices:
       if (o.matrix_world@v.co).x<-6:v.co.x-=5
    if o.name.startswith('bld') and a[:,0].max()<0:
     for v in o.data.vertices:
      if v.co.x> -10.2:v.co.x=-10.2+(v.co.x+10.2)*.35
  light((-7,18,18),(-6,18,1),3600,14,(1,.85,.66))
  sun=obj('sun',b.data.lights.new('Day','SUN'));sun.data.energy=3;sun.data.angle=.13;sun.rotation_euler=(.47,-.16,.12)
 cam=obj('Camera',b.data.cameras.new('Portrait'));s.camera=cam;cam.data.sensor_width=32;cam.data.clip_start=.04;cam.data.clip_end=470;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=1.35
 material('dda744',.73);material('172034',.28);material('fff0ca',0,.3)
 if room:
  o=b.data.objects['office'];bm=bmesh.new();bm.from_mesh(o.data)
  bmesh.ops.delete(bm,geom=[f for f in bm.faces if o.data.materials[f.material_index].name.startswith(('whisky','glass'))],context='FACES');bm.to_mesh(o.data);bm.free()
  box('172034',(0,15.13,9),(6.18,.19,4.02));text('CLEVELAND','dda744',(0,15,9.52),5.27);text('MUNICIPAL COURT','fff0ca',(0,15,8.5),5.61)
  box('172034',(0,6.23,1.7),(7,.12,1.3));text('MUNICIPAL COURT','dda744',(0,6.15,1.7),6.41)
  light((-4,3,9),(0,10,4),1250,6,(1,.78,.52));light((4,13,9),(0,10,5),1950,4,(.68,.84,1));light((-1,4,8),(0,0,3),645,5,(1,.77,.58))
  j=cast('j','rose',[(0,'cross','angry'),(14.32,'hammer','angry'),(15.55,'point','grumpy'),(16.7,'shake','angry'),(17.2,'point','angry')])
  w=cast('w','pov_mom',[(0,'think','worried'),(15.91,'gasp','shocked'),(16.49,'slump','sad')])
  p=cast('p','police',[(0,'cross','grumpy')])
  gavel=obj('Gavel');cyl('462319',(-1.48,8.37,2.88),.67,.24)
  cyl('61321c',(0,-.51,0),.083,1.17,gavel).rotation_euler.x=pi/2
  cyl('48271e',(0,-1.1,0),.27,.8,gavel);cyl('dda744',(0,-1.1,0),.28,.31,gavel)
  card=obj('License');box('eaf1ed',(0,0,0),(4.52,.11,2.58),card,.055);box('172034',(0,-.064,.89),(4.5,.022,.65),card,.01)
  text('OHIO    /    DRIVER LICENSE','fff0ca',(0,-.1,.89),3.88,card,.39)
  text('SUSPENDED','bd1820',(0,-.09,.04),3.96,card,.55);text('30 DAYS','172034',(0,-.09,-.72),3.13,card,.51)
 elif kind=='drive':
  bus=vehicle('SchoolBus.fbx');bus.rotation_euler.z=pi/2;bus.scale=(3.64,3.09,3.16);bus.location=(-3.47,15.2,3.54)
  box('ffb510',(-3.47,14.78,6.16),(4.8,.17,.97));text('SCHOOL BUS','17151c',(-3.47,14.678,6.16),4.29,h=.67)
  for x in [-5.97,-.97]:cyl('d61c10',(x,14.66,6.19),.256,.23).rotation_euler.x=pi/2
  box('33343a',(.04,15.4,3.57),(1.6,.19,.24));cyl('ffffff',(1,15.38,3.66),1.21,.15,seg=8).rotation_euler=(pi/2,pi/8,0)
  cyl('c31821',(1,15.28,3.66),1.13,.12,seg=8).rotation_euler=(pi/2,pi/8,0);text('STOP','ffffff',(1,15.18,3.66),1.89,h=.63)
  car=vehicle('sedan.glb');car.scale=(3.62,4.18,3.94)
  box('242839',(0,.32,.86),(1,.13,.53),car)
  b.ops.mesh.primitive_torus_add(major_radius=.192,minor_radius=.024,major_segments=32,minor_segments=8)
  wheel=b.context.object;prop(wheel,'191925',(.108,-.246,.76),car,0);wheel.rotation_euler.x=1.34
  cop=vehicle('police.glb');cop.scale=(3.4,)*3;cop.location=(-3,1,0);cop.rotation_euler.z=pi-.21
  blue=light((-4.2,1,4.7),(-6,5,3),350,1,(.03,.2,1));red=light((-2,1,4.7),(-5,5,3),350,1,(1,.02,.01))
  w=cast('w','pov_mom',[(0,'drive','grumpy'),(.55,'drive','smug'),(1.79,'drive','angry'),(9,'drive','grumpy'),(12.61,'drive','shocked'),(13.19,'drive','scared')],sit=True)
  d=cast('d','henry',[(0,'cross','grumpy'),(6.23,'shake','angry'),(7.01,'think','thinking'),(8.22,'selfie','angry'),(9.14,'selfie','calm')],prop='phone',propAt=8.22)
  p=cast('p','police',[(0,'cross','grumpy'),(11.78,'stop','angry'),(12.26,'point','angry')])
 else:
  w=cast('w','pov_mom',[(0,'placard','sad'),(19.56,'placard','nervous'),(20.55,'placard','worried'),(21.67,'placard','sad'),(23.02,'placard','grumpy')])
  board=obj('Court order')
  box('ba8240',(0,.102,-1.32),(.14,.14,4.52),board)
  box('fbf3d9',(0,0,.56),(3.63,.089,3.68),board,.038)
  for h,(t,c) in enumerate([('ONLY AN','172034'),('IDIOT','bc1019'),('WOULD DRIVE ON','172034'),('THE SIDEWALK TO','172034'),('AVOID A SCHOOL BUS','172034')]):
   text(t,c,(0,-.061,[1.92,1.18,.41,-.18,-.81][h]),3.3,board,.76 if h==1 else .51)
  passer=vehicle('suv.glb');passer.scale=(3.5,)*3
  p=cast('p','police',[(0,'hips','grumpy'),(19.7,'cross','calm')])
 fill=light((0,0,1),(0,1,1),540,4,(1,.89,.77))
cuts=[0,.86,1.58,2.98,4.6,6.09,7.88,8.93,9.61,10.91,12.68,13.72,14.44,15.46,16.06,16.81,18.16,19.12,19.96,21,22.38,23.39,24.75]
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def frame(f):
 t=f/24;i=int(np.searchsorted(cuts,t,side='right'))-1;u=(t-cuts[i])/(cuts[i+1]-cuts[i]);u=.46*u+.54*ease(u)
 def shot(a,z,c,d,lens=22,roll=0):
  eye=V(a).lerp(V(z),u);target=V(c).lerp(V(d),u)
  cam.location=eye;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
  cam.rotation_euler.rotate_axis('Z',roll*(1-2*u));cam.data.lens=lens
  cam.data.dof.focus_distance=(eye-target).length
  fill.location=eye+V((.7,0,1.4));fill.rotation_euler=(target-fill.location).to_track_quat('-Z','Y').to_euler();fill.data.energy=min(1450,(eye-target).length**2*10)
 if i<11:
  y=40-8.4*t if t<4.6 else 33-6.7*(t-4.6) if t<7.88 else 40-7.25*(t-7.88)
  x=-3.7-6.82*ease((40-y)/9.25);z=.3*ease((36-y)/3.3);r=-.63*sin(pi*min(1,max(0,(40-y)/9.25)))
  if 6.09<=t<9.61 or i==9:y=64;x=-4;z=0;r=0
  car.location=(x,y,z);car.rotation_euler.z=r
  for o in car.children_recursive:
   if 'wheel' in o.name:
    if '_initial' not in o:o['_initial']=list(o.rotation_euler)
    o.rotation_euler=o['_initial'];o.rotation_euler.rotate_axis('X',-y/1.1)
  def at(a):return V(car.location)+M.Rotation(r,3,'Z')@V(a)
  if i==0:shot(at((.77,-1.95,4.34)),at((-.25,-3.41,4.12)),at((.41,0,4.03)),at((.37,0,3.92)),22,.047)
  if i==1:shot((x-2.4,y-11,2.06),(x-2.34,y-10.7,4.5),(x,y-1,2.5),(x,y-1,2.6),18,.057)
  if i==2:shot((-12.05,y-12.9,9.6),(-11.88,y-13.6,16),(-8.36,y-2,3.3),(-7.92,y+1.4,2.95),17,-.067)
  if i==3:shot((3.76,3.28,3.2),(-1.36,.25,6.48),(-2.86,13.24,3.83),(-5.42,11.83,3.46),18,.04)
  if i==4:shot((-5.3,y+12,15),(-8.4,y+10.8,10.63),(-7.5,y,2.2),(-7.15,y-2,2.2),17,.064)
  if i==5:shot((-9.67,2.82,4.9),(-7.75,5.68,3.25),(-5.5,10.3,3),(-5.97,9.51,3.8),22)
  if i==6:shot((-7.66,4.95,3.5),(-6.87,4.42,4.96),(-5.74,9.4,3.9),(-6.98,9.03,4.33),21,-.05)
  if i==7:shot((-9.84,4.85,4.93),(-10.05,6.07,4.97),(-7.63,8.11,4.57),(-8.04,8.41,4.59),23)
  if i==8:shot((-7.68,9.39,4.76),(-8.6,9.29,3.87),(x,y,2.92),(x,y,3.55),24)
  if i==9:shot((-9.45,13.1,5.41),(-7.52,7.76,4.1),(-5.1,3,3.06),(-6.36,3.22,4.12),21,.035)
  if i==10:shot(at((-1.03,-6.4,4.25)),at((.91,-1.91,4.24)),at((.35,0,4)),at((.41,0,4.06)),22,.044)
  red.data.energy=2100*(sin(t*19)>0);blue.data.energy=2100*(sin(t*19)<=0)
  pose(w,at((.39,.14,.74)),r,t,.735)
  print("STEER",M.Rotation(-r,3,"Z")@(hand(w)-car.location))
  pose(d,(-5.93,9.69,0) if 5<=i<=7 else (42,25,0),-.38,t)
  if i==7:print('PHONE',hand(d),d[1].held.matrix_world.translation)
  cop.location.y=1 if i>=8 else -23
  pose(p,(-6.18,3.15 if i>=8 else -19,0),pi+.42,t)
 elif i<16:
  if i==11:shot((-4,1,5.3),(1,4.52,4.37),(0,10,4.36),(0,10,4.69),22,.04)
  if i==12:shot((-3.95,3.84,4.94),(-2.07,5.1,3.73),(-.91,9.8,4.05),(-1.13,8.9,3.77),22,.03)
  if i==13:shot((.9,1.58,5.2),(.1,2,4.08),(0,6.56,4.57),(0,6.56,4.51),16)
  if i==14:shot((-1.77,5.69,4.24),(.35,3.64,4.65),(-.64,-.37,3.7),(0,-.4,4.3),22,-.058)
  if i==15:shot((1.6,5.5,4.06),(-.85,6.57,5.16),(0,10.58,4.86),(0,10.58,4.81),24)
  pose(j,(0,10.63,.44),0,t)
  pose(w,(0,-.4 if i!=13 else -6,.08),pi,t);pose(p,(-4.01,-1.06,.08),pi-.44,t)
  gavel.location=hand(j);print('HAND',gavel.location);gavel.rotation_euler.x=-.44*sin(pi*min(1,max(0,(t-14.36)/.76)))
  if i!=12:gavel.location=(-1.49,9.43,3.41)
  else:gavel.location.z+=.035
  card.location=(0,6.56,4.54) if i==13 else (0,0,-8);card.rotation_euler.y=.08-.19*u
 else:
  if i==16:shot((1,35,2.2),(-2.07,36.4,5.49),(-11.38,38.4,3.65),(-11.44,38.45,3.86),21,.04)
  if i==17:shot((3.99,37.36,3.89),(-2.27,34.18,3.96),(-11.4,38.3,3.84),(-11.51,38.52,3.97),22)
  if i==18:shot((-8.91,36.9,3.8),(-7.28,38.57,5.62),(-11.24,40,4.73),(-11.3,40,4.66),22,-.04)
  if i==19:shot((-7.52,32.41,2.56),(-5.3,33.52,4.55),(-11.89,38.58,3.48),(-11.9,38.5,4.35),16)
  if i==20:shot((-5.27,33.48,4.46),(-7.6,33.56,5.48),(-11.9,38.5,4.35),(-11.97,37.48,5.83),17)
  if i==21:shot((-7.6,33.56,5.48),(-4.71,32.48,4.88),(-11.97,37.48,5.83),(-11.63,38.45,4.17),17)
  pose(w,(-11.37,40,.31),.92,t);pose(p,(-10.21,47,0),.24,t)
  a=ease((t-21.04)/1.22)
  board.location=hand(w)+V((-.21,-.2,1.89+.19*a));print('BOARD',board.location);board.scale=(.87,)*3;board.rotation_euler=(.03,.055*sin(t*3),.73+.92*(1-a))
  passer.location=(-4.71,52-(t-18.16)*16.35,0)
 b.context.view_layer.update()
 s.render.filepath=str(root/'out'/('%04d.jpg'%f));b.ops.render.render(write_still=True)
 print('RENDERED',f,flush=True)
kind=None
for f in (list(map(int,sys.argv[2:])) if preview else range(594*part//20,594*(part+1)//20)):
 k='drive' if f/24<13.72 else 'court' if f/24<18.16 else 'street'
 if k!=kind:setup(k);kind=k
 frame(f)
