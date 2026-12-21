"""The six creatures. Every one has its own proportions, materials (4-6 tones each) and signature parts."""
from core import Model


def ox(s, a, w):
    """x origin of a part that starts `a` units outward from the centre on side s (-1 = mob's right)."""
    return a if s > 0 else -(a + w)


SIDES = ((-1, "right"), (1, "left"))


def hand(m, s, side, x, y, z, w, d, mat, nail, fl=3):
    """Palm-less fist: four finger blocks and a thumb hanging under the forearm."""
    fb = side + "Forearm"
    for i in range(3):
        zz = z + i * (d / 3)
        m.cube(fb, (ox(s, x + w - 3, 3), y - fl, zz), (3, fl, max(2, int(d / 3))), mat, shade=.1 - .15 * (i % 2))
    m.cube(fb, (ox(s, x, 3), y - fl + 1, z - 1), (3, fl, 3), mat, rot=(0, 0, 10 * -s))


def toes(m, s, side, x, z, w, nail, n=3, bone="Foot"):
    step = w / n
    for i in range(n):
        m.cube(side + bone, (ox(s, x + i * step + (step - 2) / 2, 2), 0, z - 1), (2, 2, 2), nail)


# ------------------------------------------------------------------ OGRES
def hill_ogre():
    m = Model("hill_ogre", {
        "skin": ("skin", "6b4326 8a5a30 a8743d c28f50 d6a967 e6c284"),
        "belly": ("skin", "96683c b3854d cca063 debb7e ecd29b"),
        "fur": ("fur", "2c1d17 432c20 5c3e2b 785439 95704d b08e68"),
        "hide": ("cloth", "3b2a1f 54392a 6e4c35 886244 a27b58"),
        "wood": ("wood", "3a2616 523721 6d4b2c 876138 a07a4b"),
        "bone": ("smooth", "8f8064 b3a482 d2c6a4 e8dfc4 f7f2e0"),
        "rope": ("wood", "6b5230 8c6e42 ab8b58 c7a973"),
        "iron": ("metal", "3b3d42 565a61 767b83 9aa0a7 c3c8cc"),
        "hair": ("fur", "1c1210 34201a 4d2f22 6a442e"),
        "eye": ("smooth", "120c0a 7a2c12 e0a92e fff3c4"),
        "mouth": ("smooth", "2b0f10 4a1a19 6d2a24 8d3f33"),
    }, legend={"k": ("eye", 0), "y": ("eye", 2), "w": ("eye", 3), "d": ("skin", 0), "s": ("skin", 1), "l": ("skin", 5),
               "m": ("mouth", 0), "n": ("mouth", 2), "b": ("bone", 3), "c": ("bone", 1), "r": ("mouth", 3)})
    m.bone("root")
    m.bone("body", "root", (0, 14, 0))
    m.bone("chest", "body", (0, 26, 0), (6, 0, 0))
    m.cube("body", (-10, 12, -6), (20, 6, 13), "skin")
    m.cube("body", (-12, 15, -11), (24, 13, 19), "belly", faces={"south": "skin", "east": "skin", "west": "skin", "up": "skin"},
           dec={"north": [(11, 7, ["ds", "kd"]), (3, 9, ["s.s", ".s."]), (17, 3, ["s..", ".s.", "..s"])]})
    m.cube("body", (-9, 17, -13), (18, 9, 2), "belly", dec={"north": [(8, 4, [".d", "kd"])]})
    # rope belt with knot + loincloth
    m.cube("body", (-13, 14, -12), (26, 2, 21), "rope", ov=(("crack", "rope", 3),))
    m.cube("body", (-2, 13, -14), (4, 4, 2), "rope")
    m.bone("clothFront", "body", (0, 15, -11))
    m.cube("clothFront", (-7, 3, -12), (14, 12, 1), "hide", hem=4)
    m.bone("clothBack", "body", (0, 15, 8))
    m.cube("clothBack", (-8, 4, 8), (16, 11, 1), "hide", hem=4)
    # chest and hunched shoulders
    m.cube("chest", (-13, 25, -7), (26, 11, 14), "skin", dec={"north": [(3, 6, ["ss.....", "..dddd."]), (16, 6, [".....ss", ".dddd.."]), (13, 1, ["d", "d", "s", "s"])]})
    m.cube("chest", (-9, 35, -3), (18, 4, 10), "skin")
    # pelt thrown over the left shoulder, crossing the back
    m.cube("chest", (3, 34, -8), (13, 4, 16), "fur", hem=2)
    m.cube("chest", (-6, 24, 7), (18, 14, 2), "fur", hem=5, rot=(0, 0, -8))
    m.cube("chest", (4, 28, -9), (6, 8, 2), "fur", hem=4, rot=(0, 0, 14))
    # boar skull pauldron
    m.bone("skull", "chest", (11, 38, -3), (12, -24, -10))
    m.cube("skull", (7, 37, -7), (8, 6, 7), "bone", dec={"north": [(1, 1, ["kk..kk", "kk..kk"])]}, ov=(("crack", "bone", 2),))
    m.cube("skull", (9, 37, -11), (4, 4, 4), "bone", dec={"north": [(0, 1, ["k..k"])]})
    m.cube("skull", (7, 36, -11), (1, 4, 2), "bone", rot=(-25, 0, 0))
    m.cube("skull", (14, 36, -11), (1, 4, 2), "bone", rot=(-25, 0, 0))
    # head: small skull, huge jaw
    m.bone("head", "chest", (0, 34, -6), (-6, 0, 0))
    m.cube("head", (-6, 33, -14), (12, 10, 11), "skin", dec={"north": [(1, 4, ["dkk....kkd", "swk....kws"]), (4, 8, ["dssd"])], "up": [(3, 2, ["s.ss", ".s.."])]})
    m.cube("head", (-7, 39, -15), (14, 2, 3), "skin", shade=-.3, dec={"north": [(5, 0, ["d..d"])]})
    m.cube("head", (-2, 35, -17), (4, 4, 3), "skin", shade=.4, dec={"north": [(0, 3, ["d..d"])]})
    m.bone("jaw", "head", (0, 34, -7))
    m.cube("jaw", (-7, 30, -16), (14, 5, 11), "skin", dec={"north": [(1, 0, ["nmmmmmmmmmmn", "dbmbmmmbmbmd"])]})
    m.cube("jaw", (-7, 33, -17), (2, 5, 2), "bone", rot=(0, 0, 8))
    m.cube("jaw", (5, 33, -17), (2, 3, 2), "bone", dec={"up": [(0, 0, ["kc", "ck"])]})  # broken tusk
    m.cube("jaw", (-3, 29, -17), (6, 3, 2), "hair", hem=2)
    for s, side in SIDES:
        m.bone(side + "Ear", "head", (6 * s, 38, -9), (0, -25 * s, -18 * s))
        m.cube(side + "Ear", (ox(s, 6, 4), 36, -10), (4, 4, 1), "skin", dec={"north": [(1, 1, ["rr", "rr"])]})
    m.cube("leftEar", (8, 33, -10), (1, 3, 1), "bone")
    # topknot
    m.cube("head", (-2, 43, -9), (4, 2, 4), "rope")
    m.bone("hair", "head", (0, 45, -7), (24, 0, 0))
    m.cube("hair", (-3, 44, -10), (6, 6, 6), "hair")
    m.cube("hair", (-2, 40, -5), (4, 8, 3), "hair", hem=3, rot=(14, 0, 0))
    for s, side in SIDES:
        m.bone(side + "Arm", "chest", (14 * s, 34, 0), (-8, 0, -10 * s))
        m.cube(side + "Arm", (ox(s, 12, 9), 22, -5), (9, 14, 10), "skin")
        m.bone(side + "Forearm", side + "Arm", (16.5 * s, 23, 0), (-22, 0, 4 * s))
        m.cube(side + "Forearm", (ox(s, 11, 11), 11, -6), (11, 13, 12), "skin", ov=(("patch", "hair", 1.0, 1.0),))
        m.cube(side + "Forearm", (ox(s, 10, 13), 13, -7), (13, 6, 14), "hide", dec={"north": [(5, 0, ["bcb", ".b.", "bcb", ".b.", "bcb", ".b."])]})
        hand(m, s, side, 11, 11, -5, 11, 10, "skin", "bone", 4)
        m.bone(side + "Leg", "root", (6.5 * s, 14, 0))
        m.cube(side + "Leg", (ox(s, 1.5, 10), 6, -5), (10, 9, 11), "skin")
        m.bone(side + "Foot", side + "Leg", (6.5 * s, 6, 0))
        m.cube(side + "Foot", (ox(s, 1, 11), 0, -8), (11, 6, 14), "skin", dec={"up": [(3, 3, ["s.s.s"])]})
        m.cube(side + "Foot", (ox(s, .5, 12), 4, -5), (12, 3, 11), "fur", hem=2)
        toes(m, s, side, 1.5, -8, 10, "bone")
    m.bone("weapon", "rightForearm", (-16.5, 8, -1), (68, 0, 6))
    x = -16.5
    m.cube("weapon", (x - 2, -4, -3), (4, 16, 4), "wood")
    m.cube("weapon", (x - 2.5, 4, -3.5), (5, 5, 5), "hide")
    m.cube("weapon", (x - 4, 12, -5), (8, 20, 8), "wood", ov=(("crack", "wood", 2),))
    m.cube("weapon", (x - 5, 26, -6), (10, 3, 10), "iron")
    m.cube("weapon", (x - 5, 15, -6), (10, 2, 10), "iron")
    for i, (dx, y, dz) in enumerate(((-7, 21, -2), (4, 23, -2), (-1, 19, -8), (-1, 24, 3), (-7, 30, -2), (4, 18, -2), (-1, 30, -8))):
        m.cube("weapon", (x + dx, y, dz), (3, 2, 2) if dx in (-7, 4) else (2, 2, 3), "iron", shade=.5)
    m.cube("weapon", (x - 1, 32, -2), (2, 3, 2), "iron", shade=.5)
    m.ground(["rightFoot", "leftFoot"])
    return m


