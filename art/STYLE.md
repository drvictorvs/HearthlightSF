# Icon and asset style

Read this before you make or change an icon, bar, badge or panel. It is meant to be enough on its own: open [the sheet of finished icons](../docs/icons.jpg) next, and a script only when you work on it. Keep it short. Replace a rule that has changed instead of adding to it, and leave the history to the commits.

## The look

Small castings from an old library with a modern outline: **coloured enamel or glass in a brass rim, on a thin dark bed**. Shapes are bold, chamfered and plain.

- **Made, not drawn.** Every visible material is modelled as a height field and lit in Blender. No gradients made in code, no flat shape in a new colour: those looked cheap and were redone.
- **Light** is in `forge.render` and the same for everything: a warm lamp from the upper left, a weak cool window from the right, a long soft highlight on edges. So never mirror a finished picture, and turn one only if its lit edge still faces up or left.
- **Outline:** a brass rim of 2 to 3 units (up to 5 on signs seen very small), then a near-black bed (`170d07`) that reaches 1.5 to 2.4 units further. The bed keeps an icon readable on parchment and on a bright sky. No glow and no drop shadow of its own.
- **Depth:** two to four layers. Bodies are low domes, and small parts sit on top with a dark seam around them.
- **Detail:** one idea per icon, two or three colours. It has to read at 20 pixels. Marbling vanishes at that size; colour, rim and outline carry it.
- **No dense repeated patterns:** no rows of beads, carved repeats, engine turning, dot grids or clusters of holes. They are unpleasant to look at. Two grooves do the work of a grid.

## Materials and what they mean

Use the names from `art/icons.py` and `art/markers.py`, not new colour values.

| Name | For |
|---|---|
| `'brass'` | Rims, fittings, frames, moving parts |
| `IVORY` | Bodies of things, letters and signs on a coloured ground |
| `AQUA` | Glass, windows, lenses, water, information, quests, your own people and ship, something added |
| `GARNET` | Danger, enemies, health, blood, "no", something removed |
| `MOSS` | "Yes", done, better, plants, treatment that helps |
| `AMBER` | Caution, available, fuel |
| `GOLD`, `TOPAZ` | Money, locks, stars, light |
| `AMETHYST`, `LAPIS`, `SAPPHIRE`, `RUBY` | Gems, and a further kind beside the colours above |
| `ROSE` | Organs |
| `'steel'` | Blades, barrels, tools, heavy metal |
| `'wood:7a3c18'`, `'leather:8a4a22'`, `'cloth:2f6f7c'` | Grips and handles, packs and straps, clothes |
| `EBONY`, `'dark'` | Openings, and signs on amber, gold or ivory |

A colour that comes from somewhere else, such as an item's, goes through `toned()` first.

Around the icons: panels are dark teal leather in walnut and brass (`panel`), rows are walnut (`plate`) or near-black wood (`dark`), and the chosen row is gilt vellum with dark letters (`choice`). Letters on dark ground are warm cream (`ffecd0`), never white. Bars are glass tubes in brass with a marbled liquid: cream for health and oxygen, blue for the jetpack's boost.

## Reuse before you make

Look on the sheet first. One concept has one picture in every menu. The folder is the heading on the sheet; the markers in `art/out/mk` only have numbers:

