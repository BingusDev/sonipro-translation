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
