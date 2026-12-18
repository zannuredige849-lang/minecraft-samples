# Wendigo — Bedrock add-on (vanilla-plus mob)

A deer-skull forest stalker about 3.5 blocks tall, built from the 4-view reference sheet:
bleached skull with glowing cyan pupils, branching bark-to-ivory antlers with hanging moss,
hunched rib cage with a spiked spine, moss and charcoal-fur pauldrons, very long arms with
clawed hands, digitigrade legs on hooves.

![turnaround](previews/turnaround.png)

## Install
Open `dist/Wendigo.mcaddon` (double-click on Windows/mobile), then enable **both** packs
(Behavior + Resources) on a world. Test on a copy of a world you care about.
Spawn: `/summon wend:wendigo` or the **Spawn Wendigo** egg.

## What it does
| | |
|---|---|
| Health / damage | 60 HP, 7 damage + 3 s Slowness ("the chill") |
| Behaviour | slow quiet stroll (`wend:stalking`); on spotting a player or villager within 24 blocks it switches to a faster lope (`wend:hunting`), still slower than a sprinting player, so escape is possible |
| Spawns | at night / dark (light 0–7) on the surface in forest and taiga biomes, easy–hard, max 2 nearby |
| Drops | 1–3 bones, 0–2 rotten flesh, 0–1 moss block (+Looting) |
| Sounds | reuses vanilla warden/skeleton sounds re-pitched |
| Animations | idle breathing / head sway / finger twitch, digitigrade walk, two-claw swipe with jaw snap, head look-at |
| Glow | pupils rendered in a second, full-bright pass (same technique as the vanilla Creaking's eyes) |

## Files
```
packs/Wendigo_BP   entities/, spawn_rules/, loot_tables/, texts/
packs/Wendigo_RP   entity/, models/entity/wendigo.geo.json (148 cubes, 26 bones, box UV 128x128),
                   textures/entity/wendigo/{wendigo,wendigo_eyes}.png, animations/,
                   animation_controllers/, render_controllers/, sounds.json, texts/
tools/             generator: wendigo_model.py (geometry), texpaint.py (textures),
                   build.py (packs + previews + .mcaddon), validate.py, mcgeo.py (renderer)
```
Everything under `packs/`, `previews/` and `dist/` is generated: change `tools/*.py` and run

```
python3 tools/build.py && python3 tools/validate.py
```
(needs Python 3 with numpy and Pillow). The geometry also opens in Blockbench
(File > Open Model > `wendigo.geo.json`, then load the texture).

## Status
Static checks pass (`validate.py`: JSON, UUIDs, identifiers, bones, UVs, textures,
render/animation references). **Not yet tested in-game**: previews come from the built-in
software renderer. Playtest checklist:
- [ ] packs import without errors in the content log
- [ ] model and texture look like the previews; pupils glow in the dark
- [ ] walk / attack / look-at play in the right direction
- [ ] stalking → hunting speed switch, slowness on hit, natural spawning in forests at night
