"""Platform Seven. Twenty-second vertical proof of concept for Blender Cycles."""
import os,sys,math,subprocess
from pathlib import Path
import bpy
from mathutils import Vector as V, Quaternion, Matrix
from math import sin,cos,pi
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(os.environ['BT_ASSETS']);HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'code'))
import bt_avatar
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def material(name,col,metal=0,rough=.55,glow=0,texture=False):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;n=m.node_tree.nodes;b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if glow:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=glow
 if texture:
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4;noise.inputs['Detail'].default_value=4
  tc=n.new('ShaderNodeTexCoord');link=m.node_tree.links.new;link(tc.outputs['Object'],noise.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*(c*.36 for c in col),1);ramp.color_ramp.elements[1].color=(*(min(1,c*1.65) for c in col),1);link(noise.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],b.inputs['Base Color'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.06;link(noise.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],b.inputs['Normal'])
 return m
stone=material('Wet basalt',(.18,.24,.245),.13,.44,texture=True);iron=material('Gunmetal',(.09,.145,.16),.68,.32);plank=material('Sleeper',(.16,.09,.055),0,.72,texture=True);floor=material('Weathered concrete',(.26,.28,.245),0,.56,texture=True);yellow=material('Enamel ochre',(.76,.37,.06),.22);lamp=material('Incandescent',(.99,.46,.14),glow=5);white=material('Lettering',(.92,.84,.61),glow=.26);blue=material('Blue enamel',(.025,.115,.14),.32);green=material('Rescue canvas',(.13,.19,.105),.05,.8);water=material('Water',(.036,.14,.155),.52,.20)
def cube(name,p,size,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o
def rod(a,b,r,m):
 a,b=V(a),V(b);bpy.ops.mesh.primitive_cylinder_add(vertices=14,radius=r,depth=(b-a).length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
def ball(name,p,dim,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=p);o=bpy.context.object;o.name=name;o.scale=dim;o.data.materials.append(m);return o
def light(p,color,power,size,target=None):
 bpy.ops.object.light_add(type='AREA' if target else 'POINT',location=p);o=bpy.context.object;o.data.energy=power;o.data.color=color
 if target:o.data.shape='DISK';o.data.size=size;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
 else:o.data.shadow_soft_size=size
 return o
def label(words,p,size,m):
 bpy.ops.object.text_add(location=p,rotation=(pi/2,0,0));o=bpy.context.object;o.data.body=words;o.data.size=size;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.extrude=.003;o.data.materials.append(m)
# Reorient the downloaded bend so rails run along the passage.
bpy.ops.import_scene.gltf(filepath=str(HERE/'Tunnel.glb'))
for o in list(bpy.context.selected_objects):
 if o.type!='MESH':continue
 o.data.transform(Matrix(((0,-.28,0,-174*.28),(.40,0,0,-8*.40),(0,0,.27,12*.27),(0,0,0,1)))@o.matrix_world)
 o.parent=None;o.matrix_world=Matrix.Identity(4);o.data.materials.clear();o.data.materials.append(stone)
cube('Track ballast',(0,0,-.22),(10,85,.42),floor)
cube('Flood channel',(-2.75,0,.085),(1.15,75,.04),water)
cube('Platform',(.95,0,.18),(2.2,60,.36),floor)
cube('Warning stripe',(-.07,0,.372),(.12,60,.012),yellow)
for x in (-2.85,-1.38):
 cube('Rail head',(x,0,.23),(.12,72,.16),iron)
for i in range(-36,37):cube('Sleeper',(-2.1,i*.92,.07),(2.22,.21,.13),plank)
for y in range(-23,29,4):
 # Structural hoops and practical lights provide parallax and fading pools of colour.
 curve=bpy.data.curves.new('Arch','CURVE');curve.dimensions='3D';curve.bevel_depth=.09;curve.bevel_resolution=2
 sp=curve.splines.new('POLY');sp.points.add(32)
 for j,p in enumerate(sp.points):a=j*pi/32;p.co=(5.15*cos(a),y,.30+6.3*sin(a),1)
 hoop=bpy.data.objects.new('Steel arch',curve);s.collection.objects.link(hoop);curve.materials.append(iron)
 cube('Light housing',(3.28,y,4.66),(.50,.36,.55),iron);cube('Light lens',(3.02,y,4.63),(.045,.27,.28),lamp);light((2.79,y-.1,4.54),(1,.52,.23),340,.38)
for x in (-3.7,-3.48):rod((x,-25,3.25),(x,30,3.25),.08,iron)
# Ticket-office intercom is the clue.
call=V((-1.0,3.25,2.91))
cube('Emergency post',(-1,3.50,1.85),(.30,.25,3.7),iron);cube('Call enclosure',call,(.95,.40,1.35),yellow)
for k in range(7):cube('Grille',(call.x,call.y-.212,call.z+.39-k*.076),(.62,.028,.032),iron)
ledmat=material('Signal',(.09,.94,.55),glow=4)
ball('Pilot lamp',(call.x,call.y-.22,call.z-.31),(.10,.055,.1),ledmat)
cube('Station plate',(0,7,4.55),(3.4,.17,.85),blue);label('PLATFORM   7',(0,6.90,4.55),.41,white)
for x in (-1.4,1.4):rod((x,7,4.96),(x,7,6.2),.036,iron)
light((-2,6,4.1),(.26,.81,1),650,2,(0,1,2));light((-.1,-4,4.9),(.51,.75,1),1100,4,(.7,1,2.9));light((2,3,5.6),(1,.71,.43),620,3,(.8,1,3.6))
light((-1,1.8,3.6),(.42,.88,1),100,.6)
# The fitted avatar's attached panels move with the torso bone.
av=bt_avatar.load('max',loc=(.95,1,.37),scale=.82,eyewear='forehead');arm=av['arm']
def attach(o,b):
 bpy.context.view_layer.update();world=o.matrix_world.copy();o.parent=arm;o.parent_type='BONE';o.parent_bone=b;bpy.context.view_layer.update();o.matrix_world=world
chest=V((.95,1,2.85));vest=cube('Relief team vest',chest+V((0,-.20,0)),(1.26,.59,1.12),green);attach(vest,'UpperTorso')
stripe=cube('Reflective stripe',chest+V((0,-.506,.09)),(1.18,.026,.091),white);attach(stripe,'UpperTorso')
patch=cube('Relief orange patch',chest+V((-.28,-.51,.28)),(.22,.023,.18),yellow);attach(patch,'UpperTorso')
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.sensor_width=36;cam.data.clip_start=.045
def bone(name,axis,ang):
 pb=arm.pose.bones[name];q=pb.bone.matrix_local.to_quaternion();pb.rotation_quaternion=q.inverted()@Quaternion(V(axis),ang)@q
def smooth(v):v=min(1,max(0,v));return v*v*(3-2*v)
def state(t):
 walk=smooth(t/7.6);osc=sin(t*4.53);gait=min(1,t*3)*min(1,max(0,8-t)*2)
 arm.location=V((.92,3.4-4.2*walk,.37+.055*abs(osc)*gait))
 for side,sign in [('Right',1),('Left',-1)]:
  bone(side+'UpperLeg',(1,0,0),.33*osc*gait*sign);bone(side+'LowerLeg',(1,0,0),.27*max(0,osc*sign)*gait)
  bone(side+'UpperArm',(1,0,0),-.22*osc*gait*sign-.12);bone(side+'LowerArm',(1,0,0),-.22)
 # Focus on a second, nearby intercom face, then turn back towards the platform sign.
 face=arm.location+V((0,0,3.73));look=V((.8,-6,face.z));u=smooth((t-8.72)/1.28);v=smooth((t-15.4)/1.9)
 target=look.lerp(call,u).lerp(V((0,7,4.55)),v);d=(target-face).normalized();yaw=math.atan2(d.x,-d.y);arm.rotation_euler.z=.79*yaw
 pb=arm.pose.bones['Head'];q=pb.bone.matrix_local.to_quaternion();local=arm.rotation_euler.to_quaternion().inverted()@d;pb.rotation_quaternion=q.inverted()@V((0,-1,0)).rotation_difference(local)@q
 if t<5:
  u=smooth(t/5);pos=V((-1.24+.60*u,-6.8+3.0*u,2.08+.43*u));aim=face.lerp(V((.4,4,2.8)),.40);lens=25
 elif t<9:
  u=smooth((t-5)/4);pos=arm.location+V((-2.9+.6*u,-5.1,.0+3.1));aim=face+V((0,0,-.48));lens=34
 elif t<12.25:
  u=smooth((t-9)/3.25);pos=call+V((-.96+.48*u,-3.1+.6*u,.45-.2*u));aim=call;lens=43
 elif t<16:
  u=smooth((t-12.25)/3.75);pos=arm.location+V((-3.0+.28*u,2.1+.45*u,3.48));aim=face+V((0,0,-.18));lens=33
 else:
  u=smooth((t-16)/4);pos=V((-.82-.15*u,-3+1.9*u,3.75+.36*u));aim=V((0,7,4.55));lens=32+8*u
 cam.location=pos;cam.rotation_euler=(aim-pos).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 ledmat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1+6*int(any(a<t<a+.17 for a in [8.8,9.09,9.38,14.1,14.39,14.68]))
 bpy.context.view_layer.update()
 projected=world_to_camera_view(s,cam,aim)
 if not (.03<projected.x<.97 and .03<projected.y<.97 and projected.z>0):raise RuntimeError('Camera target outside the frame')
s.view_settings.exposure=-.45
s.world=bpy.data.worlds.new('Tunnel sky');s.world.color=(.085,.12,.16);s.render.engine='CYCLES';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
preview=os.environ.get('TUNNEL_PREVIEW')=='1'
if preview:
 s.render.resolution_percentage=35;s.cycles.samples=3;s.cycles.use_denoising=False
else:
 prefs=bpy.context.preferences.addons['cycles'].preferences
 for backend in ('OPTIX','CUDA'):
  prefs.compute_device_type=backend;prefs.refresh_devices()
  if any(d.type==backend for d in prefs.devices):
   for device in prefs.devices:device.use=device.type==backend
   break
 else:raise RuntimeError('No Kaggle GPU available to Cycles')
 s.cycles.device='GPU';s.cycles.samples=24;s.cycles.use_denoising=True
folder=Path('proof' if preview else 'frames');folder.mkdir(exist_ok=True)
for i in range(40 if preview else 480):
 state(i/(2 if preview else 24));s.render.filepath=str((folder/f'{i:04}.jpg').resolve());bpy.ops.render.render(write_still=True)
if not preview:
 out=Path('/kaggle/working/Platform_Seven_20s.mp4');subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i','frames/%04d.jpg','-i',str(HERE/'sound.m4a'),'-vf',f'ass={HERE}/captions.ass','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-c:a','copy','-t','20','-movflags','+faststart',str(out)],check=True)
