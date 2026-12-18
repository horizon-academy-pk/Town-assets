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

# Low-poly military aircraft by Quaternius, CC0. Custom flightline and mountain city.
url='https://raw.githubusercontent.com/beep2bleep/FreeAssetsByKenneyNLandQuaternius/dea756baf3b3a4889d8c245e456a4791f961578a/FreeModels%20by%20Quaternius%5BPatreon%5D/Vehicles/Airplane%20pack%20-%20Jan%202017/FBX/Military%20Airplane.fbx'
if not Path('jet.fbx').exists():urllib.request.urlretrieve(url,'jet.fbx')
assert hashlib.sha256(Path('jet.fbx').read_bytes()).hexdigest()=='5452e5d57a6f0c304408469b519c964e0d9437927b0832681e2f57b34d1deeb8'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=3 if preview else 32;s.cycles.use_denoising=True
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transparent_max_bounces=6;s.cycles.sample_clamp_indirect=3
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.085;s.cycles.adaptive_min_samples=4
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=33 if preview else 100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98;s.render.use_persistent_data=True;s.render.fps=30
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.28
mats={};cache=bt_face.FaceCache('faces_temp')
s.world=b.data.worlds.new('Midnight');s.world.use_nodes=True;bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.032,.067,.18,1);bg.inputs[1].default_value=.55
cam=obj('Camera',b.data.cameras.new('Portrait'));s.camera=cam;cam.data.sensor_width=32;cam.data.clip_start=.04;cam.data.clip_end=1800;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=1.45
fill=light((0,0,5),(0,1,4),150,3,(1,.73,.52))
sun=obj('Moon',b.data.lights.new('Moon','SUN'));sun.rotation_euler=(.6,.6,-.6);sun.data.energy=1.7;sun.data.color=(.27,.51,1);sun.data.angle=.22
for c,e in [('FF4A25',9),('FFBD63',2.7),('79CFFF',6),('D2EAFF',3),('19FFDB',7),('FF732B',4),('FFEDBD',1.1),('5387B6',.9),('4071BB',.55)]:material(c,0,e)
def batch(name,items):
 vs=[];fs=[];ids=[];cs=[]
 for c,(x,y,z),(w,d,h) in items:
  if c not in cs:cs.append(c)
  j=len(vs);vs.extend((x+a*w/2,y+b*d/2,z+e*h/2) for a in (-1,1) for b in (-1,1) for e in (-1,1))
  for f in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:fs.append(tuple(j+i for i in f));ids.append(cs.index(c))
 m=b.data.meshes.new(name);m.from_pydata(vs,[],fs)
 for c in cs:m.materials.append(material(c))
 m.polygons.foreach_set('material_index',ids);return obj(name,m)
rng=random.Random(34);U=rng.uniform;pick=rng.choice
# Mountain skyline and hand-placed avenues
items=[];add=lambda *x:items.append(x)
for k in range(3):
 for i in range(-100,101):
  x=i*5;y=245+k*66;z=26+18*k+16*sin(x*.028+k)+7*sin(x*.08)+U(-3,3)
  add(['11223A','162E4E','213C62'][k],(x,y,z/2-4),(5.1,10,z+8))
  for j in range(8):add(pick(['FFBD63','FFEDBD','5387B6']),(x+U(-2,2),y-5.2,U(2,z-1)),(.38,.28,.29))
for i in range(-11,12):
 for j in range(14):
  x=(i+.5)*14+copysign(2.4,i+.5);y=28+14*j;h=U(6,24) if j<3 else U(6,45);w=U(7,11)
  add(pick(['354461','26344B','243148','424356']),(x,y,h/2),(w,10,h))
  add('1F2C40',(x,y,h+.65),(w*.6,6,1.3))
  if h>32:add('FF4A25',(x,y,h+1.6),(.25,.25,.3))
  for z in np.arange(2,h-1,2.6):
   for a in range(-2,3):
    if U(0,1)<.43:add(pick(['FFBD63','FFEDBD','5387B6','4071BB']),(x+a*w*.18,y-5.04,z),(w*.12,.1,1))
    if abs(x)<34 and U(0,1)<.44:add(pick(['FFBD63','FFEDBD','5387B6']),(x-copysign(w/2,x),y+a*1.8,z),(.12,1.04,1))