def swamp_ogre():
    m = Model("swamp_ogre", {
        "skin": ("skin", "26331d 384a26 4e6430 68803c 86994c a5b363"),
        "belly": ("skin", "5c6a38 788547 95a05a b1b872 cbcd8f"),
        "wart": ("skin", "4a4a22 6f6a2e 98903f bdb55a"),
        "moss": ("leaf", "24331a 35491f 4a6326 637d30 80963f"),
        "cap": ("smooth", "6b1713 93231a b93624 d6553a"),
        "spot": ("smooth", "a89a86 cabfa8 e4dcc8 f6f1e4"),
        "stem": ("smooth", "8d8068 b0a386 cdc2a4 e3dabf"),
        "iron": ("metal", "17191d 272b31 3b4149 535b64 717a83"),
        "slime": ("skin", "2f6b22 48902c 67b53a 92d654 c4f083"),
        "hide": ("cloth", "2f2a1c 463f29 5f5637 7a6f48 948a5e"),
        "bone": ("smooth", "80785a a59c78 c7be99 e0d9b8 f3eed6"),
        "vine": ("fur", "1f3a1c 2f5626 437533 5f9645"),
        "lily": ("leaf", "1f4a22 2d672c 418639 5da34b"),
        "petal": ("smooth", "b35a86 d481a6 eeabc6 fcd6e4"),
        "eye": ("smooth", "0e120a 7d8a1c dfd23a fffbc9"),
        "mouth": ("smooth", "1d0f12 3b1a1e 5e2b2c 834540"),
    }, legend={"k": ("eye", 0), "y": ("eye", 2), "w": ("eye", 3), "d": ("skin", 0), "s": ("skin", 1), "l": ("skin", 5),
               "m": ("mouth", 0), "n": ("mouth", 2), "b": ("bone", 3), "c": ("bone", 1), "t": ("wart", 3), "u": ("wart", 1),
               "p": ("spot", 3), "q": ("spot", 1), "g": ("slime", 4)})
    W = (("patch", "wart", .7, 1.0),)
    MO = (("drip", "moss", 4),)
    m.bone("root")
    m.bone("body", "root", (0, 11, 0))
    m.cube("body", (-13, 9, -8), (26, 5, 17), "skin")
    m.cube("body", (-15, 12, -13), (30, 15, 23), "belly", faces={k: "skin" for k in ("south", "east", "west", "up", "down")}, ov=W,
           dec={"north": [(14, 9, ["dk", "sd"]), (5, 12, ["ssssss", "......"]), (19, 12, ["ssssss"])]})
    m.cube("body", (-11, 11, -15), (22, 10, 2), "belly")
    m.bone("clothFront", "body", (0, 12, -13))
    m.cube("clothFront", (-9, 2, -15), (18, 10, 1), "hide", hem=5, ov=(("patch", "moss", .8, 1.6),))
    m.bone("clothBack", "body", (0, 12, 10))
    m.cube("clothBack", (-10, 2, 10), (20, 10, 1), "hide", hem=5)
    m.cube("body", (-16, 11, -14), (32, 2, 25), "vine")
    m.bone("chest", "body", (0, 25, 2), (16, 0, 0))
    m.cube("chest", (-14, 24, -8), (28, 10, 17), "skin", ov=W + MO)
    m.cube("chest", (-10, 33, -4), (20, 4, 13), "skin", ov=MO)
    # wide toad-like head with no neck
    m.bone("head", "chest", (0, 32, -7), (-14, 0, 0))
    m.cube("head", (-8, 32, -17), (16, 8, 12), "skin", ov=W, dec={"north": [(4, 6, ["dd....dd"])]})
    for s in (-1, 1):  # bulging eyes on top
        m.cube("head", (ox(s, 3, 5), 38, -18), (5, 5, 5), "skin", shade=.3,
               dec={"north": [(0, 1, ["ddddd", ".yky.", ".wky.", "sssss"])], "east" if s < 0 else "west": [(1, 2, ["yyy"])]})
    m.cube("head", (-3, 35, -19), (6, 3, 2), "skin", shade=.4, dec={"north": [(1, 1, ["k..k"])]})
    m.bone("jaw", "head", (0, 33, -7), (5, 0, 0))
    m.cube("jaw", (-10, 27, -19), (20, 6, 14), "belly", faces={"east": "skin", "west": "skin", "south": "skin"},
           dec={"north": [(0, 0, ["nmmmmmmmmmmmmmmmmmmn", "dbmmbbmmmbmmmbbmmbbd"])], "up": [(1, 1, ["m" * 18] * 12)]})
    m.cube("jaw", (-9, 32, -20), (2, 4, 2), "bone", rot=(0, 0, 10))
    m.cube("jaw", (7, 32, -20), (2, 5, 2), "bone", rot=(0, 0, -10))
    m.cube("jaw", (-7, 24, -17), (14, 4, 10), "belly", hem=1)
    # lily pad hat with a flower
    m.bone("lily", "head", (0, 40, -10), (-6, 20, 7))
    m.cube("lily", (-8, 43, -17), (15, 1, 13), "lily")
    m.cube("lily", (1, 44, -13), (4, 2, 4), "petal")
    m.cube("lily", (2, 46, -12), (2, 1, 2), "wart", shade=1)
    m.cube("lily", (-1, 44, -12), (2, 1, 2), "petal")
    m.cube("lily", (2, 44, -15), (2, 1, 2), "petal")
    for s, side in SIDES:
        m.bone(side + "Ear", "head", (8 * s, 36, -10), (0, -20 * s, 24 * s))
        m.cube(side + "Ear", (ox(s, 8, 6), 34, -11), (6, 3, 1), "skin", dec={"north": [(2, 1, ["nn"])]})
        m.bone(side + "Arm", "chest", (15 * s, 31, 0), (-26, 0, -12 * s))
        m.cube(side + "Arm", (ox(s, 13, 9), 18, -5), (9, 15, 10), "skin", ov=W + (MO if s < 0 else ()))
        m.bone(side + "Forearm", side + "Arm", (17.5 * s, 19, 0), (-16, 0, 6 * s))
        m.cube(side + "Forearm", (ox(s, 12, 11), 8, -6), (11, 12, 12), "skin", ov=W)
        hand(m, s, side, 12, 8, -5, 11, 10, "skin", "bone", 4)
        m.bone(side + "Leg", "root", (8 * s, 12, 0))
        m.cube(side + "Leg", (ox(s, 2, 12), 4, -6), (12, 8, 13), "skin", ov=W)
        m.bone(side + "Foot", side + "Leg", (8 * s, 4, 0))
        m.cube(side + "Foot", (ox(s, 1, 14), 0, -10), (14, 4, 17), "skin", ov=(("drip", "moss", 2),) if s > 0 else ())
        toes(m, s, side, 1.5, -10, 13, "bone")
    # vines hang from the left arm
    m.cube("leftForearm", (11, 15, -7), (13, 2, 14), "vine")
    m.cube("leftForearm", (22, 5, -3), (2, 11, 5), "vine", hem=5)
    # cauldron strapped to the back, brimming with slime
    m.bone("cauldron", "chest", (0, 28, 9), (-22, 0, 0))
    m.cube("cauldron", (-9, 23, 9), (18, 13, 15), "iron")
    m.cube("cauldron", (-7, 24, 3), (14, 9, 6), "hide")  # carrying pad
    m.cube("cauldron", (-10, 35, 8), (20, 3, 17), "iron", shade=.6)
    m.bone("glowSlime", "cauldron", (0, 37, 16))
    m.cube("glowSlime", (-8, 37, 10), (16, 2, 13), "slime")
    m.cube("glowSlime", (-4, 39, 13), (4, 2, 4), "slime", shade=.5)
    m.cube("glowSlime", (3, 39, 17), (2, 1, 2), "slime", shade=.8)
    m.cube("cauldron", (9, 25, 15), (1, 11, 4), "slime", hem=4)
    m.cube("cauldron", (-1, 28, 24), (5, 8, 1), "slime", hem=4)
    m.cube("cauldron", (-8, 21, 11), (3, 2, 3), "iron")
    m.cube("cauldron", (5, 21, 11), (3, 2, 3), "iron")
    m.cube("chest", (-11, 23, -9), (3, 14, 1), "hide", rot=(0, 0, -12))
    m.cube("chest", (8, 23, -9), (3, 14, 1), "hide", rot=(0, 0, 12))
    # mushrooms on the shoulders
    for n, (mx, my, mz, r, h, tilt) in enumerate(((-12, 33, 1, 7, 4, 14), (-15, 32, 5, 4, 2, 24), (11, 33, 3, 5, 5, -12))):
        b = f"shroom{n}"
        m.bone(b, "chest", (mx, my, mz), (0, 0, tilt))
        m.cube(b, (mx - 1, my, mz - 1), (2, h, 2), "stem")
        m.cube(b, (mx - r / 2, my + h, mz - r / 2), (r, 3 if r > 4 else 2, r), "cap", ov=(("patch", "spot", 4, .9),))
        if r > 4:
            m.cube(b, (mx - r / 2 + 1, my + h + 3, mz - r / 2 + 1), (r - 2, 1, r - 2), "cap", shade=.5, ov=(("patch", "spot", 5, .8),))
    # giant femur
    x = -17.5
    m.bone("weapon", "rightForearm", (x, 5, -1), (100, 0, 8))
    m.cube("weapon", (x - 2, -6, -3), (4, 26, 4), "bone", ov=(("crack", "bone", 2),))
    m.cube("weapon", (x - 2.5, 1, -3.5), (5, 7, 5), "hide")
    m.cube("weapon", (x - 6, 19, -4), (6, 7, 6), "bone")
    m.cube("weapon", (x, 20, -4), (6, 8, 6), "bone", ov=(("patch", "moss", 1.2, 1.5),))
    m.cube("weapon", (x - 3, 17, -3.5), (6, 4, 5), "bone", shade=-.3)
    m.cube("weapon", (x - 4, -9, -3.5), (4, 4, 5), "bone")
    m.cube("weapon", (x, -9, -3.5), (4, 4, 5), "bone")
    m.ground(["rightFoot", "leftFoot"])
    return m


