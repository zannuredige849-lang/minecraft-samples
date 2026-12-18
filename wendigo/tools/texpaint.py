"""Atlas packing + procedural pixel-art painting for the Wendigo model.

Everything is deterministic (seeded) so `build.py` always reproduces the same PNGs.
Painting is face-aware: each cube face gets its own little canvas, shaded with
palette ramps + a 4x4 Bayer ordered dither (the hand-pixelled look of vanilla mobs).
"""
import math

import numpy as np

from mcgeo import cube_faces


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---- palette (colours taken from the brief) --------------------------------
BONE = [hexrgb(c) for c in ("#6E6552", "#8C8470", "#A99F88", "#C3BAA3", "#D8D1BD", "#E8E2D0")]
WOOD = [hexrgb(c) for c in ("#120E0C", "#1B1614", "#30241D", "#3E2F24", "#4B392B")]
MOSS = [hexrgb(c) for c in ("#262E1D", "#2F3824", "#434E34", "#59693E", "#6B7A48")]
FUR = [hexrgb(c) for c in ("#171817", "#1F201E", "#2C2D2A", "#373835", "#444540", "#53544D")]
RUST = [hexrgb(c) for c in ("#3A1B18", "#5C2C26", "#7A3B32")]
BARK = [hexrgb(c) for c in ("#2E2318", "#443526", "#5A4631", "#6B5640", "#7A6648")]
IVORY = [hexrgb(c) for c in ("#8F8366", "#A99F88", "#B7AA8B", "#CFC4A8", "#D8D1BD")]
MUD = [hexrgb(c) for c in ("#241C16", "#33281F", "#463829")]
SOCKET = [hexrgb(c) for c in ("#030303", "#0A0908", "#14100E")]
CYAN = hexrgb("#9EF2FF")
CYAN_HI = hexrgb("#D6FBFF")

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def ramp(colors, v, x, y):
    """Pick a palette entry for v in 0..1 using ordered dithering between neighbours."""
    n = len(colors) - 1
    v = min(max(v, 0.0), 1.0)
    pos = v * n
    i = int(math.floor(pos))
    frac = pos - i
    if i >= n:
        return colors[n]
    return colors[i + 1] if frac > BAYER[y & 3][x & 3] else colors[i]


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


# ---- atlas ------------------------------------------------------------------
def pack(model):
    cubes = list(model.cubes())
    items = sorted(cubes, key=lambda c: (-c.footprint()[1], -c.footprint()[0]))
    for size in (64, 128, 256, 512):
        x = y = shelf_h = 0
        ok = True
        for c in items:
            w, h = c.footprint()
            if w > size or h > size:
                ok = False
                break
            if x + w > size:
                x, y, shelf_h = 0, y + shelf_h, 0
            if y + h > size:
                ok = False
                break
            c.uv = (x, y)
            x += w
            shelf_h = max(shelf_h, h)
        if ok:
            model.tex = (size, size)
            return size
    raise RuntimeError("atlas too large")


# ---- painter ------------------------------------------------------------------
class Painter:
    def __init__(self, model, seed=7):
        self.model = model
        W, H = model.tex
        self.base = np.zeros((H, W, 4), dtype=np.uint8)
        self.glow = np.zeros((H, W, 4), dtype=np.uint8)
        self.seed = seed

    # ---- low-level -----------------------------------------------------
    def put(self, cube, face, x, y, rgba, glow=False):
        rect = next(r for f, _, _, _, r, _ in cube_faces(cube) if f == face)
        u, v, fw, fh = rect
        if not (0 <= x < fw and 0 <= y < fh):
            return
        tgt = self.glow if glow else self.base
        if len(rgba) == 3:
            rgba = (*rgba, 255)
        tgt[v + y, u + x] = rgba

    def paint_all(self):
        for idx, c in enumerate(self.model.cubes()):
            self.paint_cube(c, np.random.default_rng(self.seed * 1000 + idx))
        return self.base, self.glow

    # ---- per cube ------------------------------------------------------
    def paint_cube(self, c, rng):
        fn = STYLES[c.style]
        w, h, d = c.isize
        for face, _, _, _, (u, v, fw, fh), _ in cube_faces(c):
            if fw <= 0 or fh <= 0:
                continue
            smooth = smooth_noise(rng, fw, fh)
            white = rng.random((fh, fw))
            colcut = rng.random(fw)       # per-column random for jagged edges
            rowcut = rng.random(fh)
            tgt = self.glow if c.glow else self.base
            for y in range(fh):
                for x in range(fw):
                    F = Face(c, face, x, y, fw, fh, smooth[y, x], white[y, x],
                             colcut[x], rowcut[y])
                    rgba = fn(F)
                    tgt[v + y, u + x] = (*rgba, 255) if len(rgba) == 3 else rgba
        post = c.opts.get("post")
        if post:
            post(self, c)


