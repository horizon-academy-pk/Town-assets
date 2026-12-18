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
 m.cycles.emission_sampling="NONE";mats[c]=m;return m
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
 perf=bt_perform.Performer(dict(av=av,face=fc),e,dict(line='',chars=[e]),1,[],120,[key],([0]*6100,50),cache,key,seed=sum(map(ord,key)))
 assert av['arm'].type=='ARMATURE' and len(av['arm'].pose.bones)>=15 and fc
 return av['arm'],perf
def pose(pair,pos,ang,t,k=1):
 a,p=pair;a.location=pos;a.rotation_euler=(0,0,ang);a.scale=(k,)*3;b.context.view_layer.update()
 p.frame(t,dict(pose='idle',ts=1),list(cam.location),{})

# Low-poly military aircraft by Quaternius, CC0. Custom flightline and mountain city.
url='https://raw.githubusercontent.com/beep2bleep/FreeAssetsByKenneyNLandQuaternius/dea756baf3b3a4889d8c245e456a4791f961578a/FreeModels%20by%20Quaternius%5BPatreon%5D/Vehicles/Airplane%20pack%20-%20Jan%202017/FBX/Military%20Airplane.fbx'
if not Path('jet.fbx').exists():urllib.request.urlretrieve(url,'jet.fbx')
assert hashlib.sha256(Path('jet.fbx').read_bytes()).hexdigest()=='5452e5d57a6f0c304408469b519c964e0d9437927b0832681e2f57b34d1deeb8'
def batch(name,items):
 vs=[];fs=[];ids=[];cs=[]
 for c,(x,y,z),(w,d,h) in items:
  if c not in cs:cs.append(c)
  j=len(vs);vs.extend((x+a*w/2,y+b*d/2,z+e*h/2) for a in (-1,1) for b in (-1,1) for e in (-1,1))
  for f in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:fs.append(tuple(j+i for i in f));ids.append(cs.index(c))
 m=b.data.meshes.new(name);m.from_pydata(vs,[],fs)
 for c in cs:m.materials.append(material(c))
 m.polygons.foreach_set('material_index',ids);return obj(name,m)

def setup(kind):
 global s,cam,mats,cache,fill,sun,bg,gear,actors,items,U,pick,add,hels,fire,jets,gate,ship,sky,scans,city
 gear=[];actors=[];hels=[];fire=[];jets=[];scans=[]
 b.ops.wm.read_factory_settings(use_empty=True)
 s=b.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=3 if preview else 32;s.cycles.use_denoising=True
 s.cycles.max_bounces=6;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transparent_max_bounces=6;s.cycles.sample_clamp_indirect=3
 s.cycles.use_light_tree=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.085;s.cycles.adaptive_min_samples=4
 s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=40 if preview else 100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98;s.render.use_persistent_data=True;s.render.fps=30
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.28
 mats={};cache=bt_face.FaceCache('faces_'+kind)
 s.world=b.data.worlds.new('Midnight');s.world.use_nodes=True;bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.032,.067,.18,1);bg.inputs[1].default_value=.55
 cam=obj('Camera',b.data.cameras.new('Portrait'));s.camera=cam;cam.data.sensor_width=32;cam.data.clip_start=.04;cam.data.clip_end=1800;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=2.2
 fill=light((0,0,5),(0,1,4),150,3,(1,.73,.52))
 sun=obj('Moon',b.data.lights.new('Moon','SUN'));sun.rotation_euler=(.6,.6,-.6);sun.data.energy=1.7;sun.data.color=(.27,.51,1);sun.data.angle=.22
 for c,e in [('FF4A25',9),('FFBD63',2.7),('79CFFF',6),('D2EAFF',3),('19FFDB',7),('FF732B',4),('FFEDBD',1.1),('5387B6',.9),('4071BB',.55)]:material(c,0,e)
 rng=random.Random(34);U=rng.uniform;pick=rng.choice
 # Mountain skyline and hand-placed avenues
 items=[];add=lambda *x:items.append(x)
 if kind in ['city','attack','lights','dawncity','jet']:
  skyline()
 if kind=='jet':airfield()
 if kind in ['sea','arrival','escape','ship','sunrise','weather','jetsun']:ocean(kind)
 if kind in ['sea','arrival','escape','ship','sunrise','weather','attack']:helicopter()
 if kind in ['ship','sunrise']:carrier()
 if kind in ['ops','brief','lab','command']:operations()
 if kind in ['run','yard','gate','halls','move','deck','storm','guard','order','cabin','tarmac']:stage(kind)
 if kind in ['attack','lights','arrival','gate','move']:blast()
 if kind in ['run','yard','lab','dawncity','sunrise','jetsun']:
  bg.inputs[0].default_value=(.19,.37,.65,1);sun.data.energy=3.2;sun.data.color=(1,.79,.53)
 if kind in ['dawncity','sunrise','ship','jetsun']:dawn()
 if kind in ['ops','brief','lab','command','cabin','halls']:sun.data.energy=.12
 if kind=='weather':bg.inputs[0].default_value=(.076,.12,.2,1)
 if kind in ['ship','sunrise','sea','attack','escape','weather','arrival','run','storm','yard','dawncity','city','jet','lights','move','gate','guard']:
  atmosphere(kind)
 b.context.view_layer.update()