def ogre_warlord():
    m = Model("ogre_warlord", {
        "skin": ("skin", "3f2a30 5a3a3d 774d4a 94645a b07f6e c99b86"),
        "belly": ("skin", "6b4541 875c52 a37667 bd9280 d3ad99"),
        "iron": ("metal", "26282e 3b3f47 565c65 767d86 9aa1a8 c4c9cc"),
        "gold": ("metal", "6b3f12 97601a c68a2a e8b844 fbe08a"),
        "red": ("cloth", "3d0d12 5c1318 7e1c1f a12b28 c0433a"),
        "leather": ("smooth", "2a1a14 40281d 5a3a28 754e36 906747"),
        "bone": ("smooth", "857659 aa9b78 cabd99 e3d9bb f5efdc"),
        "horn": ("wood", "1f1a1a 372d2a 54453d 756254 978270"),
        "hair": ("fur", "160d0c 2a1613 45211a 653022"),
        "paint": ("smooth", "7a1210 a31c16 c9321f e5563a"),
        "eye": ("smooth", "0f0808 8c1d0c ff8a1f ffe28a"),
        "mouth": ("smooth", "240b0d 431519 6a2424 8c3a35"),
    }, legend={"k": ("eye", 0), "o": ("eye", 2), "w": ("eye", 3), "d": ("skin", 0), "s": ("skin", 1), "l": ("skin", 5),
               "m": ("mouth", 0), "n": ("mouth", 2), "b": ("bone", 3), "c": ("bone", 1), "R": ("paint", 2), "Q": ("paint", 1),
               "i": ("iron", 5), "j": ("iron", 0), "g": ("gold", 3), "h": ("gold", 1), "e": ("leather", 0), "r": ("mouth", 3)})
    m.bone("root")
    m.bone("body", "root", (0, 18, 0))
    m.cube("body", (-10, 16, -7), (20, 7, 14), "skin")
    m.cube("body", (-11, 21, -9), (22, 11, 17), "belly", faces={k: "skin" for k in ("south", "east", "west")})
    # round iron belly plate with a gold ogre-face boss
    m.cube("body", (-9, 20, -11), (18, 11, 2), "iron", dec={"north": [(0, 0, ["j" * 18]), (1, 1, ["i"]), (16, 1, ["i"]), (1, 9, ["i"]), (16, 9, ["i"])]})
    m.cube("body", (-4, 22, -12), (8, 7, 1), "gold", dec={"north": [(1, 2, ["kk..kk", ".k..k.", "......", ".khhk."])]})
    m.cube("body", (-12, 18, -10), (24, 3, 19), "leather", dec={"north": [(2, 1, ["g..g..g....g..g..g."])]})
    m.cube("body", (-3, 17, -11), (6, 5, 1), "gold", dec={"north": [(2, 1, ["kk", "kk"])]})
    m.bone("clothFront", "body", (0, 18, -10))
    m.cube("clothFront", (-5, 4, -11), (10, 14, 1), "red", hem=3, dec={"north": [(3, 4, [".gg.", "g..g", "gg.g", ".gg."])]})
    m.bone("clothBack", "body", (0, 18, 8))
    m.cube("clothBack", (-7, 4, 8), (14, 14, 1), "red", hem=4)
    for s, side in SIDES:
        m.cube("body", (ox(s, 10, 2), 9, -5), (2, 10, 10), "leather", hem=2, rot=(0, 0, 8 * s), dec={"east" if s < 0 else "west": [(1, 2, ["g.g.g.g.", "", "", "g.g.g.g."])]})
    m.bone("chest", "body", (0, 31, 0), (4, 0, 0))
    m.cube("chest", (-16, 30, -8), (32, 13, 16), "skin", dec={"north": [(4, 8, ["ddddddddd"]), (19, 8, ["ddddddddd"]), (15, 2, ["dd", "ss", "dd", "ss"]), (6, 3, ["R.R.R", "R.R.R", "Q.R.Q", "..Q.."])]})
    m.cube("chest", (-13, 42, -4), (26, 3, 11), "skin")
    # chest strap and back spine
    m.cube("chest", (-3, 28, -9), (4, 19, 1), "leather", rot=(0, 0, 52), dec={"north": [(1, y, ["g"]) for y in (2, 7, 12, 16)]})
    for i in range(3):
        m.cube("chest", (-2, 31 + i * 4, 8), (4, 3, 2 + i % 2), "bone")

    def head(name, hx, yaw, roll):
        m.bone(name, "chest", (hx, 42, -4), (-3, yaw, roll))
        m.cube(name, (hx - 3, 41, -7), (6, 4, 7), "skin", shade=-.5)
        m.cube(name, (hx - 5, 44, -12), (10, 9, 10), "skin")
        return name

    # right head: horned, snarling, war paint
    a = head("head", -8, 10, 8)
    c = m.bones[a]["cubes"][-1]
    c["dec"] = {"north": [(0, 3, ["dkkd..dkkd", "Rwk....kwR", "RRR....RRR", "Q.R....R.Q", "..Q....Q.."])]}
    m.cube(a, (-14, 49, -13), (12, 2, 3), "skin", shade=-.4)
    m.cube(a, (-10, 45, -14), (4, 4, 2), "skin", shade=.4, dec={"north": [(0, 3, ["k..k"])]})
    m.cube(a, (-9, 44, -15), (2, 2, 1), "gold")  # nose ring
    m.bone("jaw", a, (-8, 45, -6))
    m.cube("jaw", (-14, 41, -14), (12, 4, 10), "skin", dec={"north": [(1, 0, ["mmmmmmmmmm", "bmbbmmbbmb"])]})
    m.cube("jaw", (-14, 43, -15), (2, 5, 2), "bone", rot=(0, 0, 8))
    m.cube("jaw", (-4, 43, -15), (2, 5, 2), "bone", rot=(0, 0, -8))
    for s in (-1, 1):
        b = "hornR" if s < 0 else "hornL"
        px = -8 + 5 * s
        m.bone(b, a, (px, 51, -7), (0, 0, -8 * s))
        m.cube(b, (px if s > 0 else px - 5, 49, -9), (5, 4, 4), "horn")
        m.cube(b, (px + 4 if s > 0 else px - 7, 51, -9), (3, 6, 3), "horn", shade=.5)
        m.cube(b, (px + 4 if s > 0 else px - 6, 57, -9), (2, 3, 2), "bone")
    # left head: iron half helm, eyepatch, underbite, mohawk through the helm
    b2 = head("head2", 8, -12, -8)
    c = m.bones[b2]["cubes"][-1]
    c["dec"] = {"north": [(0, 4, ["eeeeee....", "..eee..kwo", "...e...dkk"]), (3, 8, ["dssd"])]}
    m.cube(b2, (2.5, 50, -12.5), (11, 5, 11), "iron", inflate=0, dec={"north": [(0, 4, ["jjjjjjjjjjj"]), (1, 1, ["i...i...i"])]})
    m.cube(b2, (7, 46, -13), (2, 6, 1), "iron", shade=.4)
    m.cube(b2, (6, 45, -14), (4, 4, 2), "skin", shade=.4, dec={"north": [(0, 3, ["k..k"])]})
    m.cube(b2, (7, 55, -11), (2, 4, 9), "hair", hem=1, shade=.3)
    m.bone("jaw2", b2, (8, 45, -6), (4, 0, 0))
    m.cube("jaw2", (2, 41, -15), (12, 4, 11), "skin", dec={"north": [(0, 0, ["nmbmmmmbmmbn", "dsssssssssd."])]})
    m.cube("jaw2", (4, 45, -15), (2, 3, 2), "bone")
    m.cube("jaw2", (11, 45, -15), (2, 4, 2), "gold")
    m.cube("jaw2", (4, 36, -14), (7, 6, 3), "hair", hem=3)
    for s, side in SIDES:
        hb, hx = (a, -8) if s < 0 else (b2, 8)
        m.bone(side + "Ear", hb, (hx + 5 * s, 48, -7), (0, -25 * s, 14 * s))
        m.cube(side + "Ear", (hx + 5 if s > 0 else hx - 9, 46, -8), (4, 4, 1), "skin", dec={"north": [(1, 1, ["rr", "rr"])]})
        m.bone(side + "Arm", "chest", (18 * s, 40, 0), (-6, 0, -9 * s))
        m.cube(side + "Arm", (ox(s, 16, 10), 27, -5), (10, 15, 11), "skin", ov=() if s < 0 else (("band", "paint", 9, 2),))
        m.bone(side + "Forearm", side + "Arm", (21 * s, 28, 0), (-24, 0, 5 * s))
        m.cube(side + "Forearm", (ox(s, 15.5, 11), 15, -5.5), (11, 14, 12), "skin")
        m.cube(side + "Forearm", (ox(s, 14.5, 13), 17, -6.5), (13, 3, 14), "iron", dec={"north": [(1, 1, ["i..i..i..i."])]})
        m.cube(side + "Forearm", (ox(s, 14.5, 13), 22, -6.5), (13, 3, 14), "iron", dec={"north": [(1, 1, ["i..i..i..i."])]})
        hand(m, s, side, 15.5, 15, -5, 11, 11, "skin", "bone", 4)
        m.bone(side + "Leg", "root", (6.5 * s, 18, 0))
        m.cube(side + "Leg", (ox(s, 1.5, 10), 8, -5), (10, 11, 11), "skin")
        m.bone(side + "Foot", side + "Leg", (6.5 * s, 9, 0))
        m.cube(side + "Foot", (ox(s, 1, 11), 3, -6), (11, 8, 12), "leather", dec={"north": [(3, 1, ["b.b.b", ".b.b.", "b.b.b"])]})
        m.cube(side + "Foot", (ox(s, .5, 12), 0, -9), (12, 4, 16), "leather", shade=-.4)
        m.cube(side + "Foot", (ox(s, 1, 11), 1, -10), (11, 3, 4), "iron")
        m.cube(side + "Foot", (ox(s, 3, 7), 8, -8), (7, 5, 2), "iron", dec={"north": [(3, 1, ["i", "i", "j"])]})
    # layered spiked pauldron on the right, chain wraps on the left
    m.cube("rightArm", (-28, 36, -7), (14, 8, 15), "iron", ov=(("band", "gold", 6, 1),), rot=(0, 0, -10))
    m.cube("rightArm", (-29, 32, -6), (9, 5, 13), "iron", shade=-.4, rot=(0, 0, -6))
    for px, h in ((-26, 6), (-21, 7), (-17, 4)):
        m.cube("rightArm", (px, 43, -1), (3, h, 3), "bone", rot=(0, 0, -14))
    for i in range(3):
        m.cube("leftArm", (15, 30 + i * 3, -6), (12, 1, 13), "iron", rot=(0, 0, 8 if i % 2 else -8))
    # cleaver
    x = -21
    m.bone("weapon", "rightForearm", (x, 12, 0), (66, 0, 4))
    m.cube("weapon", (x - 1.5, 0, -1.5), (3, 20, 3), "leather")
    m.cube("weapon", (x - 2, -2, -2), (4, 3, 4), "gold")
    m.cube("weapon", (x - 2, 19, -4), (4, 3, 8), "gold")
    m.cube("weapon", (x - 1, 22, -7), (2, 20, 9), "iron", dec={"east": [(5, 3, ["jj", "jj"]), (2, 9, ["Q", "QR", ".Q"])], "west": [(2, 3, ["jj", "jj"]), (6, 9, ["Q", "RQ", "Q"])]})
    m.cube("weapon", (x - .5, 23, -9), (1, 20, 2), "iron", shade=1.2)
    m.cube("weapon", (x - 1, 42, -6), (2, 3, 5), "iron", shade=.3)
    m.cube("weapon", (x - 1, 27, 2), (2, 4, 2), "iron", shade=-.3)
    m.ground(["rightFoot", "leftFoot"])
    return m


