"""Dev helper: build model+texture in memory and render the 4-view turnaround
(optionally side by side with the reference crop)."""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import mcgeo
import texpaint
import wendigo_model

REF = os.environ.get("WEND_REF", "")
# reference measured on the supplied sheet: 23.2 px per model unit, floor line y=1381
REF_VIEWS = {"front": (55, 600), "right": (700, 1251), "back": (1338, 1881), "left": (1968, 2516)}


def make():
    model = wendigo_model.build()
    texpaint.pack(model)
    base, glow = texpaint.Painter(model).paint_all()
    return model, base, glow


def sheet(model, base, glow, pose=None, scale=20):
    views = ["front", "right", "back", "left"]
    imgs = [mcgeo.render(model, base, glow, v, pose=pose, scale=scale,
                         size=(scale * (44 if v in ("right", "left") else 30), scale * 62),
                         center=((-2.5, 0) if v in ("right", "left") else (0, 0))) for v in views]
    W = sum(i.width for i in imgs)
    out = Image.new("RGB", (W, imgs[0].height), (220, 220, 220))
    x = 0
    for i in imgs:
        out.paste(i, (x, 0))
        x += i.width
    return out


REF_CENTER = {"front": 326, "right": 904.5, "back": 1608.5, "left": 2312.5}


def compare(model, base, glow, view, pose=None, scale=23.2):
    """render `view` at the reference scale (23.2 px/unit, floor y=1381) next to the reference crop."""
    ref = Image.open(REF).convert("RGB")
    x0, x1 = REF_VIEWS[view]
    pad = 40
    crop = ref.crop((x0 - pad, 40, x1 + pad, 1450))
    cxpx = REF_CENTER[view] - (x0 - pad)
    center = ((cxpx - crop.width / 2.0) / scale, 0)
    mine = mcgeo.render(model, base, glow, view, pose=pose, scale=scale,
                        size=(crop.width, crop.height), floor_y=0.0, center=center,
                        floor_margin=crop.height - (1381 - 40))
    out = Image.new("RGB", (crop.width * 2, crop.height), (220, 220, 220))
    out.paste(crop, (0, 0))
    out.paste(mine, (crop.width, 0))
    return out


def overlay(model, base, glow, view, scale=23.2):
    """50/50 blend of reference and render (alignment check)."""
    c = compare(model, base, glow, view, scale=scale)
    w = c.width // 2
    return Image.blend(c.crop((0, 0, w, c.height)), c.crop((w, 0, 2 * w, c.height)), 0.5)


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)
    model, base, glow = make()
    print("texture", model.tex, "cubes", sum(1 for _ in model.cubes()), "bones", len(model.bones))
    sheet(model, base, glow).save(os.path.join(out_dir, "sheet.png"))
    Image.fromarray(base).resize((model.tex[0] * 4, model.tex[1] * 4), Image.NEAREST).save(
        os.path.join(out_dir, "atlas.png"))
    if REF:
        for v in ("front", "right", "back", "left"):
            compare(model, base, glow, v).save(os.path.join(out_dir, f"cmp_{v}.png"))
            overlay(model, base, glow, v).save(os.path.join(out_dir, f"ovl_{v}.png"))
