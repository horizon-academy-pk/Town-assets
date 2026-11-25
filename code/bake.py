# bake.py: Mixamo FBX -> joint-position json for bt retarget. usage: python3 -I bake.py -- in.fbx out.json
import bpy,sys,json,os,math
from mathutils import Vector
src=sys.argv[sys.argv.index('--')+1];out=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];act=a.animation_data.action
f0,f1=[int(x) for x in act.frame_range]
P='mixamorig:'
J=['Hips','Spine','Spine2','Neck','Head','HeadTop_End','LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot','LeftHandMiddle1','RightHandMiddle1']
fr=[]
for f in range(f0,f1+1):
    bpy.context.scene.frame_set(f);d={}
    for j in J:
        b=a.pose.bones.get(P+j)
        if b:d[j]=list(a.matrix_world@b.head)
    fr.append(d)
json.dump({'fps':30,'frames':fr},open(out,'w'))
print('baked',src,len(fr))
