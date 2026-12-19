"""Town shot dictionaries. Anchor at eye height or at the evidence for an insert.
The actor faces -Y with Z up. Yaw is in degrees about Z. Append to the
episode's own shot timeline after measuring the actual set and blocking.
"""
import math

# size, focal length, two positions and two look offsets relative to anchor
MOVES = {
    "wide": ("wide", 18, (7,-15,4.6), (5,-12.8,3.6), (0,0,-1), (0,0,-.8)),
    "face": ("close", 26, (.8,-5.9,-.45), (.5,-5.1,-.1), (0,0,-.3), (0,0,-.18)),
    "insert": ("insert", 30, (.2,-.6,5.8), (.2,-.5,3.8), (0,0,0), (0,0,0)),
    "realize": ("close", 30, (-1,-6.8,.2), (-.35,-5.6,0), (0,0,-.22), (0,0,-.08)),
    "track": ("med", 22, (7,-6,1), (7,-5,.7), (0,0,-.6), (0,0,-.5)),
    "arc": ("med", 24, (-4,-8,.5), (4,-8,.5), (0,0,-.5), (0,0,-.5)),
}

def shot(move, anchor, end=None, yaw=0, scale=1):
    """Pass a second world anchor for a moving subject on a straight path."""
    if scale <= 0:
        raise ValueError("scale must be positive")
    end = anchor if end is None else end
    size, lens, p, q, a, b = MOVES[move]
    r = math.radians(yaw)
    c, s = math.cos(r)*scale, math.sin(r)*scale

    def at(origin, offset):
        x, y, z = offset
        i, j, k = origin
        return [i+c*x-s*y, j+s*x+c*y, k+scale*z]

    cam = dict(p0=at(anchor,p), p1=at(end,q), l0=at(anchor,a), l1=at(end,b),
               lens=lens, dist=1.0, size=size, ease="inout")
    if move == "realize":
        cam["lens1"] = 36
    if move == "arc":
        mid = [(i+j)/2 for i,j in zip(anchor,end)]
        cam["path"] = [[cam["p0"],cam["l0"]], [at(mid,(0,-9,.5)),at(mid,a)],
                       [cam["p1"],cam["l1"]]]
    return cam

if __name__ == "__main__":
    import json
    print(json.dumps({m:shot(m,(0,0,4)) for m in MOVES}, indent=2))
