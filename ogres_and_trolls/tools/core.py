"""Rig DSL, box-UV packer and pixel painter for Bedrock entity geometry.

Coordinates are Bedrock *file* coordinates: 16 units = 1 block, front = -Z, the mob's right = -X.
Every material is a ramp of 4-6 hue-shifted colours; every pixel is one of those colours.
"""
import math
import zlib

import numpy as np

FACES = ("east", "north", "west", "south", "up", "down")  # east = mob's right (first box-UV column)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def seed(*a):
    return np.random.default_rng(zlib.crc32("|".join(map(str, a)).encode()))


class Model:
    def __init__(self, name, mats, legend=None):
        self.name, self.bones, self.legend = name, {}, legend or {}
        self.mats = {k: (kind, [rgb(c) for c in ramp.split()]) for k, (kind, ramp) in mats.items()}

    def bone(self, name, parent=None, pivot=(0, 0, 0), rot=(0, 0, 0)):
        assert name not in self.bones and (parent is None or parent in self.bones), name
        self.bones[name] = dict(name=name, parent=parent, pivot=list(pivot), rot=list(rot), cubes=[])

    def cube(self, bone, origin, size, mat, rot=None, pivot=None, inflate=0, shade=0, dec=None, ov=(), hem=0, faces=None):
        """dec: {face: [(x, y, rows)]} pixel stamps; ov: procedural overlays; hem: ragged bottom rows;
        faces: {face: material} overrides."""
        assert all(float(v).is_integer() for v in size), size
        c = dict(origin=list(origin), size=[int(v) for v in size], mat=mat, rot=rot, inflate=inflate, shade=shade,
                 dec=dec or {}, ov=ov, hem=hem, faces=faces or {})
        c["pivot"] = list(pivot) if pivot else [origin[i] + size[i] / 2 for i in range(3)]
        self.bones[bone]["cubes"].append(c)
        return c

    def cubes(self):
        for b in self.bones.values():
            for i, c in enumerate(b["cubes"]):
                yield b, i, c

    # ---- transforms (INT frame: x mirrored; rotation = Rz(rz) Ry(-ry) Rx(-rx), as Blockbench does) ----
    @staticmethod
    def mat(rot, piv):
        rx, ry, rz = (math.radians(v) for v in (-rot[0], -rot[1], rot[2]))
        cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
        r = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) \
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
        p = np.array([-piv[0], piv[1], piv[2]], float)
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = r, p - r @ p
        return m

    def world(self, name):
        b = self.bones[name]
        m = self.mat(b["rot"], b["pivot"])
        return self.world(b["parent"]) @ m if b["parent"] else m

    def corners(self, c):
        o, s = c["origin"], c["size"]
        p = np.array([[-(o[0] + i * s[0]), o[1] + j * s[1], o[2] + k * s[2], 1] for i in (0, 1) for j in (0, 1) for k in (0, 1)]).T
        return self.mat(c["rot"], c["pivot"]) @ p if c["rot"] else p

    def bounds(self, only=None):
        pts = [(self.world(b["name"]) @ self.corners(c))[:3] for b, _, c in self.cubes() if only is None or b["name"] in only]
        p = np.concatenate(pts, 1)
        return p.min(1), p.max(1)

    def ground(self, feet):
        dy = -self.bounds(feet)[0][1]
        for b in self.bones.values():
            b["pivot"][1] += dy
            for c in b["cubes"]:
                c["origin"][1] += dy
                c["pivot"][1] += dy
        return dy

    # ---- UV packing ----
    def pack(self):
        items = sorted((c for _, _, c in self.cubes()), key=lambda c: (-(c["size"][2] + c["size"][1]), -c["size"][0]))
        for W, H in ((64, 64), (128, 64), (128, 128), (256, 128), (256, 256), (512, 256)):
            sky, ok = [0] * W, True
            for c in items:
                w, h, d = c["size"]
                bw, bh = 2 * (w + d), h + d
                best = None
                for x in range(W - bw + 1):
                    y = max(sky[x:x + bw])
                    if y + bh <= H and (best is None or y < best[0]):
                        best = (y, x)
                if best is None:
                    ok = False
                    break
                y, x = best
                sky[x:x + bw] = [y + bh] * bw
                c["uv"] = [x, y]
            if ok:
                self.tex = (W, H)
                return
        raise RuntimeError("atlas full")

    @staticmethod
    def rect(c, f):
        (w, h, d), (u, v) = c["size"], c["uv"]
        return {"east": (u, v + d, d, h), "north": (u + d, v + d, w, h), "west": (u + d + w, v + d, d, h),
                "south": (u + 2 * d + w, v + d, w, h), "up": (u + d, v, w, d), "down": (u + d + w, v, w, d)}[f]

    # ---- painting ----
    def field(self, kind, w, h, f, rng, n, size, shade):
        """Continuous tone field; n = tones in the ramp."""
        y, x = np.mgrid[0:h, 0:w].astype(float)
        mid = (n - 1) / 2
        base = {"up": .95, "north": .25, "east": -.15, "west": -.15, "south": -.25, "down": -1.1}[f]
        side = f not in ("up", "down")
        t = np.full((h, w), mid + base + shade)

        def noise(cx, cy):
            g = rng.normal(0, 1, (h // cy + 2, w // cx + 2))
            oy, ox = rng.integers(0, cy), rng.integers(0, cx)
            return g[((y + oy) // cy).astype(int), ((x + ox) // cx).astype(int)]

        def soft(cx, cy):
            """smooth low-frequency noise: gives clean tone patches instead of speckle"""
            g = rng.normal(0, 1, (h // cy + 3, w // cx + 3))
            yy, xx = y / cy + rng.random(), x / cx + rng.random()
            j, i, fy, fx = yy.astype(int), xx.astype(int), yy % 1, xx % 1
            return (g[j, i] * (1 - fx) + g[j, i + 1] * fx) * (1 - fy) + (g[j + 1, i] * (1 - fx) + g[j + 1, i + 1] * fx) * fy

        if side and h > 1:
            t += .55 - 1.1 * y / (h - 1)
        long_y = size[1] >= max(size[0], size[2])
        if kind == "skin":
            t += .62 * soft(5, 3)
        elif kind == "fur":
            t += .5 * soft(2, 6) + .45 * soft(6, 5)
            t += np.where((x.astype(int) + y.astype(int) // 4) % 3 == 0, -.4, .1)
        elif kind == "wood":
            if side:
                t += (.75 * noise(1, 6) if long_y else .75 * noise(6, 1)) + .25 * noise(2, 2)
            else:
                r = np.maximum(abs(x - (w - 1) / 2), abs(y - (h - 1) / 2))
                t += np.where(r.astype(int) % 2 == 0, .45, -.35) + .4 * soft(3, 3)
        elif kind == "metal":
            t += .7 * np.where(((x + y) // 3).astype(int) % 5 == 0, 1, -.1) + .3 * soft(5, 5)
        elif kind == "cloth":
            t += .55 * noise(2, 12) + .25 * soft(4, 4)
        elif kind == "stone":
            t += .8 * soft(5, 4) + .18 * noise(3, 2)
        elif kind == "ice":
            t += .9 * np.sin((x * 1.0 + y * .6 + rng.integers(0, 6)) * .9) + (.6 - 1.2 * y / max(h - 1, 1) if side else 0)
        elif kind == "leaf":
            t += .75 * soft(2, 2) + .25 * noise(2, 1)
        else:  # smooth: bone, leather, eyes
            t += .3 * soft(3, 3)
        # soft ambient occlusion on the rim, a light top edge
        if min(w, h) >= 4:
            t[-1] -= .5 if side else .15
            t[:, 0] -= .25
            t[:, -1] -= .25
            if side:
                t[0] += .35
        return t

    @staticmethod
    def quantise(t, n, vis=None):
        """Round to ramp tones; faces big enough to read always carry at least 4 of them."""
        q = np.clip(np.rint(t), 0, n - 1).astype(int)
        vis = np.ones(t.shape, bool) if vis is None else vis
        few = lambda: len(np.unique(q[vis])) < 4
        if vis.sum() >= 20:
            mu = t[vis].mean()
            m, k = float(np.clip(mu, 1.0, n - 2.0)), 1.0
            while few() and k < 8:
                k *= 1.15
                q = np.clip(np.rint(m + (t - mu) * k), 0, n - 1).astype(int)
            if few():  # flat or two-valued field: spread tones by rank instead
                lo = int(np.clip(round(m) - 1, 0, n - 4))
                jj, ii = np.mgrid[0:t.shape[0], 0:t.shape[1]]
                rank = np.zeros(t.shape)
                rank[vis] = np.argsort(np.argsort((t - .02 * (jj + ii))[vis])) / vis.sum()
                q = lo + 3 - np.digitize(1 - rank, (.18, .5, .82))
        return q

    def overlay(self, img, f, w, h, rng, spec, size, shade, wet):
        """('drip', mat, depth) from the top edge | ('patch', mat, n, r) blobs | ('crack', mat, n) lines | ('band', mat, y, hh)"""
        op, m = spec[0], spec[1]
        mask = np.zeros((h, w), bool)
        side = f not in ("up", "down")
        if op == "drip":
            if f == "up":
                mask[:] = True
            elif side:
                lens = np.repeat(rng.integers(max(1, spec[2] // 3), spec[2] + 1, w // 2 + 1), 2)[:w]
                mask = np.arange(h)[:, None] < lens
        elif op == "patch":
            for _ in range(int(round(spec[2] * w * h / 100 + rng.random() * .6))):
                cx, cy, r = rng.integers(0, w), rng.integers(0, h), spec[3] * rng.uniform(.6, 1.1)
                yy, xx = np.mgrid[0:h, 0:w]
                mask |= (xx - cx) ** 2 + ((yy - cy) * 1.25) ** 2 <= r * r
        elif op == "crack":
            for _ in range(int(round(spec[2] * w * h / 100 + rng.random() * .5))):
                cx, cy = int(rng.integers(0, w)), int(rng.integers(0, h))
                for _ in range(int(rng.integers(3, 8))):
                    if 0 <= cx < w and 0 <= cy < h:
                        mask[cy, cx] = True
                    if rng.random() < .55:
                        cy += 1
                    else:
                        cx += int(rng.choice([-1, 1]))
        elif op == "band" and side:
            mask[spec[2]:spec[2] + spec[3]] = True
        kind, ramp = self.mats[m]
        t = self.quantise(self.field(kind, w, h, f, rng, len(ramp), size, shade), len(ramp))
        if op == "crack":
            t = np.minimum(t, 1)
        col = np.array(ramp)[t]
        img[mask, :3] = col[mask]
        img[mask, 3] = 255
        if op == "patch" and min(w, h) > 3:  # cast a 1px shadow of the base colour below blobs
            below = np.zeros_like(mask)
            below[1:] = mask[:-1] & ~mask[1:]
            img[below, :3] = wet

    def paint(self):
        W, H = self.tex
        atlas = np.zeros((H, W, 4), np.uint8)
        self.report = []
        for b, i, c in self.cubes():
            for f in FACES:
                x0, y0, w, h = self.rect(c, f)
                if w == 0 or h == 0:
                    continue
                rng = seed(self.name, b["name"], i, f)
                mname = c["faces"].get(f, c["mat"])
                kind, ramp = self.mats[mname]
                cut = np.zeros((h, w), bool)  # ragged cloth edge
                if c["hem"] and f in ("north", "south", "east", "west"):
                    lens = np.repeat(seed(self.name, b["name"], i, "hem").integers(0, c["hem"] + 1, w // 2 + 1), 2)[:w]
                    if f == "south":
                        lens = lens[::-1]
                    if min(c["size"][0], c["size"][2]) <= 2 and f in ("east", "west"):  # edge of a cloth: match the front column
                        fw = c["size"][0]
                        fr = np.repeat(seed(self.name, b["name"], i, "hem").integers(0, c["hem"] + 1, fw // 2 + 1), 2)[:fw]
                        lens = np.full(w, fr[0] if f == "east" else fr[-1])
                    cut = np.arange(h)[::-1][:, None] < lens
                q = self.quantise(self.field(kind, w, h, f, rng, len(ramp), c["size"], c["shade"]), len(ramp), ~cut)
                self.report.append((b["name"], i, f, mname, w * h, len(np.unique(q))))
                img = np.zeros((h, w, 4), np.uint8)
                img[..., :3], img[..., 3] = np.array(ramp)[q], 255
                for spec in c["ov"]:
                    self.overlay(img, f, w, h, rng, spec, c["size"], c["shade"], ramp[0])
                for (sx, sy, rows) in c["dec"].get(f, ()):
                    for yy, row in enumerate(rows):
                        for xx, ch in enumerate(row):
                            if ch in ". " or not (0 <= sy + yy < h and 0 <= sx + xx < w):
                                continue
                            m, tone = self.legend[ch]
                            img[sy + yy, sx + xx, :3], img[sy + yy, sx + xx, 3] = self.mats[m][1][tone], 255
                img[cut] = 0
                atlas[y0:y0 + h, x0:x0 + w] = img
        self.atlas = atlas
        return atlas

    # ---- export ----
    def geo(self, ident):
        r = lambda v: [round(float(q), 4) + 0.0 for q in v]
        lo, hi = self.bounds()
        out = []
        for b in self.bones.values():
            e = {"name": b["name"]}
            if b["parent"]:
                e["parent"] = b["parent"]
            e["pivot"] = r(b["pivot"])
            if any(b["rot"]):
                e["rotation"] = r(b["rot"])
            cs = []
            for i, c in enumerate(b["cubes"]):
                # a hair of inflation per cube, so touching faces never share a plane (no z-fighting)
                eps = round(.012 * (i + 1) + .004 * (len(out) % 3), 3)
                k = {"origin": r(c["origin"]), "size": c["size"], "uv": c["uv"]}
                k["inflate"] = round(c["inflate"] + eps, 3)
                if c["rot"]:
                    k["pivot"], k["rotation"] = r(c["pivot"]), r(c["rot"])
                cs.append(k)
            if cs:
                e["cubes"] = cs
            out.append(e)
        return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {
            "identifier": ident, "texture_width": self.tex[0], "texture_height": self.tex[1],
            "visible_bounds_width": math.ceil(max(hi[0] - lo[0], hi[2] - lo[2]) / 16) + 3,
            "visible_bounds_height": math.ceil(hi[1] / 16) + 2,
            "visible_bounds_offset": [0, round(hi[1] / 32, 2), 0]}, "bones": out}]}
