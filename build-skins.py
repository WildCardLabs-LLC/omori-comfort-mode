#!/usr/bin/env python3
"""
Build the three static skins (blank / friendly / shitpost) from sources.

This reproduces the 32-PNG sprite folders for each skin from the original
source images. The Chaos skin has its own builder (chaos-build.py) because
it requires a user-supplied meme pool.

Usage:
    python3 build-skins.py [--peter-griffin-source PATH] [--output-base DIR]

The Shitpost skin requires a source PNG of Peter Griffin (fit-centered onto
each sprite slot). By default it looks for one at:
    ./assets/peter-griffin.png

If you don't have one, the Shitpost skin will skip building. Blank and
Friendly skins are fully self-contained — they use only programmatic
generation, no external image sources.

Requires: Python 3.8+, Pillow.
"""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

# ----- Sprite catalog -----
# Format: (relative path under skin/, (width, height), layout)
# Layout is "single" or ("grid", cols, rows)
# 93 total: 32 Hellmari + 60 Something rpgmvp + 1 Something JPG (special)
SPRITES = [
    # === HELLMARI: 32 sprites (original mod scope + extensions) ===
    ("img/pictures/blurry_mari.png", (2560, 480), "single"),
    ("img/pictures/fa_mirror_2.png", (1920, 1440), "single"),
    ("img/pictures/horror_mari.png", (174, 877), "single"),
    ("img/pictures/horror_mari_water.png", (174, 877), "single"),
    ("img/pictures/mari_mannequin_day.png", (640, 480), "single"),
    ("img/pictures/mari_mannequin_night.png", (640, 480), "single"),
    ("img/pictures/beforebed_mari.png", (1920, 1440), "single"),
    ("img/pictures/beforebed_spooks.png", (1920, 1440), "single"),
    ("img/pictures/bs_horror_mari.png", (640, 480), "single"),
    ("img/pictures/bs_mari_blur.png", (676, 815), "single"),
    ("img/pictures/bs_mari_mannequin.png", (676, 815), "single"),
    ("img/pictures/bs_mari_parallax.png", (676, 815), "single"),
    ("img/pictures/bs_mari_window.png", (676, 815), "single"),
    ("img/pictures/bs_mari_window_overlay.png", (676, 815), "single"),
    ("img/pictures/mari_window.png", (640, 480), "single"),
    ("img/pictures/mari_window_left.png", (670, 480), "single"),
    ("img/pictures/mari_window_right.png", (670, 480), "single"),
    ("img/pictures/horror_longsnout.png", (264, 492), "single"),
    ("img/pictures/fa_horror_2.png", (1920, 1440), "single"),
    ("img/pictures/family_photo_horror.png", (640, 480), "single"),
    ("img/pictures/family_photo_lighthouse_horror.png", (640, 480), "single"),
    ("img/pictures/mari_something_transform[3x2].png", (1920, 960), ("grid", 3, 2)),
    ("img/pictures/FA_Horror_2[3x2].png", (1920, 960), ("grid", 3, 2)),
    ("img/battlebacks1/battlebacks_bs_mari.png", (640, 480), "single"),
    ("img/battlebacks1/battlebacks_bs_mari_blur.png", (640, 480), "single"),
    ("img/characters/$bs_mari_hair.png", (90, 500), ("grid", 3, 4)),
    ("img/characters/[SF]MARI.png", (87, 31), "single"),
    ("img/characters/[SF]Mari_Coffin.png", (30, 51), "single"),
    ("img/characters/[SF]Hanging.png", (20, 115), "single"),
    ("img/animations/o_mannequin_mari.png", (960, 192), ("grid", 5, 1)),
    ("img/sv_actors/!battle_hanging.png", (2560, 480), "single"),
    ("img/enemies/!battle_hanging.png", (640, 480), "single"),
    ("img/characters/BS_mannequins.png", (384, 256), ("grid", 4, 2)),
    ("img/characters/BS_mannequins_2.png", (384, 256), ("grid", 4, 2)),
    ("img/characters/[SF]Mannequin.png", (72, 141), "single"),
    ("img/characters/[SF]Mannequin2.png", (72, 141), "single"),
    ("img/characters/[SF]Mannequin3.png", (72, 141), "single"),
    ("img/characters/[SF]Mannequin4.png", (72, 141), "single"),
    ("img/characters/[SF]Mannequin5.png", (72, 141), "single"),

    # === SOMETHING: 60 rpgmvp sprites (Comfort Mode addition) ===
    ("img/animations/e_attack_something.png", (960, 192), "single"),
    ("img/animations/e_attack_something_omori.png", (960, 384), "single"),
    ("img/animations/e_basil_something_attack_big.png", (3200, 960), "single"),
    ("img/animations/e_basil_something_attack_small.png", (960, 384), "single"),
    ("img/animations/e_engulf_omori_something.png", (967, 1920), "single"),
    ("img/animations/e_something_extra.png", (960, 576), "single"),
    ("img/battlebacks1/battleback_bs_something.png", (640, 480), "single"),
    ("img/characters/$BS_BASIL_SOMETHING.png", (480, 800), "single"),
    ("img/characters/$BS_BASIL_SOMETHING_2.png", (480, 800), "single"),
    ("img/characters/$BS_BASIL_SOMETHING_GROW.png", (1440, 896), "single"),
    ("img/characters/$BS_shadow_basil_something.png", (480, 1024), "single"),
    ("img/characters/$DW_BASIL_SOMETHING.png", (480, 1024), "single"),
    ("img/characters/$bs_en_something.png", (96, 256), "single"),
    ("img/characters/$bs_shadow.png", (90, 500), "single"),
    ("img/characters/[SF]bs_something_heads.png", (103, 292), "single"),
    ("img/characters/basilsomethinggrab.png", (1920, 1792), "single"),
    ("img/enemies/!battle_basil_something.png", (662, 496), "single"),
    ("img/enemies/!battle_something.png", (73, 233), "single"),
    ("img/enemies/!battle_something_cindi.png", (142, 265), "single"),
    ("img/enemies/!battle_something_dorothi.png", (262, 336), "single"),
    ("img/enemies/!battle_something_in_the_dark.png", (640, 480), "single"),
    ("img/enemies/!battle_something_in_the_walls.png", (640, 480), "single"),
    ("img/enemies/!battle_something_in_the_walls_spider.png", (88, 75), "single"),
    ("img/enemies/!battle_something_in_the_water_1.png", (640, 480), "single"),
    ("img/enemies/!battle_something_in_the_water_2.png", (640, 480), "single"),
    ("img/enemies/!battle_something_in_the_water_3.png", (640, 480), "single"),
    ("img/enemies/!battle_something_lilli.png", (192, 184), "single"),
    ("img/enemies/!battle_something_merci.png", (270, 402), "single"),
    ("img/enemies/!battle_something_salli.png", (60, 179), "single"),
    ("img/parallaxes/_!BG_BASILSOMETHING.png", (1280, 1280), "single"),
    ("img/pictures/basil_door_something.png", (122, 379), "single"),
    ("img/pictures/basil_something.png", (1920, 1440), "single"),
    ("img/pictures/basil_something_1.png", (640, 480), "single"),
    ("img/pictures/basil_something_2.png", (640, 480), "single"),
    ("img/pictures/basil_something_parallax.png", (1920, 480), "single"),
    ("img/pictures/before_neutral_something.png", (1920, 1440), "single"),
    ("img/pictures/hangman_something.png", (472, 1490), "single"),
    ("img/pictures/something_FearofSpiders.png", (1014, 970), "single"),
    ("img/pictures/something_FearofSpiders_Blurry.png", (1028, 985), "single"),
    ("img/pictures/something_attack[5x2].png", (3200, 960), ("grid", 5, 2)),
    ("img/pictures/something_border.png", (640, 526), "single"),
    ("img/pictures/something_border_fill.png", (640, 480), "single"),
    ("img/pictures/something_engulf_1.png", (640, 480), "single"),
    ("img/pictures/something_engulf_2.png", (640, 480), "single"),
    ("img/pictures/something_in_the_walls[4x1].png", (640, 461), ("grid", 4, 1)),
    ("img/pictures/something_inwater.png", (640, 480), "single"),
    ("img/sv_actors/!battle_basil_something.png", (2888, 1440), "single"),
    ("img/sv_actors/!battle_something.png", (300, 470), "single"),
    ("img/sv_actors/!battle_something_cindi.png", (568, 265), "single"),
    ("img/sv_actors/!battle_something_dorothi.png", (1048, 336), "single"),
    ("img/sv_actors/!battle_something_in_the_dark.png", (2560, 480), "single"),
    ("img/sv_actors/!battle_something_in_the_walls.png", (2560, 480), "single"),
    ("img/sv_actors/!battle_something_in_the_walls_spider.png", (264, 75), "single"),
    ("img/sv_actors/!battle_something_in_the_water_1.png", (2560, 480), "single"),
    ("img/sv_actors/!battle_something_in_the_water_2.png", (2560, 480), "single"),
    ("img/sv_actors/!battle_something_in_the_water_3.png", (2560, 480), "single"),
    ("img/sv_actors/!battle_something_lilli.png", (768, 184), "single"),
    ("img/sv_actors/!battle_something_merci.png", (1083, 402), "single"),
    ("img/sv_actors/!battle_something_salli.png", (240, 179), "single"),

    # === Special: 1 JPG file (Something content, non-encrypted in OMORI) ===
    # Stored as .jpg in the skin folder; mac-install.py copies it directly (no encryption)
    ("img/pictures/basil_something_3.jpg", (640, 480), "single"),
]

