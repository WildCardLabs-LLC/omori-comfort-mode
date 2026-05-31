# OMORI Comfort Mode

> A **comprehensive accessibility content filter** for OMORI. Removes both **Hellmari** AND **Something** imagery across the entire game while preserving game functionality and story.
>
> *Repository: [`omori-comfort-mode`](https://github.com/WildCardLabs-LLC/omori-comfort-mode)*

**By [Wild Card Labs](https://github.com/WildCardLabs-LLC)** · CC0 / public domain · v1.0

**Status:** Comprehensive coverage — **92 sprites** spanning both OMORI's horror entities, all routes, all major scenes
**Platforms:** Windows / Linux (via OneLoader), macOS (direct install, no loader required)
**Built on:** Fantasia's original [No More Hellmari](https://mods.one) mod (Dec 2023) — Hellmari concept and sprite art
**Related project:** [`omori-safe-mode`](https://github.com/WildCardLabs-LLC/omori-safe-mode) — narrower Hellmari-only scope (32 sprites) if you don't need Something coverage

---

## Comfort Mode vs Safe Mode

OMORI has two distinct horror entities — replacing only one leaves the other untouched. Choose whichever scope matches your accessibility needs:

| Aspect | OMORI Safe Mode | **OMORI Comfort Mode** |
|---|---|---|
| **Scope** | Hellmari only | Hellmari + Something |
| **Sprite count** | 32 | **92** |
| **Covers** | Photorealistic horror-Mari (faces, bodies, mannequin variants) | Everything Safe Mode covers, **plus**: the fear-vignette overlay that appears throughout the game, hanged-silhouette shadow figures, Basil's Something boss content, the something_in_the_walls/water/dark/walls_spider variants, Slime Girl Something boss forms, engulf cutscenes |
| **Best for** | Users bothered specifically by Hellmari faces but OK with abstract shadow horror | Users who want comprehensive horror-imagery accessibility — the cleanest experience for trauma-sensitive players |

---

## What this is

OMORI's horror imagery is designed to be effective. For players with trauma sensitivities — body horror, hanged-figure imagery, face distortion — many appearances are unavoidable on a normal playthrough.

The two horror entities OMORI uses:

- **Hellmari** — the photorealistic, faced horror-Mari (the one with rows of teeth, elongated necks, mannequin variants)
- **Something** — the abstract shadow figure with one vertical eye and Mari's hair drooping in a hanged posture. Appears as the fear vignette overlay throughout the game, as enemy sprites in Black Space, and in many cutscenes

Comfort Mode replaces all 92 wiki-documented Hellmari and Something sprites with the user's choice of:

| Skin | Replacement | Best for |
|---|---|---|
| **Blank** | Transparent PNGs | Pure accessibility — horror imagery does not visually appear |
| **Friendly** | Original CC0 smiley-face design | Gentle visual replacement |
| **Shitpost** | Peter Griffin (Fantasia's original art, extended to all 92 sprites) | Maximum tonal demolition |
| **Chaos** | Random assignment from a user-supplied meme pool | Maximum unpredictability — sprite sheets cycle through different memes per cell |

Scenes still occur; only the disturbing visual element is removed or replaced.

## Quick install

### Windows / Linux (OneLoader)

1. Install [OneLoader](https://github.com/rph/OneLoader) into your OMORI folder.
2. Drop the appropriate skin zip into `OMORI/www/mods/`.
3. Launch and toggle in the in-game mods menu.

### macOS (direct install, no loader)

OneLoader is Windows-focused; on Mac, mod ecosystems require a chain of patches (Snowp's Apple Silicon patcher, then 77Loader, then the mod) that's brittle and excludes many users. This project ships a **single-script Mac installer** that does the work directly:

```bash
python3 mac-install.py skins/blank        # install Blank skin
python3 mac-install.py skins/friendly     # install Friendly skin
python3 mac-install.py skins/shitpost     # install Shitpost skin
python3 mac-install.py --verify skins/blank   # dry-run check
python3 mac-install.py --restore          # revert to originals
```

The installer auto-detects your Steam install, recovers OMORI's encryption key from the existing assets, backs up each replaced file, and installs the chosen skin. No external dependencies beyond Python 3.8+ and Pillow.

## What's covered

92 sprites mapping to every Hellmari + Something appearance documented on the [OMORI Wiki](https://omori.fandom.com/wiki/HELLMARI):

- All three sprite families the wiki identifies as Hellmari: `horror_mari`, `bs_mari`, `mannequin_mari`
- Final battle Omori boss — phase 4 background, phase 5 blurry mannequins, ERASE attack animation (**original mod author noted these as unfixed**)
- Prologue bathroom mirror scene (**original mod author noted as unfixed**)
- Hikikomori-route Black Space 2: Sunny's bedroom facsimile, Corrupted Junkyard, Haunted Trees Hanging Maze
- Faraway-route horror: family photos, lighthouse, recital stage tiny-wandering Hellmari
- Before-bed animations (Mom's bed scene, conditional on WTF value)
- Mari→Something transformation animation
- Coffin staircase scene
- Mari's hanged-body sprites (battle SV, overworld, enemy slot)
- Window and door appearances throughout

Full mapping in [`docs/sprite-catalog.md`](docs/sprite-catalog.md).

---

# Technical overview

> *This section is for engineers and recruiters. If you just want to install the mod, you're done above.*

This is a reverse-engineering project that produced an accessibility tool. The interesting work isn't the sprite art — it's the asset pipeline.

## Architecture

```
┌──────────────────────────┐    ┌──────────────────────┐    ┌──────────────────────┐
│ Skin PNGs (per dimension)│ ─→ │ XOR encrypt (.rpgmvp)│ ─→ │ Drop into app.nw/img/│
│ blank / friendly / shitpost │    │ key from game's assets│    │ with backup-on-write │
└──────────────────────────┘    └──────────────────────┘    └──────────────────────┘
            ↑                              ↑
       Pillow render                  Known-plaintext attack
       (per-target dims +              on PNG signature
        sprite-sheet grid handling)
```

## The encryption format

OMORI's image assets are stored as `.rpgmvp` files — the standard RPG Maker MV format. Each file is structured:

```
[ 16 bytes "RPGMV" header (fixed, identifies file type) ]
[ 16 bytes (first 16 bytes of original PNG, XOR'd against key) ]
[ N bytes (remaining PNG bytes, unmodified) ]
```

The XOR key is a 16-byte per-project secret. The standard mod ecosystem (OneLoader, GOMORI, etc.) assumes you can ship raw PNGs and a runtime loader will encrypt them on demand. This requires a loader to be installed first — fine on Windows, fragile on macOS.

We took a different approach: **encrypt the sprites ourselves and drop them in directly.**

## Recovering the encryption key

The key isn't published. But it's recoverable in seconds via a known-plaintext attack:

```python
PNG_SIGNATURE = bytes.fromhex("89504E470D0A1A0A0000000D49484452")
# Every PNG starts with these exact 16 bytes.
# The .rpgmvp file XORs those bytes against the unknown key.
# Therefore: key = encrypted_header XOR PNG_SIGNATURE.

encrypted_header = open(any_rpgmvp_file, "rb").read()[16:32]
key = bytes(a ^ b for a, b in zip(encrypted_header, PNG_SIGNATURE))
```

Validation: we recover the key from 5 different .rpgmvp files and confirm they all produce the same 16 bytes (`a7d70260aaebbce74bbbff3194f2b316` on the Steam build). If they didn't match, the install would be assumed modified or non-standard.

## The atlas investigation (an instructive dead end)

OMORI uses sprite atlases — multiple sprites packed into a single texture, indexed by metadata files (`Atlas.yaml`, `battleATLAS.yaml`). Initial concern: are our loose-file replacements being **overridden** by atlas-packed versions at runtime?

Investigation:

1. Parse `Atlas.yaml` (1188 lines, mapping `img/pictures/<sprite>.png` → `(atlasName, sourceRect)`).
2. Search for any Hellmari-related sprite path (`horror_mari`, `bs_mari`, `mannequin_mari`, `hellmari`).
3. Result: **zero references** in any atlas metadata.

Conclusion: the atlas system carries UI, menus, photo albums, and tags — but **no Hellmari content is atlas-packed**. Our loose-file replacement has full coverage. (Bonus: this retroactively explains why the original mod's "couldn't figure out how" for the final battle background was misdiagnosed — the path `battlebacks1/battlebacks_bs_mari.rpgmvp` is a normal loose file, not in any atlas. Replacing it works.)

We also did a parallel investigation of the title screen atlas (`Omori_TitleScreen.rpgmvp`) by overlaying a test image at the documented sprite coordinates. The modified atlas did not propagate to the title screen render — suggesting OMORI's encrypted title-screen plugin (`Omori Title Screen.OMORI`, custom encryption distinct from .rpgmvp) embeds title sprites internally. We didn't pursue this further as it's not Hellmari-related; documented as future work.

## Sprite catalog construction

The original mod covered 6 sprites. To find the rest, we:

1. **Filesystem search** — listed all files in `img/{pictures,characters,battlebacks1,animations,sv_actors,enemies}/` matching `mari`, `hell`, `horror`, `spook`.
2. **Wiki cross-reference** — pulled the [HELLMARI](https://omori.fandom.com/wiki/HELLMARI) and [SOMETHING](https://omori.fandom.com/wiki/Something) wiki pages via archive.org and catalogued every documented appearance with its in-game location.
3. **Disambiguation** — filtered out false positives (`marina*` is a different character; `bullet_hell*` is an attack pattern; `DW_Mari_*_Hug` is normal-Mari and intentionally preserved).
4. **Layout detection** — identified sprite sheets via filename convention (`[3x2]` suffix) and folder convention (`sv_actors/` = side-view battle, `animations/` = effect frames).

Final: 92 sprites (32 Hellmari + 60 Something) with documented dimensions and layout types in [`docs/sprite-catalog.md`](docs/sprite-catalog.md). The wiki itself confirms the three canonical Hellmari filename prefixes: `horror_mari`, `bs_mari`, `mannequin_mari`.

## Dimension matching across heterogeneous sprite slots

Target sprites span an enormous range:

- Smallest: `characters/[SF]Hanging` at 20×115 pixels
- Largest: `pictures/fa_mirror_2` at 1920×1440 (~2.8 MP)
- Most unusual aspect ratios: `pictures/blurry_mari` at 2560×480 (5.33:1 ultra-wide)

Sprite sheets add another dimension — the `[3x2]` files are 6-frame animations, the SV battle sheets have multi-pose grids, and character sheets follow RPG Maker MV's standard 3×4 walk-cycle layout (`$` prefix).

Each replacement image is generated per-target via Pillow:

```python
def fit_centered(target_w, target_h):
    # Scale source proportionally, center on transparent canvas of target dims
    ...

def tile_grid(target_w, target_h, cols, rows):
    # Build single cell at cell-dimensions, tile across grid
    ...
```

This preserves the engine's expected dimensions exactly (avoiding crashes or rendering glitches) while ensuring each replacement renders as a discrete recognizable image rather than fragmented across cells.

## Cross-platform install architecture

The Mac installer (`mac-install.py`) handles:

- **Platform detection** — Steam install location varies (macOS uses `~/Library/Application Support/Steam/...`, Windows uses `C:\Program Files (x86)\Steam\...`, etc.) and inside the install, macOS wraps the game in `OMORI.app/Contents/Resources/app.nw/` while Windows uses a flat `www/` structure.
- **Key recovery** at runtime from the user's own installed copy — no need to embed any OMORI assets in our distribution.
- **Backup-on-write** — each replaced file gets a `.nmh-backup` sibling on first install; `--restore` walks backups and reverses.
- **Verify mode** (`--verify`) for dry-run validation against the user's install before any write.

## Project structure

```
.
├── mac-install.py              # Cross-platform installer (key recovery, encrypt, install)
├── build-skins.py              # Generate Blank/Friendly/Shitpost skin PNGs
├── chaos-build.py              # Generate Chaos skin from a meme pool (per-cell randomization)
├── generate-samples.py         # Create CC0 starter shapes for the chaos pool
├── skins/
│   ├── blank/                  # Transparent PNGs (CC0, original)
│   ├── friendly/               # Smiley-face PNGs (CC0, original design)
│   ├── shitpost/               # Peter Griffin PNGs (sourced from Fantasia's mod)
│   └── chaos/                  # Generated per-install; .gitignored
├── memes-pool-samples/         # 8 CC0 starter shapes for chaos mode
├── docs/
│   ├── sprite-catalog.md       # Full mapping of 92 sprites with dimensions + scene context
│   └── encryption-notes.md     # RPG Maker MV .rpgmvp format and key recovery
├── dist/                       # OneLoader-compatible zips for distribution
├── BLOG_POST.md                # Narrative writeup of the engineering story
├── LICENSE                     # CC0 for novel work; upstream rights preserved
└── README.md
```

## Chaos mode

The Chaos skin takes a user-supplied directory of images and randomly assigns them across all 92 Hellmari + Something sprite slots — with **per-cell randomization for sprite sheets**, so animations like the Mari→Something transformation literally cycle through different memes within a single playthrough.

The randomization runs at install time (mirroring OMORI's own [WTF value mechanic](https://omori.fandom.com/wiki/143) — rolled once, fixed until reroll). The runtime engine has no idea anything random is happening; each `.rpgmvp` file is still a single static image.

### Building a Chaos skin

```bash
# Use the bundled 8-image CC0 sample pool
python3 chaos-build.py memes-pool-samples/ --output skins/chaos/ --seed 42

# Or use your own pool of any size
python3 chaos-build.py ~/Pictures/my-memes/ --output skins/chaos/

# Aspect-ratio-aware matching (greedy Hungarian-style approximation):
python3 chaos-build.py ~/Pictures/my-memes/ --smart-fit

# Theme support — load only one subfolder of the pool:
python3 chaos-build.py memes-pool/ --theme cartoon

# Re-roll for new chaos (omit --seed to get a fresh random one):
python3 chaos-build.py memes-pool/ --output skins/chaos/
```

The chaos build:
- Detects 92 sprite slots, expands sprite sheets into individual cells (129 cells total)
- Samples without replacement if pool size ≥ cell count (every cell gets a unique meme)
- Cycles through shuffled pool if smaller (memes distribute evenly via shuffled cycling)
- Writes `chaos-manifest.json` documenting the assignment for reproducibility
- Then `mac-install.py skins/chaos/` installs it like any other skin

**The bundled sample pool** is 8 simple geometric shapes (smiley, heart, star, cloud, leaf, lightning, question mark, diamond) — all original CC0 work. They exist so Chaos mode works out of the box, but the experience is much better with a curated pool of 32+ images.

### Legal posture

We don't redistribute any copyrighted images in the Chaos skin. The bundled pool is CC0; users supply their own meme images. Chaos installs that include copyrighted content are the user's choice.

## Roadmap

- **Atlas decoding** — investigate the encrypted `Omori Title Screen.OMORI` plugin format for users who want to mod the title screen.
- **CLI tooling** — extract `rpgmvp-pack` / `rpgmvp-unpack` as a general RPG Maker MV utility for the broader modding community.
- **Community pool sharing** — curated `pool-recipe` YAML files (lists of image URLs + attribution) that users can download into their pool with a fetch command.

## Credits

- [**Fantasia**](https://mods.one) — Original *No More Hellmari* mod (Dec 2023). The sprite path conventions, mod manifest structure, and Peter Griffin source art come from her work. This release is a derivative with expanded coverage and a Mac-native install path.
- **OMORI Wiki** contributors — for the canonical Hellmari and SOMETHING documentation that informed the comprehensive sprite mapping.
- **OMOCAT** — for OMORI itself.

## License

The novel work in this repository (encryption pipeline, Mac installer, sprite catalog, Blank skin, Friendly skin design, documentation) is released under **CC0 — public domain**. Use it freely, fork it, fold it into other mods, redistribute, no attribution required (though appreciated).

Fantasia's original sprite art (used in the Shitpost skin) and Peter Griffin imagery retain their respective rights. The Shitpost skin is included for completeness and continuity with the upstream mod; users concerned about copyright should use Blank or Friendly.

OMORI is the intellectual property of OMOCAT. This mod does not redistribute OMORI assets; the encryption key used by the installer is recovered from the user's own installed copy at install time.

This project is not affiliated with or endorsed by OMOCAT, Fantasia, Fox/Family Guy, or anyone associated with any of the above.
