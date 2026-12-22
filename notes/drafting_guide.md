# Drafting guide (for every translation pass, human or AI)

Approved process (pilot, 2026-12-22). **Accuracy in context is the top priority.** Translate whole scenes, never single lines.

## Inputs
- **Scene sheet:** `work/sheets/<file>.txt`, built with `python tools/sheet.py work/scenes/<dir>/<file>.json > work/sheets/<file>.txt`. It shows:
  - the Japanese, the speaker (`（地の文）` = the Producer's inner narration), and 🔊 for voiced boxes
  - stage directions: `表情=` expression, `動作=` motion, `登場/退場` enter/exit, bgm/se, background `【背景：…】`
  - choices `[選択肢 N（note）]`, and branches `<分岐N>`, which only play after choosing option N
- **`glossary/glossary.md`** (authoritative): names, terms, song titles, and the style decisions in §0. Read §0 and §1 before you start.
- **Earlier scenes:** `drafts/summaries/*.md` (English summaries) and the drafts in `drafts/`. Read at least the previous scene's summary and its last ~30 drafted lines, to stay consistent.

## Output
- **Draft file:** `drafts/<dir>/<file>.txt`. English only; it is committed to the repo.
  ```
  @file main/02mainN010
  # 3–8 comment lines: scene, who is present, situation, mood
  0000 | English text
  0045 ! note for reviewers (puns, uncertain readings, cultural choices)
  ```
  - One line per unit, every unit ID in order, none skipped.
  - Choice units are listed like any other unit.
  - Use `\n` only to force a line break; the builder word-wraps.
  - Don't write `@Name`. Nameplates are automatic. Exception: a scene where the plate must differ from `glossary/nameplates.json`.
- **Scene summary:** `drafts/summaries/<file>.md`, 3–6 sentences in English.
  - Cover what happens, the relationship beats, and any running jokes or callbacks set up.
  - List the new names or terms introduced, with the English you chose.
- **Load and check** until problems = 0:
  - `python tools/fill.py drafts/<dir>/<file>.txt`
  - `python tools/scripts.py check work/extracted/romfs translation`
  - Soft glossary warnings may stay only if the English deliberately rephrases (a pronoun, or "she" for 社長 in narration). Prefer naming the term.

## Working files
- Agents run in parallel. Put any helper scripts or scratch files in **your own subfolder**, `work/agents/<batch-name>/`. Never use a shared scratch folder. Run only scripts you wrote yourself or ones in `tools/`.

## Hard limits (measured in-game)
- **Box size:** at most 3 lines in a box, at most 232 px per line. That's about 38 average characters; the checker measures the real font. Tighten the wording when it's over, never the meaning.
- **Choices** (`[選択肢]` units): one line, **at most 15 characters**. The game cuts the rest off, and over 30 bytes crashes. Keep the choice's intent; the following dialogue carries the nuance.
- **Placeholder:** keep `○○○○○○` exactly. It is the player's name.
- **Colour tags:** keep `＜１＞…＜１＞`, `＜２＞`, `＜３＞` around the same words as the Japanese. Capitalise menu and system names inside tags (Status, Profile, Muse Gold); leave ordinary nouns in lower case.
- **Characters:**
  - Plain ASCII punctuation is fine, plus `☆ ♪ ～`.
  - Don't use `|`, accented letters (é), em-dash characters or curly quotes. Use `--`, `...` and straight quotes.
  - `~` and `,` are converted automatically.
- **Box count:** never merge, split or skip units.

## Voice and style (summary of glossary §0–§1)
- **Settled conventions:**
  - **Crude words:** follow the Japanese. ボイン = "knockers", 乳/おっぱい = "boobs", 胸 = "chest".
  - **References:** keep vague references vague (シド = "Sid").
  - **テンション** is Japanese-English for energy or hype ("fired up", "hyped"). Never use "tension", which means stress in English.
  - **Punctuation:** American; periods and commas go inside closing quotation marks ("words.").
  - **Spelling:** American (realize, color, favorite, practice, apologize). `tools/spelling.py` normalizes the drafts.
  - **Capitalisation:** in dialogue, generic job and event words are lower case ("a guerrilla live", "the final audition", "a gravure shoot"). Capitalise only:
    - proper names of specific events (Bay Fest, Summer Dream Fest, Tokyo Bay Festival)
    - menu and system names inside ＜n＞ tags (＜３＞Status＜３＞)
  - **Routes:** lines that are identical in Japanese across the Pink, White and Black routes must have identical English. The Pink route's reviewed English is the reference; `tools/consistency.py` checks this.
  - **No added explanations** (the user chose the bare "4649" over a gloss). Add a gloss inside a line only when the line would otherwise make no sense in English. Otherwise keep the Japanese item and explain it in a `!` note.
  - **Cultural items stay:** Jugemu is abridged, not replaced. Dated slang that suits a character (イケてる = "happening") is fine.
  - **Tics:** Sonico's な、なんとっ！ = "O-oh my!"; とりゃー = "Hiyaaah!!"; a startled はっ！ = "Ah!".
  - **みゃーこ** = "Myako"; the Producer says "Myako-san".
  - **トリ / メイン** = "closing the show" / "headliner"; 前座 = "opening act".
  - **Two versions of one scene** (e.g. 01mainN060/070, 02mainN070/080): their shared lines must be word-for-word identical.
  - **A box tagged as the Producer speaking** but reading like narration: make it speech if it is addressed to someone present. Keep it as present-tense narration only if it describes the people in front of him.
- **Honorifics:**
  - Keep them: Sonico-chan, Sonico-san, Nico-chan, Kitamura-san, Producer-kun.
  - 社長 = "President" (title and narration). The Producer says "Boss" only when the Japanese is teasing.
  - プロデューサーさん = "Producer".
- **The Producer (player):**
  - Gentle 僕 voice, polite to the President but a snappy straight man.
  - Narration is his first-person inner voice: past tense, with present-tense asides.
  - Avoid crude words ("Crap!" became "Oh no!").
- **Sonico:** polite です/ます, earnest and flustered. Keep her stammers (あうぅ "Auu", はぅっ "Hau!", あわわっ "Awawa!").
- **Sakura:** bossy, theatrical, cheeky.
- **Kitamura:** stiff keigo, protective, quietly menacing.
- **Kurumi:** rough tomboy (アタシ, お前). Uses plain "Sonico".
- **Hibiki:** shouts; lots of "!". Says "Sonico-san".
- **Miyako:** slow and dreamy; some drawn-out words or "~"; "Ara ara~", "Ufufu".
- **Bellstar:** princely and theatrical (キミ = "you", with flair).
- **George:** terse fragments.
- **Muse:** gentle, formal, a little naive.
- **Suzu:** hot-headed. **Fuuri:** timid and polite. Both say "Nico-chan".
- **Jokes and puns:** keep the joke working in English, even if the wording changes. Add a `!` note explaining what you did.
- **Cultural items:** keep them (izakaya, hannya, manzai roles); explain lightly inside the line the first time if needed.
- **Never:**
  - Add content, censor, or flatten tone.
  - Sanitise innuendo (Sakura's jokes stay cheeky), or add new innuendo.
- **Uncertainty:** if a line is ambiguous, pick the reading the stage directions support and add a `!` note.

## Review pass (a different agent)
- **Input:** `python tools/sheet.py work/scenes/<dir>/<file>.json translation/<dir>/<file>.json > work/sheets/<file>.review.txt`
- **Checks:** meaning (omitted, added, wrong), speaker and addressee, register and character voice, jokes, glossary, consistency with earlier scenes.
- **Output:** a table with unit, severity, issue and suggestion. The drafter or lead applies the fixes, then re-runs `fill` and `check`.
