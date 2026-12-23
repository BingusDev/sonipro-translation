# Completeness audit (2026-12-22)
Question: did we miss anything? Method: start from the game's files, not from our own tools or lists. English descriptions only.

## Files
| | Files | Changed by the patch | Left alone |
|---|---|---|---|
| RomFS | 19,008 | 1,130 | 17,878 |
| Program (`code.bin`) | 1 | 1 (as `code.ips`) | |
| HOME Menu icon and banner | 2 | 0 | 2 (see below) |

Left alone, by kind: sound 16,431; lip-sync, motion, model and physics data; shaders and effects; fonts; 58 backgrounds, 9 event picture archives, 19 menu archives without Japanese (or with only the artwork listed below); StreetPass and HOME icons (logo only).

## Text
Every file was scanned as raw bytes for Shift-JIS, UTF-8 and UTF-16 Japanese. The scripts were also compared box by box with a second parser that shares no code with `scripts.py`: 32,895 boxes and choices, none empty, none with Japanese left, colour tags equal everywhere.

What is still Japanese in the patched files is never shown: stage commands, speaker lookup keys, background commands, comments, disabled blocks, layout placeholder text that the program overwrites, one unused mail table.

**Missed before, fixed now**
- Popup asking whether to return to the main menu (`0x20c628`)
- Hint on the system keyboard when typing the player name (`0x24dcdc`, UTF-16, so earlier scans did not see it)
- Ten fallback labels of the key help window (`0x2395b8`-`0x23961b`; probably never shown)

**Left:** an internal error name at `0x25ddb8` (a pointer into the middle of a data table; not known to be shown).

## Pictures
All 1,644 textures (1,254 different ones) were decoded and looked at. No menu picture that a screen uses has Japanese left. Two leftover headings, in `lyt_challenge/challenge00` and `layout_paneltitle/panel_calender`, sit in picture areas that no layout uses.

Japanese that stays, all artwork:
| Where | What it shows | Effort to redraw |
|---|---|---|
| `movie/` opening video, about 3 seconds | Theme song title and band name | Very hard (video) |
| Game logo | Japanese name, with English under it | Style decision |
| `2dbg_27` | Alley: ramen, Chinese noodles, soba and bar signs | Medium |
| `2dbg_35`, `2dbg_36` | Festival stalls: okonomiyaki, grilled corn and others | Medium |
| `2dbg_39` | Retro museum: oden sign, kite, old adverts | Medium |
| `2dbg_42` | Izakaya: menu strips, draft beer | Medium |
| `3dbg_16` | Classroom: motto, notices, blackboard date | Medium |
| `3dbg_02`, `3dbg_20` | Park direction signs, already bilingual | Not needed |
| `eventcg/cgticket01`, `tutorial_icon/tutorial_00` | Tiny text, unreadable in the original too | Not needed |
| `layout_2d_chara_stand/kitamura_stand` | Developer placeholder, probably unused | Not needed |
| Phone pouch accessory | Charm with a decorative word | Easy, tiny |

## Cannot be reached by a mod folder
- Game name and publisher on the HOME Menu (`exefs/icon`)
- Electronic manual (a separate partition)

## Quality
- Fit and format checks: 32,811/32,811 units, 0 problems; all 838 scripts rebuild byte-identical without translation.
- Spot check: 100 random samples (40 main story, 35 side stories and challenge scenes, 5 system, 10 challenge texts, 10 mails), read against the Japanese by two fresh reviewers. **0 wrong meanings, 9 small wording points.** 8 fixed; "hot spring commercial" was kept because all four hot spring texts use it. One doubled word was found by a separate search and fixed.
- 100 samples cannot prove that there are no errors: with 0 in 100, the real share of wrong meanings is most likely below about 3%.
- Names and terms: spellings that the glossary rules out do not occur.

## Still to be seen in the running game
See `testing_todo.md`.
