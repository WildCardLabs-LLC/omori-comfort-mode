# Contributing

This is a CC0 public-domain project; you can do whatever you want with it without permission. If you'd like to contribute back, here are a few ways that would be especially welcome.

## Bug reports

Open an issue with:
- Your OS and game build version (Steam / GOG / itch.io)
- What you expected to see vs. what actually happened
- Any error output from `mac-install.py`

## New skins

Want to add a fifth skin? Easy:

1. Build a 32-sprite skin folder using the same structure as `skins/blank/` etc.
2. Either generate sprites programmatically (see `build-skins.py` for the pattern) or use `chaos-build.py` with a custom pool.
3. Submit a PR with the new skin in `skins/yourname/` and a brief note in the README's skin table.

If the new skin uses only original / CC0 / public-domain images, it can ship in the repo. If it uses copyrighted content, ship just the build script + `mod.json` and require users to supply their own source images.

## Chaos pool recipes

A `pool-recipe.yaml` format (planned for v1.1) will let users curate themed pools by URL + attribution. If you have a clean, well-attributed pool that's safe to share, a PR adding it to `pool-recipes/` would be welcome.

## Atlas decoding

The `Omori Title Screen.OMORI` plugin and OMORI's `.KEL` / `.PLUTO` data files use custom encryption distinct from `.rpgmvp`. If you have insight into those formats (or know of community tools that decode them), a docs PR or an issue with references would help future work.

## Coverage gaps

If you find a Hellmari sprite that this mod doesn't cover (i.e., you see unfiltered Hellmari content in-game), open an issue with the scene description and we'll trace it back to the sprite file.

## Code style

- Python 3.8+ compatible
- Pillow for image work
- Standard library otherwise (no scipy/numpy required at runtime; pure Python implementations preferred)
- Keep `mac-install.py` and `chaos-build.py` as standalone scripts — no package install, no native deps