for i in [-1,1]:
 for j in range(56):add('FFBD63',(i*1.9,j*3+20,.18),(.15,.55,.12))
for j in range(620):add('D2EAFF',(U(-680,680),520,U(37,450)),(.35,.25,.35))
city=batch('Valley skyline',items)
items=[]
for side in [-1,1]:
 for j in range(55):
  y=18+j*3.8
  add('394452',(3.4*side,y,1.55),(.066,.066,3.1))
  add('FFBD63',(3.4*side,y,3.1),(.32,.27,.13))
  add('B89E68',(1.75*side,y,.01),(.056,2,.018))
batch('Avenue',items)
box('101B31',(0,80,-.3),(900,650,.5),bev=0)
b.ops.import_scene.fbx(filepath=str(root/'jet.fbx'))
air=next(o for o in b.context.selected_objects if o.type=='MESH')
air.data.transform(air.matrix_world);air.matrix_world=M.Identity(4)
idx=[f.material_index for f in air.data.polygons];air.data.materials.clear()
for c in ['8495AD','142847','314055']:air.data.materials.append(material(c,.48))
air.data.polygons.foreach_set('material_index',idx)
jets=[]
for i in range(3):
 p=obj('Flight');jets.append(p);o=air if i==0 else obj('Wing',air.data);o.parent=p
 for sign in [-1,1]:
  box('FF4A25' if sign<0 else '19FFDB',(sign*3.58,3.66,.025),(.085,.14,.065),p,.01)
  box('FF732B',(sign*.39,3.66,.03),(.48,.22,.32),p,.08)
  box('D2EAFF',(sign*.39,3.78,.03),(.28,.1,.21),p,.04)
 p.scale=(2.6,)*3
light((-15,7,66),(0,0,40),29000,16,(.37,.74,1));light((15,1,45),(0,0,41),11500,9,(1,.39,.12))
# Runway
items=[]
for i in range(-26,27):
 y=i*6
 for sign in [-1,1]:
  add('79CFFF',(sign*8,y,.05),(.22,.42,.11));add('BEC3CA',(sign*7,y,.01),(.14,6,.018))
  if i%3==0:add('FFBD63',(sign*11,y,.11),(.3,.3,.2))
 add('C3CBDA',(0,y,.013),(.24,3,.02))
batch('Landing lights',items)
# Crew at hangar apron, away from runway
items=[]
for i in range(-6,7):
 x=65+4*i
 add('17283B',(x,11,6),(3.98,.45,12))
 for j in range(8):add('34475D',(x-1.8+j*.5,10.74,6),(.055,.14,11.9))
 add('394A5B',(x-2,10.55,6),(.19,.4,12))
 add('79CFFF',(x,10.3,8.2),(3.6,.15,.1))
 for z in [1,1.5]:add('E59C47',(x,10.34,z),(4,.16,.15))
for i in range(14):
 add('E5A855',(57+i*1.25,4,.015),(.78,.42,.025))
for i in range(8):
 x=58+i*2
 add('667389',(x,7,1.2),(1.7,1.7,2.4))
 for h in [.2,2.2]:add('29374B',(x,7,h),(1.78,1.79,.22))
 for u in [-.52,.52]:add('37495D',(x+u,7,1.2),(.14,1.84,2.43))
batch('Bay 7',items)
text('07','E7E9CF',(65,10.2,5.5),6,h=4)
for x in (61,69):
 box('FF4A25',(x,4.6,4.7),(.31,.3,1.3))
 light((x,3,6),(65,0,4),1250,3,(1,.12,.034))
light((65,3,9),(65,0,4),1600,4,(.15,.73,1));light((61,-5,7),(65,0,4),750,5,(.52,.74,1))
hawk=cast('hawk','army_cap',[(0,'cross','calm'),(3.45,'think','curious'),(4.46,'stop','grumpy'),(5.6,'cross','calm'),(10.58,'think','worried'),(11.75,'point','angry'),(12.8,'cross','calm')])
reed=cast('reed','army_gen',[(0,'hips','calm'),(4.12,'cross','grumpy'),(5.44,'point','angry'),(10.62,'cross','worried'),(12.13,'stop','calm'),(13.2,'point','grumpy')])

