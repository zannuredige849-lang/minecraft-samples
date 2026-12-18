"""Wendigo (vanilla-plus forest stalker) geometry spec.

All coordinates are Bedrock model space: +Y up, entity looks to -Z, +X = entity's right.
Units: 16 = 1 block. Target height ~56 (3.5 blocks, antlers included).

Pose targets were measured on the reference turnaround (23.2 px per unit):
  spine curve  (z, y): (5.1, 33.6) -> (3.8, 36.6) -> (0.8, 39.7) -> (-2.9, 41.6)
  skull centre (-6.5, 42.7), snout tip (-14.3, 37.5), antler tips y ~ 56
  hands: wrist y 17.5, finger tips y 8.9 ; hoof centred on z = 0, hock at z = +4
The hunch is built from chained bones (torso -> chest -> neck -> head) whose rest
rotations add up; animations add on top of these rest rotations.
"""
import numpy as np

from mcgeo import Cube, Model, dir_to_rot

# ------------------------------------------------------------------ pose knobs
TORSO_PITCH = 2.0       # lower back (+X = lean forward for upright parts)
CHEST_PITCH = 10.0      # rib cage
NECK_PITCH = 9.0        # upper spine + neck curl
WORLD_HEAD_PITCH = 28.0  # skull nose-down angle in world space
HEAD_PITCH = WORLD_HEAD_PITCH - (TORSO_PITCH + CHEST_PITCH + NECK_PITCH)

SHOULDER = (7.6, 37.0, -0.6)   # world position of the right shoulder joint
LEG_X = 3.9
RIB_TILT = 12.0         # keeps the rib slats level in world space
CHEST_Z = -2.5          # rib cage sits forward of the hips
TORSO_Z = -1.2


# ------------------------------------------------------------------ helpers
def mirror_cube(c, bone):
    ox, oy, oz = c.origin
    w = c.size[0]
    piv = rot = None
    if c.rotation is not None:
        piv = (-c.pivot[0], c.pivot[1], c.pivot[2])
        rot = (c.rotation[0], -c.rotation[1], -c.rotation[2])
    n = Cube((-(ox + w), oy, oz), c.size, c.style, pivot=piv, rotation=rot,
             inflate=c.inflate, name=c.name + "_m", glow=c.glow, **dict(c.opts))
    bone.add(n)
    return n


class Frame:
    """Places cubes relative to a local origin (keeps the numbers readable)."""

    def __init__(self, bone, origin=(0, 0, 0)):
        self.bone = bone
        self.o = np.asarray(origin, dtype=float)

    def p(self, v):
        return tuple(self.o + np.asarray(v, dtype=float))

    def add(self, origin, size, style="bone", mirror=False, pivot=None, rotation=None, **kw):
        c = Cube(self.p(origin), size, style,
                 pivot=self.p(pivot) if pivot is not None else None,
                 rotation=rotation, **kw)
        self.bone.add(c)
        if mirror:
            mirror_cube(c, self.bone)
        return c

    def rod(self, start, direction, length, thick, style="antler", **kw):
        d = np.asarray(direction, dtype=float)
        d /= np.linalg.norm(d)
        start = np.asarray(start, dtype=float)
        center = start + d * length / 2.0
        size = (thick, length, thick)
        origin = center - np.array(size) / 2.0
        self.bone.add(Cube(self.p(origin), size, style, pivot=self.p(center),
                           rotation=dir_to_rot(d), **kw))
        return start + d * length


