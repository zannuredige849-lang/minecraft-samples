"""Build the Wendigo add-on: geometry, textures, animations, entity files, previews, .mcaddon.

    python3 tools/build.py            # from the wendigo/ folder (or anywhere)

Everything in packs/, previews/ and dist/ is generated - edit tools/*.py instead.
"""
import json
import os
import shutil
import sys
import zipfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mcgeo          # noqa: E402
import texpaint       # noqa: E402
import wendigo_model  # noqa: E402

ROOT = os.path.dirname(HERE)
BP = os.path.join(ROOT, "packs", "Wendigo_BP")
RP = os.path.join(ROOT, "packs", "Wendigo_RP")
PREV = os.path.join(ROOT, "previews")
DIST = os.path.join(ROOT, "dist")

NS = "wend"
ID = f"{NS}:wendigo"
VERSION = [1, 0, 0]
MIN_ENGINE = [1, 21, 0]
# fixed UUIDs (generated once with uuid.uuid4()) so updates replace the installed pack
UUID = {
    "bp_header": "5533b9fd-e038-42c7-8369-ed0aa2393e00",
    "bp_module": "bdd4c198-3a36-4ecc-a02b-758614dbbb5b",
    "rp_header": "446a610d-e32e-4200-af37-b1a984e456a9",
    "rp_module": "9dfeb4ae-cb3c-4dff-acd8-5199b03a3e40",
}