def atmosphere(kind):
 nt=s.world.node_tree;nodes=nt.nodes
 day=kind in ('run','yard');warm=kind in ('ship','sunrise','dawncity')
 c=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');nt.links.new(c.outputs['Normal'],sep.inputs[0])
 def mathnode(op,a,b):
  nd=nodes.new('ShaderNodeMath');nd.operation=op;nt.links.new(a,nd.inputs[0])
  if isinstance(b,float):nd.inputs[1].default_value=b
  else:nt.links.new(b,nd.inputs[1])
  return nd.outputs[0]
 tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=4.2;tex.inputs['Detail'].default_value=5
 vec=nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(1,1,3.5)
 nt.links.new(c.outputs['Normal'],vec.inputs[0]);nt.links.new(vec.outputs[0],tex.inputs[0])
 fac=mathnode('ADD',mathnode('MULTIPLY',sep.outputs[2],-1.14),mathnode('MULTIPLY',tex.outputs[0],.64))
 ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.19
 ramp.color_ramp.elements[1].position=.8
 cols=((2.2,.92,.32),(.56,.41,.57),(.12,.31,.58)) if warm else ((1.3,1.5,1.75),(.41,.82,1.51),(.1,.38,.9)) if day else ((.13,.21,.37),(.042,.096,.22),(.007,.014,.06))
 for e,col in zip([ramp.color_ramp.elements[0],ramp.color_ramp.elements.new(.44),ramp.color_ramp.elements[-1]],cols):e.color=(*col,1)
 nt.links.new(fac,ramp.inputs[0]);nt.links.new(ramp.outputs[0],bg.inputs[0])
def skyline():
 global city
 items=[];add=lambda *x:items.append(x)
 for k in range(3):
  for i in range(-100,101):
   x=i*5;y=245+k*66;z=26+18*k+16*sin(x*.028+k)+7*sin(x*.08)+U(-3,3)
   add(['11223A','162E4E','213C62'][k],(x,y,z/2-4),(5.1,10,z+8))
   for j in range(8):add(pick(['FFBD63','FFEDBD','5387B6']),(x+U(-2,2),y-5.2,U(2,z-1)),(.38,.28,.29))
 for i in range(-9,10):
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
def airfield():
 global jets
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
 items=[];add=lambda *x:items.append(x)
 for i in range(-26,27):
  y=i*6
  for sign in [-1,1]:
   add('79CFFF',(sign*8,y,.05),(.22,.42,.11));add('BEC3CA',(sign*7,y,.01),(.14,6,.018))
   if i%3==0:add('FFBD63',(sign*11,y,.11),(.3,.3,.2))
  add('C3CBDA',(0,y,.013),(.24,3,.02))
 batch('Landing lights',items);city.location.y=100
def mesh(name,pts,faces,c,par=None):
 m=b.data.meshes.new(name);m.from_pydata(pts,[],faces);m.update()
 return prop(obj(name,m),c,(0,0,0),par,0)
def loft(rows,c,par,n=12):
 pts=[(w*cos(2*pi*i/n+pi/n),y,z+h*sin(2*pi*i/n+pi/n)) for y,w,h,z in rows for i in range(n)]
 fs=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(len(rows)-1) for i in range(n)]
 return mesh('fuselage',pts,fs+[tuple(range(n)),tuple(reversed(range(len(pts)-n,len(pts))))],c,par)
def rod(c,a,z,r,p=None):
 a,z=V(a),V(z);o=cyl(c,(a+z)/2,r,(z-a).length,p,12);o.rotation_euler=(z-a).to_track_quat('Z','Y').to_euler();return o
def orb(c,v,sz,p=None):
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
 o=b.context.object;o.scale=sz;return prop(o,c,v,p,0)
