# builds anat.blend: Z-Anatomy/BodyParts3D meshes (CC BY-SA) for Inside You x-ray shots.
# Removes the NC parts (kidney, inner ear) and brain meshes with unclear licence.
import bpy, sys, os, mathutils, re
bpy.ops.wm.read_factory_settings(use_empty=True)
A=os.environ.get('ANAT_GLB', '/home/claude/iy/anat/')   # nqwrc/3d-anatomy public/models/*.glb, decompressed (npx gltf-transform copy)
BAN=re.compile(r'kidney|renal pelvis|cochlea|vestibul|semicircular|brain|cerebr|white matter|gyrus|sulcus|hypophysis|pineal|'
  r'penis|ductus deferens|ejaculatory|epididym|prostate|seminal|testis|urethra|omentum|mesocolon|meso-appendix|taenia|pleura|segment of liver', re.I)
HEART=re.compile(r'heart|atrium|ventricle|aorta|pulmonary trunk|vena cava|auricle|papillary|coronary|interventricular artery|circumflex artery of heart', re.I)
def imp(sysname, keep=None):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=A+sysname+'.glb')
    new=[o for o in bpy.data.objects if o not in before]
    col=bpy.data.collections.new(sysname.upper()); bpy.context.scene.collection.children.link(col)
    bpy.context.view_layer.update()
    W={o:o.matrix_world.copy() for o in new}
    for o in new: o.parent=None
    for o in new: o.matrix_world=W[o]
    for o in new:
        nm=o.get('za_name',o.name)
        if o.type!='MESH' or BAN.search(nm) or (keep and not keep.search(nm)) or len(o.data.polygons)<8:
            bpy.data.objects.remove(o); continue
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o); o['za']=nm; o['sys']=sysname.upper(); o.name=nm[:60]
    print(sysname, len(col.objects))
imp('skeletal'); imp('visceral'); imp('cardiovascular', HEART)
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
from mathutils import Matrix
for o in bpy.data.objects:   # bake transforms: identity matrices (glTF node scales broke bone parenting)
    if o.data.users>1: o.data=o.data.copy()
    o.data.transform(o.matrix_world); o.matrix_world=Matrix()
st=[o for o in bpy.data.objects if 'Sternum' in o.name or 'Manubrium' in o.name or 'Body of sternum' in o.name]
sp=[o for o in bpy.data.objects if 'vertebra' in o.name.lower() and 'thoracic' in o.name.lower()]
c=lambda o: o.matrix_world@ (sum((mathutils.Vector(v) for v in o.bound_box),mathutils.Vector())/8)
print('sternum', [ (o.name, tuple(round(x,3) for x in c(o))) for o in st[:2]])
print('spine', [ (o.name, tuple(round(x,3) for x in c(o))) for o in sp[:2]])
for nm in ('Stomach','Oesophagus','Duodenum','Jejunum','Ascending colon','Transverse colon','Liver','Left ventricle','Trachea','Tongue','Oropharynx','Laryngopharynx'):
    o=bpy.data.objects.get(nm)
    if o: print(nm, tuple(round(x,3) for x in c(o)), tuple(round(x,3) for x in o.dimensions))
bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('ANAT', '/home/claude/iy/anat.blend'), compress=True)