def W(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(obj, str):
        with open(path, "w", encoding="utf-8") as f:
            f.write(obj)
    else:
        mcgeo.save_json(path, obj)


# ============================================================ resource pack
def manifest(kind):
    is_bp = kind == "bp"
    other = "rp" if is_bp else "bp"
    return {
        "format_version": 2,
        "header": {
            "name": "Wendigo " + ("(Behavior)" if is_bp else "(Resources)"),
            "description": "Vanilla-plus forest stalker mob: deer-skull Wendigo",
            "uuid": UUID[f"{kind}_header"],
            "version": VERSION,
            "min_engine_version": MIN_ENGINE,
        },
        "modules": [{
            "type": "data" if is_bp else "resources",
            "uuid": UUID[f"{kind}_module"],
            "version": VERSION,
        }],
        "dependencies": [{"uuid": UUID[f"{other}_header"], "version": VERSION}],
    }


def client_entity():
    return {
        "format_version": "1.10.0",
        "minecraft:client_entity": {
            "description": {
                "identifier": ID,
                "materials": {"default": "entity_alphatest", "eyes": "entity_alphatest"},
                "textures": {
                    "default": "textures/entity/wendigo/wendigo",
                    "eyes": "textures/entity/wendigo/wendigo_eyes",
                },
                "geometry": {"default": "geometry.wend.wendigo"},
                "render_controllers": [
                    "controller.render.wend.wendigo",
                    "controller.render.wend.wendigo_eyes",
                ],
                "scripts": {
                    "pre_animation": [
                        "variable.walk = math.clamp(query.modified_move_speed * 2.5, 0.0, 1.0);",
                        "variable.phase = query.modified_distance_moved * 30.0;",
                    ],
                    "animate": [
                        "idle",
                        {"walk": "query.modified_move_speed > 0.02"},
                        "look_at_target",
                        "attack_controller",
                    ],
                },
                "animations": {
                    "idle": "animation.wend.wendigo.idle",
                    "walk": "animation.wend.wendigo.walk",
                    "look_at_target": "animation.wend.wendigo.look_at_target",
                    "attack": "animation.wend.wendigo.attack",
                    "attack_controller": "controller.animation.wend.wendigo.attack",
                },
                "spawn_egg": {"base_color": "#D8D1BD", "overlay_color": "#434E34"},
            }
        },
    }


def render_controllers():
    return {
        "format_version": "1.10.0",
        "render_controllers": {
            "controller.render.wend.wendigo": {
                "geometry": "Geometry.default",
                "materials": [{"*": "Material.default"}],
                "textures": ["Texture.default"],
                "part_visibility": [{"*": True}, {"eyes": False}],
            },
            # second pass: only the pupils, full-bright (same trick as vanilla creaking eyes)
            "controller.render.wend.wendigo_eyes": {
                "geometry": "Geometry.default",
                "materials": [{"*": "Material.eyes"}],
                "textures": ["Texture.eyes"],
                "ignore_lighting": True,
                "part_visibility": [{"*": False}, {"eyes": True}],
            },
        },
    }


S = "math.sin(variable.phase)"
C = "math.cos(variable.phase)"


def animations():
    lt = "query.life_time"
    return {
        "format_version": "1.8.0",
        "animations": {
            "animation.wend.wendigo.idle": {
                "loop": True,
                "bones": {
                    "chest": {"rotation": [f"math.sin({lt} * 80) * 1.5", 0, 0]},
                    "neck": {"rotation": [f"math.sin({lt} * 80 - 40) * 1.2", 0, 0]},
                    "head": {"rotation": [f"math.sin({lt} * 35) * 2", f"math.sin({lt} * 23) * 3",
                                          f"math.sin({lt} * 17) * 4"]},
                    "jaw": {"rotation": [f"math.max(0, math.sin({lt} * 50)) * 5", 0, 0]},
                    "arm_r": {"rotation": [f"math.sin({lt} * 60) * 1.5", 0, f"math.sin({lt} * 45) * 1.2"]},
                    "arm_l": {"rotation": [f"-math.sin({lt} * 60) * 1.5", 0, f"-math.sin({lt} * 45) * 1.2"]},
                    "fingers_r": {"rotation": [f"math.sin({lt} * 150) * 3 - 2", 0, 0]},
                    "fingers_l": {"rotation": [f"math.sin({lt} * 150 + 90) * 3 - 2", 0, 0]},
                    "antler_r": {"rotation": [0, 0, f"math.sin({lt} * 30) * 0.8"]},
                    "antler_l": {"rotation": [0, 0, f"-math.sin({lt} * 30) * 0.8"]},
                },
            },
            "animation.wend.wendigo.walk": {
                "loop": True,
                "bones": {
                    "body": {"position": [0, f"-math.abs({S}) * 0.8 * variable.walk", 0]},
                    "chest": {"rotation": [f"math.abs({S}) * 3 * variable.walk", f"{C} * 5 * variable.walk", 0]},
                    "head": {"rotation": [f"-math.abs({S}) * 3 * variable.walk", f"-{C} * 4 * variable.walk", 0]},
                    "leg_r": {"rotation": [f"{C} * 24 * variable.walk", 0, 0]},
                    "leg_l": {"rotation": [f"-{C} * 24 * variable.walk", 0, 0]},
                    "shin_r": {"rotation": [f"math.max(0, -{S}) * 22 * variable.walk", 0, 0]},
                    "shin_l": {"rotation": [f"math.max(0, {S}) * 22 * variable.walk", 0, 0]},
                    "hoof_r": {"rotation": [f"-math.max(0, -{S}) * 12 * variable.walk", 0, 0]},
                    "hoof_l": {"rotation": [f"-math.max(0, {S}) * 12 * variable.walk", 0, 0]},
                    "arm_r": {"rotation": [f"-{C} * 16 * variable.walk", 0, 0]},
                    "arm_l": {"rotation": [f"{C} * 16 * variable.walk", 0, 0]},
                    "forearm_r": {"rotation": [f"-math.max(0, -{C}) * 10 * variable.walk", 0, 0]},
                    "forearm_l": {"rotation": [f"-math.max(0, {C}) * 10 * variable.walk", 0, 0]},
                },
            },
            "animation.wend.wendigo.look_at_target": {
                "loop": True,
                "bones": {
                    "head": {"rotation": ["query.target_x_rotation * 0.6", "query.target_y_rotation * 0.7", 0]},
                },
            },
            # two-handed claw swipe with a jaw snap; 0.6 s, the hit lands around 0.2 s
            "animation.wend.wendigo.attack": {
                "animation_length": 0.6,
                "bones": {
                    "chest": {"rotation": {"0.0": [0, 0, 0], "0.2": [10, 0, 0], "0.6": [0, 0, 0]}},
                    "head": {"rotation": {"0.0": [0, 0, 0], "0.15": [-12, 0, 0], "0.3": [6, 0, 0], "0.6": [0, 0, 0]}},
                    "jaw": {"rotation": {"0.0": [0, 0, 0], "0.12": [22, 0, 0], "0.3": [0, 0, 0]}},
                    "arm_r": {"rotation": {"0.0": [0, 0, 0], "0.15": [-100, 0, -15], "0.3": [-35, 0, 10],
                                           "0.6": [0, 0, 0]}},
                    "arm_l": {"rotation": {"0.0": [0, 0, 0], "0.2": [-95, 0, 15], "0.38": [-30, 0, -10],
                                           "0.6": [0, 0, 0]}},
                    "fingers_r": {"rotation": {"0.0": [0, 0, 0], "0.15": [-35, 0, 0], "0.4": [0, 0, 0]}},
                    "fingers_l": {"rotation": {"0.0": [0, 0, 0], "0.2": [-35, 0, 0], "0.45": [0, 0, 0]}},
                },
            },
        },
    }


def animation_controllers():
    return {
        "format_version": "1.10.0",
        "animation_controllers": {
            "controller.animation.wend.wendigo.attack": {
                "initial_state": "default",
                "states": {
                    "default": {"transitions": [{"attack": "variable.attack_time > 0.0"}]},
                    "attack": {
                        "animations": ["attack"],
                        "transitions": [{"default": "query.all_animations_finished"}],
                        "blend_transition": 0.1,
                    },
                },
            }
        },
    }


def sounds_json():
    return {
        "entity_sounds": {
            "entities": {
                ID: {
                    "volume": 1.0,
                    "pitch": [0.8, 1.0],
                    "events": {
                        "ambient": {"sound": "mob.warden.idle", "volume": 1.0, "pitch": [1.35, 1.6]},
                        "hurt": {"sound": "mob.skeleton.hurt", "volume": 0.9, "pitch": [0.55, 0.7]},
                        "death": {"sound": "mob.warden.death", "volume": 1.0, "pitch": [1.25, 1.4]},
                        "attack": {"sound": "mob.warden.attack", "volume": 0.8, "pitch": [1.3, 1.5]},
                        "step": {"sound": "mob.skeleton.step", "volume": 0.6, "pitch": [0.55, 0.7]},
                    },
                }
            }
        }
    }


# ============================================================ behavior pack
def server_entity():
    return {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": ID,
                "is_spawnable": True,
                "is_summonable": True,
                "is_experimental": False,
                "spawn_category": "monster",
            },
            "component_groups": {
                # slow, quiet wandering until it picks a target ...
                "wend:stalking": {
                    "minecraft:movement": {"value": 0.22},
                    "minecraft:behavior.random_stroll": {"priority": 7, "speed_multiplier": 0.8},
                },
                # ... then a long-legged lope (still slower than a sprinting player: escape is possible)
                "wend:hunting": {
                    "minecraft:movement": {"value": 0.30},
                },
            },
            "components": {
                "minecraft:type_family": {"family": ["wendigo", "monster", "mob"]},
                "minecraft:health": {"value": 60, "max": 60},
                "minecraft:attack": {"damage": 7, "effect_name": "slowness", "effect_duration": 3},
                "minecraft:collision_box": {"width": 0.9, "height": 3.4},
                "minecraft:physics": {},
                "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True},
                "minecraft:movement.basic": {},
                "minecraft:jump.static": {},
                "minecraft:navigation.walk": {
                    "can_path_over_water": False,
                    "avoid_water": True,
                    "avoid_damage_blocks": True,
                },
                "minecraft:variable_max_auto_step": {"base_value": 1.0625, "jump_prevented_value": 0.5625},
                "minecraft:follow_range": {"value": 32, "max": 32},
                "minecraft:knockback_resistance": {"value": 0.4},
                "minecraft:nameable": {},
                "minecraft:despawn": {"despawn_from_distance": {}},
                "minecraft:loot": {"table": "loot_tables/entities/wendigo.json"},
                "minecraft:experience_reward": {"on_death": "query.last_hit_by_player ? 12 : 0"},
                "minecraft:ambient_sound_interval": {"event_name": "ambient", "value": 8.0, "range": 12.0},
                "minecraft:on_target_acquired": {"event": "wend:start_hunting", "target": "self"},
                "minecraft:on_target_escape": {"event": "wend:stop_hunting", "target": "self"},
                "minecraft:behavior.float": {"priority": 0},
                "minecraft:behavior.hurt_by_target": {"priority": 1},
                "minecraft:behavior.nearest_attackable_target": {
                    "priority": 2,
                    "must_see": True,
                    "reselect_targets": True,
                    "within_radius": 24.0,
                    "entity_types": [{
                        "filters": {"any_of": [
                            {"test": "is_family", "subject": "other", "value": "player"},
                            {"test": "is_family", "subject": "other", "value": "villager"},
                        ]},
                        "max_dist": 24,
                    }],
                },
                "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.15, "track_target": True},
                "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 10, "probability": 0.03},
                "minecraft:behavior.random_look_around": {"priority": 9},
            },
            "events": {
                "minecraft:entity_spawned": {"add": {"component_groups": ["wend:stalking"]}},
                "wend:start_hunting": {
                    "remove": {"component_groups": ["wend:stalking"]},
                    "add": {"component_groups": ["wend:hunting"]},
                },
                "wend:stop_hunting": {
                    "remove": {"component_groups": ["wend:hunting"]},
                    "add": {"component_groups": ["wend:stalking"]},
                },
            },
        },
    }


