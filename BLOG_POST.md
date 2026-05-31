# Reverse-engineering OMORI's asset encryption to build an accessibility patch

*How a known-plaintext attack on a XOR cipher made a beloved game playable for trauma-sensitive players.*

---

OMORI is a deeply important game. It's also, in places, a deeply disturbing one — the disturbing parts being intentional, in service of its themes about repression and trauma. For some players, those intentional parts are exactly the wall that prevents them from experiencing the rest. Specifically: Hellmari, the horror-distorted version of a beloved character that appears at several unavoidable points in the game.

A mod called *No More Hellmari* existed already. It replaced the disturbing sprites with Peter Griffin from Family Guy — pure shitpost energy, but also a real accessibility tool. The problem: it covered six sprites, missed about twenty more, and was Windows-only. Its author had publicly noted two specific scenes they "couldn't figure out how to replace," including the final battle background — which is unavoidable on every route.

I wanted to play the game. I'm on Mac. The existing mod ecosystem assumed I had a Windows machine, an Apple Silicon patcher applied, and the brittle 77Loader installed on top of it. None of which I had.

So I went looking for a different path.

## The wall: encrypted assets

OMORI is built on RPG Maker MV, an engine that ships a standard asset encryption layer. Every image in the game is a `.rpgmvp` file:

```
[ 16 bytes  "RPGMV" file-type header ]
[ 16 bytes  encrypted PNG header     ]   ← XOR'd against a per-project key
[ N  bytes  unmodified PNG body      ]
```

The "encryption" is a XOR of the first 16 bytes of the PNG against a fixed 16-byte secret. After that, the rest of the PNG file is stored unmodified. It's the kind of protection that's just enough to discourage casual asset extraction, not enough to stop anyone who's paying attention.

The standard modding ecosystem (OneLoader, GOMORI) sidesteps this entirely by running a JavaScript hook at game load that decrypts assets on demand. Drop a raw PNG into a `mods/` folder, the loader feeds it to the engine, the engine never sees the encryption layer. Works great — on Windows.

The Mac equivalent is 77Loader, which requires you to first patch your nwjs runtime from x86_64 (Rosetta) to native ARM64 via Snowp's patcher, then install 77Loader, then install the mod. Three layers of patching to a game that already runs fine via Rosetta. Each layer is a potential failure point. It's a lot of ask for a content filter.

What if we just encrypted the replacement sprites ourselves and dropped them in directly?

## Recovering the key

The encryption key isn't published anywhere. It's a 16-byte secret OMORI's developers picked at project creation and embedded in their build pipeline. But it has a glaring weakness: **every PNG file starts with the exact same 16-byte signature.**

```
89 50 4E 47 0D 0A 1A 0A 00 00 00 0D 49 48 44 52
```

That's not a hash, it's literally the magic number that identifies a file as a PNG. The XOR'd header bytes in every `.rpgmvp` file equal `key XOR PNG_signature`. We have the encrypted version (read from any `.rpgmvp` file). We have the plaintext (it's the PNG signature). The key is the XOR of those two values.

```python
PNG_SIGNATURE = bytes.fromhex("89504E470D0A1A0A0000000D49484452")
encrypted_header = Path("any_file.rpgmvp").read_bytes()[16:32]
key = bytes(a ^ b for a, b in zip(encrypted_header, PNG_SIGNATURE))
```

This is the textbook known-plaintext attack. It's the same vulnerability that broke the German military's Enigma machine when British codebreakers realized weather reports always ended with `WETTER`. Five lines of Python, six seconds to run, key recovered.

To validate, I ran the recovery against five different `.rpgmvp` files and confirmed they all produced identical keys. If they hadn't, it would have meant the game's encryption wasn't actually fixed across files (or the install was modified). They matched. The Steam build of OMORI uses the same 16-byte key for every asset.

## The atlas detour

With the key in hand, I had a path. Encrypt my replacement PNG, drop it in place of the original `.rpgmvp` file, and the game would load my version transparently.