# ------------------------------------------------------------------ model
def build():
    m = Model("geometry.wend.wendigo")

    m.bone("root", (0, 0, 0))
    body = m.bone("body", (0, 24, 3.5), "root")
    torso = m.bone("torso", (0, 24, 3.5), "body", (TORSO_PITCH, 0, 0))
    chest = m.bone("chest", (0, 29, 3.5), "torso", (CHEST_PITCH, 0, 0))
    neck = m.bone("neck", (0, 37, 3.0 + CHEST_Z), "chest", (NECK_PITCH, 0, 0))
    HP = (0.0, 44.0, 3.0 + CHEST_Z)                      # head pivot = top of the neck (un-posed)
    head = m.bone("head", HP, "neck", (HEAD_PITCH, 0, 0))
    jaw = m.bone("jaw", (HP[0], HP[1] - 1.0, HP[2] - 4.0), "head")
    eyes = m.bone("eyes", (HP[0], HP[1] + 2.0, HP[2] - 5.0), "head")

    # ------------------------------------------------------------ pelvis / waist
    B = Frame(body)
    B.add((-5.0, 23.2, 4.4), (10, 3, 3), "bone", clean=True, shift=0.02)     # pelvic plate (wide, seen from behind)
    B.add((-1.0, 22.2, 6.4), (2, 1, 2), "bone", clean=True, shift=-0.06)     # tail-bone
    B.add((-2.5, 17.0, -2.2), (5, 8, 0), "moss", vcut=True, hem_fur=0.0)       # loin moss (cut-out)
    B.add((-2.5, 21.0, 0.0), (5, 4, 4), "wood")
    B.add((3.0, 24.0, 0.5), (2, 2, 2), "bone", mirror=True, clean=True)        # hip knobs

    # ------------------------------------------------------------ lower back
    T = Frame(torso, (0, 0, TORSO_Z))
    T.add((-2.5, 24.0, 1.0), (5, 6, 5), "wood", shift=-0.04)
    for i, y in enumerate((24.8, 26.8)):
        T.add((-1.0, y, 5.0), (2, 1, 3), "bone", clean=True, shift=-0.04 * (i % 2))
    T.add((-1.0, 24.0, -0.2), (2, 2, 1), "wood", shift=0.08)

    # ------------------------------------------------------------ chest / rib cage
    C = Frame(chest, (0, 0, CHEST_Z))
    C.add((-3.5, 29.0, -0.4), (7, 9, 6), "wood", shift=-0.06)     # dark core fills the rib cage
    for i in range(4):                                    # vertebra column (body + spinous process)
        y = 28.8 + 2.0 * i
        C.add((-1.0, y, 5.6), (2, 1, 3), "bone", clean=True, shift=-0.05 * (i % 2))
    rib_y = [29.4 + 1.8 * i for i in range(5)]
    for i, y in enumerate(rib_y):
        rk = dict(pivot=(0, y + 0.5, 2.0), rotation=(-RIB_TILT, 0, 0))
        C.add((1.0, y, -1.4), (3, 1, 1), "bone", mirror=True, clean=True, **rk)          # front
        C.add((3.6, y, -1.4), (1, 1, 7), "bone", mirror=True, clean=True, shift=-0.04, **rk)  # side
        C.add((1.5, y, 5.6), (3, 1, 1), "bone", mirror=True, clean=True, shift=-0.05, **rk)   # back
        C.add((-1.0, y, -1.4), (2, 1, 1), "bone", clean=True, shift=0.03, **rk)          # sternum
    # moss draped over chest + back of the shoulders (cut-out hems)
    C.add((-5.5, 36.6, -2.4), (11, 5, 1), "moss", jag=1.0, jag_from=0.5)
    C.add((1.2, 34.0, 6.7), (4, 7, 1), "moss", mirror=True, hem_fur=0.3, jag=1.0, jag_from=0.55)

    # ------------------------------------------------------------ neck
    N = Frame(neck, (0, 0, CHEST_Z))                      # upper spine + neck (curls forward)
    N.add((-2.5, 37.0, 1.5), (5, 4, 5), "wood")
    N.add((-1.5, 40.0, 1.5), (3, 4, 3), "wood")
    N.add((-4.5, 37.0, -1.0), (9, 2, 7), "moss", hem_fur=0.4, ragged=True)          # shoulder yoke
    for i, y in enumerate((36.8, 38.8, 40.8, 42.6)):
        N.add((-1.0, y, 4.6 - 0.7 * i), (2, 1, 3), "bone", clean=True, shift=-0.05 * (i % 2))

    # ------------------------------------------------------------ head (local: pivot = back of skull base)
    H = Frame(head, HP)
    cranium = H.add((-3.5, -1.0, -6.0), (7, 6, 6), "bone", post=_post_cranium)          # cranium
    H.add((-1.0, 5.0, -5.5), (2, 1, 4), "bone", clean=True, shift=0.07)        # sagittal crest
    H.add((-3.0, 4.0, -6.3), (6, 1, 1), "bone", clean=True, shift=-0.03)       # brow ridge
    H.add((-2.0, -1.0, -10.0), (4, 4, 4), "bone", post=_post_snout1)           # muzzle base
    H.add((-1.5, -0.7, -13.0), (3, 3, 3), "bone", post=_post_snout2)           # muzzle tip
    for z in (-12.4, -10.9, -9.4):                                             # upper teeth
        H.add((0.6, -1.9, z), (1, 1, 1), "bone", mirror=True, clean=True, shift=0.1)
    H.add((1.7, 0.6, -6.2), (2, 3, 3), "socket", mirror=True)                  # eye sockets
    H.add((1.4, 4.6, -5.0), (2, 2, 2), "bone", mirror=True, clean=True, shift=-0.08)  # antler pedestals
    J = Frame(jaw, HP)
    J.add((-1.5, -3.0, -12.0), (3, 1, 8), "bone", clean=True, shift=-0.05)     # mandible
    J.add((-2.2, -3.0, -6.0), (1, 2, 3), "bone", mirror=True, clean=True)      # jaw hinge
    for z in (-11.6, -10.1, -8.6):
        J.add((0.5, -2.1, z), (1, 1, 1), "bone", mirror=True, clean=True, shift=0.1)
    E = Frame(eyes, HP)
    E.add((2.2, 1.6, -6.35), (1, 1, 1), "eye", glow=True, mirror=True)       # seen from the front
    E.add((2.8, 1.6, -5.2), (1, 1, 1), "eye", glow=True, mirror=True)        # seen from the side

    # ------------------------------------------------------------ antlers
    # Points measured on the reference turnaround (front + side view, x = entity right),
    # given relative to the reference skull centre (-6.5, 42.7) and converted into the
    # head's local frame, so the antlers sit exactly where the drawing has them.
    Mh = m.bone_matrix("head")
    Mi = np.linalg.inv(Mh)
    cc = np.array(cranium.origin) + np.array(cranium.size) / 2.0
    skull = (Mh @ np.array([*cc, 1.0]))[:3]
    dyz = np.array([0.0, skull[1] - 42.7, skull[2] + 6.5])

    def LOC(p, sg):
        w = np.array([p[0] * sg, p[1], p[2]]) + dyz
        return (Mi @ np.array([*w, 1.0]))[:3]

    #  start (x, y, z)       end (x, y, z)         thick inflate  grad          moss
    ANTLER = [
        ((2.3, 45.0, -5.7), (8.8, 48.6, -3.3), 2, -0.35, (0.00, 0.45), 0.0),   # main beam, sweeps out
        ((8.6, 48.3, -3.3), (9.4, 51.6, -2.4), 1, 0.15, (0.45, 1.00), 0.25),   # outer end tine
        ((3.4, 46.6, -6.0), (2.9, 50.4, -6.4), 1, 0.15, (0.25, 1.00), 0.55),   # front (brow) tine
        ((5.4, 47.6, -4.3), (7.0, 52.9, -3.0), 2, -0.45, (0.30, 0.70), 0.0),   # back branch, rises
        ((7.0, 52.6, -3.0), (6.2, 56.0, -3.7), 1, 0.15, (0.70, 1.00), 0.45),   # top tine
        ((6.1, 50.0, -3.6), (4.9, 53.7, -4.0), 1, 0.15, (0.50, 1.00), 0.0),    # inner tine
    ]
    #  moss strands hanging under the beam: top (x, y, z), length
    DRIPS = [((7.3, 47.9, -3.5), 4), ((6.4, 47.6, -3.8), 2), ((5.7, 47.3, -4.1), 1),
             ((8.0, 48.2, -3.3), 2)]
    for sg, nm in ((1, "r"), (-1, "l")):
        base = LOC(ANTLER[0][0], sg)
        bone = m.bone(f"antler_{nm}", tuple(base), "head")
        A = Frame(bone)
        for (p0, p1, th, infl, grad, moss) in ANTLER:
            a0, a1 = LOC(p0, sg), LOC(p1, sg)
            L = max(1, int(round(np.linalg.norm(a1 - a0))))
            A.rod(a0, a1 - a0, L, th, grad=grad, moss=moss, inflate=infl)
        for (q, h) in DRIPS:
            ql = LOC(q, sg)
            A.add((ql[0] - 0.5, ql[1] - h, ql[2]), (1, h, 0), "moss", drip=True,
                  pivot=tuple(ql), rotation=(-WORLD_HEAD_PITCH, 0, 0))
        ql = LOC((7.0, 47.8, -3.6), sg)                     # moss clump under the beam
        A.add((ql[0] - 1.0, ql[1] - 1.5, ql[2]), (2, 2, 0), "moss", drip=True,
              pivot=tuple(ql), rotation=(-WORLD_HEAD_PITCH, 0, 0))

    # ------------------------------------------------------------ arms (children of body)
    for sg, nm in ((1, "r"), (-1, "l")):
        sx, sy, sz = SHOULDER[0] * sg, SHOULDER[1], SHOULDER[2]
        arm = m.bone(f"arm_{nm}", (sx, sy, sz), "body", (-6.0, 0, 3.0 * sg))
        fore = m.bone(f"forearm_{nm}", (sx, sy - 10.0, sz), f"arm_{nm}", (-5.0, 0, 1.5 * sg))
        hand = m.bone(f"hand_{nm}", (sx, sy - 21.0, sz), f"forearm_{nm}", (-2.0, 0, 0))
        fingers = m.bone(f"fingers_{nm}", (sx, sy - 24.0, sz), f"hand_{nm}")
        A = Frame(arm, (sx, sy, sz))
        A.add((-1.5, -10.5, -1.5), (3, 11, 3), "bone", stain=0.1, shift=-0.04)

        def X(x0, w):            # mirror a local x-span for the left side
            return x0 if sg > 0 else -(x0 + w)
        # pauldron: moss cap sloping down over the shoulder + side drape (moss over charcoal, ragged hem)
        # pauldron: moss-topped drape wrapped round the shoulder, charcoal ragged hem below
        A.add((X(-2.0, 4), -5.0, -3.0), (4, 7, 6), "moss", hem_fur=0.5, jag=1.0, jag_from=0.6,
              pivot=(0, 2.0, 0), rotation=(0, 0, -6 * sg))
        A.add((X(-3.0, 4), 0.6, -3.0), (4, 1, 5), "moss", ragged=True,
              pivot=(-1.0 * sg, 1.0, 0), rotation=(0, 0, 12 * sg))
        F = Frame(fore, (sx, sy - 10.0, sz))
        F.add((-1.5, -11.0, -1.5), (3, 11, 3), "bone", stain=0.36, shift=-0.05)
        Hd = Frame(hand, (sx, sy - 21.0, sz))
        Hd.add((-1.5, -3.0, -1.5), (3, 3, 3), "claw", rust=0.55)
        Hd.add((-1.5, -0.6, -1.5), (3, 1, 3), "claw", rust=0.9, inflate=0.15)   # cuff
        Fg = Frame(fingers, (sx, sy - 24.0, sz))
        # (x, z, length, curl, splay) - long claws, mostly hanging, slight fan and curl
        for (fx, fz, ln, curl, spl) in ((0.9, -1.1, 6, -14, 9), (0.4, -0.4, 6, -9, 5),
                                        (-0.1, 0.4, 6, -5, 2), (-0.6, 1.1, 5, -2, -1)):
            Fg.add((X(fx - 0.5, 1), -ln + 0.5, fz - 0.5), (1, ln, 1), "claw", rust=0.15, tip_light=0.6,
                   pivot=(fx * sg, 0.3, fz), rotation=(curl, 0, spl * sg))
        Fg.add((X(-2.0, 1), -3.5, -1.6), (1, 4, 1), "claw", rust=0.1,
               pivot=(-1.5 * sg, 0.5, -1.1), rotation=(-22, 0, -22 * sg))

    # ------------------------------------------------------------ legs (digitigrade)
    # Measured on the reference side view: hip (z 3.0, y 24) -> knee hidden under the fur
    # (0.4, 18.6) -> hock pointing back (4.9, 12.1) -> ankle over the hoof (0.5, 3.0).
    # world segment angles (file X, hanging limbs: negative = forward)
    THIGH, SHIN, META = -24.0, 34.7, -26.0
    for sg, nm in ((1, "r"), (-1, "l")):
        hx = LEG_X * sg
        leg = m.bone(f"leg_{nm}", (hx, 24.0, 3.0), "body", (THIGH, 0, 0))
        shin = m.bone(f"shin_{nm}", (hx, 18.0, 3.0), f"leg_{nm}", (SHIN - THIGH, 0, 0))
        meta = m.bone(f"meta_{nm}", (hx, 10.0, 3.0), f"shin_{nm}", (META - SHIN, 0, 0))
        hoof = m.bone(f"hoof_{nm}", (hx, 0.0, 3.0), f"meta_{nm}", (-META, 0, 0))
        L = Frame(leg, (hx, 24.0, 3.0))
        L.add((-2.5, -9.0, -2.5), (5, 10, 5), "fur", moss=0.2, jag=1.0, jag_from=0.7)   # charcoal fur thigh
        L.add((-2.0, -6.5, -2.0), (4, 6, 4), "bone", stain=0.3)                         # thigh bone (under fur)
        S = Frame(shin, (hx, 18.0, 3.0))
        S.add((-2.0, -8.5, -2.0), (4, 9, 4), "bone", stain=0.3, shift=0.02)            # knee -> hock
        M_ = Frame(meta, (hx, 10.0, 3.0))
        M_.add((-1.5, -10.3, -1.5), (3, 11, 3), "bone", stain=0.1, moss=0.45)          # cannon bone
        Hf = Frame(hoof, (hx, 0.0, 3.0))
        Hf.add((-2.0, -3.0, -2.6), (4, 3, 4), "hoof")

    return m


