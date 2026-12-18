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

SHOULDER = (8.3, 37.0, -0.6)   # world position of the right shoulder joint
LEG_X = 4.0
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
    B.add((-4.0, 21.5, 3.0), (8, 4, 3), "bone", clean=True, shift=-0.03)     # sacrum / pelvic plate
    B.add((-2.5, 18.0, -2.2), (5, 7, 0), "moss", vcut=True, hem_fur=0.0)       # loin moss (cut-out)
    B.add((-2.5, 21.0, 0.0), (5, 4, 4), "wood")
    B.add((2.4, 22.6, 0.3), (2, 2, 2), "bone", mirror=True, clean=True)        # hip knobs

    # ------------------------------------------------------------ lower back
    T = Frame(torso, (0, 0, TORSO_Z))
    T.add((-2.5, 24.0, 1.0), (5, 6, 5), "wood", shift=-0.04)
    for i, y in enumerate((24.2, 25.9, 27.6)):
        T.add((-1.5, y, 5.6), (3, 1, 2), "bone", clean=True, shift=-0.04 * (i % 2))
    T.add((-0.5, 25.8, 7.6), (1, 1, 1), "bone", clean=True, inflate=0.15)
    T.add((-1.0, 24.0, -0.2), (2, 2, 1), "wood", shift=0.08)

    # ------------------------------------------------------------ chest / rib cage
    C = Frame(chest, (0, 0, CHEST_Z))
    C.add((-2.5, 29.0, 1.0), (5, 9, 6), "wood")
    for i in range(5):                                    # vertebra column
        y = 29.3 + 1.65 * i
        C.add((-1.5, y, 6.0), (3, 1, 2), "bone", clean=True, shift=-0.05 * (i % 2))
        if i % 2 == 0:                                    # spinous processes
            C.add((-0.5, y - 0.1, 8.0), (1, 1, 1), "bone", clean=True, inflate=0.15)
    rib_y = [29.4 + 1.8 * i for i in range(5)]
    for i, y in enumerate(rib_y):
        rk = dict(pivot=(0, y + 0.5, 2.0), rotation=(-RIB_TILT, 0, 0))
        C.add((1.0, y, -1.4), (3, 1, 1), "bone", mirror=True, clean=True, **rk)          # front
        C.add((3.6, y, -1.4), (1, 1, 7), "bone", mirror=True, clean=True, shift=-0.04, **rk)  # side
        C.add((1.5, y, 5.6), (3, 1, 1), "bone", mirror=True, clean=True, shift=-0.05, **rk)   # back
        C.add((-1.0, y, -1.4), (2, 1, 1), "bone", clean=True, shift=0.03, **rk)          # sternum
    # moss draped over chest + back of the shoulders (cut-out hems)
    C.add((-5.5, 36.6, -2.4), (11, 5, 1), "moss", jag=1.0, jag_from=0.5)
    C.add((-6.0, 39.0, -2.2), (12, 2, 7), "moss", ragged=True)                      # shoulder mantle
    C.add((1.6, 33.0, 7.6), (4, 6, 1), "moss", mirror=True, jag=1.0, jag_from=0.5)

    # ------------------------------------------------------------ neck
    N = Frame(neck, (0, 0, CHEST_Z))                      # upper spine + neck (curls forward)
    N.add((-2.5, 37.0, 1.5), (5, 4, 5), "wood")
    N.add((-1.5, 40.0, 1.5), (3, 4, 3), "wood")
    N.add((-4.0, 36.6, 0.0), (8, 2, 6), "fur", moss=0.6, jag=0.6, jag_from=0.4)    # shoulder yoke
    for i, y in enumerate((37.6, 39.3, 41.0, 42.6)):
        N.add((-1.5, y, 5.3 - 0.6 * i), (3, 1, 2), "bone", clean=True, shift=-0.05 * (i % 2))
        if i % 2 == 0:
            N.add((-0.5, y - 0.1, 7.3 - 0.6 * i), (1, 1, 1), "bone", clean=True, inflate=0.15)

    # ------------------------------------------------------------ head (local: pivot = back of skull base)
    H = Frame(head, HP)
    H.add((-3.5, -1.0, -6.0), (7, 6, 6), "bone", post=_post_cranium)          # cranium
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
    for sg, nm in ((1, "r"), (-1, "l")):
        base = (2.4 * sg, 6.4, -4.0)
        bone = m.bone(f"antler_{nm}", tuple(np.add(HP, base)), "head")
        A = Frame(bone, HP)

        def D(x, y, z):
            return (x * sg, y, z)
        p1 = A.rod(base, D(0.72, 0.62, 0.28), 5, 2, grad=(0.0, 0.3), inflate=-0.3)
        p2 = A.rod(p1, D(0.32, 0.92, 0.22), 5, 2, grad=(0.3, 0.65), inflate=-0.45)
        A.rod(p2, D(0.08, 1.0, 0.05), 3, 1, grad=(0.65, 1.0), inflate=0.05)
        tA = A.rod(p1, D(0.82, 0.58, -0.10), 4, 1, grad=(0.35, 1.0), moss=0.25, inflate=0.05)  # outer tine
        A.rod(p1 + np.array([-0.1 * sg, 2.4, 0.5]), D(-0.35, 1.0, -0.2), 4, 1, grad=(0.45, 1.0),
              inflate=0.05)                                                                  # inner tine
        A.rod(p2 - np.array([0.1 * sg, 1.0, 0.2]), D(0.80, 0.65, 0.05), 3, 1, grad=(0.6, 1.0),
              inflate=0.05)                                                                  # upper outer
        A.rod((2.1 * sg, 6.0, -4.8), D(0.25, 0.55, -1.0), 3, 1, grad=(0.25, 0.9))          # brow tine
        # thin hanging moss strands, rotated so they hang straight down in world space
        for (q, h) in ((p1 + np.array([0.3 * sg, -0.6, -0.4]), 4),
                       (p1 + np.array([1.4 * sg, 0.2, -0.5]), 3),
                       ((p1 + tA) / 2 + np.array([0.6 * sg, -0.5, 0.0]), 5),
                       (tA + np.array([0.0, -0.8, 0.0]), 3)):
            A.add((q[0] - 0.5, q[1] - h, q[2]), (1, h, 0), "moss", drip=True,
                  pivot=tuple(q), rotation=(-WORLD_HEAD_PITCH, 0, 0))

    # ------------------------------------------------------------ arms (children of body)
    for sg, nm in ((1, "r"), (-1, "l")):
        sx, sy, sz = SHOULDER[0] * sg, SHOULDER[1], SHOULDER[2]
        arm = m.bone(f"arm_{nm}", (sx, sy, sz), "body", (-6.0, 0, 3.0 * sg))
        fore = m.bone(f"forearm_{nm}", (sx, sy - 10.0, sz), f"arm_{nm}", (-5.0, 0, 1.5 * sg))
        hand = m.bone(f"hand_{nm}", (sx, sy - 19.5, sz), f"forearm_{nm}", (-2.0, 0, 0))
        fingers = m.bone(f"fingers_{nm}", (sx, sy - 23.5, sz), f"hand_{nm}")
        A = Frame(arm, (sx, sy, sz))
        A.add((-1.5, -10.5, -1.5), (3, 11, 3), "bone", stain=0.1, shift=-0.04)

        def X(x0, w):            # mirror a local x-span for the left side
            return x0 if sg > 0 else -(x0 + w)
        # pauldron: moss cap sloping down over the shoulder + side drape (moss over charcoal, ragged hem)
        A.add((X(-3.2, 7), 0.4, -3.6), (7, 2, 7), "moss", hem_fur=0.0,
              pivot=(0, 1.4, 0), rotation=(0, 0, -16 * sg))
        A.add((X(1.6, 2), -7.0, -3.5), (2, 8, 7), "moss", hem_fur=0.6, jag=1.0, jag_from=0.55,
              pivot=(2.0 * sg, 1.0, 0), rotation=(0, 0, -9 * sg))
        F = Frame(fore, (sx, sy - 10.0, sz))
        F.add((-1.5, -9.5, -1.5), (3, 10, 3), "bone", stain=0.36, shift=-0.05)
        Hd = Frame(hand, (sx, sy - 19.5, sz))
        Hd.add((-1.5, -4.0, -1.5), (3, 4, 3), "claw", rust=0.55)
        Fg = Frame(fingers, (sx, sy - 23.5, sz))
        # (x, z, length, curl, splay) - fingers fan out front-to-back and curl forward
        for (fx, fz, ln, curl, spl) in ((0.6, -1.5, 6, -26, 16), (0.7, -0.5, 6, -16, 10),
                                        (0.6, 0.5, 6, -9, 6), (0.4, 1.5, 5, -4, 2)):
            Fg.add((X(fx - 0.5, 1), -ln + 0.5, fz - 0.5), (1, ln, 1), "claw", rust=0.15, tip_light=0.6,
                   pivot=(fx * sg, 0.3, fz), rotation=(curl, 0, spl * sg))
        Fg.add((X(-1.5, 1), -3.5, -1.9), (1, 4, 1), "claw", rust=0.1,
               pivot=(-1.0 * sg, 0.5, -1.4), rotation=(-28, 0, -14 * sg))

    # ------------------------------------------------------------ legs (digitigrade)
    # world segment angles (file X, hanging limbs: negative = forward)
    THIGH, SHIN, META = -15.0, 56.7, -32.4
    for sg, nm in ((1, "r"), (-1, "l")):
        hx = LEG_X * sg
        leg = m.bone(f"leg_{nm}", (hx, 24.0, 3.5), "body", (THIGH, 0, 0))
        shin = m.bone(f"shin_{nm}", (hx, 12.5, 3.5), f"leg_{nm}", (SHIN - THIGH, 0, 0))
        meta = m.bone(f"meta_{nm}", (hx, 7.5, 3.5), f"shin_{nm}", (META - SHIN, 0, 0))
        hoof = m.bone(f"hoof_{nm}", (hx, -0.5, 3.5), f"meta_{nm}", (-META, 0, 0))
        L = Frame(leg, (hx, 24.0, 3.5))
        L.add((-2.5, -6.0, -2.5), (5, 7, 5), "fur", moss=0.25, jag=0.5, jag_from=0.7)   # charcoal fur thigh
        L.add((-2.0, -11.5, -2.0), (4, 9, 4), "bone", stain=0.3)                         # thigh bone
        S = Frame(shin, (hx, 12.5, 3.5))
        S.add((-2.0, -5.0, -2.0), (4, 5, 4), "bone", stain=0.2, shift=0.02)            # knee -> hock
        M_ = Frame(meta, (hx, 7.5, 3.5))
        M_.add((-1.5, -8.0, -1.5), (3, 8, 3), "bone", stain=0.15, moss=0.45)            # cannon bone
        Hf = Frame(hoof, (hx, -0.5, 3.5))
        Hf.add((-2.0, -3.4, -3.0), (4, 3, 5), "hoof")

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