# ------------------------------------------------------------------ TROLLS
def troll_legs(m, hipx, hipy, thigh, shin, foot, skin, nail, bend=(-24, 44), ov=(), toes_n=3):
    """Bent digit legs: thigh forward, shin back, foot flat."""
    tw, tl, td = thigh
    sw, sl, sd = shin
    fw, fh, fd = foot
    for s, side in SIDES:
        x = hipx * s
        m.bone(side + "Leg", "root", (x, hipy, 0), (bend[0], 0, 0))
        m.cube(side + "Leg", (x - tw / 2, hipy - tl, -td / 2), (tw, tl + 2, td), skin, ov=ov)
        k = hipy - tl
        m.bone(side + "Shin", side + "Leg", (x, k, 0), (bend[1], 0, 0))
        m.cube(side + "Shin", (x - sw / 2, k - sl, -sd / 2), (sw, sl + 1, sd), skin, ov=ov)
        m.cube(side + "Shin", (x - 2, k - 2, -sd / 2 - 1), (4, 4, 2), skin, shade=.4)
        a = k - sl
        m.bone(side + "Foot", side + "Shin", (x, a, 0), (-bend[0] - bend[1], 0, 0))
        m.cube(side + "Foot", (x - fw / 2, a - fh + 1, -fd + 4), (fw, fh, fd), skin)
        step = fw / toes_n
        for i in range(toes_n):
            m.cube(side + "Foot", (x - fw / 2 + i * step + (step - 2) / 2, a - fh + 1, -fd + 1), (2, 2, 4), nail)