# ------------------------------------------------------------------ texture details
def _post_cranium(P, c):
    from texpaint import BONE
    for (x, y) in ((3, 0), (3, 1), (2, 2), (5, 3)):
        P.put(c, "north", x, y, BONE[1])
    for (x, y) in ((1, 0), (1, 1), (2, 2), (5, 4)):
        P.put(c, "up", x, y, BONE[1])
    for (x, y) in ((4, 3), (5, 3), (4, 4)):
        P.put(c, "west", x, y, BONE[2])
        P.put(c, "east", 1 + (x - 4), y, BONE[2])


def _post_snout1(P, c):
    from texpaint import BONE
    for y in (1, 2):
        P.put(c, "up", 1 + (y % 2), y, BONE[1])
    P.put(c, "east", 1, 2, BONE[1]); P.put(c, "west", 2, 2, BONE[1])


def _post_snout2(P, c):
    from texpaint import SOCKET, BONE
    # the two nasal cavities seen head-on
    for x in (0, 2):
        P.put(c, "north", x, 0, SOCKET[1]); P.put(c, "north", x, 1, SOCKET[0])
    P.put(c, "up", 1, 3, BONE[1]); P.put(c, "up", 0, 2, BONE[2]); P.put(c, "up", 2, 1, BONE[2])
    for x in (0, 2):
        P.put(c, "up", x, 0, SOCKET[2])
