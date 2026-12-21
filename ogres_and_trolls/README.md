# Ogres & Trolls (Bedrock add-on)

Six vanilla-plus mobs. Each has its own body, face, weapon and 4-6 colour tones per material.

![All six](previews/all.png)

| Mob | HP | Damage | Spawns at night in | Special |
|---|---|---|---|---|
| Hill Ogre | 60 | 9 | plains, hills | boar-skull shoulder, studded club |
| Swamp Ogre | 70 | 7 | swamps | poison 4 s, glowing slime cauldron |
| Ogre Warlord | 140 | 13 | savanna, badlands (rare) | two heads, cleaver, no knockback |
| Forest Troll | 40 | 6 | forests, taiga | fast, slowly heals |
| Frost Troll | 65 | 9 | cold and frozen biomes | slowness 4 s, two-fisted slam |
| Bridge Troll | 100 | 11 | rivers, stony shores | glowing lantern, no knockback |

**Install:** open `dist/OgresAndTrolls.mcaddon` with Minecraft Bedrock 1.21+, then turn on both packs in a world. No experiments needed.
Test: `/summon ot:hill_ogre`, `ot:swamp_ogre`, `ot:ogre_warlord`, `ot:forest_troll`, `ot:frost_troll`, `ot:bridge_troll`, or use the spawn eggs.

- `models/<mob>/`: `.glb` (any 3D viewer or Blender, with idle/walk/attack clips), `.bbmodel` (Blockbench), and the raw `.geo.json`, `.animation.json`, `.png`.
- `viewer/`: interactive 3D page (serve the folder over HTTP).
- `previews/`: images.

**Status:** the packs pass `tools/validate.py`, and all models open in Blockbench with matching bounds. They have not been run in the game yet.

## Rebuild
```
python3 tools/build.py        # packs, .mcaddon, viewer data (needs numpy, pillow)
python3 tools/validate.py
THREE_JS=<three@0.128.0>/build/three.min.js BLOCKBENCH=<built blockbench repo> node tools/export.js   # models, previews, pack icon (needs playwright)
```
Run `build.py` again after `export.js` if the pack icon changed. Shapes and palettes are in `tools/mobs.py`; stats, spawns, loot, sounds and animations are in `tools/build.py`.
