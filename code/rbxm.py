# rbxm.py - minimal reader for Roblox binary model files (.rbxm): instances, properties, parents.
# Enough for emote animations (CurveAnimation / KeyframeSequence) downloaded by kaggle/roblox_emotes.py.
import struct

def _lz4(data, size):
    import lz4.block
    return lz4.block.decompress(data, uncompressed_size=size)

def _rbxf(u):   # Roblox float: sign bit rotated to the end
    u = ((u >> 1) | (u << 31)) & 0xFFFFFFFF
    return struct.unpack('<f', struct.pack('<I', u))[0]

def _deint(b, n, w=4):   # byte-interleaved big-endian ints
    out = []
    for i in range(n):
        v = 0
        for k in range(w): v = (v << 8) | b[k*n+i]
        out.append(v)
    return out

def _zz(u): return (u >> 1) ^ -(u & 1)

class Inst:
    def __init__(s, cls, ref): s.cls, s.ref, s.props, s.children, s.parent = cls, ref, {}, [], None
    def get(s, name, d=None): return s.props.get(name, d)
    @property
    def name(s): return s.props.get('Name', '')
    def find(s, cls=None, name=None):
        return [c for c in s.children if (cls is None or c.cls == cls) and (name is None or c.name == name)]
    def __repr__(s): return f'<{s.cls} {s.name!r}>'

def read(path):
    b = open(path, 'rb').read() if isinstance(path, str) else path
    assert b[:8] == b'<roblox!', 'not a binary rbxm'
    pos = 32; classes = {}; insts = {}
    while pos < len(b):
        name = b[pos:pos+4]; clen, ulen = struct.unpack('<II', b[pos+4:pos+12]); pos += 16
        raw = b[pos:pos+(clen or ulen)]; pos += clen or ulen
        if clen:
            raw = __import__('zstandard').ZstdDecompressor().decompress(raw, max_output_size=ulen) if raw[:4] == b'\x28\xb5\x2f\xfd' else _lz4(raw, ulen)
        if name == b'INST':
            cid, ln = struct.unpack('<iI', raw[:8]); cls = raw[8:8+ln].decode(); p = 8+ln+1; n = struct.unpack('<i', raw[p:p+4])[0]; p += 4
            refs = _deint(raw[p:p+4*n], n); acc = 0; lst = []
            for r in refs: acc += _zz(r); lst.append(acc); insts[acc] = Inst(cls, acc)
            classes[cid] = lst
        elif name == b'PROP':
            cid, ln = struct.unpack('<iI', raw[:8]); prop = raw[8:8+ln].decode(); p = 8+ln; t = raw[p]; p += 1
            refs = classes[cid]; n = len(refs); vals = _prop(t, raw[p:], n)
            if vals is not None:
                for r, v in zip(refs, vals): insts[r].props[prop] = v
        elif name == b'PRNT':
            n = struct.unpack('<i', raw[1:5])[0]; p = 5
            ch = _deint(raw[p:p+4*n], n); p += 4*n; pa = _deint(raw[p:p+4*n], n)
            a = 0; c_ = []
            for r in ch: a += _zz(r); c_.append(a)
            a = 0; p_ = []
            for r in pa: a += _zz(r); p_.append(a)
            for c, par in zip(c_, p_):
                if par in insts: insts[c].parent = insts[par]; insts[par].children.append(insts[c])
        elif name == b'END\x00': break
    return [i for i in insts.values() if i.parent is None], insts

