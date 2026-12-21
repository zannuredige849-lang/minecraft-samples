"""Build the Ogres & Trolls add-on: geometry, textures, animations, entity files, .mcaddon.

    python3 tools/build.py      then      node tools/export.js   (GLB models + previews, optional)

Everything in packs/ and dist/ is generated - edit tools/*.py instead. All numbers live in MOBS below.
"""
import base64
import json
import os
import shutil
import sys
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mobs  # noqa: E402

ROOT = os.path.dirname(HERE)
BP, RP = (os.path.join(ROOT, "packs", "OgresTrolls_" + k) for k in ("BP", "RP"))
DIST = os.path.join(ROOT, "dist")
VERSION, MIN_ENGINE = [1, 0, 0], [1, 21, 0]
UUID = dict(zip(("bp_header", "bp_module", "rp_header", "rp_module"), ['da0bfa0b-1d1c-4139-93d6-b11997df2fd7', 'f88fdaf7-1407-4a8b-a1e3-8e9a9e1de142', '4996bfdf-8b10-4357-955f-31e0a35956a1', '541b3f3a-0e9a-4b26-932b-af1682449027']))

def tag(*names):
    return {"any_of": [{"test": "has_biome_tag", "value": n} for n in names]}


# hp, dmg, speed; box = collision [width, height]; hit = (effect, seconds) put on whoever it strikes
# leg = leg length in model units (drives the walk cycle), amp = leg swing in degrees, smash = "right" | "both"
MOBS = {
    "hill_ogre": dict(en="Hill Ogre", ru="Холмовой огр", hp=60, dmg=9, speed=.22, chase=1.2, box=[1.7, 2.9], kb=.7, xp=12, weight=5,
                      biomes=tag("plains", "extreme_hills"), hit=None, family="ogre", leg=14, amp=24, smash="right", egg=("#A8743D", "#5C3E2B"),
                      sounds=("ravager", .8), loot=[("bone", 1, 3), ("leather", 1, 2), ("iron_nugget", 0, 4)]),
    "swamp_ogre": dict(en="Swamp Ogre", ru="Болотный огр", hp=70, dmg=7, speed=.19, chase=1.15, box=[1.8, 2.6], kb=.8, xp=12, weight=6,
                       biomes=tag("swamp", "mangrove_swamp"), hit=("poison", 4), family="ogre", leg=12, amp=22, smash="right", egg=("#4E6430", "#B93624"),
                       sounds=("hoglin", .6), loot=[("slime_ball", 1, 3), ("red_mushroom", 0, 2), ("bone", 0, 2)]),
    "ogre_warlord": dict(en="Ogre Warlord", ru="Двухголовый огр-вождь", hp=140, dmg=13, speed=.21, chase=1.25, box=[1.9, 3.6], kb=1.0, xp=40, weight=1,
                         biomes=tag("savanna", "mesa"), hit=None, family="ogre", leg=18, amp=22, smash="right", egg=("#774D4A", "#C68A2A"),
                         sounds=("ravager", .62), loot=[("gold_ingot", 1, 4), ("iron_ingot", 1, 3), ("bone", 1, 3)]),
    "forest_troll": dict(en="Forest Troll", ru="Лесной тролль", hp=40, dmg=6, speed=.27, chase=1.2, box=[1.2, 2.9], kb=.3, xp=8, weight=7,
                         biomes=tag("forest"), hit=None, regen=True, family="troll", leg=21, amp=26, smash="right", egg=("#52716A", "#5C8A2D"),
                         sounds=("piglin_brute", .7), loot=[("oak_log", 1, 2), ("sweet_berries", 0, 3), ("flint", 0, 2)]),
    "frost_troll": dict(en="Frost Troll", ru="Ледяной тролль", hp=65, dmg=9, speed=.24, chase=1.25, box=[1.9, 2.6], kb=.6, xp=12, weight=5,
                        biomes=tag("frozen", "cold", "ice_plains"), hit=("slowness", 4), family="troll", leg=15, amp=22, smash="both", egg=("#C4D4DB", "#3F6B93"),
                        sounds=("polarbear", .7), loot=[("packed_ice", 1, 2), ("snowball", 1, 5), ("bone", 0, 2)]),
    "bridge_troll": dict(en="Bridge Troll", ru="Мостовой тролль", hp=100, dmg=11, speed=.17, chase=1.2, box=[1.9, 3.5], kb=1.0, xp=20, weight=4,
                         biomes=tag("river", "stone"), hit=None, family="troll", leg=19, amp=20, smash="right", egg=("#6C7178", "#759234"),
                         sounds=("irongolem", .7), loot=[("gold_nugget", 3, 9), ("mossy_cobblestone", 1, 3), ("lantern", 0, 1)]),
}
SOUNDS = {  # vanilla sound events, pitched down
    "ravager": dict(ambient="mob.ravager.ambient", hurt="mob.ravager.hurt", death="mob.ravager.death", attack="mob.ravager.bite", step="mob.ravager.step"),
    "hoglin": dict(ambient="mob.hoglin.ambient", hurt="mob.hoglin.hurt", death="mob.hoglin.death", attack="mob.hoglin.attack", step="mob.hoglin.step"),
    "piglin_brute": dict(ambient="mob.piglin_brute.ambient", hurt="mob.piglin_brute.hurt", death="mob.piglin_brute.death", attack="mob.piglin_brute.angry", step="mob.piglin_brute.step"),
    "polarbear": dict(ambient="mob.polarbear.idle", hurt="mob.polarbear.hurt", death="mob.polarbear.death", attack="mob.polarbear.warning", step="mob.polarbear.step"),
    "irongolem": dict(ambient="mob.warden.idle", hurt="mob.irongolem.hit", death="mob.irongolem.death", attack="mob.irongolem.throw", step="mob.irongolem.walk"),
}


