# SoniPro — technical findings

Feasibility check, 2026-12-22. Source: your own decrypted dump `Soni Pro.3ds`, never committed.

## The dump

| Item | Value |
|---|---|
| Product code | CTR-P-BS2J |
| Title ID | 00040000000FA600 |
| Dump | 2 GiB untrimmed NCSD; partition 0 has the NoCrypto flag set (already decrypted) |
| RomFS | 19,008 files, 1.54 GB |
| ExeFS code.bin | compressed with BLZ; 2.6 MB once decompressed |

- Copyright on the title screen reads "©Nitroplus ©Nitroplus/Imageepoch/GSC".
- 4Gamer and the Super Sonico wiki list Tamsoft as co-developer alongside Imageepoch. The formats below look like an in-house engine on top of Nintendo's NW4C formats (darc, CLYT, CLIM, CFNT, CGFX).

## Text containers

### Story scripts
- **Location:** `romfs/script/{main,sub,system,99other}/*.txt`
- **Format:** plain Shift-JIS (cp932) text with CRLF line endings.
- **Size:** 838 files. Translatable text is about 780k Japanese characters across about 51,700 text lines and 32,000 text boxes.

| Folder | Files | Boxes | JP chars |
|---|---:|---:|---:|
| main (story) | 148 | 14,305 | 313k |
| sub (side events) | 294 | 13,926 | 373k |
| system (tutorial / system talk) | 341 | 3,585 | 89k |
| 99other | 55 | 185 | 6.5k |

**Script syntax:**
- `￥Speaker` starts a text box. Text lines follow, indented with a tab.
  - `￥○○○○○○` is the protagonist; the game swaps in the player's name.
  - `（地の文）` marks narration.
  - `￥Name＠Display` overrides the displayed name, e.g. `＠？？？？？？`.
- `__cmd:key[val],...` lines are stage directions:
  - `__voice:cue[...]` voice cue (20k of them)
  - `__face*` / `__motion*` expression and pose, e.g. `face[怒]` = angry, `face[困る]` = troubled. **Use these as tone context when translating.**
  - also `__se`, `__bgm`, `__screen*`, `__eventcg`, `__game_song` and others.
- `【背景：…】` sets the background (internal name, not shown). `［ＥＮＤ］` ends the script.
- Choices:
  - `＠選択肢` opens a choice.
  - `・１（effect）` lines give each option, with the option text on the next tab-indented line.
  - `＠１` / `＠２` mark the branch labels.
  - The text in （…） is a dev note on the effect (good/bad, trust up/down); it is not displayed.
- Inline tags `＜１＞ ＜２＞ ＜３＞` wrap keywords, probably for colour.
- A comment ruler `//	０１２…０１` marks **22 full-width characters per line**. Boxes hold up to 3 lines.
- The 2015 GBAtemp demo reported that text overflowing the box makes the game throw an error naming the file. **The real width limit for ASCII text is not measured yet.**

### Other text in RomFS

| What | Where | Format | Size |
|---|---|---|---|
| Challenge descriptions | `challenge/*.txt` (76 files) | Shift-JIS text, hard-wrapped at 21 full-width chars | ~360 lines |
| Phone mails | `mail/*.txt` (113 files), `mail/mail.csv`, `mail/mail_data.bin` | Text body; title in a header comment and/or the bin | ~500 lines |
| Costume / accessory names and descriptions | `textbin/*text.bin` (9 files) | u32 count + fixed-size Shift-JIS records (name field, then description with `\n`) | ~700 strings |
| Staff credits | `textbin/staffname.bin` | Fixed 0x50-byte Shift-JIS records | 265 strings |
| Item / parameter tables | `script/param.cat`, `script/rule.csv`, `script/flow.tbl` | Custom binary/CSV, Shift-JIS strings | ~550 strings |
| Song lyrics | `lyrics/cdNN_lyrics.bin` (24 songs) | 16-byte header (u32 count) + 48-byte records: u16 timestamp + 46-byte Shift-JIS line | 734 lines |
| Hard-coded strings | `exefs/code.bin` .rodata/.data | NUL-terminated Shift-JIS | ~2,200 strings, ~10k JP chars (tutorial pages, menu prompts, skill names, system messages) |

### Rough size in English
About 800k Japanese characters in total. That is roughly 350–450k English words, several long novels' worth. Main story alone is about 150k words.

