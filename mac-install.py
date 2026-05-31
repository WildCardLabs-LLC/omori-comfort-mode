#!/usr/bin/env python3
"""
OMORI Safe Mode
Mac direct installer (no OneLoader required)

Usage:
    python3 mac-install.py <skin-folder>      # install a skin
    python3 mac-install.py --restore          # restore from backup
    python3 mac-install.py --verify <folder>  # check installation without writing

Requires: Python 3.8+, Pillow (pip install Pillow)
"""

import sys
import os
import struct
import hashlib
import shutil
import io
from pathlib import Path

# ----- Configuration -----
PNG_SIGNATURE = bytes.fromhex("89504E470D0A1A0A0000000D49484452")
RPGMV_HEADER = bytes.fromhex("5250474D560000000003010000000000")
BACKUP_SUFFIX = ".osm-backup"

# Default Steam install paths
STEAM_PATHS = [
    Path.home() / "Library/Application Support/Steam/steamapps/common/OMORI",  # macOS
    Path.home() / ".steam/steam/steamapps/common/OMORI",                       # Linux
    Path("C:/Program Files (x86)/Steam/steamapps/common/OMORI"),               # Windows
]


def find_omori_install():
    """Locate the OMORI game folder. Returns Path to the app.nw folder."""
    for steam_path in STEAM_PATHS:
        if not steam_path.exists():
            continue
        # macOS: OMORI.app/Contents/Resources/app.nw/
        mac_app = steam_path / "OMORI.app/Contents/Resources/app.nw"
        if mac_app.exists():
            return mac_app
        # Windows/Linux: www/ folder directly under OMORI/
        win_app = steam_path / "www"
        if win_app.exists():
            return win_app
    return None


def recover_encryption_key(app_nw_path):
    """
    Recover the XOR encryption key by XORing the encrypted PNG header
    of any .rpgmvp file against the known PNG signature.
    """
    img_dir = app_nw_path / "img/pictures"
    if not img_dir.exists():
        raise RuntimeError(f"img/pictures not found at {img_dir}")

    samples = [p for p in img_dir.iterdir() if p.suffix == ".rpgmvp"]
    if not samples:
        raise RuntimeError("No .rpgmvp files found to recover key from")

    keys = set()
    for p in samples[:5]:
        data = p.read_bytes()
        if len(data) < 32:
            continue
        encrypted_header = data[16:32]
        key = bytes(a ^ b for a, b in zip(encrypted_header, PNG_SIGNATURE))
        keys.add(key)

    if len(keys) > 1:
        raise RuntimeError("Encryption key not consistent across files — game may be modified")
    if not keys:
        raise RuntimeError("Could not recover encryption key")
    return keys.pop()


def encrypt_png(png_bytes, key):
    """Encrypt raw PNG bytes into .rpgmvp format."""
    if len(png_bytes) < 16:
        raise ValueError("PNG file too small")
    xored = bytes(a ^ b for a, b in zip(png_bytes[:16], key))
    return RPGMV_HEADER + xored + png_bytes[16:]


def find_sprites(skin_folder):
    """Walk skin folder and yield (relative_img_path, absolute_path) for each PNG or JPG."""
    skin = Path(skin_folder).resolve()
    img_root = skin / "img"
    if not img_root.exists():
        raise RuntimeError(f"No img/ folder found in {skin}")
    for ext in ("*.png", "*.jpg"):
        for f in img_root.rglob(ext):
            rel = f.relative_to(skin)
            yield rel, f


def install(skin_folder):
    print(f"Installing skin: {skin_folder}")

    app_nw = find_omori_install()
    if not app_nw:
        print("ERROR: Could not find OMORI install. Edit STEAM_PATHS in this script.")
        sys.exit(1)
    print(f"  Found OMORI at: {app_nw}")

    print("  Recovering encryption key from your install...")
    key = recover_encryption_key(app_nw)
    print(f"  Key recovered (last 4 bytes: {key[-4:].hex()})")

    sprites = list(find_sprites(skin_folder))
    if not sprites:
        print("ERROR: No PNG or JPG sprites found in skin folder.")
        sys.exit(1)
    print(f"  {len(sprites)} sprites to install.")

    installed = 0
    backed_up = 0
    skipped = 0
    for rel_src, src_path in sprites:
        # PNG → encrypt and save as .rpgmvp. JPG → copy directly (OMORI doesn't encrypt JPGs).
        if rel_src.suffix.lower() == ".png":
            rel_target = rel_src.with_suffix(".rpgmvp")
        else:
            rel_target = rel_src  # .jpg stays .jpg

        target = app_nw / rel_target

        if not target.exists():
            print(f"    SKIP (target not in game): {rel_target}")
            skipped += 1
            continue

        # Back up original if no backup exists yet
        backup = target.with_suffix(target.suffix + BACKUP_SUFFIX)
        if not backup.exists():
            shutil.copy2(target, backup)
            backed_up += 1

        # Encrypt PNG → rpgmvp, or copy JPG directly
        if rel_src.suffix.lower() == ".png":
            png_bytes = src_path.read_bytes()
            encrypted = encrypt_png(png_bytes, key)
            target.write_bytes(encrypted)
        else:
            shutil.copy2(src_path, target)
        installed += 1

    print(f"\nDone. Installed {installed} sprites ({backed_up} fresh backups). Skipped {skipped}.")
    print(f"\nTo restore originals: python3 {Path(__file__).name} --restore")
    print(f"Backups have suffix '{BACKUP_SUFFIX}' next to each modified file.")


def restore():
    print("Restoring from backups...")
    app_nw = find_omori_install()
    if not app_nw:
        print("ERROR: Could not find OMORI install.")
        sys.exit(1)

    restored = 0
    for backup in (app_nw / "img").rglob(f"*{BACKUP_SUFFIX}"):
        original = backup.with_name(backup.name[:-len(BACKUP_SUFFIX)])
        shutil.copy2(backup, original)
        backup.unlink()
        restored += 1

    print(f"Done. Restored {restored} files from backup. Backups removed.")


def verify(skin_folder):
    """Check what would be installed without writing."""
    app_nw = find_omori_install()
    if not app_nw:
        print("ERROR: Could not find OMORI install.")
        sys.exit(1)

    sprites = list(find_sprites(skin_folder))
    print(f"Checking {len(sprites)} sprites against game install...")
    missing = []
    found = []
    for rel_src, _ in sprites:
        if rel_src.suffix.lower() == ".png":
            rel_target = rel_src.with_suffix(".rpgmvp")
        else:
            rel_target = rel_src
        target = app_nw / rel_target
        if target.exists():
            found.append(rel_target)
        else:
            missing.append(rel_target)

    print(f"  Targets present in game: {len(found)}")
    print(f"  Targets missing:         {len(missing)}")
    for m in missing:
        print(f"    - {m}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "--restore":
        restore()
    elif cmd == "--verify":
        if len(sys.argv) < 3:
            print("Usage: --verify <skin-folder>")
            sys.exit(1)
        verify(sys.argv[2])
    else:
        install(cmd)


if __name__ == "__main__":
    main()