def W(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(obj if isinstance(obj, str) else json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def manifest(kind):
    other = "rp" if kind == "bp" else "bp"
    return {"format_version": 2,
            "header": {"name": "Ogres & Trolls " + ("(Behavior)" if kind == "bp" else "(Resources)"),
                       "description": "Six vanilla-plus ogres and trolls", "uuid": UUID[kind + "_header"], "version": VERSION,
                       "min_engine_version": MIN_ENGINE},
            "modules": [{"type": "data" if kind == "bp" else "resources", "uuid": UUID[kind + "_module"], "version": VERSION}],
            "dependencies": [{"uuid": UUID[other + "_header"], "version": VERSION}]}


# ------------------------------------------------------------------ animations
S, C, WK, LT = "math.sin(variable.phase)", "math.cos(variable.phase)", "variable.walk", "query.life_time"


def animations(name, d, bones):
    """One set of moves for every mob; bones a mob does not have are dropped."""
    rot = lambda *v: {"rotation": list(v)}
    osc = lambda f, a, ph=0: f"math.sin({LT} * {f}{f' + {ph}' if ph else ''}) * {a}"
    A = d["amp"]
    idle = {
        "body": rot(osc(70, .6), 0, 0), "chest": rot(osc(70, 1.6), 0, osc(35, .6)),
        "head": rot(osc(70, 1.4, 180), osc(23, 5), osc(17, 2)), "head2": rot(osc(70, 1.4, 150), osc(19, 6, 90), osc(27, 2.5, 60)),
        "jaw": rot(f"math.max(0, math.sin({LT} * 45)) * 5", 0, 0), "jaw2": rot(f"math.max(0, math.sin({LT} * 38 + 120)) * 6", 0, 0),
        "rightArm": rot(osc(70, 1.8, 30), 0, osc(35, 1)), "leftArm": rot(osc(70, 1.8, 60), 0, osc(35, -1)),
        "rightForearm": rot(osc(70, 1.5, 90), 0, 0), "leftForearm": rot(osc(70, 2, 110), 0, 0),
        "rightEar": rot(0, osc(60, 4), osc(110, 2)), "leftEar": rot(0, osc(60, -4), osc(110, -2)),
        "clothFront": rot(osc(50, 2), 0, 0), "clothBack": rot(osc(50, 2, 90), 0, 0),
        "lantern": rot(osc(80, 6), 0, osc(60, 5)), "lily": rot(0, 0, osc(40, 1.5)), "crest": rot(osc(55, 3), 0, 0), "hair": rot(osc(55, 2), 0, 0),
        "nose": rot(osc(70, 1.5, 45), 0, 0),
    }
    up_r, up_l = f"math.max(0, {S})", f"math.max(0, -{S})"  # that foot is travelling forward
    shins = "rightShin" in bones
    walk = {
        "root": {"rotation": [0, 0, f"{C} * 2.5 * {WK}"], "position": [0, f"math.abs({S}) * .9 * {WK}", 0]},
        "chest": rot(f"math.abs({S}) * 3 * {WK}", f"{C} * 6 * {WK}", 0),
        "head": rot(f"-math.abs({S}) * 2.5 * {WK}", f"-{C} * 5 * {WK}", 0), "head2": rot(f"-math.abs({S}) * 2 * {WK}", f"-{C} * 5 * {WK}", 0),
        "rightLeg": {"rotation": [f"{C} * {A} * {WK}", 0, 0], "position": [0, f"{up_r} * {.6 if shins else 1.6} * {WK}", 0]},
        "leftLeg": {"rotation": [f"-{C} * {A} * {WK}", 0, 0], "position": [0, f"{up_l} * {.6 if shins else 1.6} * {WK}", 0]},
        "rightShin": rot(f"{up_r} * 28 * {WK}", 0, 0), "leftShin": rot(f"{up_l} * 28 * {WK}", 0, 0),
        # feet stay level with the ground
        "rightFoot": rot(f"(-{C} * {A} * .8 - {up_r} * {18 if shins else 0}) * {WK}", 0, 0),
        "leftFoot": rot(f"({C} * {A} * .8 - {up_l} * {18 if shins else 0}) * {WK}", 0, 0),
        "rightArm": rot(f"-{C} * {A * .6:.1f} * {WK}", 0, 0), "leftArm": rot(f"{C} * {A * .8:.1f} * {WK}", 0, 0),
        "rightForearm": rot(f"-{up_l} * 6 * {WK}", 0, 0), "leftForearm": rot(f"-{up_r} * 10 * {WK}", 0, 0),
        "clothFront": rot(f"-math.abs({C}) * 14 * {WK}", 0, 0), "clothBack": rot(f"math.abs({C}) * 14 * {WK}", 0, 0),
        "lantern": rot(f"{S} * 14 * {WK}", 0, f"{C} * 8 * {WK}"), "cauldron": rot(0, 0, f"{C} * 2 * {WK}"),
        "crest": rot(f"{S} * 5 * {WK}", 0, 0), "hair": rot(f"{S} * 5 * {WK}", 0, 0),
    }
    kf = lambda **k: {"rotation": {t[1:].replace("_", "."): v for t, v in k.items()}}
    z = [0, 0, 0]
    # overhead smash: wind-up 0.14 s, impact 0.28 s, recover by 0.75 s
    att = {
        "chest": kf(t0_0=z, t0_14=[-14, -8, 0], t0_28=[20, 8, 0], t0_45=[18, 6, 0], t0_75=z),
        "head": kf(t0_0=z, t0_14=[4, 6, 0], t0_28=[-16, -6, 0], t0_45=[-14, -4, 0], t0_75=z),
        "head2": kf(t0_0=z, t0_14=[4, 6, 0], t0_28=[-16, -6, 0], t0_45=[-14, -4, 0], t0_75=z),
        "jaw": kf(t0_0=z, t0_14=[22, 0, 0], t0_45=[14, 0, 0], t0_75=z), "jaw2": kf(t0_0=z, t0_18=[24, 0, 0], t0_45=[10, 0, 0], t0_75=z),
        "rightArm": kf(t0_0=z, t0_14=[-120, 0, -6], t0_28=[-32, 0, 6], t0_45=[-28, 0, 6], t0_75=z),
        "rightForearm": kf(t0_0=z, t0_14=[-18, 0, 0], t0_28=[4, 0, 0], t0_75=z),
        "clothFront": kf(t0_0=z, t0_28=[-18, 0, 0], t0_75=z),
        "lantern": kf(t0_0=z, t0_14=[30, 0, 0], t0_28=[-35, 0, 0], t0_5=[15, 0, 0], t0_75=z),
    }
    if d["smash"] == "both":
        att["rightArm"] = kf(t0_0=z, t0_14=[-85, 0, -4], t0_28=[-22, 0, 8], t0_45=[-18, 0, 8], t0_75=z)
        att["leftArm"] = kf(t0_0=z, t0_14=[-85, 0, 4], t0_28=[-22, 0, -8], t0_45=[-18, 0, -8], t0_75=z)
        att["leftForearm"] = att["rightForearm"]
    else:
        att["leftArm"] = kf(t0_0=z, t0_14=[-22, 0, 8], t0_28=[26, 0, 4], t0_45=[22, 0, 4], t0_75=z)
    look = {"head": rot("query.target_x_rotation * .6", "query.target_y_rotation * .6", 0),
            "head2": rot("query.target_x_rotation * .6", "query.target_y_rotation * .6", 0)}
    keep = lambda b: {k: v for k, v in b.items() if k in bones}
    pre = f"animation.ot.{name}."
    return {pre + "idle": {"loop": True, "bones": keep(idle)}, pre + "walk": {"loop": True, "bones": keep(walk)},
            pre + "look_at_target": {"loop": True, "bones": keep(look)}, pre + "attack": {"animation_length": .75, "bones": keep(att)}}


def client_entity(name, d):
    import math
    a = f"animation.ot.{name}."
    # vanilla: modified_distance_moved * 38.17 for a 12-unit leg swinging 80 degrees; longer legs step slower
    step = round(1150 / (4 * d["leg"] * math.sin(math.radians(d["amp"]))), 1)
    return {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
        "identifier": "ot:" + name,
        "materials": {"default": "entity_alphatest"},
        "textures": {"default": f"textures/entity/ot/{name}"},
        "geometry": {"default": f"geometry.ot.{name}"},
        "render_controllers": ["controller.render.ot.default", "controller.render.ot.glow"],
        "scripts": {"pre_animation": ["variable.walk = math.clamp(query.modified_move_speed * 2.5, 0.0, 1.0);",
                                      f"variable.phase = query.modified_distance_moved * {step};"],
                    "animate": ["idle", {"walk": "query.modified_move_speed > 0.02"}, "look_at_target", "attack_controller"]},
        "animations": {**{k: a + k for k in ("idle", "walk", "look_at_target", "attack")}, "attack_controller": "controller.animation.ot.attack"},
        "spawn_egg": {"base_color": d["egg"][0], "overlay_color": d["egg"][1]}}}}