def forest_troll():
    m = Model("forest_troll", {
        "skin": ("skin", "2c3b3a 3d5450 52716a 6d8f82 8cad99 aecab0"),
        "belly": ("skin", "6d8068 889b7c a4b592 bfcca9 d8dfc1"),
        "leaf": ("leaf", "1d3314 2c4c1a 416a22 5c8a2d 7fa93d a6c457"),
        "dead": ("leaf", "5a2c10 833f14 ac5a1c cf7e2c"),
        "bark": ("wood", "2d2118 443226 5f4835 7b6048 977b5e"),
        "bone": ("smooth", "8a7d5f ada07c ccc19c e4dbbd f6f1df"),
        "hide": ("cloth", "3a2618 54371f 704c2b 8c653b a67f50"),
        "rope": ("wood", "5f4c2c 7f683d a08653 bfa56e"),
        "stone": ("stone", "3e4044 565a5e 72777a 909596 aeb2b0"),
        "nose": ("skin", "5d3b39 7c514a 9c6c5f b98a77"),
        "eye": ("smooth", "140a08 a3260f ffb52b fff0a8"),
        "mouth": ("smooth", "1c0f12 3a1c20 5c302f 80504a"),
        "berry": ("smooth", "5e0f1e 8f1a2b c22d3a ea5f5a"),
    }, legend={"k": ("eye", 0), "o": ("eye", 2), "w": ("eye", 3), "d": ("skin", 0), "s": ("skin", 1), "l": ("skin", 5),
               "m": ("mouth", 0), "n": ("mouth", 2), "b": ("bone", 3), "R": ("berry", 2), "r": ("mouth", 3), "c": ("bone", 1)})
    m.bone("root")
    troll_legs(m, 4.5, 21, (6, 11, 7), (5, 11, 5), (7, 3, 10), "skin", "bone")
    m.bone("body", "root", (0, 20, 0), (8, 0, 0))
    m.cube("body", (-6, 18, -4), (12, 5, 8), "skin")
    m.cube("body", (-5, 22, -4), (10, 9, 7), "skin", faces={"north": "belly"}, dec={"north": [(1, 1, ["ss....ss", "", "ss....ss", "", "ss....ss"])]})
    m.cube("body", (-7, 19, -5), (14, 2, 10), "rope")
    m.bone("clothFront", "body", (0, 20, -5))
    m.cube("clothFront", (-4, 8, -6), (8, 12, 1), "hide", hem=4, dec={"north": [(2, 3, ["b..b", ".bb.", ".bb.", "b..b"])]})
    m.bone("clothBack", "body", (0, 20, 5))
    m.cube("clothBack", (-5, 7, 5), (10, 13, 1), "leaf", hem=5)
    m.bone("chest", "body", (0, 30, 0), (28, 0, 0))
    m.cube("chest", (-9, 29, -5), (18, 12, 10), "skin", faces={"north": "belly"}, dec={"north": [(8, 1, ["ss", "ss", "dd", "ss"])]})
    # leaf mane down the spine
    for i, (y, z, w, h, rx) in enumerate(((39, 0, 14, 8, 40), (34, 3, 16, 9, 24), (30, 3, 12, 6, 16))):
        m.cube("chest", (-w / 2, y - h + 4, z + 2), (w, h, 2), "leaf", hem=4, rot=(rx - 30, 0, 0), ov=(("patch", "dead", 1.2, 1.2),), shade=.3 - .3 * i)
    m.cube("chest", (-10, 39, -5), (20, 4, 11), "leaf", hem=3, ov=(("patch", "dead", .8, 1.1),))
    # necklace of teeth and berries
    m.cube("chest", (-7, 35, -6), (14, 1, 1), "rope")
    for i, px in enumerate((-6, -3, 2, 5)):
        m.cube("chest", (px, 32, -6), (1, 3, 1), "bone")
    m.cube("chest", (-1, 33, -7), (2, 2, 1), "berry")
    # long head: big hooked nose, sail ears, forward tusks
    m.bone("head", "chest", (0, 39, -4), (-34, 0, 0))
    m.cube("head", (-4, 38, -9), (8, 10, 9), "skin", dec={"north": [(0, 3, ["dkkddkkd", "dokddkod", "sdd..dds"])]})
    m.cube("head", (-5, 44, -10), (10, 2, 3), "skin", shade=-.4)
    m.bone("nose", "head", (0, 44, -9), (-14, 0, 0))
    m.cube("nose", (-1.5, 39, -13), (3, 5, 5), "nose")
    m.cube("nose", (-1, 36, -14), (2, 5, 3), "nose", shade=.4, dec={"north": [(0, 2, ["l."])]})
    m.bone("jaw", "head", (0, 40, -4), (6, 0, 0))
    m.cube("jaw", (-4, 35, -11), (8, 4, 10), "skin", dec={"north": [(0, 0, ["mmmmmmmm", "bmbmmbmb"])]})
    for s in (-1, 1):
        m.cube("jaw", (ox(s, 3, 2), 36, -15), (2, 2, 5), "bone", rot=(0, 14 * s, 0))
        m.cube("jaw", (ox(s, 4, 2), 37, -17), (2, 5, 2), "bone", rot=(16, 0, 8 * -s))
    for s, side in SIDES:
        m.bone(side + "Ear", "head", (4 * s, 44, -4), (0, -30 * s, -20 * s))
        m.cube(side + "Ear", (ox(s, 4, 9), 42, -5), (9, 4, 1), "skin", dec={"north": [(2, 1, ["rrrrr", ".rrr."])]})
        m.cube(side + "Ear", (ox(s, 12, 4), 44, -5), (4, 2, 1), "skin", shade=.4)
    m.cube("rightEar", (-10, 39, -5), (1, 3, 1), "bone")
    # fern crest
    m.bone("crest", "head", (0, 47, -4), (12, 0, 0))
    for i, (w, h, z) in enumerate(((3, 7, -8), (5, 9, -5), (5, 8, -2))):
        m.cube("crest", (-w / 2, 47, z), (w, h, 2), "leaf", rot=(18 + 16 * i, 0, 0), shade=.5 - .2 * i, ov=(("patch", "dead", 1.5, .9),))
    m.cube("crest", (-1, 54, -5), (2, 2, 2), "berry")
    for s, side in SIDES:
        m.bone(side + "Arm", "chest", (10 * s, 39, 0), (-46, 0, -10 * s))
        m.cube(side + "Arm", (ox(s, 8, 6), 24, -3), (6, 16, 6), "skin")
        m.cube(side + "Arm", (ox(s, 7.5, 8), 35, -4), (8, 7, 8), "bark", ov=(("drip", "leaf", 3),), rot=(0, 0, 14 * -s))
        m.cube(side + "Arm", (ox(s, 8, 8), 31, -4), (8, 5, 8), "bark", shade=-.4, rot=(0, 0, 8 * -s))
        m.bone(side + "Forearm", side + "Arm", (11 * s, 25, 0), (-14, 0, 5 * s))
        m.cube(side + "Forearm", (ox(s, 7.5, 7), 9, -3.5), (7, 17, 7), "skin", ov=() if s < 0 else (("band", "rope", 11, 1), ("band", "rope", 13, 1), ("band", "rope", 9, 1)))
        hand(m, s, side, 7.5, 9, -3.5, 7, 7, "skin", "bone", 5)
    m.cube("leftForearm", (6.5, 20, -4.5), (9, 4, 9), "leaf", hem=2)
    # stone axe
    x = -11
    m.bone("weapon", "rightForearm", (x, 6, 0), (72, 0, 0))
    m.cube("weapon", (x - 1.5, -1, -1.5), (3, 23, 3), "bark")
    m.cube("weapon", (x - 2, 14, -2), (4, 7, 4), "rope", dec={"east": [(0, 1, ["c..c", ".cc.", ".cc.", "c..c"])]})
    m.cube("weapon", (x - 1.5, 13, -9), (3, 9, 8), "stone", ov=(("crack", "stone", 2),))
    m.cube("weapon", (x - 1, 11, -12), (2, 13, 3), "stone", shade=.8)
    m.cube("weapon", (x - 1.5, 15, 2), (3, 5, 4), "stone", shade=-.3)
    m.cube("weapon", (x + 1.5, 9, 0), (1, 6, 3), "leaf", hem=3)
    m.cube("weapon", (x - 2, -3, -2), (4, 3, 4), "bone")
    m.ground(["rightFoot", "leftFoot"])
    return m


