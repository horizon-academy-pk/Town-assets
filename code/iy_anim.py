# iy_anim.py - retarget a Mixamo FBX (mixamorig bones, T-pose rest) onto an iy_human armature (same bone names, A-pose rest).
# World-space method: for every bone, target world rotation = (source pose * source rest^-1) * (target rest aligned to the source rest direction).
import bpy, re
from mathutils import Matrix, Vector, Quaternion

def load_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)
    new = [o for o in bpy.data.objects if o not in before]
    src = next(o for o in new if o.type == 'ARMATURE')
    for o in new:
        if o is not src: bpy.data.objects.remove(o)
    return src

def retarget(src, tgt, start=1, frame_offset=0, speed=1.0, frames=None, loop_to=None, root_motion=True, name=None):
    """bakes src's action onto tgt as one action. frames: source frame range (a, b). loop_to: target length in frames (loops the clip)."""
    sc = bpy.context.scene
    act = src.animation_data.action; a0, a1 = frames or (int(act.frame_range[0]), int(act.frame_range[1]))
    names = [b.name for b in tgt.data.bones if b.name in src.data.bones]
    order = [b.name for b in tgt.data.bones if b.name in names]   # bones are listed parents first
    SW = src.matrix_world; TW = tgt.matrix_world
    srest = {n: (SW @ src.data.bones[n].matrix_local) for n in names}
    trest = {n: (TW @ tgt.data.bones[n].matrix_local) for n in names}
    align = {}
    def sdir(n):   # source rest direction along the real joint chain (bone Y axes of a Mixamo FBX are arbitrary)
        b = src.data.bones[n]; kids = [c for c in b.children]
        if not kids: return (srest[n].to_3x3() @ Vector((0, 1, 0))).normalized()
        k = max(kids, key=lambda c: (c.name in names, -abs(c.head_local.x)))
        return ((SW @ k.head_local) - (SW @ b.head_local)).normalized()
    for n in names:
        tb = tgt.data.bones[n]; dt = ((TW @ tb.tail_local) - (TW @ tb.head_local)).normalized()
        align[n] = dt.rotation_difference(sdir(n))
    hs = (SW @ src.data.bones['mixamorig:Hips'].head_local); ht = (TW @ tgt.data.bones['mixamorig:Hips'].head_local)
    k = ht.z / max(hs.z, 1e-6)
    a = tgt.animation_data_create(); ta = bpy.data.actions.new(name or ('ret_' + act.name)); a.action = ta
    pbs = tgt.pose.bones
    for pb in pbs: pb.rotation_mode = 'QUATERNION'
    n_out = loop_to or int((a1 - a0) / speed) + 1
    for i in range(n_out):
        f_src = a0 + ((i * speed) % (a1 - a0 + 1) if loop_to else i * speed)
        sc.frame_set(int(f_src), subframe=f_src - int(f_src))
        want = {}
        for n in order:
            sp = SW @ src.pose.bones[n].matrix
            delta = sp.to_quaternion() @ srest[n].to_quaternion().inverted()
            rot = delta @ align[n] @ trest[n].to_quaternion()
            b = tgt.data.bones[n]
            if b.parent and b.parent.name in want:
                pw = want[b.parent.name]; prest = trest[b.parent.name]
                loc = pw @ (prest.inverted() @ trest[n].translation)
            else:
                loc = trest[n].translation.copy()
                if root_motion:
                    d = (SW @ src.pose.bones[n].head) - hs; loc = ht + d * k
                    loc.z = ht.z + d.z * k
            want[n] = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
        fr = start + frame_offset + i
        for n in order:
            b = tgt.data.bones[n]; pb = pbs[n]
            arm_space = TW.inverted() @ want[n]
            if b.parent:
                par_arm = TW.inverted() @ want[b.parent.name] if b.parent.name in want else b.parent.matrix_local
                basis = b.matrix_local.inverted() @ b.parent.matrix_local @ par_arm.inverted() @ arm_space
            else:
                basis = b.matrix_local.inverted() @ arm_space
            loc, q, _ = basis.decompose()
            pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=fr)
            if not b.parent: pb.location = loc; pb.keyframe_insert('location', frame=fr)
    return ta
