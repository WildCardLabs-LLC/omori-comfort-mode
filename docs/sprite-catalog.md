# Sprite Catalog

The complete mapping of 32 OMORI sprite files this mod replaces, with dimensions, sprite-sheet layouts, route relevance, and scene context.

## Methodology

This catalog was assembled by:

1. **Filesystem search** in the game's `app.nw/img/` tree for filenames matching `mari`, `hell`, `horror`, `spook`, and `hanging`.
2. **OMORI Wiki cross-reference** against the [HELLMARI](https://omori.fandom.com/wiki/HELLMARI) and [SOMETHING](https://omori.fandom.com/wiki/Something) pages, mapping each documented appearance to its corresponding file.
3. **Atlas-override elimination** by parsing `Atlas.yaml` and `battleATLAS.yaml/json` — confirmed zero Hellmari sprite references in any atlas metadata, so loose-file replacement has full coverage.
4. **Disambiguation** to exclude false positives:
   - `marina*` files (Marina the mermaid — different character)
   - `bullet_hell*` (attack pattern, not Hellmari)
   - `DW_Mari_*_Hug`, `MARI_Curtain`, `WS_Mari`, `SGL_*` (normal-Mari content, intentionally preserved)
   - `MainCharacter_Mari` (dialogue face portrait — replacing breaks all normal Mari scenes)

The wiki's own [HELLMARI trivia section](https://omori.fandom.com/wiki/HELLMARI#Trivia) confirms the three canonical filename prefixes: **"In the game's files, HELLMARI is referred as `horror_mari`, `bs_mari`, and `mannequin_mari`."** All three families are covered here.

## Coverage table

| Path | Dimensions | Layout | Route | Scene context |
|---|---|---|---|---|
| `img/pictures/blurry_mari.png` | 2560×480 | single | Both | Generic blur effect overlay |
| `img/pictures/fa_mirror_2.png` | 1920×1440 | single | Sunny (prologue) | Bathroom mirror scene after opening the door for Mari in prologue. **Original mod author noted this as unfixed ("Paint 3D issue")** |
| `img/pictures/horror_mari.png` | 174×877 | single | Both | Default red-colored Hellmari in Sunny's house and Red Space |
| `img/pictures/horror_mari_water.png` | 174×877 | single | Both | Water reflection variant |
| `img/pictures/mari_mannequin_day.png` | 640×480 | single | Both | Mannequin Hellmari, day variant. Neighborhood appearance |
| `img/pictures/mari_mannequin_night.png` | 640×480 | single | Both | Mannequin Hellmari, night variant |
| `img/pictures/beforebed_mari.png` | 1920×1440 | single | Hikikomori (door-opened) | Mom's bed apparition before sleeping. Triggers conditional on WTF value ≥ 6 + prologue door |
| `img/pictures/beforebed_spooks.png` | 1920×1440 | single | Hikikomori (door-opened) | Variant of the bed scene |
| `img/pictures/bs_horror_mari.png` | 640×480 | single | Hikikomori | Black Space 2 horror Mari, e.g., Corrupted Junkyard face |
| `img/pictures/bs_mari_blur.png` | 676×815 | single | Hikikomori | Black Space blur variant |
| `img/pictures/bs_mari_mannequin.png` | 676×815 | single | Hikikomori | Black Space mannequin variant |
| `img/pictures/bs_mari_parallax.png` | 676×815 | single | Hikikomori | Black Space parallax layer |
| `img/pictures/bs_mari_window.png` | 676×815 | single | Hikikomori | Window apparition in Black Space |
| `img/pictures/bs_mari_window_overlay.png` | 676×815 | single | Hikikomori | Overlay for the window scene |
| `img/pictures/mari_window.png` | 640×480 | single | Both | Generic window appearance |
| `img/pictures/mari_window_left.png` | 670×480 | single | Both | Left-side window variant |
| `img/pictures/mari_window_right.png` | 670×480 | single | Both | Right-side window variant |
| `img/pictures/horror_longsnout.png` | 264×492 | single | Both | Elongated-snout Hellmari variant |
| `img/pictures/fa_horror_2.png` | 1920×1440 | single | Sunny | Faraway horror full-frame |
| `img/pictures/family_photo_horror.png` | 640×480 | single | Both | Family photo with Hellmari overlay |
| `img/pictures/family_photo_lighthouse_horror.png` | 640×480 | single | Both | Lighthouse family photo variant |
| `img/pictures/mari_something_transform[3x2].png` | 1920×960 | grid 3×2 | Both | 6-frame Mari→Something transformation animation (coffin staircase, Truth segment) |
| `img/pictures/FA_Horror_2[3x2].png` | 1920×960 | grid 3×2 | Sunny | 6-frame Faraway horror animation |
| `img/battlebacks1/battlebacks_bs_mari.png` | 640×480 | single | Both | **Final Omori boss fight phase 4 background.** Original mod author noted as unfixed ("couldn't figure out how") |
| `img/battlebacks1/battlebacks_bs_mari_blur.png` | 640×480 | single | Both | **Final Omori boss fight phase 5 background** (blurry mannequins) |
| `img/characters/$bs_mari_hair.png` | 90×500 | grid 3×4 | Hikikomori | Black Space Mari hair sprite, character-sheet format |
| `img/characters/[SF]MARI.png` | 87×31 | single | Sunny | Small distant Mari wandering at recital stage during Truth segment |
| `img/characters/[SF]Mari_Coffin.png` | 30×51 | single | Both | Coffin scene staircase Mari |
| `img/characters/[SF]Hanging.png` | 20×115 | single | Both | Overworld hanged-Mari character sprite (Haunted Trees Hanging Maze) |
| `img/animations/o_mannequin_mari.png` | 960×192 | grid 5×1 | Both | 5-frame mannequin animation. Likely the ERASE attack from Omori boss phase 5 |
| `img/sv_actors/!battle_hanging.png` | 2560×480 | single | Both | Side-view battle sprite for hanged Mari (Boss Rush simulated Mari fight) |
| `img/enemies/!battle_hanging.png` | 640×480 | single | Both | Battle enemy sprite for hanged Mari |

## Layout legend

- **single** — The whole image is one sprite. Replace with one image at target dimensions.
- **grid N×M** — Sprite sheet of N columns × M rows. The game's engine slices the image into individual cells (each `width/N` × `height/M`) and treats each cell as one animation frame. Replacing such files with a single big image causes the engine to display sliced fragments instead of the full image. Correct approach: tile a cell-sized image across all cells (uniform), or assign different cell-sized images per cell (chaos mode).

## Route coverage summary

| Route | Forced exposures the mod covers |
|---|---|
| **Sunny (Faraway)** | Truth segment recital stage tiny-Mari, final battle phases 4–5 background, ERASE attack |
| **Sunny (door-opened prologue)** | Bathroom mirror scene, optional Mom's-bed apparition |
| **Sunny (Neutral ending — leave Basil)** | Additional Hellmari content tied to that branch |
| **Hikikomori** | Black Space 2 (Sunny's bedroom facsimile, Corrupted Junkyard, Hanging Maze), pre-bed animations, Mom's-bed apparition, stairs jumpscare |
| **Both routes** | All `horror_mari`, `mannequin_mari`, and shared sprite paths |

## Files explicitly NOT replaced

- `img/faces/MainCharacter_Mari.rpgmvp` — Mari's dialogue portrait. Replacing this would put a non-Mari face on every normal-Mari conversation, including the Headspace hug scenes and Truth segment reveals. Intentionally preserved.
- `img/characters/DW_Mari_*` — Dream World Mari (the ghost-sister Mari). Normal, kindly content.
- `img/characters/$MarinaBridge.rpgmvp`, `$MarinaTumor.rpgmvp`, etc. — Marina the mermaid character, unrelated to Hellmari.
- `img/animations/e_bullet_hell*.rpgmvp` — Bullet-hell attack pattern, not Hellmari.

## References

- [OMORI Wiki — HELLMARI](https://omori.fandom.com/wiki/HELLMARI)
- [OMORI Wiki — SOMETHING](https://omori.fandom.com/wiki/Something)
- [OMORI Wiki — WTF Value (143)](https://omori.fandom.com/wiki/143)
- [OMORI Modding Wiki](https://omori-modding.miraheze.org/)
- Fantasia's original *No More Hellmari* mod page on mods.one (the upstream this builds on)