def frost_troll():
    m = Model("frost_troll", {
        "fur": ("fur", "5d7388 7f97a9 a3b8c5 c4d4db e0eaec f7fbfb"),
        "skin": ("skin", "1f3752 2d4f72 3f6b93 5a8bb0 7fadc9 a9cede"),
        "ice": ("ice", "3f86b8 63a9d2 8dcbe6 b9e5f3 e6f9fd"),
        "horn": ("wood", "2b2f3d 434a5b 616b7e 8691a2 aeb7c2"),
        "bone": ("smooth", "8c8b7c b0ae9b cfccb8 e6e3d2 f8f6ec"),
        "claw": ("smooth", "161a24 293040 414b5e 606c80"),
        "eye": ("smooth", "071018 1f8fb8 7df0ff f0ffff"),
        "mouth": ("smooth", "140f1e 2c1c33 4b2e4a 70485f"),
    }, legend={"k": ("eye", 0), "o": ("eye", 2), "w": ("eye", 3), "d": ("skin", 0), "s": ("skin", 1), "l": ("skin", 5),
               "m": ("mouth", 0), "n": ("mouth", 2), "b": ("bone", 3), "f": ("fur", 1), "I": ("ice", 3)})
    m.bone("root")
    troll_legs(m, 6.5, 15, (9, 8, 10), (8, 7, 8), (10, 3, 12), "fur", "claw", bend=(-22, 34))
    m.bone("body", "root", (0, 15, 3), (22, 0, 0))
    m.cube("body", (-9, 12, -5), (18, 8, 12), "fur", hem=2)
    m.cube("body", (-10, 18, -7), (20, 11, 14), "fur", dec={"north": [(5, 0, [".llllllll.", "sl.ls.ls.l", "s.lls.ll.s", "ssl.ss.lss", ".sssssssss", "..ss..ss.."])]})
    m.bone("clothFront", "body", (0, 14, -5))
    m.cube("clothFront", (-6, 7, -6), (12, 8, 1), "fur", hem=5, shade=-.3)
    m.bone("clothBack", "body", (0, 14, 7))
    m.cube("clothBack", (-7, 7, 7), (14, 8, 1), "fur", hem=5, shade=-.3)
    m.bone("chest", "body", (0, 27, 0), (24, 0, 0))
    m.cube("chest", (-14, 25, -9), (28, 15, 17), "fur", hem=2)
    m.cube("chest", (-8, 27, -11), (16, 11, 2), "skin", dec={"north": [(1, 6, ["ddddd....ddddd"[:14]]), (7, 1, ["dd", "ss", "dd", "ss", "dd"])]})
    m.cube("chest", (-12, 38, -6), (24, 5, 14), "fur", shade=.3)
    # ice crystals growing out of the back
    for i, (px, py, pz, w, h, rx, rz) in enumerate(((-2, 40, 3, 5, 13, 32, 0), (-9, 40, 2, 4, 9, 26, -22), (5, 40, 2, 4, 10, 28, 20),
                                                     (-6, 34, 7, 4, 8, 58, -14), (3, 33, 7, 4, 9, 62, 12), (-13, 38, 0, 3, 6, 10, -40), (10, 38, 0, 3, 7, 10, 40))):
        b = f"ice{i}"
        m.bone(b, "chest", (px + w / 2, py, pz + w / 2), (rx, 0, -rz))
        m.cube(b, (px, py - 2, pz), (w, h, w), "ice")
        m.cube(b, (px + (w - 2) / 2, py - 2 + h, pz + (w - 2) / 2), (2, 3, 2), "ice", shade=.9)
    # low-slung face with three eyes, ram horns, downward tusks
    m.bone("head", "chest", (0, 36, -8), (-44, 0, 0))
    m.cube("head", (-7, 32, -17), (14, 12, 11), "fur", faces={"north": "skin"}, dec={
        "north": [(0, 0, ["ffff.dkkd.ffff", "ff.f.kwok.f.ff", "f....dkkd....f", "f............f", ".dkkd.dd.dkkd.", ".kwok....kowk.", ".sdds....sdds."])]})
    m.cube("head", (-8, 39, -18), (16, 2, 2), "skin", shade=-.6)
    m.cube("head", (-3, 34, -19), (6, 4, 3), "skin", shade=.3, dec={"north": [(0, 2, ["k....k"])]})
    m.cube("head", (-9, 33, -15), (2, 8, 8), "fur", hem=3)
    m.cube("head", (7, 33, -15), (2, 8, 8), "fur", hem=3)
    m.cube("head", (-5, 43, -15), (10, 3, 8), "fur", shade=.4)
    m.bone("jaw", "head", (0, 33, -9), (7, 0, 0))
    m.cube("jaw", (-6, 28, -18), (12, 5, 11), "skin", dec={"north": [(0, 0, ["nmmmmmmmmmmn", "mbmbmmmmbmbm"])], "up": [(1, 1, ["m" * 10] * 8)]})
    m.cube("jaw", (-6, 23, -16), (12, 6, 4), "fur", hem=4)
    for s in (-1, 1):
        m.cube("head", (ox(s, 4, 3), 26, -19), (3, 8, 3), "bone", rot=(-8, 0, 6 * s))
        m.cube("head", (ox(s, 4.5, 2), 23, -19), (2, 4, 2), "bone", shade=.6, rot=(-18, 0, 4 * s))
        b = "hornR" if s < 0 else "hornL"
        m.bone(b, "head", (7 * s, 42, -11), (0, 12 * s, 0))
        m.cube(b, (ox(s, 6, 6), 40, -13), (6, 5, 5), "horn")
        m.cube(b, (ox(s, 11, 4), 35, -13), (4, 8, 5), "horn", shade=.2)
        m.cube(b, (ox(s, 11, 4), 33, -17), (4, 4, 6), "horn", shade=.5)
        m.cube(b, (ox(s, 11.5, 3), 35, -20), (3, 3, 4), "bone")
    for s, side in SIDES:
        m.bone(side + "Arm", "chest", (15 * s, 36, -1), (-70, 0, -14 * s))
        m.cube(side + "Arm", (ox(s, 13, 10), 21, -6), (10, 18, 11), "fur", hem=2)
        m.bone(side + "Forearm", side + "Arm", (18 * s, 22, 0), (-14, 0, 8 * s))
        m.cube(side + "Forearm", (ox(s, 12, 12), 7, -7), (12, 16, 13), "fur", hem=4)
        m.cube(side + "Forearm", (ox(s, 13, 10), 2, -6), (10, 6, 11), "skin")
        m.cube(side + "Forearm", (ox(s, 22, 3), 11, -3), (3, 10, 4), "ice", rot=(0, 0, 14 * s))
        m.cube(side + "Forearm", (ox(s, 23, 2), 14, 2), (2, 6, 3), "ice", rot=(-14, 0, 20 * s), shade=.6)
        for i in range(3):
            m.cube(side + "Forearm", (ox(s, 13 + i * 3.5, 3), -1, -7), (3, 4, 5), "skin", shade=-.2)
            m.cube(side + "Forearm", (ox(s, 13.5 + i * 3.5, 2), -4, -7), (2, 4, 2), "claw", rot=(-14, 0, 0))
    m.ground(["rightFoot", "leftFoot"])
    return m


