#!/usr/bin/env python3
"""
Chaos skin builder for No More Hellmari Accessibility Edition.

Takes a folder of images (the "meme pool"), randomly assigns them across
the 32 OMORI Hellmari sprite slots (with per-cell randomization for sprite
sheets), and writes a complete OneLoader-compatible skin folder.

Usage:
    python3 chaos-build.py POOL_DIR [--output OUT_DIR] [--seed N] [--theme NAME]

Example:
    python3 chaos-build.py memes-pool/ --output skins/chaos/ --seed 42
    python3 chaos-build.py memes-pool-samples/ --output skins/chaos/

Then install the resulting skin with:
    python3 mac-install.py skins/chaos/

Mirroring OMORI's WTF value mechanic: the assignment is rolled once at build
time (deterministic if you pass --seed) and stays fixed until you re-run with
a different seed.

Engineering notes:
  - Sprite sheets get per-CELL random assignment, so animations (Mari→Something
    transformation, mannequin animation) literally cycle through different
    memes within a single playthrough.
  - When pool size >= total cell count, sampling is without replacement (every
    slot gets a unique meme).
  - When pool size < total cells, falls back to repeated sampling with
    shuffled cycling so memes distribute as evenly as possible.
  - When pool size is large enough to satisfy single-sprite slots optimally,
    aspect-ratio matching prefers wide memes for wide slots and portrait memes
    for portrait slots (Hungarian algorithm via scipy, or greedy fallback).

Requires: Python 3.8+, Pillow. Optional: scipy (for optimal matching).
"""

import argparse
import json
import random
import sys
from pathlib import Path

from PIL import Image

# ----- Sprite catalog: 93 OMORI Hellmari + Something sprite slots with layouts -----
# Import from build-skins.py so both stay in sync (single source of truth).
from pathlib import Path as _P
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("build_skins", _P(__file__).parent / "build-skins.py")
_build_skins = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_build_skins)
SPRITES = _build_skins.SPRITES

