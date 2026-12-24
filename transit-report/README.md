# Transit Report patch

Source of `loadingmenu.swf` and `fadermenu.swf` in Hearthlight's patch for [Transit Report](https://github.com/JerKnuts/Transit-Report) 1.2.6 by JerKnuts, whose code is under the GPL 3.0 or later.

- `LoadingMenu.as`, `FaderMenu.as`: the scripts as they are in the patch, written out by JPEXS Free Flash Decompiler.
- `LoadingMenu.diff`: what changed from the original. `FaderMenu.as` is unchanged. In both movies, two calls in the game's `Shared.GlobalFunc` no longer force capitals.
- `pictures/`: the artwork in the movies, by character number. The fade screen uses 28519, 9000 and 94xx.

`menus/hl/loading3.py` makes the changes and `menus/badgein.py` puts in the badge.

The patch for OSF Settings changes two colours: the text fields `MenuLabelField` and `MenuBodyField` go from `FFFFFF` to `FFECD0`.