RENDER = {"format_version": "1.10.0", "render_controllers": {
    "controller.render.ot.default": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"],
                                     "part_visibility": [{"*": True}, {"glow*": False}]},
    # second pass: lantern light and cauldron slime stay bright in the dark
    "controller.render.ot.glow": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"],
                                  "ignore_lighting": True, "part_visibility": [{"*": False}, {"glow*": True}]}}}

CONTROLLER = {"format_version": "1.10.0", "animation_controllers": {"controller.animation.ot.attack": {
    "initial_state": "default", "states": {
        "default": {"transitions": [{"attack": "variable.attack_time > 0.0"}]},
        "attack": {"animations": ["attack"], "transitions": [{"default": "query.all_animations_finished"}], "blend_transition": .1}}}}}


def sounds():
    out = {}
    for n, d in MOBS.items():
        kind, p = d["sounds"]
        out["ot:" + n] = {"volume": 1.0, "pitch": [round(p * .94, 2), round(p * 1.06, 2)],
                          "events": {k: {"sound": v, "volume": .5 if k == "step" else 1.0, "pitch": [round(p * .94, 2), round(p * 1.06, 2)]}
                                     for k, v in SOUNDS[kind].items()}}
    return {"entity_sounds": {"entities": out}}


# ------------------------------------------------------------------ behavior
def server_entity(name, d):
    attack = {"damage": d["dmg"]}
    if d["hit"]:
        attack.update(effect_name=d["hit"][0], effect_duration=d["hit"][1])
    groups, spawned = {}, []
    if d.get("regen"):
        groups["ot:regenerate"] = {"minecraft:spell_effects": {"add_effects": [{"effect": "regeneration", "duration": 1000000, "amplifier": 0, "visible": False}]}}
        spawned = ["ot:regenerate"]
    e = {"description": {"identifier": "ot:" + name, "is_spawnable": True, "is_summonable": True, "spawn_category": "monster"},
         "component_groups": groups,
         "components": {
             "minecraft:type_family": {"family": [name, d["family"], "monster", "mob"]},
             "minecraft:health": {"value": d["hp"], "max": d["hp"]},
             "minecraft:attack": attack,
             "minecraft:movement": {"value": d["speed"]},
             "minecraft:collision_box": {"width": d["box"][0], "height": d["box"][1]},
             "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True},
             "minecraft:movement.basic": {}, "minecraft:jump.static": {},
             "minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True},
             "minecraft:variable_max_auto_step": {"base_value": 1.0625, "jump_prevented_value": .5625},
             "minecraft:follow_range": {"value": 28, "max": 28},
             "minecraft:knockback_resistance": {"value": d["kb"]},
             "minecraft:nameable": {}, "minecraft:despawn": {"despawn_from_distance": {}},
             "minecraft:loot": {"table": f"loot_tables/entities/ot/{name}.json"},
             "minecraft:experience_reward": {"on_death": f"query.last_hit_by_player ? {d['xp']} : 0"},
             "minecraft:ambient_sound_interval": {"event_name": "ambient", "value": 8.0, "range": 10.0},
             "minecraft:behavior.float": {"priority": 0},
             "minecraft:behavior.hurt_by_target": {"priority": 1},
             "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "reselect_targets": True, "within_radius": 20.0, "entity_types": [
                 {"filters": {"any_of": [{"test": "is_family", "subject": "other", "value": v} for v in ("player", "villager", "irongolem")]}, "max_dist": 20}]},
             "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": d["chase"], "track_target": True},
             "minecraft:behavior.random_stroll": {"priority": 7, "speed_multiplier": .8},
             "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 10, "probability": .03},
             "minecraft:behavior.random_look_around": {"priority": 9}},
         "events": {"minecraft:entity_spawned": {"add": {"component_groups": spawned}} if spawned else {}}}
    return {"format_version": "1.21.0", "minecraft:entity": e}


