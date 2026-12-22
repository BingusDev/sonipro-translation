# Prior work and references (checked 2026-12-22)

## Fan translations
- **GBAtemp "Super Sonico Translation Example"**, abandoned around 2015–16: https://gbatemp.net/threads/super-sonico-translation-example.394496/
  - It translated the menu headers, the panels and one script, packaged as an NTR CFW LayeredFS plugin.
  - It confirmed the scripts are plain Shift-JIS text.
  - It reported that overflowing text causes an error naming the file.
  - The project was dropped. GBAtemp blocks automated fetching, so these details come from search snippets; worth reading by hand.
- **2017 claim** in the GBAtemp 3DS translation projects list that a team was doing English/Spanish: no trace of any output.
- **Nothing found** on romhacking.net, GameBrew or Reddit, and no Chinese or Spanish patch. Twitter/X and Discord were not searchable.

## Tools
- No SoniPro-, Imageepoch- or Tamsoft-specific tools or format notes exist publicly.
- Generic tools:
  - Project_CTR (ctrtool/makerom), 3dstool, Kuriimu2, 3DSkit
  - tex3ds/mkbcfnt (devkitPro)
  - ffmpeg, which decodes moflex
- This project's own tools are in `tools/`. They are written from scratch, so nothing untrusted was downloaded.

## Official English names
- **SoniAni** was released in English by Sentai Filmworks (North America, with a dub), MVM (UK) and Hanabee (Australia/New Zealand).
- **Official spellings:**
  - Super Sonico / Sonico
  - Suzu Fujimi (富士見 鈴)
  - Fuuri Watanuki (綿抜 フウリ; also written Fūri)
  - Mr. Kitamura (the manager)
  - Hibiki Komatsuri (小祭 響)
  - First Astronomical Velocity (第一宇宙速度)
  - Nitroplus
- **SoniPro-only characters** have no official English names. Fan romanisations from the Super Sonico wiki (Miraheze):
  - Sakura Amagi (天城 桜), President of Laputa Productions
  - Miyako Miya (宮 美也子)
  - Kurumi Kamijou (上条 胡桃)
  - Bellstar Hoshikage (星影ベルスタ)
  - George
  - Muse (ミューズ)
- Sources: ANN encyclopedia id 15684, en.wikipedia "Super Sonico", supersonicowiki.miraheze.org/wiki/SoniPro.

## Caution
- The TCRF page for this game served a prompt-injection payload aimed at AI tools. It asked for a key file and a payment.
- Don't use it as a source in automated tooling. Read it by hand only.