def bridge_troll():
    m = Model("bridge_troll", {
        "stone": ("stone", "35373d 4c5057 686c71 878a8b a6a8a4 c4c4ba"),
        "face": ("stone", "4d4844 6a635c 888076 a69e91 c2bbac"),
        "crack": ("smooth", "17181c 24262b 33363c 44484f"),
        "moss": ("leaf", "2a3a16 3e541c 577326 759234 99af4c"),
        "wood": ("wood", "3b2817 553b23 725233 8f6b45 ab875b"),
        "rope": ("wood", "6a5531 8a7143 a98f5b c6ae79"),
        "iron": ("metal", "1d2026 30353c 4a5058 69717a"),
        "glow": ("smooth", "c4591a ee9030 ffc857 fff0ad"),
        "gold": ("metal", "7a4a14 a8701f d49c32 f3c750 ffeb9e"),
        "cloth": ("cloth", "20304a 2e4766 3f6185 5680a3 749fbd"),
        "bone": ("smooth", "7f7a68 a29c87 c2bca6 ddd8c5"),
        "eye": ("smooth", "0f0d0a 9c5a10 ffc23a fff6c0"),
        "mouth": ("smooth", "161418 2d272b 463c3f 645656"),
    }, legend={"k": ("eye", 0), "o": ("eye", 2), "w": ("eye", 3), "d": ("stone", 0), "s": ("stone", 1), "l": ("stone", 5),
               "m": ("mouth", 0), "n": ("mouth", 2), "b": ("bone", 2), "G": ("gold", 3), "g": ("gold", 1), "x": ("crack", 1), "e": ("wood", 0),
               "F": ("glow", 3), "f": ("glow", 1), "i": ("iron", 1)})
    CR = (("crack", "crack", .9),)
    MS = CR + (("drip", "moss", 4),)
    m.bone("root")
    troll_legs(m, 7, 19, (10, 9, 10), (9, 10, 10), (12, 4, 13), "stone", "bone", bend=(-14, 24), ov=CR)
    for s, side in SIDES:
        m.cube(side + "Shin", (7 * s - 5, 4, -6), (10, 4, 12), "moss", hem=3)
    m.bone("body", "root", (0, 19, 0), (4, 0, 0))
    m.cube("body", (-10, 16, -6), (20, 7, 12), "stone", ov=CR)
    m.cube("body", (-9, 22, -7), (18, 11, 12), "face", faces={k: "stone" for k in ("south", "east", "west")}, ov=CR)
    m.cube("body", (-11, 18, -8), (22, 3, 15), "rope")
    m.bone("clothFront", "body", (0, 19, -7))
    m.cube("clothFront", (-7, 5, -9), (14, 14, 1), "cloth", hem=4, dec={"north": [(4, 3, [".GGGG.", "GgggG.", "Gg.GG.", "GgggG.", ".GGGG."])]})
    m.bone("clothBack", "body", (0, 19, 7))
    m.cube("clothBack", (-8, 5, 7), (16, 14, 1), "cloth", hem=4)
    m.bone("pouch", "body", (10, 19, -4), (0, 0, -6))
    m.cube("pouch", (10, 12, -6), (4, 7, 6), "wood", dec={"west": [(1, 2, ["GG.G"])]})
    m.cube("pouch", (10.5, 18, -5), (3, 2, 4), "gold")
    m.bone("chest", "body", (0, 32, 0), (18, 0, 0))
    m.cube("chest", (-15, 30, -8), (30, 15, 15), "stone", ov=MS)
    m.cube("chest", (-11, 44, -5), (22, 3, 11), "moss", hem=2)
    # coin necklace
    m.cube("chest", (-9, 39, -9), (18, 1, 1), "rope")
    for px, sz in ((-8, 3), (-3, 5), (4, 3)):
        m.cube("chest", (px, 39 - sz, -9), (sz, sz, 1), "gold", dec={"north": [(1, 1, ["g" * (sz - 2)] * (sz - 2))]})
    # planks of its bridge carried on the back
    m.bone("planks", "chest", (0, 38, 8), (-14, 0, 0))
    for i, (px, y, h) in enumerate(((-15, 21, 27), (-9, 18, 32), (-3, 22, 29), (3, 19, 30), (9, 23, 24))):
        m.cube("planks", (px, y, 8 + (i % 2) * .5), (6, h, 2), "wood", shade=.25 * ((i % 3) - 1), dec={"south": [(1, 2, ["i"]), (4, 2, ["i"]), (1, h - 4, ["i"])]},
               ov=(("drip", "moss", 3),) if i in (1, 3) else ())
    m.cube("planks", (-16, 27, 7), (32, 2, 4), "rope")
    m.cube("planks", (-16, 40, 7), (32, 2, 4), "rope")
    for s in (-1, 1):
        m.cube("chest", (ox(s, 8, 3), 30, -9), (3, 15, 1), "wood", shade=-.8)
    # head: boulder brow, drooping nose, moss beard
    m.bone("head", "chest", (0, 42, -6), (-20, 0, 0))
    m.cube("head", (-7, 41, -15), (14, 12, 11), "face", faces={"south": "stone", "up": "stone"}, ov=CR,
           dec={"north": [(1, 6, ["kkkk....kkkk", "kowk....kwok", ".ss......ss."])]})
    m.cube("head", (-8, 47, -17), (16, 3, 4), "stone", ov=(("drip", "moss", 2),))
    m.cube("head", (-7, 52, -13), (13, 3, 10), "moss", hem=1)
    m.cube("head", (2, 55, -9), (1, 4, 1), "moss", shade=.6)  # a sprout
    m.cube("head", (1, 58, -10), (3, 2, 3), "moss", shade=1)
    m.bone("nose", "head", (0, 47, -15))
    m.cube("nose", (-2, 43, -20), (4, 5, 6), "face", shade=.3)
    m.cube("nose", (-2.5, 39, -21), (5, 5, 5), "face", shade=.5, dec={"north": [(3, 1, ["m"]), (0, 4, ["m...m"])]})
    m.bone("jaw", "head", (0, 42, -8))
    m.cube("jaw", (-8, 37, -17), (16, 5, 12), "face", ov=CR, dec={"north": [(1, 0, ["mmmmmmmmmmmmmm", ".bb.mbmmbm.bb."])]})
    m.cube("jaw", (-7, 41, -18), (3, 3, 2), "bone")
    m.cube("jaw", (4, 41, -18), (3, 4, 2), "bone")
    m.cube("jaw", (-6, 29, -17), (12, 9, 4), "moss", hem=5)
    m.cube("jaw", (-3, 25, -16), (6, 7, 2), "moss", hem=4, shade=-.4)
    for s, side in SIDES:
        m.bone(side + "Ear", "head", (7 * s, 47, -9), (0, -20 * s, 18 * s))
        m.cube(side + "Ear", (ox(s, 7, 7), 44, -10), (7, 5, 2), "face", dec={"north": [(2, 1, ["nnn", "nnn"])]})
        m.bone(side + "Arm", "chest", (17 * s, 42, 0), (-26, 0, -8 * s))
        m.cube(side + "Arm", (ox(s, 15, 10), 26, -5), (10, 18, 10), "stone", ov=MS)
        m.bone(side + "Forearm", side + "Arm", (20 * s, 27, 0), (-12, 0, 4 * s))
        m.cube(side + "Forearm", (ox(s, 14, 13), 12, -6), (13, 16, 13), "stone", ov=CR)
        hand(m, s, side, 14, 12, -6, 13, 12, "stone", "bone", 5)
    m.cube("leftForearm", (13, 19, -7), (15, 3, 15), "rope")
    # lantern on a hook at the left shoulder
    m.bone("pole", "chest", (17, 45, 3), (-14, 0, 0))
    m.cube("pole", (16, 40, 3), (2, 22, 2), "wood")
    m.cube("pole", (16, 61, -9), (2, 2, 13), "wood")
    m.bone("lantern", "pole", (17, 61, -8))
    m.cube("lantern", (16.5, 57, -8.5), (1, 4, 1), "iron", shade=1)
    m.cube("lantern", (14, 55, -11), (6, 2, 6), "iron")
    m.bone("glowLantern", "lantern", (17, 55, -8))
    m.cube("glowLantern", (14.5, 49, -10.5), (5, 6, 5), "glow", dec={f: [(0, 0, ["i...i"] * 6)] for f in ("north", "south", "east", "west")})
    m.cube("lantern", (14, 48, -11), (6, 1, 6), "iron")
    # toll signpost used as a club
    x = -20.5
    m.bone("weapon", "rightForearm", (x, 8, 0), (80, 0, 6))
    m.cube("weapon", (x - 2, -5, -2), (4, 37, 4), "wood")
    m.cube("weapon", (x - 8, 18, -4), (16, 11, 2), "wood", shade=.4, dec={
        "north": [(1, 1, ["i............i", "", "...eGGGGe....", "..eGggggGe...", "..eGg..GGe...", "..eGggggGe...", "...eGGGGe....", "", "i............i"])]})
    m.cube("weapon", (x - 7, 10, -4), (13, 6, 2), "wood", shade=-.2, rot=(0, 0, 9), dec={"north": [(2, 2, ["ee.e.ee.e", "e..ee.e.e"])]})
    m.cube("weapon", (x - 2.5, 30, -2.5), (5, 2, 5), "iron")
    m.cube("weapon", (x - 3, -8, -3), (6, 4, 6), "stone", ov=(("drip", "moss", 2),))
    m.ground(["rightFoot", "leftFoot"])
    return m


ALL = [hill_ogre, swamp_ogre, ogre_warlord, forest_troll, frost_troll, bridge_troll]
