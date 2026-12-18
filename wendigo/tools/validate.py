"""Static checks for the generated packs (no game needed). Prints PASS/FAIL lines.

    python3 tools/validate.py
"""
import json
import os
import re
import sys
import zipfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = os.path.join(ROOT, "packs", "Wendigo_BP")
RP = os.path.join(ROOT, "packs", "Wendigo_RP")
fails = 0


def check(ok, msg):
    global fails
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails += 1


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# 1. every JSON file parses
jsons = {}
for pack in (BP, RP):
    for dp, _, files in os.walk(pack):
        for fn in files:
            if fn.endswith(".json"):
                p = os.path.join(dp, fn)
                try:
                    jsons[os.path.relpath(p, ROOT)] = load(p)
                except Exception as e:  # noqa: BLE001
                    check(False, f"json parse {p}: {e}")
check(len(jsons) >= 11, f"{len(jsons)} JSON files parse")

# 2. manifests: v4 uuids, unique, cross dependencies
bpm, rpm = load(os.path.join(BP, "manifest.json")), load(os.path.join(RP, "manifest.json"))
uuids = [bpm["header"]["uuid"], bpm["modules"][0]["uuid"], rpm["header"]["uuid"], rpm["modules"][0]["uuid"]]
v4 = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
check(all(v4.match(u) for u in uuids), "manifest UUIDs are valid v4")
check(len(set(uuids)) == 4, "manifest UUIDs are unique")
check(bpm["dependencies"][0]["uuid"] == rpm["header"]["uuid"], "BP depends on RP")
check(rpm["dependencies"][0]["uuid"] == bpm["header"]["uuid"], "RP depends on BP")
check(bpm["modules"][0]["type"] == "data" and rpm["modules"][0]["type"] == "resources", "module types")

# 3. identifiers line up
ent = load(os.path.join(BP, "entities", "wendigo.json"))["minecraft:entity"]
cli = load(os.path.join(RP, "entity", "wendigo.entity.json"))["minecraft:client_entity"]["description"]
eid = ent["description"]["identifier"]
check(eid == cli["identifier"], f"client/server identifier match ({eid})")
sr = load(os.path.join(BP, "spawn_rules", "wendigo.json"))
check(sr["minecraft:spawn_rules"]["description"]["identifier"] == eid, "spawn rule identifier")
loot = ent["components"]["minecraft:loot"]["table"]
check(os.path.isfile(os.path.join(BP, loot)), f"loot table exists ({loot})")
for g in ent["events"].values():
    for key in ("add", "remove"):
        for cg in g.get(key, {}).get("component_groups", []):
            check(cg in ent["component_groups"], f"event references component group {cg}")
for comp in ("minecraft:on_target_acquired", "minecraft:on_target_escape"):
    check(ent["components"][comp]["event"] in ent["events"], f"{comp} event defined")

# 4. geometry: bones, parents, UVs inside the texture
geo = load(os.path.join(RP, "models", "entity", "wendigo.geo.json"))["minecraft:geometry"][0]
gid = geo["description"]["identifier"]
check(cli["geometry"]["default"] == gid, f"client geometry -> {gid}")
tw, th = geo["description"]["texture_width"], geo["description"]["texture_height"]
names = [b["name"] for b in geo["bones"]]
check(len(names) == len(set(names)), f"{len(names)} unique bone names")
check(all(("parent" not in b) or b["parent"] in names for b in geo["bones"]), "all bone parents exist")
uv_ok = True
ncubes = 0
for b in geo["bones"]:
    for c in b.get("cubes", []):
        ncubes += 1
        w, h, d = (int(round(v)) for v in c["size"])
        u, v = c["uv"]
        if u < 0 or v < 0 or u + 2 * (w + d) > tw or v + d + h > th:
            uv_ok = False
        if any(abs(x - round(x)) > 1e-6 for x in c["size"]):
            uv_ok = False
        if "rotation" in c and "pivot" not in c:
            uv_ok = False
check(uv_ok, f"{ncubes} cubes: integer sizes, box UV inside {tw}x{th}, rotated cubes have pivots")

# 5. textures match geometry size; eyes texture only lights the pupils
for key, rel in cli["textures"].items():
    p = os.path.join(RP, rel + ".png")
    ok = os.path.isfile(p)
    check(ok, f"texture {key} exists")
    if ok:
        im = Image.open(p)
        check(im.size == (tw, th) and im.mode == "RGBA", f"texture {key} is {im.size} RGBA")
eyes = Image.open(os.path.join(RP, cli["textures"]["eyes"] + ".png"))
import numpy as np
lit = int((np.asarray(eyes)[..., 3] > 0).sum())
check(0 < lit < 200, f"eyes texture has {lit} opaque pixels (pupils only)")

# 6. render controllers reference declared materials/textures and real bones
rc = load(os.path.join(RP, "render_controllers", "wendigo.render_controllers.json"))["render_controllers"]
check(set(cli["render_controllers"]) <= set(rc), "client render controllers defined")
for name, ctl in rc.items():
    mats = [list(m.values())[0] for m in ctl["materials"]]
    check(all(m.split(".")[1] in cli["materials"] for m in mats), f"{name}: materials declared")
    check(all(t.split(".")[1] in cli["textures"] for t in ctl["textures"]), f"{name}: textures declared")
    for pv in ctl.get("part_visibility", []):
        for k in pv:
            check(k == "*" or k in names, f"{name}: part_visibility bone '{k}' exists")

# 7. animations only drive existing bones; client animation keys resolve
anims = load(os.path.join(RP, "animations", "wendigo.animation.json"))["animations"]
ctls = load(os.path.join(RP, "animation_controllers", "wendigo.animation_controllers.json"))["animation_controllers"]
for an, a in anims.items():
    missing = [b for b in a.get("bones", {}) if b not in names]
    check(not missing, f"{an}: bones exist {missing if missing else ''}")
for short, full in cli["animations"].items():
    check(full in anims or full in ctls, f"animation key '{short}' -> {full}")
for ctl in ctls.values():
    for st in ctl["states"].values():
        for a in st.get("animations", []):
            key = a if isinstance(a, str) else list(a)[0]
            check(key in cli["animations"], f"controller plays declared animation '{key}'")
for a in cli["scripts"]["animate"]:
    key = a if isinstance(a, str) else list(a)[0]
    check(key in cli["animations"], f"scripts.animate '{key}' declared")

# 8. the .mcaddon contains both packs
mc = os.path.join(ROOT, "dist", "Wendigo.mcaddon")
check(os.path.isfile(mc), "dist/Wendigo.mcaddon exists")
if os.path.isfile(mc):
    with zipfile.ZipFile(mc) as z:
        nl = z.namelist()
    check("Wendigo_BP/manifest.json" in nl and "Wendigo_RP/manifest.json" in nl,
          f"mcaddon has both manifests ({len(nl)} files)")

print(f"\n{'ALL CHECKS PASSED' if not fails else str(fails) + ' CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
