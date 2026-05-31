# Changelog

All notable changes to this project will be documented in this file.

## [1.0] — Initial release

### Added

- **Comprehensive sprite coverage** — 32 Hellmari sprite replacements across both routes, mapped to every appearance documented on the OMORI Wiki.
- **Four skin variants:**
  - Blank (transparent PNGs — pure accessibility)
  - Friendly (original CC0 smiley-face design)
  - Shitpost (Peter Griffin, sourced from Fantasia's original mod)
  - Chaos (random assignment from user-supplied meme pool, with per-cell randomization for sprite sheets)
- **Cross-platform installer** (`mac-install.py`) with auto-detection of Steam install paths on macOS, Linux, and Windows.
- **Encryption key recovery at runtime** via known-plaintext attack on the PNG signature — no OMORI assets bundled in this distribution.
- **Backup-on-write and restore** support — every replaced file gets a `.nmh-backup` sibling; `--restore` reverses.
- **Verify mode** (`--verify`) for dry-run validation before any write.
- **Mac-native install path** that bypasses OneLoader / 77Loader / Snowp's Apple Silicon patcher entirely — works on stock Steam OMORI installs.

### Fixed (compared to upstream Fantasia's *No More Hellmari*)

- **Final Omori boss fight backgrounds** (phase 4 close-up, phase 5 blurry mannequins) — original mod author publicly noted these as unfixed.
- **Prologue bathroom mirror scene** (`fa_mirror_2`) — original mod author publicly noted as unfixed ("Paint 3D issue").
- **Hikikomori-route Black Space 2 content** — Sunny's bedroom facsimile, Corrupted Junkyard, Haunted Trees Hanging Maze.
- **Mari's hanged-body sprites** — battle (sv_actors + enemies) + overworld character sprite, all three replaced.

### Engineering details

- Atlas-override risk eliminated via metadata analysis (`Atlas.yaml`, `battleATLAS.yaml/json` — zero Hellmari references).
- Per-cell randomization on sprite-sheet replacements (Chaos mode): 6-frame transformation animation cycles through 6 different memes.
- Aspect-ratio-aware matching (greedy Hungarian-style approximation) in Chaos mode when pool size ≥ slot count.
- Seed reproducibility (`--seed N`) for shareable Chaos installs.
- Reproducible static-skin generation (`build-skins.py` produces byte-identical output across runs).

### Documentation

- `README.md` — user-facing install instructions + engineering-portfolio technical overview.
- `BLOG_POST.md` — narrative writeup of the reverse-engineering investigation.
- `docs/sprite-catalog.md` — complete sprite catalog with dimensions, layouts, route relevance, and scene context.
- `docs/encryption-notes.md` — RPG Maker MV `.rpgmvp` format breakdown and key recovery methodology.
