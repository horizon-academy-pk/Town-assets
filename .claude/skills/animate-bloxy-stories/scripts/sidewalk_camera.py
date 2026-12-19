"""Evaluate one Sidewalk-style move from global seconds, independently of render splits."""
from math import dist

def sample(t, start, end, eye0, eye1, aim0, aim1, lens=22, roll=0):
    """Points are world XYZ triples. Lens is in mm and roll is in radians."""
    if end <= start or lens <= 0:
        raise ValueError("Use a positive interval and focal length")
    x = min(1., max(0., (t-start)/(end-start)))
    u = .46*x + .54*x*x*(3-2*x)

    def mix(a, b):
        if len(a) != 3 or len(b) != 3:
            raise ValueError("Expected XYZ camera points")
        return tuple(i + (j-i)*u for i, j in zip(a, b))

    eye, aim = mix(eye0, eye1), mix(aim0, aim1)
    focus = dist(eye, aim)
    if focus <= .04:
        raise ValueError("Target is inside near clipping plane")
    return eye, aim, lens, roll*(1-2*u), focus

def apply(camera, *args, **kwargs):
    """Call per frame after posing actors. Use on a free perspective camera."""
    from mathutils import Vector
    eye, aim, lens, roll, focus = sample(*args, **kwargs)
    camera.location = eye
    camera.rotation_mode = 'XYZ'
    camera.rotation_euler = (Vector(aim)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    camera.rotation_euler.rotate_axis('Z', roll)
    data = camera.data
    data.type = 'PERSP'
    data.sensor_fit = 'AUTO'
    data.sensor_width = 32
    data.clip_start = .04
    data.lens = lens
    data.dof.use_dof = True
    data.dof.focus_object = None
    data.dof.focus_distance = focus
