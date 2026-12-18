"""Tiny Bedrock-geometry toolkit: model data classes, pose maths, JSON export and a
software orthographic renderer used for the turnaround previews.

Conventions (verified against vanilla geometry in bedrock-samples and Blockbench):
  * +Y is up, the entity looks toward -Z (pig snout / zombie face sit on the -Z side).
  * +X is the entity's right side.
  * Bone/cube "rotation" in the file is the NEGATED Blockbench X/Y angle:
    internal = (-rx, -ry, +rz) and matrices are composed Rz @ Ry @ Rx.
    => hanging limbs swing forward with NEGATIVE X, upright parts lean forward
       with POSITIVE X.
  * Box UV (per cube, integer w/h/d):  [east d][north w][west d][south w] on the
    lower row (height h), up/down (w x d) on the row above.
"""
import json
import math

import numpy as np


# --------------------------------------------------------------------------- maths
def rotm(rx=0.0, ry=0.0, rz=0.0):
    ix, iy, iz = math.radians(-rx), math.radians(-ry), math.radians(rz)
    cx, sx = math.cos(ix), math.sin(ix)
    cy, sy = math.cos(iy), math.sin(iy)
    cz, sz = math.cos(iz), math.sin(iz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def about(R, pivot):
    """4x4 transform: rotate by R around pivot."""
    M = np.eye(4)
    M[:3, :3] = R
    p = np.asarray(pivot, dtype=float)
    M[:3, 3] = p - R @ p
    return M


def dir_to_rot(d):
    """File-format (rx, ry, rz) turning the +Y axis into direction d (ry stays 0)."""
    d = np.asarray(d, dtype=float)
    d = d / np.linalg.norm(d)
    ix = math.asin(max(-1.0, min(1.0, d[2])))
    iz = math.atan2(-d[0], d[1])
    return (-math.degrees(ix), 0.0, math.degrees(iz))


# --------------------------------------------------------------------------- model
class Cube:
    def __init__(self, origin, size, style="bone", pivot=None, rotation=None,
                 inflate=0.0, name="", glow=False, **opts):
        self.origin = tuple(float(v) for v in origin)
        self.size = tuple(float(v) for v in size)
        self.style = style
        self.pivot = tuple(pivot) if pivot is not None else None
        self.rotation = tuple(rotation) if rotation is not None else None
        self.inflate = float(inflate)
        self.name = name
        self.glow = glow
        self.opts = opts
        self.uv = None          # assigned by the atlas packer
        self.bone = None

    @property
    def isize(self):
        return tuple(int(round(v)) for v in self.size)

    def footprint(self):
        w, h, d = self.isize
        return 2 * (w + d), d + h

    def local_matrix(self):
        if self.rotation is None:
            return np.eye(4)
        return about(rotm(*self.rotation), self.pivot)


class Bone:
    def __init__(self, name, pivot, parent=None, rotation=(0, 0, 0)):
        self.name = name
        self.pivot = tuple(float(v) for v in pivot)
        self.parent = parent
        self.rotation = tuple(float(v) for v in rotation)
        self.cubes = []

    def add(self, cube):
        cube.bone = self
        self.cubes.append(cube)
        return cube


class Model:
    def __init__(self, identifier):
        self.identifier = identifier
        self.bones = {}
        self.order = []
        self.tex = (128, 128)

    def bone(self, name, pivot, parent=None, rotation=(0, 0, 0)):
        b = Bone(name, pivot, parent, rotation)
        self.bones[name] = b
        self.order.append(name)
        return b

    def cubes(self):
        for n in self.order:
            for c in self.bones[n].cubes:
                yield c

    # -- pose ---------------------------------------------------------------
    def bone_matrix(self, name, pose=None, _cache=None):
        pose = pose or {}
        b = self.bones[name]
        add = pose.get(name, (0, 0, 0))
        rot = tuple(b.rotation[i] + add[i] for i in range(3))
        M = about(rotm(*rot), b.pivot)
        if b.parent:
            M = self.bone_matrix(b.parent, pose) @ M
        return M

    # -- export -------------------------------------------------------------
    def to_bedrock(self):
        bones = []
        for n in self.order:
            b = self.bones[n]
            e = {"name": b.name}
            if b.parent:
                e["parent"] = b.parent
            e["pivot"] = list(b.pivot)
            if any(abs(v) > 1e-9 for v in b.rotation):
                e["rotation"] = [round(v, 4) for v in b.rotation]
            cl = []
            for c in b.cubes:
                ce = {"origin": [round(v, 4) for v in c.origin],
                      "size": [round(v, 4) for v in c.size],
                      "uv": list(c.uv)}
                if c.rotation is not None:
                    ce["pivot"] = [round(v, 4) for v in c.pivot]
                    ce["rotation"] = [round(v, 4) for v in c.rotation]
                if c.inflate:
                    ce["inflate"] = round(c.inflate, 4)
                cl.append(ce)
            if cl:
                e["cubes"] = cl
            bones.append(e)
        return {
            "format_version": "1.12.0",
            "minecraft:geometry": [{
                "description": {
                    "identifier": self.identifier,
                    "texture_width": self.tex[0],
                    "texture_height": self.tex[1],
                    "visible_bounds_width": 4,
                    "visible_bounds_height": 5,
                    "visible_bounds_offset": [0, 2, 0],
                },
                "bones": bones,
            }],
        }


# --------------------------------------------------------------------------- faces
def cube_faces(c):
    """Yield (face, P0, A, B, uv_rect(u,v,w,h), normal) in cube-local space.
    P(s,t) = P0 + s*A + t*B ; s runs along texture u, t along texture v."""
    w, h, d = c.isize
    i = c.inflate
    x0, y0, z0 = (c.origin[0] - i, c.origin[1] - i, c.origin[2] - i)
    x1, y1, z1 = (c.origin[0] + c.size[0] + i, c.origin[1] + c.size[1] + i,
                  c.origin[2] + c.size[2] + i)
    W, H, D = x1 - x0, y1 - y0, z1 - z0
    u, v = c.uv
    out = []
    out.append(("north", (x1, y1, z0), (-W, 0, 0), (0, -H, 0), (u + d, v + d, w, h), (0, 0, -1)))
    out.append(("south", (x0, y1, z1), (W, 0, 0), (0, -H, 0), (u + 2 * d + w, v + d, w, h), (0, 0, 1)))
    out.append(("east", (x1, y1, z1), (0, 0, -D), (0, -H, 0), (u, v + d, d, h), (1, 0, 0)))
    out.append(("west", (x0, y1, z0), (0, 0, D), (0, -H, 0), (u + d + w, v + d, d, h), (-1, 0, 0)))
    out.append(("up", (x1, y1, z1), (-W, 0, 0), (0, 0, -D), (u + d, v, w, d), (0, 1, 0)))
    out.append(("down", (x1, y0, z0), (-W, 0, 0), (0, 0, D), (u + d + w, v, w, d), (0, -1, 0)))
    return out


# --------------------------------------------------------------------------- renderer
VIEWS = {
    # name: (screen-right axis, toward-camera axis)
    "front": ((-1, 0, 0), (0, 0, -1)),
    "right": ((0, 0, -1), (1, 0, 0)),
    "back": ((1, 0, 0), (0, 0, 1)),
    "left": ((0, 0, 1), (-1, 0, 0)),
}
LIGHT = np.array([0.35, 0.85, -0.4])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def render(model, tex_rgba, glow_rgba, view, pose=None, scale=24, size=(560, 1400),
           floor_y=0.0, center=(0.0, 0.0), bg=(220, 220, 220), supersample=2,
           show_glow=True, floor_margin=40):
    """Render one orthographic view. tex_rgba / glow_rgba: HxWx4 uint8 arrays."""
    ss = supersample
    S = scale * ss
    Wp, Hp = size[0] * ss, size[1] * ss
    right = np.array(VIEWS[view][0], dtype=float)
    cam = np.array(VIEWS[view][1], dtype=float)
    up = np.array([0.0, 1.0, 0.0])
    color = np.zeros((Hp, Wp, 3), dtype=np.float32)
    color[:] = bg
    depth = np.full((Hp, Wp), -1e9, dtype=np.float32)
    TH, TW = tex_rgba.shape[0], tex_rgba.shape[1]
    cx = Wp / 2.0 + center[0] * S
    base_y = Hp - floor_margin * ss  # floor line in px

    def proj(p):
        return np.array([cx + float(p @ right) * S, base_y - (float(p[1]) - floor_y) * S])

    mats = {}
    for c in model.cubes():
        if c.bone.name not in mats:
            mats[c.bone.name] = model.bone_matrix(c.bone.name, pose)
        M = mats[c.bone.name] @ c.local_matrix()
        R3 = M[:3, :3]
        tex = glow_rgba if c.glow else tex_rgba
        if c.glow and not show_glow:
            continue
        for fname, P0, A, B, (fu, fv, fw, fh), nrm in cube_faces(c):
            if fw <= 0 or fh <= 0:
                continue
            n = R3 @ np.array(nrm, dtype=float)
            if float(n @ cam) <= 1e-6:
                continue
            P0w = (M @ np.array([*P0, 1.0]))[:3]
            Aw = R3 @ np.array(A, dtype=float)
            Bw = R3 @ np.array(B, dtype=float)
            if np.linalg.norm(Aw) < 1e-9 or np.linalg.norm(Bw) < 1e-9:
                continue
            S0 = proj(P0w)
            SA = np.array([float(Aw @ right) * S, -float(Aw[1]) * S])
            SB = np.array([float(Bw @ right) * S, -float(Bw[1]) * S])
            det = SA[0] * SB[1] - SA[1] * SB[0]
            if abs(det) < 1e-6:
                continue
            pts = np.array([S0, S0 + SA, S0 + SB, S0 + SA + SB])
            x_lo = max(int(math.floor(pts[:, 0].min())), 0)
            x_hi = min(int(math.ceil(pts[:, 0].max())), Wp - 1)
            y_lo = max(int(math.floor(pts[:, 1].min())), 0)
            y_hi = min(int(math.ceil(pts[:, 1].max())), Hp - 1)
            if x_hi < x_lo or y_hi < y_lo:
                continue
            xs = np.arange(x_lo, x_hi + 1) + 0.5
            ys = np.arange(y_lo, y_hi + 1) + 0.5
            gx, gy = np.meshgrid(xs, ys)
            dx, dy = gx - S0[0], gy - S0[1]
            s = (dx * SB[1] - dy * SB[0]) / det
            t = (SA[0] * dy - SA[1] * dx) / det
            inside = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
            if not inside.any():
                continue
            dz0 = float(P0w @ cam)
            dzA = float(Aw @ cam)
            dzB = float(Bw @ cam)
            dep = dz0 + s * dzA + t * dzB
            tu = np.clip(np.floor(fu + s * fw).astype(int), 0, TW - 1)
            tv = np.clip(np.floor(fv + t * fh).astype(int), 0, TH - 1)
            texel = tex[tv, tu].astype(np.float32)
            alpha_ok = texel[..., 3] >= 128
            m = inside & alpha_ok & (dep > depth[y_lo:y_hi + 1, x_lo:x_hi + 1] - 1e-4)
            if not m.any():
                continue
            if c.glow:
                shade = 1.0
            else:
                shade = 0.50 + 0.50 * max(0.0, float(n @ LIGHT) * 0.9 + 0.1)
                shade = min(1.0, shade + 0.12)
            sub = color[y_lo:y_hi + 1, x_lo:x_hi + 1]
            sub[m] = texel[..., :3][m] * shade
            depth[y_lo:y_hi + 1, x_lo:x_hi + 1][m] = dep[m]
    # soft floor shadow
    from PIL import Image, ImageDraw
    img = Image.fromarray(np.clip(color, 0, 255).astype(np.uint8))
    if ss > 1:
        img = img.resize((size[0], size[1]), Image.LANCZOS)
    return img


def save_json(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")