def spawn_rules():
    return {
        "format_version": "1.8.0",
        "minecraft:spawn_rules": {
            "description": {"identifier": ID, "population_control": "monster"},
            "conditions": [{
                "minecraft:spawns_on_surface": {},
                "minecraft:brightness_filter": {"min": 0, "max": 7, "adjust_for_weather": True},
                "minecraft:difficulty_filter": {"min": "easy", "max": "hard"},
                "minecraft:weight": {"default": 6},
                "minecraft:herd": {"min_size": 1, "max_size": 1},
                "minecraft:density_limit": {"surface": 2},
                "minecraft:biome_filter": {"all_of": [
                    {"test": "has_biome_tag", "value": "monster"},
                    {"any_of": [
                        {"test": "has_biome_tag", "value": "forest"},
                        {"test": "has_biome_tag", "value": "taiga"},
                    ]},
                ]},
            }],
        },
    }


def loot_table():
    def entry(name, lo, hi):
        return {"rolls": 1, "entries": [{"type": "item", "name": name, "weight": 1, "functions": [
            {"function": "set_count", "count": {"min": lo, "max": hi}},
            {"function": "looting_enchant", "count": {"min": 0, "max": 1}},
        ]}]}
    return {"pools": [entry("minecraft:bone", 1, 3), entry("minecraft:rotten_flesh", 0, 2),
                      entry("minecraft:moss_block", 0, 1)]}


