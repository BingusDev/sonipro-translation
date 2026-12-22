# Decisions log

Newest at the bottom. Each entry is dated and notes who decided.

- **2026-12-22, user:** test targets are Azahar on PC and a modded 3DS (Luma3DS). The patch must work on both.
- **2026-12-22, user:** release only a patch. Never commit or share game files. The repo holds tools, notes and our English text only. Extracted Japanese text stays in `work/`, which is git-ignored.
- **2026-12-22, user:** accuracy matters most. Every line is translated with the whole scene in view: speaker, listener, situation, and *how* it is said (tone, politeness, verbal tics). Never translate lines in isolation. Draft with AI scene by scene, then review against the glossary and the Japanese.
- **2026-12-22, user:** use official English Super Sonico spellings where they exist. The glossary is checked with the user before drafting.
- **2026-12-22, user:** style choices (font, logo, lyrics, and similar) are shown to the user as options with screenshots before deciding.
- **2026-12-22, technical constraint (not a style choice):**
  - English must keep each script's box count unchanged. Lines per box may change, up to 3.
  - Width budget is 232 font px per line.
  - The fit checker enforces both.
- **2026-12-22, user:** plan in notes/plan.md approved. Starting Phase 1: tools, fit checker, and glossary draft.
- **2026-12-22, user:** git author for this repo is anonymous ("SoniPro Translation" <soniprotl@users.noreply.local>), set in the repo-local config only.
- **2026-12-22, user, glossary style:**
  - Keep honorifics. Given-name-first order.
  - 社長 = "President", with "Boss" in teasing lines. プロデューサーさん = "Producer".
  - Verbal tics imitated lightly. Yen and Western dates.
  - 湾フェス = Tokyo Bay Festival / Bay Fest. グラビア = Gravure. プレゼント = Gift.
  - Clients' nameplates = "Client". Cats keep Japanese names (Shu, Cha, Naruto, Ajitama).
  - Calendar = Early Week / Late Week / Weekend.
  - Challenge virtues = Devotion / Comfort / Endurance / Bravery / Encouragement.
  - Izakaya = Tseppelin. Profile titles = Picasso / Runaway / Loner Idol.
- **2026-12-22, user:**
  - Song titles: check official and English-fan names online before choosing.
  - Agency: prefers "Laputa Production", but check fan usage first.
- **2026-12-22, user:** song titles use the official GEORIDE romanisations (Spotify box set, ANN 2015), keeping the game's ☆ styling: HAPPY☆LUCKY STAR!, Jyonetsu Rocket, Hatsukoi Flashlight, Susume, BLUE STAR!, Paradise☆Summer, Dream☆Again, Namida, Start Up.
- **2026-12-22, user:** the agency is "Laputa Productions", matching the fan wiki. Defaults with no objection: Mel; nameplate "TV News". **Glossary v1 locked.**
- **2026-12-22, probe v7:** the builder automatically converts ", " → "，", "~" → "～", and spaces next to colour tags → full-width spaces. English nameplates go through the ＠ override.
- **2026-12-22, pilot:**
  - Prologue and the first office day (550 boxes) were drafted and independently reviewed. 31 review suggestions were applied.
  - The pilot was built and checked in Azahar; screenshots are in notes/screens/pilot/ (git-ignored).
  - Choices are limited to 15 characters, which the checker enforces.
  - Waiting for the user's review of tone and accuracy.
- **2026-12-22, user:** pilot approved ("Looks good, continue"). Scaling the same process to the main story.
- **2026-12-22, user:** シド stays "Sid" (no expansion to Sid Vicious). Crude body words follow the Japanese word: ボイン = knockers, 乳/おっぱい = boobs, 胸 = chest.
- **2026-12-22:** wave 1 (chapters 1–3 part 1) drafted and independently reviewed. 3 meaning slips and about 120 tone and polish fixes applied. 2,950/31,509 units done.
