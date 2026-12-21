# Handoff: Ogres & Trolls (work in progress)

## Request (user's words)
"Make for Addon ogres and troll. With any different details in design. 4-6 of color differences per face or material. Vanilla plus. And send me 3D models. Show me"

## Done
- `tools/core.py`: rig DSL, box-UV packer, painter (4-6 tone ramps), Bedrock geo export.
- `tools/mobs.py`: six designs: hill_ogre, swamp_ogre, ogre_warlord (two heads), forest_troll, frost_troll, bridge_troll. 68-83 cubes each.
- `tools/dump.py <dir>`: writes geo.json + png per mob and prints stats.
- The generator runs and exports all six. Nothing has been rendered or looked at yet, neither in Blockbench nor in the game.

## Known problems
- Parts below y=0 in the rest pose: frost_troll -6.1 (knuckles/claws), swamp_ogre -3.2, forest_troll -3.0, bridge_troll -1.3.
- A few faces of 20+ px report only 2 tones; not investigated.
- `hand()` has a leftover unused variable; forest_troll `stone` ramp has an odd `.replace()` to clean up.

## Remaining
1. Render each mob from several angles, look, fix shapes/textures.
2. Check in a locally built Blockbench (blockbench repo: `npm ci --ignore-scripts`, `node build.js --target=web`, open with Playwright).
3. Animations (idle, walk, attack, look_at_target; ogre_warlord has head and head2), controllers.
4. BP/RP: entities, spawn rules, loot, sounds, lang (en/ru), manifests with fresh UUIDs, `.mcaddon`.
   Ideas, not agreed with the user: swamp ogre poison, warlord knockback, forest troll regeneration, frost troll slowness, bridge troll petrified by day.
5. Validator, including the 4-6 colours rule.
6. Deliver: `.geo.json`/`.bbmodel`/GLB files, preview images, an interactive 3D viewer page (three.js), `.mcaddon`, README.

## Conventions
- File coords: 16 units = 1 block, front = -Z, mob's right = -X.
- Blockbench frame: x = -x_file, rotation = Rz(rz) Ry(-ry) Rx(-rx); three.js: `rotation.set(-rx,-ry,rz,'ZYX')`.
- Box UV columns: mob's right, front, mob's left, back; up/down above. Negative X raises limbs forward, positive X leans the torso forward.
- Reusable reference: `wendigo/` on branch `claude/zealous-mendel-frwus8` (packs, build.py, validate.py).