class Face:
    """Everything a style function may want to know about one texel."""

    def __init__(self, cube, face, x, y, fw, fh, nz, rnd, colcut, rowcut):
        self.cube, self.face = cube, face
        self.x, self.y, self.fw, self.fh = x, y, fw, fh
        self.nz, self.rnd, self.colcut, self.rowcut = nz, rnd, colcut, rowcut
        self.tx = (x + 0.5) / fw
        self.ty = (y + 0.5) / fh
        self.opts = cube.opts
        side = face in ("north", "south", "east", "west")
        # vertical position along the cube: 0 = top, 1 = bottom
        self.cv = self.ty if side else (0.0 if face == "up" else 1.0)
        self.edge = min(x, y, fw - 1 - x, fh - 1 - y)

    @property
    def side(self):
        return self.face in ("north", "south", "east", "west")


def smooth_noise(rng, w, h):
    a = rng.random((h + 4, w + 4))
    for _ in range(2):
        b = a.copy()
        b[1:-1, 1:-1] = (a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:] + a[1:-1, 1:-1] * 2) / 6.0
        a = b
    a = a[2:-2, 2:-2]
    lo, hi = a.min(), a.max()
    return (a - lo) / (hi - lo + 1e-9) if hi - lo > 1e-6 else np.full((h, w), 0.5)


# ---- style functions -----------------------------------------------------------
def _edge_dim(F, amt=0.10):
    return amt if (F.edge == 0 and min(F.fw, F.fh) > 2) else 0.0


def style_bone(F):
    o = F.opts
    v = 0.66 + 0.30 * (F.nz - 0.5) + 0.10 * (F.rnd - 0.5)
    v += {"up": 0.08, "down": -0.18, "east": -0.02, "west": -0.05}.get(F.face, 0.0)
    v -= _edge_dim(F)
    v += o.get("shift", 0.0)
    col = ramp(BONE, v, F.x, F.y)
    # hairline cracks / pits
    if F.rnd > 0.965 and not o.get("clean"):
        col = BONE[1] if F.rnd > 0.985 else BONE[2]
    # rust stain creeping up from the lower end
    st = o.get("stain", 0.0)
    if st:
        g = F.cv if F.side else (1.0 if F.face == "down" else 0.4)
        amt = st * max(0.0, (g - 0.45) / 0.55) * (0.55 + 0.9 * F.nz)
        if amt > 0.28 + 0.4 * BAYER[F.y & 3][F.x & 3]:
            col = ramp(RUST, 0.25 + amt * 0.9, F.x, F.y)
    # moss creeping from the top
    ms = o.get("moss", 0.0)
    if ms:
        g = (1 - F.cv) if F.side else (1.0 if F.face == "up" else 0.2)
        amt = ms * max(0.0, (g - 0.45) / 0.55) * (0.5 + F.nz)
        if amt > 0.30 + 0.35 * BAYER[F.x & 3][F.y & 3]:
            col = ramp(MOSS, 0.35 + amt * 0.6, F.x, F.y)
    return col


def style_wood(F):
    streak = math.sin(F.x * 1.7 + (F.rnd * 0.6)) * 0.5 + 0.5
    v = 0.30 + 0.30 * F.nz + 0.20 * streak * 0.6 + 0.10 * (F.rnd - 0.5)
    v += F.opts.get("shift", 0.0)
    if F.face == "down":
        v -= 0.1
    return ramp(WOOD, v - _edge_dim(F, 0.06), F.x, F.y)


def _jag(F, strength, base_row=0.65):
    """True if this texel is cut away to give a ragged cloth/moss hem."""
    if not F.side:
        return False
    if F.cv > base_row:
        keep = base_row + (1 - base_row) * (F.colcut ** 1.6) * strength
        return F.cv > keep
    return False


def style_moss(F):
    o = F.opts
    clump = F.nz
    v = 0.30 + 0.55 * clump + 0.18 * (F.rnd - 0.5)
    if o.get("dark"):
        v -= o["dark"]
    col = ramp(MOSS, v, F.x, F.y)
    # blend into charcoal at the hem (fur underlayer showing through)
    hem = o.get("hem_fur", 0.0)
    if hem and F.side and F.cv > 1 - hem:
        col = ramp(FUR, 0.25 + 0.5 * F.nz, F.x, F.y)
    if o.get("jag") is not None and _jag(F, o["jag"], o.get("jag_from", 0.62)):
        return (0, 0, 0, 0)
    if o.get("ragged") and F.edge == 0 and F.rnd > 0.6:
        return (0, 0, 0, 0)
    if o.get("drip"):
        # hanging strands: ragged end, darker toward the tip
        if F.fw > 1 and F.colcut < 0.25:
            return (0, 0, 0, 0)
        if F.cv > 0.45 + 0.55 * F.colcut:
            return (0, 0, 0, 0)
        if F.cv > 0.5:
            col = ramp(MOSS, 0.2 + 0.4 * F.nz, F.x, F.y)
    if o.get("vcut") and F.side:
        # pointed flap: V-shaped lower edge with a little raggedness
        lim = 0.42 + 0.58 * (1 - abs(2 * F.tx - 1)) - 0.08 * F.colcut
        if F.cv > lim:
            return (0, 0, 0, 0)
    return col


