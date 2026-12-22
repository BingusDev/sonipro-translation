# SoniPro English fan translation

An English fan translation patch for **ソニプロ — Super Sonico in Production** (3DS, 2014, CTR-P-BS2J, Title ID 00040000000FA600).

This repository holds tools, notes and our English text only. **It contains no game files.** You need your own legally dumped, decrypted copy.

- `notes/findings.md`: file formats and text inventory
- `notes/plan.md`: risks and plan
- `notes/decisions.md`: decisions log
- `notes/prior-work.md`: existing work and references
- `glossary/glossary.md`: names and terms (draft, awaiting approval)
- `translation/<dir>/<script>.json`: our English, keyed by unit ID plus a hash of the Japanese unit. No Japanese is stored here.
- `tools/`: Python tools (see below)

## Tools
| Tool | Purpose |
|---|---|
| `extract_3ds.py` | Extracts ExeFS and RomFS from a decrypted .3ds into `work/` |
| `scripts.py` | Story scripts: `extract` units with context, `roundtrip` (byte-exact check), `check` (fit rules), `build` (writes LayeredFS) |
| `bintext.py` | Fixed-record tables (costumes, staff credits, lyrics): extract, roundtrip, check, build |
| `consistency.py` | Lists identical Japanese lines that were translated differently (twin scenes, routes) |
| `apply_fixes.py` | Applies reviewer fixes (`file unit \| text`) to drafts and reloads them |
| `sheet.py`, `fill.py` | Scene sheets for drafting and review; load drafts into `translation/` |
| `darc.py`, `bclim.py`, `bcfnt_info.py` | Archive, texture and font helpers |
| `text_stats.py` | Text volume statistics |
| `make_test_build.py`, `make_probe_build.py` | In-game test and probe builds |

## Working setup (developer)
```
python tools/extract_3ds.py "Soni Pro.3ds" work/extracted   # ExeFS + RomFS → work/ (git-ignored)
python tools/scripts.py extract work/extracted/romfs work/scenes translation
python tools/scripts.py check   work/extracted/romfs translation
python tools/scripts.py build   work/extracted/romfs translation build/patch
```
- **Azahar:** copy `build/patch/azahar/*` to `%APPDATA%\Azahar\load\mods\`.
- **3DS:** copy `build/patch/luma/` to the SD card root. In Luma's config (hold Select at boot), enable "Enable game patching".
