# iy_build_char.py <cast.json> <id> <out.blend>  - builds one Inside You character (MakeHuman data + anatomy + x-ray materials),
# packs its textures and saves it as a single .blend the renderer appends (Kaggle needs no MakeHuman data then).
# env MH = MPFB2 data folder, PACKS = unzipped MakeHuman asset packs, ANAT = anat.blend
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iy_human import build_human
from iy_xray import attach_anatomy, xray_character
cast_path, cid, out = sys.argv[-3:]
spec = json.load(open(cast_path))[cid]
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = build_human(spec, os.environ['MH'], os.environ['PACKS'], cid)
anat = attach_anatomy(arm, os.environ['ANAT'], highlight=spec.get('highlight', ['stomach', 'oesophagus']))
xray_character(arm)
col = bpy.data.collections.new('CHAR_' + cid); bpy.context.scene.collection.children.link(col)
for o in [arm] + list(arm.children_recursive):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
for c in list(bpy.context.scene.collection.children):
    if c is not col: bpy.data.collections.remove(c)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('CHAR', cid, len(col.objects), 'objects ->', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