LANG = (
    f"entity.{ID}.name=Wendigo\n"
    f"item.spawn_egg.entity.{ID}.name=Spawn Wendigo\n"
)
LANG_RU = (
    f"entity.{ID}.name=Вендиго\n"
    f"item.spawn_egg.entity.{ID}.name=Призвать вендиго\n"
)


# ============================================================ previews
def turnaround(model, base, glow, pose=None, scale=16, label=None):
    views = ["front", "right", "back", "left"]
    imgs = [mcgeo.render(model, base, glow, v, pose=pose, scale=scale,
                         size=(scale * (44 if v in ("right", "left") else 32), scale * 62),
                         center=((-2.5, 0) if v in ("right", "left") else (0, 0))) for v in views]
    W_ = sum(i.width for i in imgs)
    out = Image.new("RGB", (W_, imgs[0].height), (220, 220, 220))
    x = 0
    for i in imgs:
        out.paste(i, (x, 0))
        x += i.width
    if label:
        ImageDraw.Draw(out).text((12, 10), label, fill=(60, 60, 60))
    return out


def pack_icon(model, base, glow):
    img = mcgeo.render(model, base, glow, "front", scale=40, size=(40 * 26, 40 * 62))
    # crop around the skull (y ~ 37..56 units)
    H = img.height
    top = H - 40 - int(57 * 40)
    crop = img.crop((img.width // 2 - 400, top, img.width // 2 + 400, top + 800))
    return crop.resize((256, 256), Image.LANCZOS)


# ============================================================ main
def main():
    model = wendigo_model.build()
    size = texpaint.pack(model)
    base, glow = texpaint.Painter(model).paint_all()

    for d in (os.path.join(ROOT, "packs"), PREV, DIST):
        if os.path.isdir(d):
            shutil.rmtree(d)

    # resource pack
    W(os.path.join(RP, "manifest.json"), manifest("rp"))
    W(os.path.join(RP, "entity", "wendigo.entity.json"), client_entity())
    W(os.path.join(RP, "models", "entity", "wendigo.geo.json"), model.to_bedrock())
    W(os.path.join(RP, "render_controllers", "wendigo.render_controllers.json"), render_controllers())
    W(os.path.join(RP, "animations", "wendigo.animation.json"), animations())
    W(os.path.join(RP, "animation_controllers", "wendigo.animation_controllers.json"), animation_controllers())
    W(os.path.join(RP, "sounds.json"), sounds_json())
    W(os.path.join(RP, "texts", "en_US.lang"), LANG)
    W(os.path.join(RP, "texts", "ru_RU.lang"), LANG_RU)
    W(os.path.join(RP, "texts", "languages.json"), ["en_US", "ru_RU"])
    os.makedirs(os.path.join(RP, "textures", "entity", "wendigo"), exist_ok=True)
    Image.fromarray(base, "RGBA").save(os.path.join(RP, "textures", "entity", "wendigo", "wendigo.png"))
    Image.fromarray(glow, "RGBA").save(os.path.join(RP, "textures", "entity", "wendigo", "wendigo_eyes.png"))

    # behavior pack
    W(os.path.join(BP, "manifest.json"), manifest("bp"))
    W(os.path.join(BP, "entities", "wendigo.json"), server_entity())
    W(os.path.join(BP, "spawn_rules", "wendigo.json"), spawn_rules())
    W(os.path.join(BP, "loot_tables", "entities", "wendigo.json"), loot_table())
    W(os.path.join(BP, "texts", "en_US.lang"), LANG)
    W(os.path.join(BP, "texts", "ru_RU.lang"), LANG_RU)
    W(os.path.join(BP, "texts", "languages.json"), ["en_US", "ru_RU"])

    icon = pack_icon(model, base, glow)
    icon.save(os.path.join(RP, "pack_icon.png"))
    icon.save(os.path.join(BP, "pack_icon.png"))

    # previews: rest pose turnaround + key animation poses
    os.makedirs(PREV, exist_ok=True)
    turnaround(model, base, glow).save(os.path.join(PREV, "turnaround.png"))
    Image.fromarray(base, "RGBA").resize((size * 4, size * 4), Image.NEAREST).save(
        os.path.join(PREV, "texture_x4.png"))
    poses = {
        "walk_a": {"leg_r": (24, 0, 0), "leg_l": (-24, 0, 0), "shin_l": (22, 0, 0), "hoof_l": (-12, 0, 0),
                   "arm_r": (-16, 0, 0), "arm_l": (16, 0, 0), "forearm_r": (-10, 0, 0), "chest": (3, 5, 0)},
        "attack": {"chest": (10, 0, 0), "head": (-12, 0, 0), "jaw": (22, 0, 0), "arm_r": (-100, 0, -15),
                   "arm_l": (-95, 0, 15), "fingers_r": (-35, 0, 0), "fingers_l": (-35, 0, 0)},
    }
    for name, pose in poses.items():
        turnaround(model, base, glow, pose=pose, label=f"pose: {name}").save(
            os.path.join(PREV, f"pose_{name}.png"))

    # .mcaddon = zip containing both pack folders
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, "Wendigo.mcaddon")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for pack in (BP, RP):
            for dp, _, files in os.walk(pack):
                for fn in sorted(files):
                    full = os.path.join(dp, fn)
                    z.write(full, os.path.relpath(full, os.path.join(ROOT, "packs")))
    print(f"texture {size}x{size}, {sum(1 for _ in model.cubes())} cubes, {len(model.bones)} bones")
    print("wrote", out)


if __name__ == "__main__":
    main()