def helicopter():
 h=obj('Utility helicopter');tone='455968';dark='182435';glass='123557';material(glass,.42,.23)
 loft([(-4.55,.42,.38,-.38),(-4.12,1,.76,-.21),(-3.32,1.39,1.28,.04),(-2.3,1.55,1.51,.08),(1.8,1.52,1.53,.08),(3.1,1.16,1.03,.3),(4.3,.61,.64,.58),(10,.18,.22,1.68)],tone,h)
 loft([(-4.23,.9,.19,.09),(-3.36,1.435,.71,.51),(-2.52,1.53,.81,.61),(-1.81,1.59,.7,.61)],glass,h)
 rod(dark,(0,-4.25,.19),(0,-2.56,1.45),.07,h)
 box(dark,(0,-.2,1.49),(2.05,3.86,.52),h,.22)
 for k in [-1,1]:
  rod(dark,(k*1.5,-2,.05),(k*1.38,-2,1.13),.1,h)
  box('2B4050',(k*1.475,.12,-.08),(.095,3,2.09),h,.09)
  for y in [-1.16,-.13,.96,2]:
   box(glass,(k*(1.51 if y<2 else 1.39),y,.44),(.14,.85,.9),h,.08)
  box('C4CFBF',(1.55*k,-.22,-.37),(.056,.8,.06),h,.016)
  rod('718394',(k*.93,-1.49,1.52),(k*.93,2.28,1.52),.41,h)
  rod(dark,(k*.93,2.25,1.52),(k*.93,2.64,1.52),.34,h)
  rod(dark,(k*.93,-1.54,1.52),(k*.93,-1.47,1.52),.32,h)
  rod(dark,(k*.95,-1.96,-.7),(k*1.81,-1.62,-1.71),.098,h)
  rod(dark,(k*1.5,-1.62,-1.71),(k*1.91,-1.62,-1.71),.39,h)
  rod('81939B',(k*1.92,-1.62,-1.71),(k*1.95,-1.62,-1.71),.18,h)
  orb('FF4A25' if k==-1 else '19FFDB',(k*1.54,.58,-.64),(.09,.15,.09),h)
  box(tone,(k*.87,8.19,1.4),(2,.83,.13),h).rotation_euler.y=-.16*k
 box(tone,(0,9.68,2.46),(.32,1.23,2.7),h,.11).rotation_euler.x=-.36
 rod('222934',(0,4,.28),(0,4.85,-1.68),.09,h);rod(dark,(-.16,4.83,-1.73),(.16,4.83,-1.73),.31,h)
 orb('D2EAFF',(0,-4.51,-.54),(.27,.16,.2),h)
 rotor=obj('rotor');rotor.parent=h;rotor.location=(0,0,2.37)
 rod('838C99',(0,0,1.6),(0,0,2.45),.17,h)
 tail=obj('tail');tail.parent=h;tail.location=(.28,10,3.11)
 for i in range(4):
  a=i*pi/2
  box('101E30',(4.19*cos(a),4.19*sin(a),0),(8,.32,.067),rotor,.017).rotation_euler.z=a
  box('DDAA42',(8.08*cos(a),8.08*sin(a),0),(.25,.34,.076),rotor,.01).rotation_euler.z=a
  box(dark,(0,.76*cos(a),.76*sin(a)),(.067,1.39,.13),tail,.012).rotation_euler.x=a
 hels.append((h,rotor,tail))
 for j in [1,2]:
  lookup={}
  for o in [h]+list(h.children_recursive):
   k=o.copy();s.collection.objects.link(k);lookup[o]=k
  for o,k in lookup.items():k.parent=lookup.get(o.parent)
  hels.append(tuple(lookup[o] for o in [h,rotor,tail]))