def style_fur(F):
    o = F.opts
    streak = 0.5 + 0.5 * math.sin(F.x * 2.3 + F.rnd * 0.8)
    v = 0.34 + 0.40 * F.nz + 0.12 * streak + 0.16 * (F.rnd - 0.5) + o.get("shift", 0.0)
    # frosted-grey tips toward the hem
    if F.side:
        v += 0.10 * max(0.0, F.cv - 0.6)
    v -= _edge_dim(F, 0.06)
    col = ramp(FUR, v, F.x, F.y)
    if o.get("moss"):
        g = (1 - F.cv) if F.side else 1.0
        if g > 0.55 and F.nz > 0.45 and BAYER[F.y & 3][F.x & 3] < o["moss"]:
            col = ramp(MOSS, 0.3 + 0.5 * F.nz, F.x, F.y)
    if o.get("jag") is not None and _jag(F, o["jag"], o.get("jag_from", 0.62)):
        return (0, 0, 0, 0)
    return col


def style_antler(F):
    o = F.opts
    ca = (1 - F.cv) if F.side else (1.0 if F.face == "up" else 0.0)
    g0, g1 = o.get("grad", (o.get("base", 0.0), 1.0))
    ca = g0 + (g1 - g0) * ca          # position along the whole antler: 0 burr .. 1 tip
    v = ca + 0.16 * (F.nz - 0.5) + 0.10 * (F.rnd - 0.5)
    v = min(max(v, 0.0), 1.0)
    # bark in the lower half, ivory tips: switch palettes along the beam
    if ca < 0.62:
        col = ramp(BARK, 0.15 + v * 1.0, F.x, F.y)
    else:
        col = ramp(IVORY, (v - 0.4) * 1.3, F.x, F.y)
    ms = o.get("moss", 0.0)
    if ms and F.nz > 0.55 and BAYER[F.x & 3][F.y & 3] < ms:
        col = ramp(MOSS, 0.2 + 0.5 * F.nz, F.x, F.y)
    if F.face == "down":
        col = tuple(int(c * 0.75) for c in col)
    return col


def style_claw(F):
    o = F.opts
    v = 0.30 + 0.35 * F.nz + 0.10 * (F.rnd - 0.5) + o.get("shift", 0.0)
    if F.side:
        v += 0.18 * (F.cv - 0.5) * o.get("tip_light", 0.0)
    col = ramp(FUR, v - _edge_dim(F, 0.05), F.x, F.y)
    st = o.get("rust", 0.0)
    if st:
        g = (1 - F.cv) if F.side else 0.6
        amt = st * max(0.0, (g - 0.35) / 0.65) * (0.4 + F.nz)
        if amt > 0.22 + 0.4 * BAYER[F.y & 3][F.x & 3]:
            col = ramp(RUST, 0.2 + amt, F.x, F.y)
    return col


def style_hoof(F):
    v = 0.30 + 0.30 * F.nz + 0.12 * (F.rnd - 0.5)
    col = ramp(FUR, v, F.x, F.y)
    if F.face == "down":
        return ramp(MUD, 0.3 + 0.4 * F.nz, F.x, F.y)
    g = (F.cv) if F.side else 0.0
    # mud toward the sole, moss on top
    if F.side and g > 0.65 and F.nz > 0.35:
        col = ramp(MUD, 0.4 + 0.6 * F.nz, F.x, F.y)
    if (F.face == "up" or (F.side and F.cv < 0.34)) and F.nz > 0.3:
        col = ramp(MOSS, 0.25 + 0.6 * F.nz, F.x, F.y)
    return col


def style_socket(F):
    return ramp(SOCKET, 0.2 + 0.6 * F.rnd, F.x, F.y)


def style_eye(F):
    return CYAN_HI if (F.face in ("north", "east", "west") and F.rnd > 0.5) else CYAN


def style_blank(F):
    return (0, 0, 0, 0)


STYLES = {
    "bone": style_bone, "wood": style_wood, "moss": style_moss, "fur": style_fur,
    "antler": style_antler, "claw": style_claw, "hoof": style_hoof,
    "socket": style_socket, "eye": style_eye, "blank": style_blank,
}