## Fonts
- `font/font01_Shift_JIS.bcfnt` and `fontW13H16_Shift_JIS.bcfnt`:
  - 12×13 cells, 7,111 glyphs.
  - **All 95 ASCII characters are present with proportional widths** (i=1px, m=8px, W=10px plus spacing).
- `font01_Unicode.bcfnt` is the same design with Unicode mapping (9,804 glyphs).
- `font.bcfna` and `emoji.bcfna` are a CFNA "archived font" (GLGR blocks), not parsed yet.
- **Still to confirm:** whether the text box renderer uses those proportional widths for half-width characters, or a fixed cell.

## Images and UI
- **Archives:** 155 darc `.arc` files, holding 337 BCLYT layouts, 1,305 BCLAN animations and 1,090 BCLIM textures (710 unique).
- **Decoding:** all decode with `tools/bclim.py`, which supports ETC1/ETC1A4/RGBA/LA and other formats.
- **Baked Japanese text**, a rough visual estimate of 100–150 unique textures:
  - menu buttons (イベント出演, グラビアライブ, 週前半/週後半)
  - chapter titles (calendar_month images)
  - the result screen (行動結果, ミューズゴールド), the shop (ダイレクト, 食べ物, 装飾品)
  - the profile and status headers (すーぱーそに子)
  - many labels are already English (YES/NO, GOOD/BAD, STATUS, MUSE SHOP).
- **Logo:** the ソニプロ logo already carries "SUPER SONICO IN PRODUCTION" in English.
- **Still to check:** BCLYT text panes (`txt1`) may hold a few more strings.
- **3D models and CGFX:** `model/`, `bg/` (CGFX `.bctex`, `.bcmdl`). Not checked for text yet; posters and signs in 3D backgrounds may have Japanese.

## Audio, video and lyrics
- **Voice:** 16,230 voice clips (BCSTM).
  - All but 155 are triggered from a script line that also shows a text box, so story scenes do not need a separate subtitle system.
  - The 155 unscripted clips (mostly `vs…`) are probably code-triggered reactions or unused. Still to check.
  - The protagonist is unvoiced.
  - About 64% of boxes are voiced.
