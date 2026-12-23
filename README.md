# SoniPro English fan translation

An unofficial English translation of **ソニプロ — Super Sonico in Production** (Nintendo 3DS, 2014, Japan, title ID 00040000000FA600). You need your own copy of the game.

## For players
**Translated:** the whole story, side stories, challenge and system scenes, phone mails, menus, popups, help pages, items, outfits and song titles. Song lyrics are in romaji.

**Still in Japanese:** the voices, about 60 names in the staff credits, the game's name on the HOME Menu, the electronic manual, the title card in the opening movie, the logo, and signs in some backgrounds.

**Tested:** in the Azahar emulator, but not every scene yet. Not tested on a real 3DS.

### Installing
There is a ready-made folder for each system. The zips are not in this repository because they contain modified game files. Your saves are not touched.

**Azahar (PC)**, with the zip named "Azahar":
1. Close the game. Right-click it in Azahar's game list and choose **Open > Mods Location**.
2. Copy `exefs` and `romfs` from the zip's folder `00040000000FA600` into the folder that opened.
3. Start the game.

**Modded 3DS (Luma3DS)**, with the zip named "3DS-Luma":
1. Copy the folder `luma` from the zip to the top level of the SD card and let it merge.
2. Hold SELECT while turning the 3DS on, switch on **Enable game patching**, and press START.
3. Start the game.

**Updating:** delete the old folder `00040000000FA600` in `load/mods` (Azahar) or `luma/titles` (3DS), then copy the new one. **Removing:** delete that folder.

## Status
Version 0.9.0: 32,811 of 32,811 text units translated and reviewed. See `CHANGELOG.md`, `notes/audit.md` (what was checked and what stays Japanese) and `notes/testing_todo.md` (what still has to be seen in the game).

## For developers
This repository holds tools, notes and our English text only, **no game files**.
- `drafts/`: English drafts, one line per text box (the source of truth); `drafts/summaries/` has a summary per scene
- `translation/`: the same English keyed by unit ID and a hash of the Japanese, plus menu, mail and table text
- `glossary/`: names and terms
- `notes/drafting_guide.md`: conventions. **Read this before translating.**
- `notes/findings.md` (file formats), `ui_inventory.md` (menu text), `decisions.md`, `flags_main.md`, `flags_system.md`, `prior-work.md`, `plan.md` (the original plan)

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
| `build_menu_text.py`, `code_patch.py` | Build `code.ips` from the English menu text in `translation/ui/menu/` |
| `build_buttons.py`, `build_headings.py`, `build_labels.py`, `build_layout_text.py` | Buttons, headings, words in menu pictures, layout text |
| `make_release.py` | Packs the finished build into the zips for players |
| `text_stats.py` | Text volume statistics |
| `make_test_build.py`, `make_probe_build.py` | In-game test and probe builds |

## Setting up on a new machine
The repo has no game data. You rebuild `work/` from your own dump on each machine.
1. **Install:**
   - Git
   - Python 3.10+ with `pip install numpy pillow` (only `bclim.py` needs them; scripts can't use `-I` if those packages are in the user site)
   - Azahar
   - optionally the GitHub CLI
2. **Clone:** `git clone <address of this repository>`, then open the folder.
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

## Packing a release
```
bash tools/build_all.sh build/release          # clean build; the folder must not exist yet
python tools/make_release.py VERSION build/release/00040000000FA600 work/extracted/romfs work/extracted/exefs/code.bin dist
```
The zips and checksums go to `dist/`, which is git-ignored: they contain modified game files and must never be committed.