hawk[0].location=(64,0,0);reed[0].location=(66.66,.47,0)
b.context.view_layer.update()
shots=[
(0,(-3,-12,43),(6,-24,50),(0,0,41),(0,1,41),19,.06),
(1.6,(2,-9,2),(9,-19,8),(0,0,3),(0,2,6),18,-.047),
(3.02,(63,-5,3.45),(64.7,-3.4,4.75),(64,0,4.04),(64,0,4.35),23,.04),
(4.3,(68,-8,5.2),(64,-10,3.4),(65.3,0,3.5),(65.2,0,3.56),20,-.026),
(5.7,(66.3,-4.55,3.6),(67.25,-3.34,4.51),(66.6,.45,4.13),(66.65,.45,4.38),23,0),
(7,(12,-35,85),(1,-4,45),(0,95,25),(0,93,17),22,.04),
(8.73,(-1,8,26),(1,42,10),(0,81,16),(0,101,15),21,-.042),
(10.8,(61,-8,5),(64,-6,3.55),(64.4,0,3.76),(64,0,3.93),22,.041),
(12.24,(63,-6,4.3),(66.85,-4,4.45),(65,0,4.17),(66.68,.48,4.23),22,-.023),
(13.76,(-10,-14,47),(-4,-20,43),(0,0,41),(0,0,41),19,.062),
(15.83,(-4,-13,40),(5,-29,55),(0,0,41),(0,2,41),18,-.065),
(17.2,(0,-22,52),(5,-45,68),(0,3,41),(0,42,34),21,.032)]
s.render.use_border=True;s.render.use_crop_to_border=True
s.render.border_min_x=.12;s.render.border_max_x=.75;s.render.border_min_y=0;s.render.border_max_y=.29
def frame(f):
 t=f/30;i=max(k for k,q in enumerate(shots) if t>=q[0]);st,a,z,c,d,lens,roll=shots[i];end=shots[i+1][0] if i+1<len(shots) else 20
 u=(t-st)/(end-st);u=.46*u+.54*u*u*(3-2*u)
 eye=V(a).lerp(V(z),u);target=V(c).lerp(V(d),u);step=V((0,0,0))
 if i==1:step.y=11-u*48
 if i in (0,9,10,11):step.y=(u*30-15) if i in (9,11) else 11-u*26
 city.location.y=0 if i in (5,6) else 65
 eye+=step;target+=step
 cam.location=eye;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
 cam.rotation_euler.rotate_axis('Z',roll*(1-2*u));cam.data.lens=lens;cam.data.dof.focus_distance=(eye-target).length
 fill.location=eye+V((1,0,1.6));fill.rotation_euler=(target-fill.location).to_track_quat('-Z','Y').to_euler();fill.data.energy=min(2300,(eye-target).length**2*(7 if i in (2,3,4,7,8) else 3))
 for j,p in enumerate(jets):
  p.location=step+V(([0,-13,13][j],(0 if not j else (-13-j*2 if i in (9,11) else 16+j*2)),(3+3*u if i==1 else 41)+j*1.7+sin(t*3+j)*.32))
  if i in (5,6) or (i in (1,9) and j):p.location.z=-40
  p.rotation_euler=(-.11 if i==1 else .018*sin(t),.24*sin(2*t+j) if i!=1 else 0,pi if i in (9,11) else 0)
 if i in (2,3,4,7,8):
  pose(hawk,(64,0,0),.32,t);pose(reed,(66.66,.47,0),-.4,t)
 s.render.filepath=str(root/'out'/('%04d.jpg'%f));b.ops.render.render(write_still=True)
for f in ([0,38,67,99,124,146,195,219,272,313,344,391,436,489,557,599] if preview else (list(range(28,48))+list(range(420,432))+list(range(496,568)))[part*13:part*13+13]):
 frame(f)