| Concept | Picture |
|---|---|
| Quest, place, own marker, enemy, ship on the map | `mk/2`, `mk/23`, `mk/45`, `mk/48`, `mk/32` |
| Mine and grenade on the HUD, calm and as a warning | `mk/1376`, `mk/1379` and `mk/1377`, `mk/1380` |
| Physical, energy and EM damage | `ic/signs/Physical`, `Energy`, `EM` |
| Resistances, hazards, afflictions, treatments | The HUD's cut stones. They are made from the game's shapes by `menus/hl/icons3.py`; get one with `stone()` in `menus/cardicons.py` |
| Legendary effects by rank, a mod | `ic/Star1` to `Star4`, `ic/Cog` |
| Caution, error | `ic/signs/Required`, `ic/signs/Error` |
| Oxygen | `ic/horizon/Tank`, not letters or lungs |
| Crew | `ic/ship/Crew`; the ivory one in `ic/injector` is for item lists |
| A skill | `ic/skills/<group>_<name>`, 82 of them, on a badge from `ic/badges/<group><rank>` |
| A faction, missions, activities in the quest log | `ic/factions/<name>`, also for the loading screen of Transit Report (`menus/coins.py`) |
| The chosen skill | `ic/plates/<group>`, rendered grey and dyed gold by `menus/plates.py` |
| Food and drink items | `ic/food/Item<FormID>`, 277 of them, not on the sheet |

`horizon-ui/signs.py` is the longest list of which picture stands for what, with sizes.

## Make a new one

1. Set up once: the `pip install` line in the README, `./workspace.sh`, then `cd /work/art && python3 standins.py`. The stand-in textures are fine for icons: a test render could hardly be told from the finished one. Panels and frames need the real photos.
2. Draw it in `art/icons.py` in a square of 76 units with the middle at (0,0), and stay within about 31 units of it. Most are one `put(...)`, from the bottom layer up:

   ```python
   Pill2=put((rr(-28,-12,56,24,12),IVORY,dict(rim=2.2,rad=10,h=.6)),        # outline, material, options
             (rr(-4,-12,8,24,.6),GARNET,dict(base=4.4,rim=1.6,rad=5,h=.5,hot=1.2)),seed=130)
   ```

   `rim` is the width of the brass, `rad` and `h` the dome's width and height, `base` the level it starts at, `hot` its brightness (1 to 1.3). Outlines: `rr`, `oval`, `poly_`, `line`, `path`, `hoop`, joined with `both`, `mirror`, `at`. `Heart`, `Tank`, `Cargo` and `Eye` are good models to copy.
3. Add it to the dictionary of its group: `HORIZON` for general signs, `SHIP`, `SORTS` or `CARD` for those menus.
4. Render: `python3 icons.py Name 16` for a look (two take about 20 seconds), `64` for the final one. All names in one call must be from one dictionary. The preview is `/work/tmp/icons.png`.
5. Copy the `.npz` from `/work/art/out/ic/...` to the same place in the repository. Edit scripts in the repository and run `workspace.sh` again, because it overwrites `/work`.
6. Judge it beside its neighbours at its real size, then enlarged: `python3 art/catalogue.py out.png ic/horizon/Name ic/horizon/Heart ic/Cog px=24`. Try `ground=d9b67c` too if it can lie on a chosen row.
7. Renew the sheet: `python3 art/catalogue.py docs/icons.jpg`.

Skills and factions are in `art/skills.py`, with their own commands at the top. Their square is larger, 84 units: stay within 28 to the sides and 35 up and down. Hands, faces and animals, which plain outlines can't give, take their contours from the game's symbol (`art/trace.py`) and are then layered and modelled like the rest.

Icons made from somebody's flat outline (weapons, powers, StarUI Injector's) come from `menus/icons.py`: `flat()` for signs, `casting()` for weapons, `medallion()` for powers. A new icon class in StarUI Injector stays flat until it has a picture there; the count in `menus/iconsin.py` has to follow.

## Put it into a menu

| Where | Script |
|---|---|
| Favorites, research, HUD | `menus/iconsin.py` |
| Item card | `menus/cardicons.py` |
| Inventory categories | `menus/sorticons.py` |
| Afflictions and hazards | `menus/conditions.py` |
| Ship screen | `menus/shipmenu.py` |
| Skills and quest emblems, in every menu that shows them | `menus/skillicons.py` |
| The chosen skill, in the three skill menus | `menus/plates.py` |
| Inventory menus with the earlier, flat category icons | `menus/flatsorts.py` |
| Horizon UI | `horizon-ui/signs.py` |
| Small icons behind item names (font characters) | `menus/font/marks.py`, `boxes.py` |
| HUD markers | `art/markers.py`, `menus/hl/markers3.py` |

