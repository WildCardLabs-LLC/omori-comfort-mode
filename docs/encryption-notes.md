# Encryption Notes: RPG Maker MV `.rpgmvp` Format

Technical reference for how OMORI's image assets are encrypted and how this mod's installer recovers the encryption key at runtime without embedding any OMORI-derived secrets in the distribution.

## TL;DR

OMORI uses the standard RPG Maker MV asset encryption: a single 16-byte XOR key applied to the first 16 bytes of each PNG file. This is broken by a textbook **known-plaintext attack** because every PNG file begins with the same 16-byte signature.

```python
PNG_SIG = bytes.fromhex("89504E470D0A1A0A0000000D49484452")
encrypted = open("any.rpgmvp", "rb").read()[16:32]
key = bytes(a ^ b for a, b in zip(encrypted, PNG_SIG))
```

This is not a critique of OMORI's developers — RPG Maker MV's encryption was designed as light asset obfuscation, not cryptographic protection. It does its intended job (discouraging casual asset extraction); it just doesn't survive directed attention.

## File format

Each `.rpgmvp` file has this structure:

```
Offset  Length  Content
------  ------  -----------------------------------------------------
0       16      RPGMV file header (fixed):
                "RPGMV" (5 bytes) + 0x00 0x00 0x00 0x03 0x01 (5 bytes) +
                0x00 × 6
16      16      Encrypted PNG header bytes (key XOR'd against
                the first 16 bytes of the original PNG)
32      N       Remaining PNG body, completely unmodified
```

In hex form, the file header for any `.rpgmvp` file is:

```
52 50 47 4D 56 00 00 00 00 03 01 00 00 00 00 00
```

This header is constant across all `.rpgmvp` files regardless of project — it identifies the file type to the RPG Maker MV runtime. The XOR layer only applies to the next 16 bytes.

## Why this is trivially breakable

Every valid PNG file in existence starts with the same 16-byte signature:

```
89 50 4E 47 0D 0A 1A 0A 00 00 00 0D 49 48 44 52
```

(8 bytes of PNG magic number + 4 bytes IHDR chunk length + 4 bytes IHDR chunk type identifier)

So for every `.rpgmvp` file:
- The encrypted bytes at offset 16–31 = `KEY ⊕ PNG_SIGNATURE`
- We know `PNG_SIGNATURE` (it's public, it's in the spec)
- Therefore `KEY = encrypted_bytes ⊕ PNG_SIGNATURE`

XOR is its own inverse, so this is a direct algebraic step. One file, 16 bytes, key recovered.

This is the same class of vulnerability that broke German military Enigma traffic in WWII — the British codebreakers at Bletchley Park exploited that German weather reports always ended with the same plaintext (`WETTER`), turning the encrypted output of those bytes into a key-recovery oracle. The German cipher was vastly more sophisticated than RPG Maker MV's XOR; the principle is identical.

## Validation

Run the recovery against multiple `.rpgmvp` files and confirm they all yield the same key:

```python
def recover_key(rpgmvp_path):
    with open(rpgmvp_path, "rb") as f:
        data = f.read(32)
    return bytes(a ^ b for a, b in zip(data[16:32], PNG_SIG))

keys = set()
for p in some_directory.glob("*.rpgmvp")[:5]:
    keys.add(recover_key(p))

assert len(keys) == 1, "Inconsistent keys — install may be modified"
```

For the Steam (PC) build of OMORI, all `.rpgmvp` files produce the same 16-byte key:

```
a7 d7 02 60 aa eb bc e7 4b bb ff 31 94 f2 b3 16
```

(Hex shown for documentation; the installer recovers this at runtime from the user's own installed game, never embedded in our distribution.)

## Encrypting and decrypting

To **decrypt** a `.rpgmvp` back to a normal PNG:

```python
def decrypt_rpgmvp(data, key):
    # Strip the 16-byte fixed header, XOR the next 16 bytes against key,
    # append the rest unchanged.
    return bytes(a ^ b for a, b in zip(data[16:32], key)) + data[32:]
```

To **encrypt** a PNG into `.rpgmvp` format for the engine to load:

```python
RPGMV_HEADER = bytes.fromhex("5250474D560000000003010000000000")

def encrypt_png(png_bytes, key):
    # Prepend fixed header, XOR first 16 bytes against key, append rest unchanged.
    return RPGMV_HEADER + bytes(a ^ b for a, b in zip(png_bytes[:16], key)) + png_bytes[16:]
```

## Why we don't embed the key in our distribution

Three reasons:

1. **Legal posture.** Embedding a key derived from OMORI's assets would be borderline redistribution of a cryptographic component of the game. Recovering it at install time from the user's own install is cleaner — we never ship anything derived from OMORI's data.
2. **Cross-version safety.** GOG, Switch, and pre-release builds of OMORI may use different keys. Recovering at install time means our installer works regardless of build version, as long as it's a valid OMORI install on the user's machine.
3. **Demonstrates the technique.** From a portfolio perspective, the recovery code is more interesting than a hardcoded constant.

## RPG Maker MV format references

- [PVGames RPG Maker MV Documentation — Encryption](https://forums.rpgmakerweb.com/index.php?threads/rpg-maker-mv-encryption.50571/)
- [Petschko/RPG-Maker-MV-Decrypter](https://github.com/Petschko/RPG-Maker-MV-Decrypter) — established community tool that uses the same technique
- [RPG Maker MV asset extension list](https://rpgmaker.fandom.com/wiki/RPG_Maker_MV) — `.rpgmvp` (images), `.rpgmvo` (audio), `.rpgmvm` (MIDI)

## What this does NOT cover

- **Audio encryption** (`.rpgmvo`) — same technique applies but with WAV/OGG magic numbers instead of PNG. Not needed for this mod.
- **OMORI's custom `.OMORI` plugin format** — distinct, non-XOR encryption used by OMORI's title screen, custom data files (`.KEL`, `.PLUTO`), and gameplay scripts. The standard `.rpgmvp` recovery technique does NOT work on these. Decoding them is a separate engineering project (noted in the project roadmap).
- **OMORI's custom data file formats** (`.KEL`, `.PLUTO`) — these replace RPG Maker MV's standard JSON data files with OMORI's own encrypted format. Out of scope for sprite replacement.