- **Songs:** 24 songs (`CDnn_*.bcstm`), plus inst/sample variants.
  - Lyrics display in-game as timed text from `lyrics/*.bin`, so they can be translated without touching video.
  - Each line is capped at 46 bytes, which means up to 45 ASCII characters.
  - Some lines are already English in full-width letters (ＲＯＣＫ'n ＲＯＬＬ ＳＴＡＲ！).
- **Video:** one Mobiclip video, `movie/op.moflex` (400×240, 84 s, 29.97 fps, opening song "Startup").
  - ffmpeg decodes it.
  - It has no burned-in Japanese text apart from the ソニプロ logo, which already has an English subtitle line.
  - **No re-encode needed.** Adding karaoke subtitles would need a Mobiclip encoder, which has no open-source option; treat that as optional.
- **Live shows** are real-time 3D (`live/*.bin` charts, `mot/`, `lipsync/`), not FMV.

## Patching and delivery
- **Azahar:** `%APPDATA%\Azahar\load\mods\00040000000FA600\romfs\...` (LayeredFS). `exefs/code.ips` or `.bps` handle code patches.
- **Luma3DS:** `SD:/luma/titles/00040000000FA600/romfs/...`, with `code.ips`/`code.bps` beside it. Needs "Enable game patching" turned on.
- The same folder tree works for both, so no RomFS or CIA rebuild is needed.
- Not yet checked: whether a game update exists. Partition 7 of the dump is the system update data only.
- `.ps1` scripts are blocked by this PC's execution policy. Install with direct `Copy-Item` commands.

## Prior work
See `notes/prior-work.md`.

## Story text box rules (measured in Azahar, 2026-12-22)
**Rules for the translation:**
1. **Keep the number of text boxes (`￥` blocks) in every script exactly the same.** Adding boxes gives "Script Error  main/<file>.txt" when the scene loads (probes v1–v4).
   - Removing boxes is untested.
2. **The number of lines inside a box can change.** 1→3, 2→1 and 1→2 all work (probe v6). Three lines fill the box.
3. **The file size can grow.** A file about 1 KB larger than the original loads fine (probes v5/v6).
4. **Line width:** each character advances (CWDH charWidth + 2) font px, and the game draws the font at about 1.4×.
   - **The usable width is about 233 font px:** a 230 px line fits, 233 fits, 236 touches the edge, and 242 overflows.
   - In practice that is about 38–40 average English characters.
   - Overflowing text draws past the box. It does not crash the game.
   - The fit checker should allow **232 px**.
5. **Characters** (probe v7):
   - These render fine: letters, digits, `. ' : ! ? - " ( ) ; & %`, `☆ ♪ ～`, space, and full-width Ａ–Ｚ (same glyphs with wider spacing).
   - **The half-width comma `,` renders blank.** The full-width `，` renders as a comma followed by a space, so the builder turns ", " into "，".
   - `~` renders as a small raised mark, so the builder uses `～`. `|` renders as a broken bar `¦`; avoid it.
6. **Colour tags:** `＜１＞…＜１＞` red, `＜２＞` blue, `＜３＞` green.
   - **A half-width space on either side of a tag, inside or outside, is dropped.** A full-width space survives, with a slightly wider gap.
   - The builder converts spaces next to tags to full-width spaces.
7. **Nameplates:**
   - `￥Key＠English` shows the English on the plate. Verified with Sonico: `＠???` showed "???".
   - The internal key stays Japanese. The protagonist's plate always shows the player's name and ignores `＠`.
   - The builder writes a unit's `name` field as this override.
8. **Choices (・ options), pilot 2026-12-22:**
   - Shown on bottom-screen buttons.
   - **At most 15 characters are shown** (a layout limit that `tools/text_limits.py` can raise). "Focus on singing" was cut to "Focus on singin".
   - **More than 30 bytes is a Script Error.** The original choices are at most 15 full-width characters (30 bytes).
   - The game shuffles the order of the options.
   - A code patch could raise the 15-character cap: 30 ASCII characters would still fit the button.
9. **Box styles:** boxes with a character portrait at the left (`__icon`) are shifted right. Their usable width is about the same as normal boxes, and 3-line text fits.
10. **Fast-forward:** holding R (Azahar key `w`) skips about 7 boxes per second. It stops at tutorial pages and choices.
11. **Text found in other places during the pilot:**
    - tutorial pop-ups (code.bin strings, e.g. ★会話心得１！)
    - the unlock banner "メインメニューに「すれちがい通信」が解放" (code)
    - the location banner (★公園)
    - the chapter card "1st stage / すーぱーアイドル1年生!" (texture)
    - the calendar 週前半 (texture; the original art misspells "CALENDER")
    - the anti-piracy notice at boot (texture)
12. **Player name:**
   - Name entry uses the system keyboard (Azahar shows a dialog, "up to 6 characters").
   - Latin input works in Azahar, and "[Test]で決定…" displays fine.
   - Not yet checked on real hardware.

**Testing notes:**
- After every crashed or killed session, Azahar's OpenGL shader cache for this title can make the emulator crash about 0.5 s into boot.
  - Fix: move `shaders/opengl/{precompiled/separable,transferable}/00040000000FA600.bin` aside. Backups are in `work/shader_backup/`.
- Save states are unreliable here: loading one hung the game at 0 FPS. Use Emulation → Restart, then Continue → save slot 6, which goes straight into the prologue.
- Emulator keys: A = `a`, d-pad left/right = `f`/`h`. Game screenshots are in `notes/screens/` (git-ignored if they show game art).

**Probe history:** `tools/make_probe_build.py` holds the current probe (v6).
- v1–v4 inserted new boxes and all failed.
- v5 kept the structure and was larger than the original: it loaded.
- v6 changed line counts and tested characters: it loaded.

## Script units (tools/scripts.py, 2026-12-22)
- **Units:** 838 scripts parse into **32,811 units** (31,509 before the comment fix below).
  - Round-trip rebuild is byte-identical for all 838 files.
- **Parser quirks:**
  - A few original text lines have no leading tab.
  - Some files mix CRLF and LF line endings.
  - Multi-line `__cos:` commands continue on lines like `acce_a[...]`.
  - `/* */` blocks hold disabled dialogue, which is not translated. **A block can close at the end of a line of commands.** Until 2026-12-22 the parser only saw `*/` at the start of a line, so it skipped the live dialogue after such a block: 1,302 boxes in 28 scripts (983 in 10 main story scripts, 319 in 18 side story scripts). `check` now compares the parser with an independent count of the live text lines.
- **Builder:**
  - Word-wraps English to 232 px using the font's widths.
  - Writes one box per original box, so the box count can't change.
  - Normalises curly quotes, dashes and ellipses to ASCII.
  - The comma is currently written as-is. It shows blank in-game until the font fix.
- **Checker flags:**
  - more than 3 lines
  - lines over 232 px
  - characters that won't encode
  - untested characters (`" ( ) ; & % ~ |`)
  - a half-width space next to a colour tag
  - a hash mismatch, meaning the Japanese source changed or unit IDs shifted
- **Sonico's in-game profile** (strings in code.bin) gives official facts:
  - age 18, birthday 14 October, 158 cm, blood type A, from Kichijoji
  - marine-biology college student, guitar and vocals in First Astronomical Velocity
  - her family runs the izakaya 「つぇっぺりん」
  - her cats are シュー, ちゃー, なると and あじたま

## Translation workflow (pilot, 2026-12-22)
1. `tools/sheet.py work/scenes/<dir>/<file>.json > work/sheets/<file>.txt` builds a readable scene sheet: Japanese, the speaker, voice flag, expressions and motions, background and music, and choice branches.
2. Draft the whole scene in `drafts/<dir>/<file>.txt` (`id | English`, `id ! note`, `id @Name | …`). Drafts are English only and are committed.
3. `tools/fill.py drafts/...` writes the draft into `translation/<dir>/<file>.json`.
4. `tools/scripts.py check` enforces fit (3 lines, 232 px) and glossary terms.
5. `tools/sheet.py <scene> <translation> > work/sheets/<file>.review.txt` pairs Japanese and English. An independent reviewer agent checks meaning and tone against it.
6. `tools/scripts.py build` builds the LayeredFS patch. Nameplates come automatically from `glossary/nameplates.json`; "？？？" plates become "???".

The pilot covered 550 units (00mainN010, 00mainN020, 01mainN010).

## Fixed-record text tables (tools/bintext.py, 2026-12-22)
- **Coverage:** 33 tables, 1,857 text fields. Round-trip is byte-identical.
  - Costume and accessory files (`textbin/*text.bin`): name field 32 bytes, description 88 bytes, with `\n` line breaks. The original descriptions use up to 81 bytes.
  - Staff credits (`textbin/staffname*.bin`, two copies): 267 entries each, 64-byte field.
  - Lyrics (`lyrics/cdNN_lyrics.bin`): 46-byte field. Arranged versions repeat the same lyrics.
- Lyric line (pane `kashi_text`, live shows): the layout cut it at 22 characters. `raise_menu_limits.py` raises it to 46 and narrows the letters to 0.86. Confirmed in-game with lines of 30 and more.

## In-game test, 2026-12-22 (Azahar 2126.2)
**Scene jump:** `tools/make_scene_jump.py` swaps a scene into the first story slot (`flow.tbl` string pool), so any scene opens from save slot 6. Several scenes can be chained with `+`. Adding boxes works in a file that is new to `main/`, unlike in the originals. Remove its output before leaving a patch installed. If keys stop working, click the game window once.

**Real patch:** boots at full speed; title buttons, load popup and help line, prologue text.

**Test build (scene jump):**
- `01chocolate010_c` (wipe outcome), `01GticketN010` (text, colour tag, start of the shoot), `02preP010` / `02preB010` / `02preW010` (sampled, not every box), `01mainN020` up to the first choice, `99system30`: all display correctly.
- `99system38`-`40`: the game fills in both theme names, and the lines fit. The names come from `code.bin` and are still Japanese. They were played directly; chapter 1's own shoot did not show them first, so their normal trigger has not been seen.

**Character limits are in the layouts:** every text pane (BCLYT `txt1`) stores a buffer size, and the game cuts text there. Help bar 16, load popup 18, choice buttons 15 characters. `tools/text_limits.py` raises them; confirmed for all three.
- Choices then hold about 21 characters before they wrap, in the middle of a word. The 30-byte script limit still applies.
- The load popup holds about 27 characters per line and accepts a line break.

**Still not tested:** a full photo shoot, live, shop, mail, the other ticket and sweets scenes, side stories, real hardware.

## Menu text in code.bin (2026-12-22)
- 1,084 texts: popups, help lines, key help, places, songs, items, outfits, profile, business card phrases, unlock messages, tutorial pages. Display tables addressed by pointer. **Three look-alikes are script keywords** (two background commands at 0x249dd8 and 0x249ddf, the main character's name at 0x23fc21): translating them stops every scene with "Script Error", so the builder refuses them.
- Some short names are the tail of a longer string (shared by the linker), so a plain dump misses them. The builder gives each one its own text.
- Tutorial and popup window: 278 px, 10 lines. The builder checks every text against its box (`KINDS`), with box sizes taken from the layouts.
- Build order, from clean layouts: `build_buttons.py`, `build_headings.py`, `build_labels.py` (225 words drawn into 59 pictures, tutorial screenshots and copyright notice included, `translation/ui/labels.txt`; `--draft` makes previews only), `build_layout_text.py` (29 labels stored inside layouts, `translation/ui/layout_text.txt`), `raise_menu_limits.py` (doubles the text limits and narrows the letters in 29 layouts), `build_menu_text.py`, `bintext.py build`.
- **Menu letter width (measured in-game 2026-12-22):** the layouts ask for 17 px letters from a 12 px font, so menu text drew 1.4 times wider than first assumed and words split across lines. `raise_menu_limits.py` now sets 0.7 of the width; drawn width = letter widths + (layout spacing + 0.8 px) per letter. `box_width` in `build_menu_text.py` uses this.
- The plain comma draws blank in menus too; `build_menu_text.py` now swaps it like the script builder does.
- For menus that need an unlocked save, test in a separate copy of Azahar with its own `user` folder (`build/azahar_test`, git-ignored). Set `nand_directory` and `sdmc_directory` in its `qt-config.ini` to the copy first, or it writes to the real saves.
- Built and checked by tool only. **Not seen in-game yet.** Which box shows which text is inferred for some groups (unlock banners, outfits, posters), so check those first.

## Phone mails and challenge texts (read from code.bin, 2026-12-22)
- `mail/*.txt` and `challenge/*.txt` are loaded by name. `mail_data.bin` looks unused.
- The mail screen shows 7 rows and breaks a row after 12 characters, whatever their width. Five instructions set that number; `build_menu_text.py` (`CODE`) changes it to 48, so English rows are broken by pixel width in `build_mail.py`. Without `code.ips` the English mails would break every 12 characters.
- A row is stored in 64 bytes and the 7 visible rows hold 255 characters; `raise_menu_limits.py` raises the text box to 255. A reply over 30 bytes is a "Mail Script Error".
- Titles are strings in `script/flow.tbl`: a string pool at the end, with a u16 end offset per string before it. Seven strings are column names and stay Japanese.
- Row widths are computed, not yet measured in-game.

## In-game test of the full build (2026-12-22, test copy)
- **The game cuts a tutorial page after about 255 characters**, although its box holds 420. `build_menu_text.py` refuses more than 250.
- Thirteen texts sat inside the program code and were missed by the first inventory (mail sender name, card, StreetPass and SD messages). They are in `1_popups.txt` under `# @popup`.
- The 25 CD pictures of Song Select (`layout_songselect`, `bgmNN.bclim`) carry titles too. `build_titles.py` redraws the 19 with Japanese on them; the picture under the lettering is filled in from its surroundings.
- To test a late scene in the test copy: `make_scene_jump.py`, then keep only the first lines and the part to see. **Cutting inside a branch block gives "Script Error"**, so an error after a cut says nothing about the real scene; replay it whole.

## Text outside the usual string tables (2026-12-23)
- The name entry of a new game uses two UTF-16 texts: the keyboard hint at 0x24DCE6 and the confirmation popup at 0x1AF874, inside the program code. `build_menu_text.py` (`WIDE`) checks an md5 before it replaces them. A scan of the patched program in Shift-JIS, UTF-8 and UTF-16 at every offset finds no other visible Japanese text.
- Dialogue lines: 232 px is the hard limit, but lines over about 226 px touch the frame. `scripts.py` wraps at 226 where the box still fits in three lines, and `raise_menu_limits.py` sets the letter spacing of the dialogue window from 2 to 1.8.
