"""Static checks for the generated packs (no game needed). Prints FAIL lines and a summary."""
import json
import os
import re
import sys
import zipfile

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import mobs  # noqa: E402
from build import BP, DIST, MOBS, RP  # noqa: E402

n_ok = fails = 0


def check(ok, msg):
    global n_ok, fails
    if ok:
        n_ok += 1
    else:
        fails += 1
        print("FAIL " + msg)


def load(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f)


for pack in (BP, RP):
    for dp, _, files in os.walk(pack):
        for fn in files:
            if fn.endswith(".json"):
                try:
                    load(dp, fn)
                    check(True, "")
                except ValueError as e:
                    check(False, f"{fn}: {e}")

b, r = load(BP, "manifest.json"), load(RP, "manifest.json")
ids = [x for m in (b, r) for x in (m["header"]["uuid"], m["modules"][0]["uuid"])]
check(len(set(ids)) == 4 and all(re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", i) for i in ids), "manifest uuids")
check(b["dependencies"][0]["uuid"] == r["header"]["uuid"] and r["dependencies"][0]["uuid"] == b["header"]["uuid"], "manifest dependencies")
rcs = load(RP, "render_controllers", "ot.render_controllers.json")["render_controllers"]
ctl = load(RP, "animation_controllers", "ot.animation_controllers.json")["animation_controllers"]
snd = load(RP, "sounds.json")["entity_sounds"]["entities"]
langs = {k: open(os.path.join(RP, "texts", k + ".lang"), encoding="utf-8").read() for k in ("en_US", "ru_RU")}

for f in mobs.ALL:
    m = f()
    n = m.name
    eid = "ot:" + n
    for k, (_, ramp) in m.mats.items():
        check(4 <= len(set(ramp)) <= 6, f"{n}: material {k} has {len(set(ramp))} tones")
    ent = load(BP, "entities", n + ".json")["minecraft:entity"]
    cli = load(RP, "entity", n + ".entity.json")["minecraft:client_entity"]["description"]
    check(ent["description"]["identifier"] == cli["identifier"] == eid, f"{n}: identifiers")
    check(load(BP, "spawn_rules", n + ".json")["minecraft:spawn_rules"]["description"]["identifier"] == eid, f"{n}: spawn rule id")
    check(os.path.isfile(os.path.join(BP, ent["components"]["minecraft:loot"]["table"])), f"{n}: loot table")
    for ev in ent["events"].values():
        for g in ev.get("add", {}).get("component_groups", []):
            check(g in ent["component_groups"], f"{n}: group {g}")
    check(eid in snd, f"{n}: sounds")
    for k, t in langs.items():
        check(f"entity.{eid}.name=" in t and f"item.spawn_egg.entity.{eid}.name=" in t, f"{n}: {k} names")

    geo = load(RP, "models", "entity", n + ".geo.json")["minecraft:geometry"][0]
    d = geo["description"]
    tw, th = d["texture_width"], d["texture_height"]
    check(cli["geometry"]["default"] == d["identifier"], f"{n}: geometry id")
    names = [x["name"] for x in geo["bones"]]
    check(len(names) == len(set(names)), f"{n}: duplicate bones")
    seen = set()
    for x in geo["bones"]:
        check("parent" not in x or x["parent"] in seen, f"{n}: parent of {x['name']}")
        seen.add(x["name"])
    im = Image.open(os.path.join(RP, cli["textures"]["default"] + ".png"))
    check(im.size == (tw, th) and im.mode == "RGBA", f"{n}: texture {im.size} {im.mode}")
    px = np.asarray(im)
    used = np.zeros((th, tw), bool)
    for x in geo["bones"]:
        for i, c in enumerate(x.get("cubes", [])):
            (w, h, dd), (u, v) = c["size"], c["uv"]
            check(all(float(q).is_integer() for q in c["size"]) and u >= 0 and v >= 0 and u + 2 * (w + dd) <= tw and v + dd + h <= th, f"{n}: uv {x['name']}#{i}")
            check("rotation" not in c or "pivot" in c, f"{n}: pivot {x['name']}#{i}")
            for a, b_, cw, ch in ((u, v + dd, 2 * (w + dd), h), (u + dd, v, 2 * w, dd)):
                check(not used[b_:b_ + ch, a:a + cw].any(), f"{n}: uv overlap {x['name']}#{i}")
                used[b_:b_ + ch, a:a + cw] = True
            for a, b_, cw, ch in ((u, v + dd, dd, h), (u + dd, v + dd, w, h), (u + dd + w, v + dd, dd, h), (u + 2 * dd + w, v + dd, w, h), (u + dd, v, w, dd), (u + dd + w, v, w, dd)):
                a_ = px[b_:b_ + ch, a:a + cw].reshape(-1, 4)
                a_ = a_[a_[:, 3] > 0]
                if len(a_) >= 20:
                    check(len(np.unique(a_, axis=0)) >= 4, f"{n}: {x['name']}#{i} face with {len(np.unique(a_, axis=0))} colours")
    check(set(np.unique(px[..., 3])) <= {0, 255}, f"{n}: half-transparent pixels")
    lo, _ = m.bounds()
    check(lo[1] > -.6, f"{n}: {-lo[1]:.1f} units below the ground")

    an = load(RP, "animations", n + ".animation.json")["animations"]
    for k, a in an.items():
        check(set(a["bones"]) <= set(names), f"{k}: unknown bones")
    for k, full in cli["animations"].items():
        check(full in an or full in ctl, f"{n}: animation {k}")
    for a in cli["scripts"]["animate"]:
        check((a if isinstance(a, str) else list(a)[0]) in cli["animations"], f"{n}: animate {a}")
    check(set(cli["render_controllers"]) <= set(rcs), f"{n}: render controllers")

with zipfile.ZipFile(os.path.join(DIST, "OgresAndTrolls.mcaddon")) as z:
    nl = z.namelist()
check({"OgresTrolls_BP/manifest.json", "OgresTrolls_RP/manifest.json", "OgresTrolls_BP/pack_icon.png"} <= set(nl), "mcaddon content")
print(f"{n_ok} checks passed, {fails} failed")
sys.exit(bool(fails))
