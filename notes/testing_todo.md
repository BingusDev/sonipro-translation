# To check in the game
The user (2026-12-22) wanted translating finished before more testing. This is the running list; tick items off when seen on screen.

Seen so far (build 37cddce): title, load, main menu, Options, Free Mode, Library, Status, Profile, outfit names and descriptions, StreetPass phrases, Yes/No popup, start of the story.

- [ ] The 225 picture labels (built, never installed): readable size, no clipping, right colors
- [ ] Menus not reached: shop, mail, calendar, place names, live show, gravure, AR, DLC
- [x] Tutorial pages (shop, live, office, challenge, photo shoot)
- [x] Choices of 14-15 characters fit their buttons
- [ ] Side stories, chapters 1-11: one job and one outing per route
- [ ] The 983 late main story boxes, e.g. the run-up to the Bellstar live and its results
- [ ] Challenges: one part per route; long rows of dots in 99challengeP091; the last part (Grandma)
- [ ] Phone mails: rows break where we put them (needs the program patch), scrolling, picture symbols, the three reply buttons, titles in the list
- [x] Challenge screen: text fits 7 rows, names, tasks and places not cut
- [ ] Song title art in live shows (all songs, "Arrange ver" tag), the Kichijoji title on the tutorial picture, the handwritten letter
- [ ] Romaji lyrics in live shows: line fits, timing, ☆ and ♪ show; listen for "123" in Jyonetsu Rocket, hoho/hoo in cd08 (Namida), yuku/iku in cd15 (SPACESHIP)
- [ ] Song list (25 lines) and the six concert tickets in the ending pictures
- [x] Staff credits scroll without clipping
- [x] Install the finished build in the real Azahar (backup first), then compare the folders Done 2026-12-22, 1,131 files match; title screen reached.

## Seen 2026-12-22 in the test copy (scenes marked * were opened with the scene jump)
Shop*, mail with sender name*, office menu and its help*, challenge 99challengeN010 with results*, chapter 11 and 13 gaps* (parts of 11mainN050 and 13mainN010), one chapter 4 scene with a complete photo shoot*, one side story (04osubN011)*, live with long lyric lines and results*, Song Select with four CDs*.

Not reached: concert tickets, the handwritten letter, staff credits, calendar, day-off visits, AR, downloadable content, StreetPass messages, route versions of the side stories, the gaps in chapters 3, 6 and 10, most songs' lyrics and title art.

## Added by the audit (`audit.md`), not seen yet
- [x] Popup "Return to the main menu?"
- [x] Hint on the keyboard when entering the player name (new game)
- [ ] A modded 3DS (never tested)
The build of version 0.9.0 was started in the test copy without looking at the screen: the program patch and the files load, and it kept running.

## Seen 2026-12-23 in the test copy, builds 0.9.0 and 0.9.1
Opened with test scenes and temporary program patches (test copy only):
- Staff credits (first part of the roll, no clipping), the handwritten letter, all six concert tickets
- Name entry of a new game: keyboard hint and confirmation popup (both fixed in 0.9.1); "Return to the main menu?"
- AR Mode help (three pages) and its popup; StreetPass: help, card front with all three lists, card back up to the outfit list; Free Mode with its unlock messages; the empty photo album
- Lyric strip: the widest line of every song and other wide lines, 23 lines in one song, none cut
- Twelve of the longest choices; some of the widest dialogue boxes from chapter 3 as text excerpts, not the scenes themselves

Found and fixed: `CHANGELOG.md`, 0.9.1.

Still not seen, normal play will show them: calendar, day-off visits, the scenes with the gaps in chapters 3, 6 and 10, side stories and challenges per route, song title art and most CD pictures, lyric timing song by song, the AR view with a real card, StreetPass exchange, a modded 3DS.
Known and left: on about 400 full three-line boxes the "next" arrow is close to the last letter.
