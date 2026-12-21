# Handoff: Ogres & Trolls

## Request (user's words)
"Make for Addon ogres and troll. With any different details in design. 4-6 of color differences per face or material. Vanilla plus. And send me 3D models. Show me"

## State
All six mobs, animations, packs, `.mcaddon`, models (GLB, bbmodel, geo), previews and the 3D page are built; see README.md for commands.
Everything outside `tools/` and `viewer/index.html` is generated.

## Open
- Not tested in the game. Check: spawn eggs, walk speed vs foot sliding, attack timing, glow parts (lantern, slime), sounds, natural spawns.
- Stats and abilities (poison, slowness, regeneration) were chosen without asking the user.

## Conventions
- File coords: 16 units = 1 block, front = -Z, mob's right = -X.
- Blockbench frame: x = -x_file, rotation = Rz(rz) Ry(-ry) Rx(-rx); three.js: `rotation.set(-rx,-ry,rz,'ZYX')`.
- Box UV columns: mob's right, front, mob's left, back; up/down above. Negative X raises limbs forward, positive X leans the torso forward.