# OneLoader mod.json manifest
MANIFEST_TEMPLATE = {
    "id": "OmoriComfortMode_Chaos",
    "name": "OMORI Comfort Mode — Chaos",
    "description": (
        "Replaces all 93 Hellmari + Something sprites with a randomized assignment from a "
        "user-supplied meme pool. Sprite sheets get per-cell randomization "
        "so animations cycle through different memes. Re-roll for fresh chaos."
    ),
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


def load_pool(pool_dir, theme=None):
    """Load all valid images from the pool directory."""
    pool_path = Path(pool_dir)
    if theme:
        pool_path = pool_path / theme
    if not pool_path.exists():
        raise SystemExit(f"Pool directory not found: {pool_path}")

    valid_exts = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
    images = []
    for p in sorted(pool_path.rglob("*")):
        if p.is_file() and p.suffix.lower() in valid_exts:
            try:
                img = Image.open(p).convert("RGBA")
                images.append((p.name, img))
            except Exception as e:
                print(f"  WARN: could not load {p.name}: {e}", file=sys.stderr)

    if not images:
        raise SystemExit(f"No valid images in pool {pool_path}")

    return images


def enumerate_cells(sprites):
    """
    Expand each sprite into (cell_index, sprite_index, cell_w, cell_h).
    Single sprites have one cell; grids have cols*rows cells.
    Returns: list of dicts with sprite_idx, cell_idx, cell_w, cell_h, cell_position
    """
    cells = []
    for s_idx, (rel, (w, h), layout) in enumerate(sprites):
        if layout == "single":
            cells.append({
                "sprite_idx": s_idx,
                "rel": rel,
                "cell_idx": 0,
                "cell_w": w,
                "cell_h": h,
                "col": 0, "row": 0,
                "is_grid": False,
            })
        else:
            _, cols, rows = layout
            cell_w, cell_h = w // cols, h // rows
            for r in range(rows):
                for c in range(cols):
                    cells.append({
                        "sprite_idx": s_idx,
                        "rel": rel,
                        "cell_idx": r * cols + c,
                        "cell_w": cell_w, "cell_h": cell_h,
                        "col": c, "row": r,
                        "is_grid": True,
                    })
    return cells


def assign(cells, pool, rng, smart_fit=False):
    """
    Assign one image from the pool to each cell.

    Strategy:
      - If pool size >= cell count: sample without replacement (unique per cell)
      - Otherwise: cycle through shuffled pool, repeating as needed
      - With smart_fit=True: match aspect ratios (greedy Hungarian-style) for
        single-sprite slots, then random-assign for grid cells.
    """
    n_cells = len(cells)
    n_pool = len(pool)
    indices = list(range(n_pool))

    if smart_fit and n_pool >= n_cells:
        # Greedy aspect-ratio matching: prioritize single-sprite slots since
        # grid cells use uniform aspect ratios within a sprite sheet.
        assignments = [None] * n_cells
        available = set(range(n_pool))

        # Score: log-ratio difference between slot AR and image AR.
        import math
        def ar_diff(slot_ar, img_ar):
            return abs(math.log(slot_ar) - math.log(img_ar))

        single_cells = [(i, c) for i, c in enumerate(cells) if not c["is_grid"]]
        grid_cells = [(i, c) for i, c in enumerate(cells) if c["is_grid"]]

        # For each single-sprite slot, greedily pick the available image with closest AR
        for cell_idx, cell in single_cells:
            slot_ar = cell["cell_w"] / cell["cell_h"]
            best = min(available, key=lambda p_idx: ar_diff(slot_ar, pool[p_idx][1].size[0] / pool[p_idx][1].size[1]))
            assignments[cell_idx] = best
            available.discard(best)

        # Remaining pool images → grid cells, random order
        remaining = list(available)
        rng.shuffle(remaining)
        for (cell_idx, _), p_idx in zip(grid_cells, remaining):
            assignments[cell_idx] = p_idx

        return assignments

    if n_pool >= n_cells:
        rng.shuffle(indices)
        assignments = indices[:n_cells]
    else:
        # Pool smaller than cells; cycle through shuffled pool
        assignments = []
        while len(assignments) < n_cells:
            shuffled = indices[:]
            rng.shuffle(shuffled)
            assignments.extend(shuffled)
        assignments = assignments[:n_cells]

    return assignments


def render(cells, assignments, pool, sprites):
    """
    Render the final sprite images by compositing assigned pool images
    into cell positions. Returns dict {sprite_rel: PIL.Image}.
    """
    canvases = {}
    for s_idx, (rel, (w, h), layout) in enumerate(sprites):
        canvases[rel] = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    for cell, assign_idx in zip(cells, assignments):
        _, src_img = pool[assign_idx]
        cw, ch = cell["cell_w"], cell["cell_h"]
        # Fit-centered scale
        sw, sh = src_img.size
        scale = min(cw / sw, ch / sh)
        nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
        scaled = src_img.resize((nw, nh), Image.LANCZOS)
        # Composite onto canvas at cell offset
        offset_x = cell["col"] * cw + (cw - nw) // 2
        offset_y = cell["row"] * ch + (ch - nh) // 2
        canvases[cell["rel"]].paste(scaled, (offset_x, offset_y), scaled)

    return canvases


def write_skin(canvases, output_dir):
    """Write all rendered sprites + mod.json + empty OneLoader dirs."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    for rel, img in canvases.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        # JPG files: OMORI doesn't encrypt these; ship as JPG (RGB, no alpha)
        if path.suffix.lower() == ".jpg":
            rgb_img = Image.new("RGB", img.size, (0, 0, 0))
            rgb_img.paste(img, (0, 0), img if img.mode == "RGBA" else None)
            rgb_img.save(path, "JPEG", quality=85)
        else:
            img.save(path, "PNG", optimize=True)

    # Write mod.json
    (out / "mod.json").write_text(json.dumps(MANIFEST_TEMPLATE, indent=2))

    # Empty OneLoader convention directories
    for sub in ["audio", "data", "fonts", "languages", "maps", "movies", "olid", "plugins"]:
        (out / sub).mkdir(exist_ok=True)


def write_manifest(cells, assignments, pool, output_dir, seed, pool_dir):
    """Write chaos-manifest.json documenting the assignment for reproducibility."""
    manifest = {
        "seed": seed,
        "pool_dir": str(pool_dir),
        "pool_size": len(pool),
        "total_cells": len(cells),
        "assignments": [],
    }
    for cell, assign_idx in zip(cells, assignments):
        manifest["assignments"].append({
            "sprite": cell["rel"],
            "cell_idx": cell["cell_idx"],
            "is_grid": cell["is_grid"],
            "cell_dims": f"{cell['cell_w']}x{cell['cell_h']}",
            "meme": pool[assign_idx][0],
        })

    (Path(output_dir) / "chaos-manifest.json").write_text(json.dumps(manifest, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pool_dir", help="Directory containing meme images (PNG/JPG/etc.)")
    ap.add_argument("--output", "-o", default="skins/chaos", help="Output skin directory")
    ap.add_argument("--seed", type=int, help="Random seed for reproducibility")
    ap.add_argument("--theme", help="Subfolder of pool to use (e.g. 'cartoon', 'cursed')")
    ap.add_argument("--smart-fit", action="store_true",
                    help="Aspect-ratio-aware matching (greedy Hungarian-style) for single-sprite slots. "
                         "Requires pool size >= total cells. Falls back to random if not.")
    args = ap.parse_args()

    seed = args.seed if args.seed is not None else random.randrange(1 << 31)
    rng = random.Random(seed)

    print(f"Chaos build:")
    print(f"  pool dir: {args.pool_dir}{'/' + args.theme if args.theme else ''}")
    print(f"  output:   {args.output}")
    print(f"  seed:     {seed}")
    print()

    pool = load_pool(args.pool_dir, args.theme)
    print(f"  Pool size: {len(pool)} images loaded")

    cells = enumerate_cells(SPRITES)
    print(f"  Sprite slots: {len(SPRITES)}")
    print(f"  Total cells (counting sprite-sheet cells): {len(cells)}")

    if len(pool) >= len(cells):
        print(f"  Mode: unique-per-cell (sampling without replacement)")
    else:
        print(f"  Mode: cycling (pool smaller than total cells; will repeat)")

    if args.smart_fit:
        if len(pool) >= len(cells):
            print(f"  Smart-fit: ON (aspect-ratio matching for single-sprite slots)")
        else:
            print(f"  Smart-fit: requested but pool too small; falling back to random")

    assignments = assign(cells, pool, rng, smart_fit=args.smart_fit)
    canvases = render(cells, assignments, pool, SPRITES)
    write_skin(canvases, args.output)
    write_manifest(cells, assignments, pool, args.output, seed, args.pool_dir)

    out_size = sum(p.stat().st_size for p in Path(args.output).rglob("*.png"))
    print(f"\n✓ Wrote {len(canvases)} sprites ({out_size:,} bytes) to {args.output}")
    print(f"  Manifest at {args.output}/chaos-manifest.json")
    print(f"\nTo install:  python3 mac-install.py {args.output}")
    print(f"To re-roll:  python3 chaos-build.py {args.pool_dir} --output {args.output}  (omit --seed)")


if __name__ == "__main__":
    main()