def ocean(k):
 o=box('0B3453',(0,0,-.21),(1200,1300,.4),bev=0)
 m=o.data.materials[0];nt=m.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.29;bs.inputs['Metallic'].default_value=.32
 tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=.81;tex.inputs['Detail'].default_value=3
 coords=nt.nodes.new('ShaderNodeTexCoord');bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.47;bump.inputs['Distance'].default_value=.32
 nt.links.new(coords.outputs['Object'],tex.inputs[0]);nt.links.new(tex.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 light((0,7,27),(0,0,9),12000,18,(.25,.59,1))
 light((-15,-7,13),(0,0,10),3800,10,(.83,.45,.24))
 items=[]
 for i in range(130):
  x=U(-150,150);y=U(60,210);h=U(3,16)
  items.append(('132D49',(x,y,h/2),(6,6,h)))
  items.append((pick(['FFEDBD','FFBD63','79CFFF']),(x,y-3.1,h*.85),(.32,.25,.21)))
 if k in ['arrival','weather']:batch('Distant port',items)

def dawn():
 bg.inputs[0].default_value=(.81,.43,.29,1);bg.inputs[1].default_value=.84
 sun.data.color=(1,.57,.21);sun.data.energy=4;sun.rotation_euler=(1.29,.18,-.38)
 material('FFCF86',0,6);orb('FFCF86',(15,259,35),(17,17,17))
def carrier():
 global ship
 ship=obj('LHD 7')
 loft([(-56,1,1,4),(-48,6,5,2),(-36,9,6,2),(38,9,6,2),(51,8,5,2)],'425265',ship,8)
 box('637283',(0,0,7.55),(19,103,2),ship,.43);box('344253',(0,0,8.63),(19.6,104,.27),ship,.08)
 for k in [-1,1]:
  box('F5CD70',(k*8.4,0,8.79),(.15,102,.025),ship,0)
  for j in range(-9,10):box('79CFFF',(k*9.78,5.33*j,8.72),(.18,.39,.17),ship,0)
 for i in range(-4,5):
  y=i*11
  box('FFF3D9',(-2.5,y,8.8),(.24,4.5,.03),ship,0)
  box('FFF3D9',(-2.5,y,8.8),(6,.24,.036),ship,0)
  b.ops.mesh.primitive_torus_add(major_radius=3.4,minor_radius=.071,major_segments=36,minor_segments=4)
  prop(b.context.object,'FFF3D9',(-2.5,y,8.79),ship,0)
 for z,w,d,c in [(11,5.6,24,'677785'),(14,5,18,'8798A2'),(15.7,6,17,'344956'),(16.7,6.4,18,'9CABAC')]:box(c,(6,1,z),(w,d,1 if z>15 else 3.9),ship,.1)
 for j in range(12):box('79CFFF',(2.95,j*1.35-6,15.8),(.12,.87,.55),ship,0)
 for y in [-3,6]:
  rod('6B7B84',(6,y,17),(6,y,26),.28,ship)
  for z in [19,21,23]:box('7F8B8E',(6,y,z),(5,.32,.26),ship)
  orb('E0E7DB',(6,y,25),(1.21,1.21,1.21),ship)
 text('7','FFEDBD',(6,-11.1,11.25),3.4,ship,3.2)
 for k in [-1,1]:
  for j in range(35):orb('93C4C9',(k*(9+.23*j),j*2-15,.06),(U(.2,1.3),U(.9,3),.19),ship)
def crew(kind,n):
 for j in range(n):
  asset=['army_cap','army_brooks','army_radio','army_scout'][j%4]
  if kind in ('command','order','brief','ops') and j==0:asset='army_gen'
  if kind=='guard':asset='army_rival'
  if kind=='lab':asset='army_radio'
  q=j*.22
  acts=[(0,'cross','calm'),(1+q,'think','thinking'),(2.72+q,'nod','grumpy'),(4+q,'point','angry')]
  if kind in ('yard','gate','halls','move','run','deck','guard'):
   acts=[(0,'nod','grumpy'),(1.24+q,'lookaround','worried'),(2.31+q,'nod','angry'),(3.65+q,'lookaround','calm')]
  if kind=='storm':acts=[(0,'hips','worried'),(1.5+q,'cross','nervous'),(3.1+q,'lookaround','surprised'),(4+q,'nod','grumpy')]
  if kind=='cabin':acts=[(0,'cross','calm'),(.7+q,'lookaround','surprised'),(1.38+q,'stop','worried'),(2.7+q,'nod','angry')]
  if kind in ('ops','lab') and j>0:acts=[(0,'type','calm'),(1.34+q,'think','curious'),(2.4+q,'type','worried')]
  if kind in ('order','command') and j==0:acts=[(0,'think','worried'),(1.1,'nod','calm'),(1.85,'point','grumpy'),(3,'cross','calm')]
  actors.append(cast('actor'+str(j),asset,acts))
def operations():
 box('1C2635',(0,0,-.2),(38,44,.4));box('111827',(0,6.4,5),(32,.35,15))
 items=[]
 for ix in range(-2,3):
  x=ix*5.65
  for iz in range(2):
   z=3.25+iz*3.33
   items.append(('121820',(x,6,z),(5.64,.44,3.32)))
   items.append(('0A3153',(x,5.75,z),(5.49,.08,3.16)))
   for i in range(11):items.append(('296390',(x-2.6+i*.52,5.69,z),(.02,.04,3)))
   for i in range(7):items.append(('296390',(x,5.69,z+i*.48-1.44),(5.4,.04,.015)))
   for j in range(50):
    xx=U(-2.48,2.48);zz=sin(xx*3+iz)*.42+U(-.38,.38)
    items.append((pick(['5387B6','79CFFF','4071BB']),(x+xx,5.62,z+zz),(.11,.045,U(.05,.34))))
   for i in range(4):items.append(('FFBD63' if i==0 else '5387B6',(x-1.9,5.61,z-1.17+.12*i),(U(.53,1.34),.04,.045)))
   scans.append(box('19FFDB',(x,5.57,z),(.037,.045,2.89),bev=0))
   text((['UTC','SECTOR','CARACAS','WEATHER','ARCHIVE'] if iz else ['LINK','RELAY','NIGHT WATCH','FORECAST','FILES'])[ix+2],'79CFFF',(x,5.54,z+1.14),3,h=.31)
 for k in [-1,1]:
  for i in range(12):
   items.append(('243549',(k*10,i*1.3-8,4),(.5,1.26,10)))
   items.append(('79CFFF',(k*9.68,i*1.3-8,5),(.1,.14,5)))
 batch('Telemetry',items)
 box('344553',(0,-2.05,2.39),(12,1.62,.26))
 for x in [-4,0,4]:
  box('111923',(x,-2.65,1.2),(2,.21,2.4))
  box('143B56',(x,-2.21,2.55),(3.3,.87,.08))
  for j in range(5):box('79CFFF',(x+.18*j,-2.41,2.612),(.11,.08,.041),bev=0)
 light((0,4.6,7),(0,0,3),1250,5,(.1,.72,1));light((-5,-3,6),(0,0,4),580,4,(.15,.65,1));light((5,0,6),(0,0,4),720,3,(1,.32,.11))
def stage(kind):
 global gate
 indoor=kind in ['cabin','halls'];day=kind in ['yard','run'];cabin=kind=='cabin'
 items=[]
 box('343F50' if not day else '948675',(0,0,-.19),(180,180,.38))
 for j in range(-9,10):
  items.append(('242D3D',(j*3,0,.002),(.026,92,.01)))
  items.append(('242D3D',(0,3*j,.002),(58,.026,.01)))
 for k in [-1,1]:
  x=k*(4.9 if indoor else 12)
  for j in range(-5,12):
   y=3*j
   items.append(('334353' if not day else 'AC9168',(x,y,4),(.48,3,8)))
   items.append(('1D3040',(x-.29*k,y,4),(.35,.24,8)))
   items.append(('FF4A25' if indoor else 'FFEDBD',(x-.51*k,y,6.39),(.12,1.52,.13)))
   if not indoor:items.append(('3F5260',(x-.1*k,y,8.4),(.18,.2,1.4)))
   if cabin:
    items.append(('0A1B30',(x-.28*k,y+1.38,4.5),(.16,1.97,1.78)))
    items.append(('6E7B8F',(x-.33*k,y+1.38,3.57),(.2,2.27,.1)))
  for j in range(-5,11):
   items.append(('E0BE74' if not indoor else '8791A4',(k*(3.5 if indoor else 7.2),j*2.8,.025),(.13,2.29,.026)))
 if indoor:
  items.append(('192C3C',(0,0,8),(10,48,.18)))
  for i in range(-4,8):
   items.append(('536578',(0,i*3,7.6),(10,.22,.41)))
   items.append(('FF4A25' if cabin else 'D2EAFF',(0,i*3,7.33),(3,.17,.12)))
 if not indoor:
  for x in [-9,9]:
   for y in [2,10,16]:
    for z in [1.17,3.53]:
     items.append(('5A6857',(x,y,z),(3,2.15,2.24)))
     for k in [-1,1]:items.append(('233442',(x+k*.97,y,z),(.17,2.27,2.32)))
 y=10 if cabin else 24
 items.append(('746854' if day else '364453',(0,y,5),(32,.6,12)))
 for i in range(-8,9):
  items.append(('1B2737',(1.7*i,y-.39,8),(1.47,.21,1.83)))
  items.append(('FFEDBD' if i%3 else '5387B6',(1.7*i,y-.53,8),(1.29,.1,1.56)))
 batch('Perimeter',items)
 gate=obj('Steel');gate.location=(0,y-.7,0)
 box('121E2C',(0,y-.42,3.24),(7,.19,6.48))
 for k in [-1,1]:box('63778A',(3.61*k,y-.9,3.28),(.31,.62,6.56))
 for i in range(16):box('435465',(0,0,.2+.4*i),(6.87,.29,.39),gate,.03)
 box('FF4A25',(0,y-1,6.79),(3,.16,.18))
 text('07' if kind not in ['run','yard','gate'] else 'TRAINING' if day else 'ACCESS','FFEDBD',(0,-.23,4.43),4.4,gate,1.1)
 for k in [-1,1]:
  box('293544',(k*2.95,-.18,3.25),(.18,.13,6.4),gate)
  box('232F3B',(k*1.9,-.23,2.46),(1.49,.13,.9),gate)
  for j in range(4):box('6C8090',(k*1.9,-.32,2.2+.18*j),(1.33,.08,.055),gate,.01)
 box('192B39',(0,-.27,2.53),(1.3,.22,1.61),gate)
 for i in range(9):box('83969F',(-.31+.31*(i%3),-.41,2.04+.28*(i//3)),(.18,.07,.17),gate,.02)
 box('FF4A25',(0,-.4,3.02),(.85,.08,.18),gate)
 light((1,6,7),(0,0,3),1250,4,(1,.11,.035) if cabin else (.21,.52,1))
 light((-4,-2,7),(0,0,4),720,4,(1,.1,.03) if cabin else (.37,.66,1))
 light((5,17,8),(0,19,4),1250,5,(1,.41,.16))
 if kind=='storm':
  for k in [-1,1]:rod('697F92',(k*6,5,0),(k*6,5,15),.13);box('79CFFF',(k*6,5,15),(3,.21,.83))
def blast():
 material('FFA12C',0,7);material('FFF6AE',0,12)
 for ix in range(2):
  p=obj('Flare')
  for i in range(21):
   r=U(.45,1.35);z=U(.12,3.7)
   orb(pick(['FFA12C','FF732B','FFF6AE']) if z<2.19 else '393138',(U(-1,1),U(-1,1),z),(r,r,r),p)
  for i in range(28):
   o=box('FFBD63',(U(-2.5,2.5),U(-2,2),U(.45,4.5)),(.035,.05,.34),p,0);o.rotation_euler.y=o.location.x*.33
  d=b.data.lights.new('orange','POINT');d.color=(1,.23,.03);d.shadow_soft_size=2;o=obj('blast',d);fire.append((p,o))
# start, scene, eye in/out, subject in/out, lens, roll, number of crew
shots=[]
def q(t,k,a,z,c,d=None,l=22,r=0,n=0):shots.append((t,k,a,z,c,d or c,l,r,n))
q(20,'ops',(-4,-10,6),(0,-6,4.2),(0,0,4.1),n=3)
q(21.97,'ops',(-3,1,5),(1,2,5.5),(0,6,6.3),(0,6,5.8),19,.046,3)
q(23.48,'ops',(5,-6,3.5),(2.9,-4.9,4.6),(3.2,0,4.15),n=3)
q(25.46,'city',(-21,-39,67),(5,1,49),(0,76,23),(0,81,30),21,.032)
q(27.23,'city',(1,16,15),(-1,48,7),(0,76,10),(0,102,8),18,-.03)
q(28.86,'brief',(-1,-6,3.2),(1,-3.6,4.4),(0,0,4.18),n=1)
q(30.44,'run',(-5,-14,1),(2,-9,5),(0,3,2.9),(0,2,3.5),19,.052,12)
q(32.24,'run',(1,-21,17),(-5,-15,10),(0,6,1),(0,5,3),17,-.023,12)
q(33.63,'yard',(-7,-7,1.55),(-2,-5,4.5),(0,0,3.2),(0,0,4.12),21,.031,3)
q(35.23,'yard',(1,1,3),(0,10,4),(0,23,4),(0,23,3.34),22,-.02,3)
q(36.55,'yard',(3,-9,5),(1,-5,3.6),(0,0,3.31),(0,0,4),21,0,3)
q(38.14,'storm',(-3,-7,3),(.6,-3.5,4.4),(0,0,4.2),n=3)
q(39.94,'weather',(-8,-22,6),(11,-12,12),(0,0,11),(0,0,10),19,.045)
q(41.48,'storm',(0,-13,8),(4,-8,3),(0,0,3),(3.2,0,4.2),22,-.03,3)
q(43.6,'command',(4,-6,3),(-.5,-5,4),(0,0,4.3),n=3)
q(45.52,'command',(-1,-6,4),(1,-3.6,4.42),(0,0,4.14),n=3)
q(47.34,'jet',(2,-12,1),(-8,-18,5),(0,0,3),(0,0,8),18,.045)
q(49.55,'jet',(-6,-12,29),(5,-26,53),(0,0,30),(0,0,37),18,-.04)
q(51.58,'jet',(7,-28,48),(-3,-36,60),(0,8,36),(0,8,36),20,.03)
q(53.16,'sea',(-8,-11,8),(6,-16,13),(0,0,10),l=19,r=.044)
q(55.09,'sea',(10,-35,23),(-7,-49,31),(0,6,8),(0,13,10),17,-.04)
q(56.91,'cabin',(-3,-7,4.2),(1,-4,3.55),(0,0,4.08),l=21,r=.04,n=3)
q(58.6,'sea',(11,-7,6),(18,2,16),(0,1,10),(0,1,10),18,-.043)
q(60.2,'attack',(-15,-29,44),(2,-24,32),(0,19,20),(0,22,20),18,.023)
q(61.73,'lights',(-21,-35,31),(4,-12,21),(0,33,15),(0,38,13),21,.049)
q(63.53,'lights',(4,2,43),(-4,25,50),(0,62,15),l=19)
q(65.37,'gate',(-6,3,9),(2,11,5),(0,24,5),(0,23,3.9),l=20,n=2)
q(67.1,'move',(-2,-10,1),(4,-12,4),(0,1,2.8),(0,2,3.5),19,-.042,6)
q(68.99,'gate',(3,-8,2),(0,-5,4.8),(0,0,4.2),l=21,r=.04,n=2)
q(70.35,'arrival',(-8,-14,6),(5,-16,12),(0,1,10),l=18,r=.063)
q(71.94,'cabin',(-3,-8,3.2),(-.6,-4,4.2),(0,0,4.09),l=20,r=-.055,n=3)
q(73.35,'halls',(1,-10,2),(-2,-7,5),(0,2,2.7),(0,1,3.7),19,.03,4)
q(75.41,'halls',(0,-6,3),(-.9,1,4.2),(0,23,4),l=20,n=4)
q(77.1,'guard',(-3,-7,4),(0,-4.3,4.35),(0,0,4.18),l=23,r=.05,n=2)
q(78.61,'gate',(4,11,3),(0,16,4.6),(0,23,4),(0,23,3.8),l=22,n=2)
q(80.28,'gate',(1,18,4),(-.52,19.85,2.42),(0,23,3.4),(0,22.9,2.7),l=21,r=-.04,n=2)
q(81.88,'command',(-5,-9,6),(1,-6,4.8),(0,0,3.8),(0,0,4.3),22,0,3)
q(84.25,'command',(-1,1,6),(0,2.5,6.5),(0,5.5,6.6),l=20,n=3)
q(85.47,'cabin',(2,-6,3.5),(-1,-4.8,4.5),(0,0,4.31),n=3)
q(87.21,'escape',(-6,-12,5),(7,-17,8),(0,0,10),l=20,r=.04)
q(89.28,'attack',(4,-23,27),(-12,-39,43),(0,0,20),(0,12,18),19,-.051)
q(91.46,'escape',(-18,-10,23),(-5,-28,17),(0,0,10),l=18,r=.05)
q(93.52,'sea',(-8,-24,8),(3,-47,26),(0,0,10),(0,14,11),18,.037)
q(95.34,'ship',(-12,-100,12),(1,-83,30),(0,0,11),(0,-8,9),21,.032)
q(97.87,'ship',(-53,-79,54),(-62,-68,62),(0,0,8),l=16,r=-.02)
q(100.24,'sunrise',(-1,-46,12),(1,-26,16),(0,3,12),(0,3,12),l=21)
q(102.3,'dawncity',(1,-20,36),(0,11,61),(0,100,25),(0,130,23),l=22)
q(104.45,'brief',(-2,1,6),(.82,1.75,6.8),(0,5.5,6.47),l=22,n=1)
q(106.26,'ops',(1,-7,4),(-1,-4,4.6),(0,0,4.2),n=3)
q(107.5,'run',(0,-16,2),(3,-19,9),(0,3,3),l=18,r=.03,n=12)
q(108.69,'jet',(3,-25,42),(-4,-32,46),(0,4,37),l=19,r=-.047)
q(110.1,'sunrise',(-23,-94,36),(0,-131,50),(0,0,10),(0,11,12),l=20)
active=None
def frame(f):
 global active
 t=f/30;i=max(k for k,q in enumerate(shots) if t>=q[0]);st,k,a,z,c,d,lens,roll,n=shots[i];end=shots[i+1][0] if i+1<len(shots) else 113
 if k!=active:
  setup(k);crew(k,n);active=k
 start=next(x[0] for x in shots[:i+1][::-1] if x[0]==20 or shots[shots.index(x)-1][1]!=k)
 T=t-start;D=end-st;u=(t-st)/D;u=.46*u+.54*u*u*(3-2*u)
 eye=V(a).lerp(V(z),u);target=V(c).lerp(V(d),u)
 if k=='jet' or hels and k not in ['ship','sunrise','attack','weather']:
  step=V((0,12-27*u,0))
  eye+=step;target+=step
 for j,p in enumerate(jets):
  height=3+5*u if st<49 else (30+7*u if st<51 else 36)
  p.location=step+V(([0,-13,13][j],18*j,height+j*2));p.rotation_euler=(-.12 if st<49 else 0,.23*sin(T*1.8+j),0)
 for j,(p,r,tr) in enumerate(hels):
  r.rotation_euler.z=t*19+j;tr.rotation_euler.x=t*39+j
  pos=V(([0,-18,18][j],19*(j!=0),10+j*2+.24*sin(T*3+j)))
  if k in ['ship','sunrise']:
   pos=V((-2.5,9-min(9,T*3),16-min(4.75,T*1.55))) if j==0 else V((24*j,14,17+j*5))
  elif k=='attack':pos+=V((0,12-22*u,13))
  elif k!='weather':pos+=step
  p.location=pos;p.rotation_euler=(.041*sin(3*T+j)+.061,.09*sin(2*T+j)+(.32*sin(5*u) if k=='arrival' else 0),.028*cos(T+j))
 if k in ['gate','halls']:
  gate.location.z=3.2*min(1,max(0,(T-2.05)*1.7)) if k=='halls' else (2.7-1.36*u if t>=78.61 and t<80.28 else 1.34 if t>=80.28 else 0)
 if k=='lights':
  for col in ['FFBD63','79CFFF','FFEDBD','5387B6','4071BB','FF4A25']:
   mats[col].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(2.4 if col[0]=='F' else 1.1)*(.08 if T>2.23 else 1)
  sun.data.energy=.38 if T>2.23 else 1.33
 if k in ['storm','weather']:
  sun.data.energy=1.15+14*max(0,sin(t*7.21))**46
 for j,(p,l) in enumerate(fire):
  when=[.31,1.13][j];D=(t-68.74 if k=="gate" else T)-when
  if k in ['gate','move'] and t<68.94 or t>=75 and k=='gate':D=-1
  strength=0 if D<0 else min(1,D*7)*max(0,1-D/1.7)
  x=[-6.5,8][j];y=27+4*j
  if k in ['arrival','gate','move']:y=12
  if k in ['attack','lights']:y=17;x=(-3.4,4.5)[j]
  p.location=(x,y,max(0,D*2.2));p.scale=(.001+strength*(4.1 if k in ('attack','lights') else 1.7),)*3
  l.location=(x,y-3,6);l.data.energy=11000*strength
  if strength:eye+=V((.074*sin(83*t),0,.085*cos(62*t)))*strength
 if k=='cabin':eye+=V((.026*sin(24*t),0,.032*cos(38*t)))
 if k in ['run','move','halls'] and (k!='halls' or T<2.06):
  move=V((0,6-4.66*T,0));eye+=move;target+=move
 cam.location=eye;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler();cam.rotation_euler.rotate_axis('Z',roll*(1-2*u));cam.data.lens=lens;cam.data.dof.focus_distance=(eye-target).length
 fill.location=eye+V((1,0,1.7));fill.rotation_euler=(target-fill.location).to_track_quat('-Z','Y').to_euler();fill.data.energy=min(3400,(eye-target).length**2*(6 if n else 3))
 fill.data.color=(.42,.73,1) if k in ['ops','brief','command','storm','weather','gate','cabin'] else (1,.75,.55)
 if k in ['command','brief'] and st in [84.25,104.45]:fill.data.energy=24
 for j,o in enumerate(scans):o.location.x=(j//2-2)*5.65+2.52*sin(T*1.44+j)
 for j,(arm,perf) in enumerate(actors):
  moving=k in ['run','move','halls']
  pos=[0,3.3,-3.3][j%3],.24*j,0
  ang=.1*sin(T+j)-pos[0]*.12
  if moving:
   if k=='halls':pos=((-1.65,1.65)[j%2],6-4.66*T+4*(j//2)+.39*(j%2),0)
   else:pos=([0,-3.65,3.65][j%3],6-4.66*T+4.18*(j//3)+.31*(j%3),0)
   ang=.035*sin(T*4+j)
  arm.location=pos;arm.rotation_euler=(0,0,ang)
  b.context.view_layer.update()
  perf.frame(T,dict(pose='run' if moving else 'idle',ts=.96),list(cam.location),{})
 s.render.filepath=str(root/'out'/('%04d.jpg'%f));b.ops.render.render(write_still=True)
if preview:
 for i,q0 in enumerate(shots):
  if i%4==-part-1:
   end=shots[i+1][0] if i+1<len(shots) else 113
   frame(round((q0[0]+end)*15))
else:
 for f in range(600+2790*part//20,600+2790*(part+1)//20):frame(f)
