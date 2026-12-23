# SoniPro English fan translation

An English fan translation patch for **ソニプロ — Super Sonico in Production** (3DS, 2014, CTR-P-BS2J, Title ID 00040000000FA600).

This repository holds tools, notes and our English text only. **It contains no game files.** You need your own legally dumped, decrypted copy.

- `notes/findings.md`: file formats and text inventory
- `notes/plan.md`: risks and plan
- `notes/decisions.md`: decisions log
- `notes/prior-work.md`: existing work and references
- `glossary/glossary.md`: names and terms (v1, approved). `glossary/terms.json` and `nameplates.json` are what the checker and builder use.
- `notes/drafting_guide.md`: the translation process and every settled convention. **Read this before translating.**
- `notes/flags_main.md`: lines and choices flagged during drafting and review
- `notes/flags_system.md`: the same for the system scripts
- `drafts/<dir>/<script>.txt`: English drafts, one line per text box (the source of truth). `drafts/summaries/` holds one English summary per scene.
- `translation/<dir>/<script>.json`: our English, keyed by unit ID plus a hash of the Japanese unit. Generated from the drafts by `tools/fill.py`; no Japanese is stored here.
- `tools/`: Python tools (see below)

## Status (2026-12-22)
- **Main story:** 14,520/14,520 boxes translated and reviewed. The last 983 (in 10 scripts) were added late: `scripts.py` used to skip them (see `notes/findings.md`).
- **System scripts:** 3,757/3,757 boxes translated and reviewed.
- **Side stories (`script/sub`):** chapters 1-11 (7,357 boxes) and the challenge scripts (7,177 boxes) translated and reviewed.
- **Menus:** buttons, headings, picture labels, menu text and code.bin strings translated; the picture labels have not been seen in-game yet.
- **Phone mails (113), challenge texts (76) and their 215 titles:** translated and reviewed; not seen in-game yet.
- **Staff credits:** roles, companies, characters, songs and names with a known spelling are done (192 of 267 entries). About 60 staff names stay in Japanese (user decision): their reading is not verified.
- **Song title art and the handwritten letter:** redrawn in English; not seen in-game yet.
- **Song lyrics:** romaji for all 24 files (user decision); not seen in-game yet.
- **Next:** the complete in-game test (`notes/testing_todo.md`), then the install.
- See `notes/plan.md` and the end of `notes/decisions.md`.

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
| `bclim_encode.py`, `button_label.py` | Write edited textures back; redraw menu button labels |
| `build_mail.py` | Phone mails, challenge texts and the titles in `flow.tbl`, from `translation/ui/mail.txt`, `challenge.txt` and `flow.txt` |
| `build_titles.py` | Song title art, the title on the tutorial picture and the handwritten letter |
| `code_patch.py` | Builds `code.ips` from the English code.bin strings in `translation/ui/` |
| `text_stats.py` | Text volume statistics |
| `make_test_build.py`, `make_probe_build.py` | In-game test and probe builds |

## Setting up on a new machine
The repo has no game data. You rebuild `work/` from your own dump on each machine.
1. **Install:**
   - Git
   - Python 3.10+ with `pip install numpy pillow` (only `bclim.py` needs them; scripts can't use `-I` if those packages are in the user site)
   - Azahar
   - optionally the GitHub CLI
2. **Clone:** `git clone https://github.com/BingusDev/sonipro-translation.git`, then `cd sonipro-translation`.
3. **Add the dump:** copy your decrypted dump into the repo folder as `Soni Pro.3ds`. It is git-ignored and never committed.
4. **Rebuild the working files:**
   ```
   python tools/extract_3ds.py "Soni Pro.3ds" work/extracted
   python tools/scripts.py extract work/extracted/romfs work/scenes translation   # keeps existing translation/*.json
   python tools/bintext.py extract work/extracted/romfs work/bintext translation/bin
   python tools/scripts.py check work/extracted/romfs translation                 # expect "problems: 0"
   ```
5. **Make scene sheets:** run `python tools/sheet.py work/scenes/main/<file>.json > work/sheets/<file>.txt` for each scene you work on.
6. **Before translating:** read `notes/drafting_guide.md`.

## Working setup (developer)
```
python tools/extract_3ds.py "Soni Pro.3ds" work/extracted   # ExeFS + RomFS → work/ (git-ignored)
python tools/scripts.py extract work/extracted/romfs work/scenes translation
python tools/scripts.py check   work/extracted/romfs translation
python tools/scripts.py build   work/extracted/romfs translation build/patch
```
- **Azahar:** copy `build/patch/azahar/*` to `%APPDATA%\Azahar\load\mods\`.
- **3DS:** copy `build/patch/luma/` to the SD card root. In Luma's config (hold Select at boot), enable "Enable game patching".
