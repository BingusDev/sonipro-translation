# Japanese text outside the scripts: where it lives
Made on 2026-12-22 from the extracted files (contact sheets of all 547 unique menu textures, `code.bin` string dump). **Partly checked in the running game** (2026-12-22): title menu, load screen, main menu, costume select, place select, shoot screen, Colorful Event popup. English descriptions only.

## 1. Textures (`ui/*.arc`, `ui_menu/**/*.arc`)
Nearly all are ETC1A4 (small, lossy); a few are ETC1. Everything decodes with `tools/bclim.py`. `tools/bclim_encode.py` writes them back.

### Menu buttons (86 tiles, 128x64, one word each)
All in `ui_menu/panel/*.arc`, teal tile with an icon and a label. About 70 have Japanese labels; the rest are already English (STATUS, TITLE, GRAVURE, LIVE...).
- **Title and system:** new game, continue, option, system, save, title screen, menu, settings reset, library, extra content, AR mode, StreetPass
- **Story, office:** story, produce, daily activities, talk, gift, shopping, visit, go out, check mail, go to bed, status, profile, challenge, day off, gravure practice, live practice
- **Going out:** Nyan Q, Chaotic Rush (JET RECORDS and BAR 4649 are already English)
- **Free mode:** free mode, free live, free gravure, free play, live viewing, normal, hard, random, 0%, 100%
- **Library:** gallery, event CG, photo album, music, Sonico's room, poster
- **Camera and gravure:** camera settings, normal/sepia camera, pose change, face change, focus, reset, frame settings, no frame, natural/black/pink/white
- **Business cards and shop:** card front/back, card settings, card list, set select, costume select, buy/manage content, first-print bonus

### Headings and labels
| Archive | Texture | What it says |
|---|---|---|
| `layout_paneltitle` | `panel_title00`-`02` | About 95 screen titles (main menu, schedule, status, prologue, card list...) |
| `layout_jimusyo_menu` | `cui_story_menu00`, `01` | "First/second half of the week"; "choose an activity" prompt (other words are English) |
| `layout_calender_week` | `mui_calendar_week01` | Week halves, weekend, event names (guerrilla live, joint live, first live...) |
| `lyt_status` | `calendar_month01`-`04` | Month kanji, 14 chapter subtitles, produce rating |
| `lyt_status`, `lyt_challenge` | `challenge00` | "Super Sonico" heading |
| `lyt_challenge` | `calendar_no`, `challenge_icon` | "Challenge", challenge start/end |
| `lyt_challenge` | `result02` | Result screen: Muse Gold, point names, six themes, "activity results" |
| `lyt_challenge` and 3 more | `cui_gravure_menu01` | Chosen theme, chosen place, six themes |
| `lyt_parameter` | `parameter01`, `02` | Point up/down banners (small English lines already sit under them) |
| `colorfull_event` | `colorfull_event_00`, `01` | Colorful Event start/end, pink/white/black |
| `lyt_eventcg`, `lyt_gravure` | `cui_gravure_menu03`-`07`, `cui_gravure_theme_d`, `cui_gravure_satuei` | Shoot controls, six themes, camera effects, gyro on/off, best angle/position, shoot start/end |
| `lyt_gravure_set` | `cui_gravure_bgname`, `bgname1` | About 22 place names |
| `lyt_gravure_set` | `sonico_change00` | Pink, natural, white, black |
| `lyt_gravure_set` | `connect00`, `connectbg_u00` | Business card questions and fields |
| `lyt_livegame` | `free_live02` | Camera change, lights and effects on/off |
| `lyt_dlc_shop` | `dlc_00`, `shop00`, `shop01` | Purchased; ticket, food, accessories; "direct" |
| `lyt_dress_up` | `dress_up00` | Body slots: head, body, hands, legs, shoes, costume |
| `lyt_mail` | `mail_phone00_u`, `mail_phone01`, `mail_sender02` | Incoming call, mail sent/received, "other" |
| `layout_choice` | `cui_gravure_menu02` | Chosen theme |
| `layout_poster_menu` | `icon_poster00`, `01` | Poster, first poster |
| `layout_menu_profile` | `p_soniko01` | "Super Sonico" heading, vertical |

### Songs
- `layout_songselect`: `free_songlist00`-`02` (all titles) plus disc art; `lyt_livegame`: title art for each song and an "arranged version" tag.
- The song list is in English (official titles). Song title art is a style choice: options go to the user first.

### Full pictures
- `layout_logodata/copyright`: the anti-piracy notice at boot.
- `lyt_eventcg/evcg07_u`: Sonico's handwritten thank-you letter. Style choice.
- `ui_menu/tuto_capture`, `layout_tutorial_icon`: about 27 tutorial screenshots with Japanese menus in them. They have to be redone after the menus are final.
- The game logo already says "SUPER SONICO IN PRODUCTION".
- `lyt_staffcg` (74 textures): the six concert tickets are in English (`build_labels.py`); the letter waits for its style.
- `2dbg` backgrounds: checked at small size. Only signs that are part of the scenery (festival stalls, izakaya, museum) are Japanese; left as they are. "MUSE SHOP Direct" is done.
- `script/param.cat` holds script keywords, not shown text: must stay Japanese.

## 2. `code.bin` strings
About 2,190 entries in the dump, including some that are not real text and need filtering. They cover:
- tutorial pages and pop-ups, unlock banners
- confirm and error dialogs (save, delete, image export, AR card, StreetPass)
- one-line help under menu buttons
- skill, item and gift names with descriptions
- business card choices and Sonico's profile
- place banners

These are fixed slots, so longer English needs a pointer change or free space. Delivered as an IPS/BPS patch.

## 3. Tables
- `textbin/*text.bin`: costume and accessory names and descriptions; staff credits (extracted to `translation/bin/`)
- `lyrics/`: 24 lyric files (extracted to `translation/bin/`)
- `script/param.cat`, `rule.csv`: item and parameter tables (no tool yet)
- `script/flow.tbl`: mail titles, challenge names, tasks and places (`build_mail.py`)
- `mail/`, `challenge/*.txt`: mail and challenge text (`build_mail.py`)

## 4. Not checked yet
- Layout text panes (BCLYT `txt1`)
- 3D backgrounds and models (posters, signs)
- HOME menu title and icon (`exefs`)

## Plan for the proof of concept
1. One `code.bin` pop-up translated through a patch.
2. One menu button: write an ETC1A4 encoder, rebuild one archive, load it through the mod folder.
3. Confirm both in Azahar with screenshots, then show button style options before doing the full set.

**Result (2026-12-22): both work in Azahar.** Style A was chosen by the user.

## Seen in the game
- Title menu, main menu, load, costume select, place select, shoot: heading is a texture (`layout_paneltitle`), help line is `code.bin`.
- Tutorial pages (gravure practice, shoot, Colorful Event): `code.bin`, with screenshots from `tuto_capture`.
- Confirm popups: text is `code.bin`; the YES and NO buttons are already English.
- Save slots: chapter names, "date" and "play time" labels. Source still to check.
- Costume names and descriptions: `textbin` tables. Theme names: `code.bin`.
- Chapter title card and opening movie: texture and video.