`menus/build.sh` has the order of the steps.

- Save a picture at about 2 pixels per menu unit at the size it is seen. Much larger ones shimmer at 1440p.
- Change `_lrg` (large text) and the patches' copies of the menu as well.
- **The game can crash** on a picture without a tint, under a nine-slice grid or under a mask in the 3D parts of the HUD. Run `safe.py`, then `drawcheck.py`: it has to print `pictures of ours that could crash: 0`.
- Keep the one child in each place for all states (`steady.py`). Before laying art over something, check whether a script moves, stretches or colours it.
- Never stretch a framed picture: cut it to size, or make one per size.
- Look at it on the bench (`bench/`) in every state. The bench isn't the game, so say which of the two you checked.

## Decisions that stand

- New pictures in place of the game's flat signs, not the old shapes recoloured. But reuse one that exists.
- An icon keeps its own colours. Rarity, accent or selection colours the row and its letters, not the icon.
- Effect icons behind a name are no taller than a capital, sit in equal boxes with equal gaps, and never compete with the item's own icon.
- HUD icons beside text that are one colour, such as the weapon on the health panel, take the colour and shadow of that text, not white.
- **Ship screen:** power is plain flat rectangles with the colour, shading and material of gold, without frames or wires and not shaped like ingots. Added is aqua, removed garnet, unpowered lead, missing a dark hollow. The chosen system is brighter gold with a soft glow and a gold plate under its name. The bar is shaded as if lying and seen from a little above: a bright upper third, a thin line of light at the edge, and a darker front below it, not one smooth gradient. All are one grey `Bar`, dyed by `METAL` in `art/icons.py`. "Ship Overview" is a plain centred header like "Ship systems", with no strip behind it.
- **Skills:** one picture for a skill, the same at every rank, with the idea of the game's symbol so that it is recognised. The badge has the group's shape (shield, coffin, oval, hexagon, tall hexagon) and colour (Combat garnet, Physical green, Science blue, Social gold, Technology violet), and it shows the rank: the ground gets lighter and the rim goes from bronze to gold, rank 3 has a second line, rank 4 a stone at the top. Not learned is a casting of lead on dark leather, dimmed if it can't be learned yet.
- **The chosen skill** lies on a larger piece of gold in the shape of its badge, nothing else: no square tile, no glow.
- **Quest emblems** keep the faction's own device, all of it (Constellation has eight stars), its colours and nearly its outline. A faction's colours are part of its design: compare the finished render with the game's emblem side by side. The light here is warm and pulls blues to green and white to cream, so give cool colours more blue than they should have in the end. United Colonies is slate, steel blue, ice blue and white, with silver lines inside and brass only at the edge. Constellation is deep navy (the game's 2a4d7b) with white stars in silver lines, and the planet below is red, off to the left in an orange crescent under a gold line.
- **Look for dyes:** the game paints some signs over in one colour where a menu places them, which only works with gaps in the sign. Before a flat sign gets a ground, look for a colour record on it in every menu (`menus/undye.py` removes two), and try every kind of entry on the bench, not only the usual ones.
- **New icons are a choice:** in the installer the modeled ones are picked from the start, and the earlier ones stay available. Only the coloured set is ours: other menus dye the plain one.
- Ornament stays calm: no leaves, scrolls or vines. No text on a border.
- "New" in the inventory is the open crate; a red "!" read as a warning.
- Labels on small items get dark signs, and long thin weapons are drawn stouter. Pale or thin ones vanished.
- Flat on purpose: the minimalistic HUD (brass lines, cream bars, see-through dark), key caps, crosshairs, and window controls such as arrows, pins and ticks on buttons.