# OneLoader empty-directory conventions (added parallaxes since Something includes one)
ONELOADER_DIRS = ["audio", "data", "fonts", "languages", "maps", "movies", "olid", "plugins"]


# ----- Builders -----

def make_blank(w, h):
    """Fully transparent. Pure accessibility — Hellmari does not visually appear."""
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def make_smiley(w, h):
    """CC0 original smiley face — warm yellow circle with simple features."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    size = min(w, h)
    margin = max(2, size // 10)
    diameter = size - 2 * margin
    cx, cy = w // 2, h // 2

    d.ellipse(
        [cx - diameter // 2, cy - diameter // 2, cx + diameter // 2, cy + diameter // 2],
        fill=(255, 220, 100, 255), outline=(80, 60, 30, 255), width=max(1, diameter // 40),
    )
    if diameter >= 20:
        eye_r = max(2, diameter // 14)
        eye_dx = diameter // 5
        eye_dy = diameter // 8
        for dx in [-eye_dx, eye_dx]:
            d.ellipse(
                [cx + dx - eye_r, cy - eye_dy - eye_r, cx + dx + eye_r, cy - eye_dy + eye_r],
                fill=(40, 30, 20, 255),
            )
        smile_w = diameter // 2
        smile_h = diameter // 4
        d.arc(
            [cx - smile_w // 2, cy - smile_h // 4, cx + smile_w // 2, cy + 3 * smile_h // 4],
            start=20, end=160, fill=(40, 30, 20, 255), width=max(1, diameter // 25),
        )
    return img


def make_peter_griffin_builder(source_path):
    """Returns a builder that fit-centers Peter Griffin onto target dimensions."""
    if not source_path.exists():
        return None
    source = Image.open(source_path).convert("RGBA")

    def builder(w, h):
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sw, sh = source.size
        scale = min(w / sw, h / sh)
        nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
        scaled = source.resize((nw, nh), Image.LANCZOS)
        canvas.paste(scaled, ((w - nw) // 2, (h - nh) // 2), scaled)
        return canvas

    return builder


def render(builder, w, h, layout):
    """Apply a builder to either a single canvas or every cell of a sprite-sheet grid."""
    if layout == "single":
        return builder(w, h)
    _, cols, rows = layout
    cell_w, cell_h = w // cols, h // rows
    cell = builder(cell_w, cell_h)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for r in range(rows):
        for c in range(cols):
            canvas.paste(cell, (c * cell_w, r * cell_h), cell)
    return canvas


def write_manifest(out_dir, skin_id, name, description):
    """Write the OneLoader mod.json manifest."""
    manifest = {
        "id": skin_id,
        "name": name,
        "description": description,
        "version": "1.0",
        "manifestVersion": 1,
        "_flags": ["do_olid"],
        "image_deltas": [],
        "files": {
            "plugins": [],
            "assets": [rel for rel, _, _ in SPRITES],
            "files": [],
            "maps": [],
            "text": [],
            "data": [],
        },
        "$schema": "https://rph.space/oneloader.manifestv1.schema.json",
    }
    (out_dir / "mod.json").write_text(json.dumps(manifest, indent=2))


def build_skin(name, builder, out_dir, skin_id, display_name, description):
    """Build one complete skin folder: 93 sprite files + mod.json + OneLoader dirs."""
    print(f"Building skin: {name} → {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    for sub in ONELOADER_DIRS:
        (out_dir / sub).mkdir(exist_ok=True)

    for rel, (w, h), layout in SPRITES:
        img = render(builder, w, h, layout)
        path = out_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)

        # JPG files: OMORI doesn't encrypt these; ship as JPG (RGB, no alpha)
        if path.suffix.lower() == ".jpg":
            rgb_img = Image.new("RGB", img.size, (0, 0, 0))
            rgb_img.paste(img, (0, 0), img if img.mode == "RGBA" else None)
            rgb_img.save(path, "JPEG", quality=85)
        else:
            img.save(path, "PNG", optimize=True)

    write_manifest(out_dir, skin_id, display_name, description)
    total = sum(p.stat().st_size for p in (out_dir / "img").rglob("*"))
    print(f"  → {len(SPRITES)} sprites, {total:,} bytes")


def main():
    here = Path(__file__).parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--peter-griffin-source", type=Path,
                    default=here / "assets/peter-griffin.png",
                    help="Source PNG for the Shitpost skin (default: assets/peter-griffin.png)")
    ap.add_argument("--output-base", type=Path, default=here / "skins",
                    help="Base output directory (default: ./skins/)")
    args = ap.parse_args()

    build_skin(
        "blank", make_blank, args.output_base / "blank",
        "OmoriComfortMode_Blank",
        "OMORI Comfort Mode — Blank",
        "Comprehensive Hellmari + Something filter. Removes all disturbing imagery "
        "by replacing 93 sprites with transparent files. Scenes still play out but "
        "the horror visuals do not appear.",
    )
    build_skin(
        "friendly", make_smiley, args.output_base / "friendly",
        "OmoriComfortMode_Friendly",
        "OMORI Comfort Mode — Friendly",
        "Replaces all 93 Hellmari + Something sprites with a friendly smiley face. "
        "Accessibility-focused with a gentle visual replacement.",
    )

    pg_builder = make_peter_griffin_builder(args.peter_griffin_source)
    if pg_builder:
        build_skin(
            "shitpost", pg_builder, args.output_base / "shitpost",
            "OmoriComfortMode_Shitpost",
            "OMORI Comfort Mode — Shitpost",
            "Replaces all 93 Hellmari + Something sprites with Peter Griffin. "
            "Maximum tonal demolition; preserves comedy across both horror entities.",
        )
    else:
        print(f"Skipping Shitpost skin — no source PNG at {args.peter_griffin_source}")
        print("  Drop a Peter Griffin PNG there, or use --peter-griffin-source to point at one.")


if __name__ == "__main__":
    main()
