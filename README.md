# SoniPro English fan translation

An unofficial fan-made English translation of **ソニプロ — Super Sonico in Production** (Nintendo 3DS, 2014, Japan, title ID 00040000000FA600). It is not connected to the makers of the game. You need your own copy of the game.

## Screenshots
<table>
<tr><td width="50%" valign="top"><img src="docs/screenshots/main-menu.png" alt="Main menu with the buttons Story, Free Mode, StreetPass and Options"><br>Main menu</td>
<td width="50%" valign="top"><img src="docs/screenshots/office-menu.png" alt="Office scene and the Management menu with Gravure Lesson, Live Lesson, Challenge and Day Off"><br>Planning the week at the office</td></tr>
<tr><td width="50%" valign="top"><img src="docs/screenshots/story-park.png" alt="Sonico in a park under cherry trees, saying &quot;Um, excuse me...?&quot;"><br>The first meeting</td>
<td width="50%" valign="top"><img src="docs/screenshots/story-studio.png" alt="Sonico in a music studio, with the line &quot;All right, Sonico-chan. Practice starts today.&quot;"><br>Before the first practice</td></tr>
<tr><td width="50%" valign="top"><img src="docs/screenshots/choice.png" alt="Sonico in a music shop, and two answers: &quot;If they ask, OK&quot; and &quot;Not on your own&quot;"><br>Giving advice during a challenge</td>
<td width="50%" valign="top"><img src="docs/screenshots/shop.png" alt="The shop with its categories and a necklace for sale"><br>Muse Shop</td></tr>
<tr><td width="50%" valign="top"><img src="docs/screenshots/song-select.png" alt="Song details and the redrawn CD for Kichijoji Supersonic"><br>Song Select</td>
<td width="50%" valign="top"><img src="docs/screenshots/live.png" alt="Sonico singing in a park, with the score and one lyric line in romaji"><br>A live show, with romaji lyrics</td></tr>
</table>

Taken in the Azahar emulator during testing. "Test" is the player's name.

## Download
Get the newest version from the [Releases page](../../releases/latest). Pick one zip:

| You play on | Zip |
|---|---|
| PC, with the Azahar emulator | `SoniPro-English-v0.9.1-Azahar.zip` |
| A modded 3DS, with Luma3DS | `SoniPro-English-v0.9.1-3DS-Luma.zip` |

**You need:**
- The Japanese version of the game, title ID `00040000000FA600`. It is not included. If it's already installed, you don't have to reinstall or patch it: the translation is a folder that sits next to it.
- For a 3DS: custom firmware with Luma3DS. An unmodified 3DS can't use the translation.

## Install
Your saves are not touched, and existing saves keep working.

**Azahar (PC)**
1. Close the game. Right-click it in Azahar's game list and choose **Open > Mods Location**. A folder named `00040000000FA600` opens.
2. Open the folder `00040000000FA600` in the zip. Copy `exefs` and `romfs` from it into the folder that Azahar opened.
3. Start the game. The menus are now in English.

**Modded 3DS (Luma3DS)**, not yet tested on a real 3DS
1. Turn the 3DS off and put its SD card in your computer. Copy the folder `luma` from the zip to the top level of the card and let it merge.
2. Put the card back. Hold SELECT while turning the 3DS on, switch on **Enable game patching**, and press START.
3. Start the game.

**Update:** delete the old folder `00040000000FA600` in `load/mods` (Azahar) or `luma/titles` (3DS), then install the new version.

**Uninstall:** delete that same folder, and the game is Japanese again. Don't delete the folder of the same name inside `sdmc` or `title`: that is the game itself.

## If it doesn't work
- **The game is still in Japanese:** check the path. It must be `load/mods/00040000000FA600/romfs` (Azahar) or `luma/titles/00040000000FA600/romfs` (3DS), without a second `00040000000FA600` folder inside the first.
- **Still in Japanese on a 3DS:** check that **Enable game patching** is on in Luma's settings.
- **Only some of it is in English:** the copy may be incomplete. Delete the folder and copy it again.
- **The mod folder doesn't match the game:** only the Japanese version with the title ID above is supported.

**To report a problem,** open an [issue](../../issues) with a screenshot, the scene or menu, the version number, and whether you play on Azahar or a 3DS.

## What is translated
**In English:** the whole story, side stories, challenge and system scenes, phone mails, menus, popups, help pages, items, outfits and song titles. Song lyrics are in romaji.

**Still in Japanese:** the voices, about 60 names in the staff credits, the game's name on the HOME Menu, the electronic manual, the title card in the opening movie, the logo, and signs in some backgrounds.

**Not checked in the game yet:** the calendar, day-off visits, many side stories and challenges, most song title art, AR with a real card, StreetPass exchanges, and anything on a real 3DS.

## Status
Version 0.9.1: 32,811 of 32,811 text units translated and reviewed. See `CHANGELOG.md`, `notes/audit.md` (what was checked and what stays Japanese) and `notes/testing_todo.md` (what still has to be seen in the game).

## For developers
This repository holds tools, notes and our English text, and **no game files** apart from a few screenshots in `docs/screenshots/`.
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