def _prop(t, d, n):
    if t == 0x01:   # String / BinaryString
        out = []; p = 0
        for _ in range(n): l = struct.unpack('<I', d[p:p+4])[0]; out.append(d[p+4:p+4+l]); p += 4+l
        return [o.decode('utf-8', 'replace') if all(32 <= c < 127 or c in (9, 10, 13) for c in o[:64]) else o for o in out]
    if t == 0x02: return [bool(x) for x in d[:n]]
    if t == 0x03: return [_zz(u) for u in _deint(d, n)]
    if t == 0x04: return [_rbxf(u) for u in _deint(d, n)]
    if t == 0x05: return list(struct.unpack(f'<{n}d', d[:8*n]))
    if t == 0x12: return _deint(d, n)   # enum
    if t == 0x0E:   # Vector3
        xs, ys, zs = (_deint(d[i*4*n:(i+1)*4*n], n) for i in range(3))
        return [(_rbxf(a), _rbxf(b_), _rbxf(c)) for a, b_, c in zip(xs, ys, zs)]
    if t == 0x10:   # CFrame: n rotations (id byte, 9 floats when id==0), then interleaved positions
        rots = []; p = 0; V = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]
        for _ in range(n):
            i = d[p]; p += 1
            if i == 0: rots.append(struct.unpack('<9f', d[p:p+36])); p += 36
            else:
                x = V[(i-1)//6]; y = V[(i-1) % 6]; z = (x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0]); rots.append(x+y+z)
        xs, ys, zs = (_deint(d[p+i*4*n:p+(i+1)*4*n], n) for i in range(3))
        return [(r, (_rbxf(a), _rbxf(b_), _rbxf(c))) for r, a, b_, c in zip(rots, xs, ys, zs)]
    return None

def keyframe_sequence(path):
    """KeyframeSequence -> dict(name, loop, length, keys={PartName: [(time, rot9, pos, easing)]}, parent={PartName: parent})"""
    roots, insts = read(path)
    ks = next(i for i in insts.values() if i.cls == 'KeyframeSequence'); keys = {}; parent = {}; length = 0.0
    def walk(pose, par, t):
        for ch in pose.find('Pose'):
            cf = ch.get('CFrame')
            if cf and ch.get('Weight', 1) > 0: keys.setdefault(ch.name, []).append((t, cf[0], cf[1], ch.get('EasingStyle', 0)))
            parent[ch.name] = par; walk(ch, ch.name, t)
    for kf in ks.find('Keyframe'):
        t = kf.get('Time', 0.0); length = max(length, t); walk(kf, None, t)
    for v in keys.values(): v.sort(key=lambda k: k[0])
    return dict(name=ks.name, loop=ks.get('Loop', True), length=length, keys=keys, parent=parent)

def any_animation(path):
    """CurveAnimation or KeyframeSequence, whichever the file holds"""
    roots, insts = read(path)
    if any(i.cls == 'CurveAnimation' for i in insts.values()): return dict(kind='curve', **curve_animation(path))
    if any(i.cls == 'KeyframeSequence' for i in insts.values()): return dict(kind='kfs', **keyframe_sequence(path))
    raise ValueError('no animation in ' + str(path))

# ---------------- animation curves ----------------
TICKS = 2400.0   # Roblox curve time unit (ticks per second)
def float_curve(blob):
    """FloatCurve.ValuesAndTimes (v2): u32 ver, u32 n, n x [u8 interp, u8 flags, f32 value, f32 tanL, f32 tanR], u32 ?, u32 n, n x f32 time"""
    if isinstance(blob, str): blob = blob.encode('latin1')
    ver, n = struct.unpack('<II', blob[:8]); p = 8; keys = []
    for _ in range(n): it, fl, v, tl, tr = struct.unpack('<BBfff', blob[p:p+14]); keys.append((it, v, tl, tr)); p += 14
    _x, nt = struct.unpack('<II', blob[p:p+8]); p += 8
    times = [x/TICKS for x in struct.unpack(f'<{nt}I', blob[p:p+4*nt])] if nt else []   # u32 ticks
    return [(t, k[0], k[1], k[2], k[3]) for t, k in zip(times, keys)]

def sample(keys, t):
    """value of a FloatCurve at time t (constant/linear/cubic hermite)"""
    if not keys: return 0.0
    if t <= keys[0][0]: return keys[0][2]
    if t >= keys[-1][0]: return keys[-1][2]
    lo, hi = 0, len(keys)-1
    while hi-lo > 1:
        m = (lo+hi)//2
        if keys[m][0] <= t: lo = m
        else: hi = m
    t0, it, v0, _l0, r0 = keys[lo]; t1, _i1, v1, l1, _r1 = keys[hi]; dt = max(1e-6, t1-t0); u = (t-t0)/dt
    if it == 0: return v0
    if it == 1: return v0+(v1-v0)*u
    h00, h10, h01, h11 = 2*u**3-3*u**2+1, u**3-2*u**2+u, -2*u**3+3*u**2, u**3-u**2
    return h00*v0+h10*dt*r0+h01*v1+h11*dt*l1

def curve_animation(path):
    """-> dict(name, length, loop, bones={PartName: {'pos': [X,Y,Z keys], 'rot': [X,Y,Z keys], 'order': int, 'parent': PartName}})"""
    roots, insts = read(path)
    ca = next(i for i in insts.values() if i.cls == 'CurveAnimation')
    bones = {}; length = 0.0
    def walk(folder, parent):
        for f in folder.find('Folder'):
            d = {'parent': parent, 'pos': [[], [], []], 'rot': [[], [], []], 'order': 0}
            for c in f.children:
                if c.cls in ('Vector3Curve', 'EulerRotationCurve'):
                    key = 'pos' if c.cls == 'Vector3Curve' else 'rot'
                    if c.cls == 'EulerRotationCurve': d['order'] = c.get('RotationOrder', 0)
                    for fc in c.find('FloatCurve'):
                        ks = float_curve(fc.get('ValuesAndTimes', b'\x02\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0'))
                        d[key]['XYZ'.index(fc.name)] = ks
                        if ks: length_[0] = max(length_[0], ks[-1][0])
            bones[f.name] = d; walk(f, f.name)
    length_ = [0.0]; walk(ca, None)
    return dict(name=ca.name, loop=ca.get('Loop', True), length=length_[0], bones=bones)
