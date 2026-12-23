# Risks and plan (the original plan, approved 2026-12-22; kept for reference)

## Biggest risks
1. **Text box width and the overflow error.**
   - Japanese lines are capped at 22 full-width characters × 3 lines, and overflow reportedly crashes with an error.
   - English needs roughly 1.5–2× the characters. If half-width ASCII counts as one byte per character, we get about 44 characters a line. That is tight but workable, given proportional glyphs.
   - If the renderer uses fixed cells, or counts characters rather than pixels, we'll need a code patch: a proportional renderer, or a smaller font.
   - Splitting long lines into extra boxes is possible, but voiced boxes need care.
   - *First thing to measure in Phase 1.*
2. **Name entry.** The protagonist's name (○○○○○○) is typed on a Japanese keyboard screen. Latin input may need a keyboard or code patch, or else a fixed default name.
3. **Hard-coded strings in code.bin.** About 2,200 strings. Short ones can be replaced in place; longer ones must move to free space and have their pointers repointed. This needs disassembly work, delivered as IPS/BPS.
4. **Volume.** About 800k Japanese characters, roughly 350–450k English words. AI drafting is fast; **your review time is the bottleneck**. I'll put your review where it matters most: the main story, and lines I flag as uncertain.
5. **Speaker names are also lookup keys.** `￥天城　桜` may drive the nameplate, the voice and the face. We'll probably translate nameplates through the `＠Display` override or a name table rather than renaming the keys.
6. **Baked-text images.** About 100–150 unique textures plus layouts. Re-encoding ETC1 loses some quality, and English labels must fit the art.
7. **Song lyrics.** 46 bytes a line, and lyrics are timed to the singing. This is a style choice for you: translated, romaji, or both.
8. **Choice length.** The game shows at most 15 characters per choice. That is enough for most choices but forces terse English (843 choices). A code patch to show 30 characters is a candidate for Phase 1.
9. **Coverage testing.** Branching choices, sub-events, mails and challenges are spread across a long calendar. We'll need save states, a script-coverage checklist, and possibly a debug flag to jump to scenes.

Low risk: the opening movie needs no change, the voice audio needs no subtitles, the LayeredFS layout is the same on Azahar and Luma, and no RomFS rebuild is needed.

## Plan
### Phase 1: engine limits and tooling (before translating)
- Measure:
  - the real line and box limits for ASCII
  - proportional vs fixed rendering
  - what the overflow error looks like
  - nameplate handling
  - ＜n＞ tag colours
  - Latin name entry
- **Script tools.** Extract every script into a keyed working file: file, box id, speaker, the stage directions as context, Japanese, English. Insert English back while keeping all commands byte-exact. Add an automatic **fit checker** that uses the real font widths.
- **Tools for the rest of the text:** challenge/mail text, textbin records, lyrics, staff credits, param.cat/rule.csv, and a code.bin string table plus IPS patcher.
- **Image tools:** BCLIM encoder, darc rebuild (already written), and a BCLYT text-pane check.
- **Release builder:** takes the user's own .3ds and outputs `luma/` and `azahar/` mod folders. It ships only our English data and diffs, never game files.

### Phase 2: glossary (you approve before drafting)
- Characters with age, role, personality, speech style and how they address others; songs; costumes and items; places; game terms (Muse Gold, Colorful Points, the job types).
- Official spellings where they exist, with each name's source noted.
- Style questions for you: honorifics (-chan/-san) or not, name order, the "President" vs "the boss" kind of register, and units/dates.

### Phase 3: draft, scene by scene
- Order: main story → system/tutorial → sub events → mails/challenges/items → lyrics.
- Each scene is drafted whole. The model gets:
  - the glossary and character sheets
  - the previous scene's summary
  - every stage direction (expressions, motions, choices)
  - which branch the scene is in
- Lines I'm unsure about are flagged with a note, not smoothed over.

### Phase 4: review passes
1. Meaning against the Japanese: a line-by-line second model pass that reads the whole scene.
2. Glossary and consistency: names, terms, each character's voice.
3. Fit: automatic width check, then in-game screenshots of every box layout type.
4. You review flagged lines and spot-check scenes.

### Phase 5: style options (screenshots for you to pick from)
- Font: the built-in ASCII glyphs, or a custom font. Logo: keep it, or add an English logo. Lyrics: translated, romaji, or both. Nameplates. UI art.

### Phase 6: images and UI
- Redraw the baked-text textures in the chosen style, then test every menu.

### Phase 7: release
- Patch-only package and install guide for Azahar and Luma, with a version number and changelog.