def spawn_rules(name, d):
    return {"format_version": "1.8.0", "minecraft:spawn_rules": {
        "description": {"identifier": "ot:" + name, "population_control": "monster"},
        "conditions": [{"minecraft:spawns_on_surface": {}, "minecraft:brightness_filter": {"min": 0, "max": 7, "adjust_for_weather": True},
                        "minecraft:difficulty_filter": {"min": "easy", "max": "hard"}, "minecraft:weight": {"default": d["weight"]},
                        "minecraft:herd": {"min_size": 1, "max_size": 1}, "minecraft:density_limit": {"surface": 1 if name == "ogre_warlord" else 2},
                        "minecraft:biome_filter": d["biomes"]}]}}


def loot(d):
    return {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": "minecraft:" + n, "weight": 1, "functions": [
        {"function": "set_count", "count": {"min": a, "max": b}}, {"function": "looting_enchant", "count": {"min": 0, "max": 1}}]}]} for n, a, b in d["loot"]]}


def lang(key):
    pre = "Spawn " if key == "en" else "Призвать: "
    return "".join(f"entity.ot:{n}.name={d[key]}\nitem.spawn_egg.entity.ot:{n}.name={pre}{d[key]}\n" for n, d in MOBS.items())


def main():
    for d in (os.path.join(ROOT, "packs"), DIST):
        shutil.rmtree(d, ignore_errors=True)
    for kind, base in (("bp", BP), ("rp", RP)):
        W(os.path.join(base, "manifest.json"), manifest(kind))
        W(os.path.join(base, "texts", "en_US.lang"), lang("en"))
        W(os.path.join(base, "texts", "ru_RU.lang"), lang("ru"))
        W(os.path.join(base, "texts", "languages.json"), ["en_US", "ru_RU"])
        icon = os.path.join(HERE, "pack_icon.png")  # made by export.js
        if os.path.exists(icon):
            shutil.copy(icon, os.path.join(base, "pack_icon.png"))
    os.makedirs(os.path.join(RP, "textures", "entity", "ot"))
    page = []
    for f in mobs.ALL:
        m = f()
        n, d = m.name, MOBS[m.name]
        m.pack()
        Image.fromarray(m.paint()).save(os.path.join(RP, "textures", "entity", "ot", n + ".png"), optimize=True)
        W(os.path.join(RP, "models", "entity", n + ".geo.json"), m.geo("geometry.ot." + n))
        W(os.path.join(RP, "entity", n + ".entity.json"), client_entity(n, d))
        W(os.path.join(RP, "animations", n + ".animation.json"), {"format_version": "1.8.0", "animations": animations(n, d, m.bones)})
        W(os.path.join(BP, "entities", n + ".json"), server_entity(n, d))
        W(os.path.join(BP, "spawn_rules", n + ".json"), spawn_rules(n, d))
        W(os.path.join(BP, "loot_tables", "entities", "ot", n + ".json"), loot(d))
        lo, hi = m.bounds()
        page.append(dict(id=n, name=d["en"], hp=d["hp"], dmg=d["dmg"], hit=d["hit"], regen=bool(d.get("regen")), height=round(hi[1] / 16, 1),
                         cubes=sum(1 for _ in m.cubes()), ramps={k: ["#%02x%02x%02x" % c for c in r] for k, (_, r) in m.mats.items()},
                         geo=m.geo("geometry.ot." + n), anims={k.split(".")[-1]: v for k, v in animations(n, d, m.bones).items()},
                         tex="data:image/png;base64," + base64.b64encode(open(os.path.join(RP, "textures", "entity", "ot", n + ".png"), "rb").read()).decode()))
        few = [r for r in m.report if r[4] >= 20 and r[5] < 4]
        print(f"{n:13} {sum(1 for _ in m.cubes())} cubes  {len(m.bones)} bones  texture {m.tex[0]}x{m.tex[1]}  height {hi[1] / 16:.1f} blocks  faces under 4 tones: {len(few)}")
    # data for the 3D page: one record per line
    shutil.copy(os.path.join(HERE, "mcview.js"), os.path.join(ROOT, "viewer", "mcview.js"))
    W(os.path.join(ROOT, "viewer", "mobs.json"), "[\n" + ",\n".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) for r in page) + "\n]\n")
    W(os.path.join(RP, "render_controllers", "ot.render_controllers.json"), RENDER)
    W(os.path.join(RP, "animation_controllers", "ot.animation_controllers.json"), CONTROLLER)
    W(os.path.join(RP, "sounds.json"), sounds())
    os.makedirs(DIST)
    out = os.path.join(DIST, "OgresAndTrolls.mcaddon")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for pack in (BP, RP):
            for dp, dirs, files in os.walk(pack):
                dirs.sort()
                for fn in sorted(files):
                    p = os.path.join(dp, fn)
                    z.write(p, os.path.relpath(p, os.path.join(ROOT, "packs")))
    print("wrote", os.path.relpath(out, ROOT), os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