I started building the comprehensive sprite catalog. The OMORI Wiki documents every appearance of Hellmari (and the related "SOMETHING" horror entity), often with helpful filename hints. By cross-referencing wiki documentation against `find img/ -iname "*mari*" -o -iname "*horror*"`, I built up a list of 32 sprites — six times what the original mod covered. (A follow-up project — Comfort Mode — later extended this to 92, adding the related SOMETHING horror entity that the original Hellmari mod didn't address.)

I encrypted my Peter Griffin replacements, dropped them in, did a hash-check to confirm the writes succeeded. Done?

Not quite. OMORI also uses **sprite atlases** — multiple sprites packed into a single texture with metadata mapping `(atlas, x, y, width, height)` to logical sprite names. Atlases are a performance optimization: instead of loading 100 small files, you load one big texture and the engine slices coordinates out of it. If the game serves my "horror_mari" sprite from an atlas instead of the loose file, my loose-file replacement does nothing.

I needed to find out.

The atlas metadata files (`Atlas.yaml`, `battleATLAS.yaml`, etc.) are unencrypted YAML/JSON files in the game install. I parsed them looking for any reference to a Hellmari sprite path:

```bash
grep -rE "horror_mari|bs_mari|mannequin_mari|hellmari" img/atlases/*.yaml *.json
```

Zero matches. Across 1188 lines of `Atlas.yaml` and the battle metadata, **no Hellmari sprite is atlas-packed**. The atlases carry UI elements, menus, photo albums, character tags — but every Hellmari sprite is served as a loose file. My loose-file replacement had full coverage.

This also retroactively explained why the original mod author had failed to replace the final battle background. They had assumed it was atlas-served and gave up. It isn't. It's a normal loose file at `img/battlebacks1/battlebacks_bs_mari.rpgmvp`. Encrypting and replacing it works.

(I did follow the atlas thread for a separate experiment: replacing a region of the title screen's atlas as a way to visually verify the install pipeline. That experiment didn't propagate to the rendered title — strongly suggesting OMORI's title screen plugin embeds its sprites internally rather than reading from the atlas file. The plugin uses a custom encryption format distinct from `.rpgmvp` and decoding it would be a separate project. Worth noting in the roadmap; not blocking for accessibility.)

## Verifying the pipeline visually

Hash checks are cheap and they confirm bytes-on-disk match expected output. They don't confirm the engine actually renders them. For peace of mind, I needed a visual test.

I needed a sprite that:
1. Definitely renders on every launch
2. Isn't an atlas-served sprite (would confound the test)
3. Has zero gameplay impact if it's wrong

The OMOCAT splash logo — the studio logo that flashes for two seconds at game launch — is perfect. It's loaded via the standard Galv splash plugin (a popular community plugin), read directly from `img/system/splashGalv.rpgmvp` as a single loose file. No atlas, no custom plugin embedding, no gameplay coupling.

I encrypted a Peter Griffin face at the correct dimensions, dropped it in place of the OMOCAT logo, and launched. The studio logo on game start was Peter Griffin's face. Pipeline confirmed end-to-end.

## The Mac install path

The remaining engineering challenge was making this usable for people who aren't me. The Mac path looks like:

```python
def find_omori_install():
    """Locate the OMORI game folder. Returns Path to the app.nw folder."""
    for steam_path in STEAM_PATHS:
        # macOS: OMORI.app/Contents/Resources/app.nw/
        mac_app = steam_path / "OMORI.app/Contents/Resources/app.nw"
        if mac_app.exists():
            return mac_app
        # Windows/Linux: www/ folder directly under OMORI/
        win_app = steam_path / "www"
        if win_app.exists():
            return win_app
```

The installer handles:
- **Auto-detection** of Steam install paths across macOS, Linux, Windows
- **Runtime key recovery** from the user's own install (so we never embed any OMORI assets in our distribution — important for the legal posture)
- **Backup-on-write** so every replaced file gets a `.nmh-backup` sibling, restorable with `--restore`
- **Verify mode** for dry-run validation against the user's install before any byte is written

The whole thing is one Python file. No package install, no native dependencies beyond Pillow. Single command:

```bash
python3 mac-install.py skins/blank
```

That's the difference between this and the existing Mac modding path. Instead of three layers of patches and an undocumented compatibility matrix, it's one script that runs against the stock Steam install.

## Why "accessibility"

The original mod is framed as a shitpost — replace scary lady with cartoon character, very funny, ha. And it IS funny. But the actual users I imagine being served by this aren't laughing. They're people who want to play a story-driven game about grief and reconciliation, who could connect with that story deeply, and who happen to have body-horror or hanging-imagery triggers that the unmodified game would not accommodate.

There's a long tradition of accessibility mods in PC gaming — color-blind modes for games without them, motion-sickness fixes, dyslexia-friendly fonts, content filters for sexual or graphic material. This fits squarely in that tradition. The fact that the shitpost version exists and works is great, but the version that ships transparent PNGs and removes the imagery entirely is the one that's doing accessibility work.

I'm shipping three skins together: Blank (pure accessibility, transparent PNGs), Friendly (an original CC0 smiley face, for users who want the scenes visually grounded but not horrifying), and Shitpost (continuity with the upstream mod). The Blank skin is the one that matters.

## What I learned

A few things that surprised me, in order of how much they reframed my thinking:

**1. Known-plaintext attacks remain relevant.** XOR encryption with a fixed key against a known file format is broken by undergraduate cryptography. RPG Maker shipped this as their default protection. It's been broken publicly for years. Half the modding community already knows about this. The takeaway isn't "the developers were incompetent" — it's that the encryption was never meant to be cryptographically meaningful. It's there to gently dissuade casual asset extraction. The economics of game asset protection are weird.

**2. Mac users are systematically underserved in modding communities.** This isn't a technical limitation; it's a community priorities artifact. Most modders are on Windows. The tooling reflects that. Building a tool that explicitly considers macOS as a first-class target made the project meaningfully more useful than it would otherwise be. Worth keeping in mind as a general portfolio consideration: "this works on the platform people actually use" is a real feature.

**3. The atlas dead end was the most valuable investigation.** I spent a couple of hours convinced that atlas overrides would invalidate the loose-file replacement approach. Ruling that out — and understanding *why* atlases don't carry Hellmari content — was the moment I knew the project would actually work. Negative results from systematic investigation are real engineering output.

**4. The accessibility framing reframed the whole project.** Same code, same byte-level output, completely different positioning. The shitpost version exists for the laugh. The accessibility version exists because someone needs to play OMORI and currently can't. Both can be true; only one is interesting to a hiring manager reading my GitHub.

## Where this goes next

Three follow-ons I'm considering:

**Chaos mode** — a user-supplied meme pool with random assignment at install time. Reframes the project from "a mod with three skins" to "an asset replacement framework with several reference skins built on it." Adds randomization, dimension matching across heterogeneous inputs, seed reproducibility for shareable installs. Probably involves a Hungarian algorithm for optimal aspect-ratio matching, which would be fun.

**General RPG Maker MV tooling** — `rpgmvp-pack` and `rpgmvp-unpack` as a standalone CLI utility for the broader modding community. The encryption recovery technique here generalizes to any MV-engine game (Persona Q-likes, lots of indie horror titles, etc.). I haven't seen a good cross-platform tool for this.

**The encrypted plugin format** — the title screen mystery from earlier. OMORI's `.OMORI` plugin files use a custom encryption scheme distinct from `.rpgmvp`. The modding community probably has tooling for it; if not, that's a third interesting reverse-engineering target.

## Repo

[github.com/WildCardLabs-LLC/omori-comfort-mode](https://github.com/WildCardLabs-LLC/omori-comfort-mode) — installer, all four skins (including Chaos mode), sprite catalog documentation, encryption notes, and OneLoader-compatible distribution zips.

---

*Built by [Wild Card Labs](https://github.com/WildCardLabs-LLC). Public domain (CC0).*

If you need this to play the game, I hope it helps.
