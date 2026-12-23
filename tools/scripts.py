"""SoniPro story-script tool: extract units with context, insert English, check fit.

  python tools/scripts.py extract  work/extracted/romfs  work/scenes  translation
  python tools/scripts.py roundtrip work/extracted/romfs            (must be byte-identical)
  python tools/scripts.py build    work/extracted/romfs  translation  build/patch
  python tools/scripts.py check    work/extracted/romfs  translation  [--show N]

Script syntax (see notes/findings.md):
  ￥Key[（地の文）][＠Display]   starts a text box; text lines follow, tab-indented
  ・N（note）                    choice option; its text is the next tab-indented line(s)
  __cmd:args;                    stage direction    【背景：…】 background    ［ＥＮＤ］ end
  // comment     /* block */     ＜n＞…＜n＞ colour tags (1 red, 2 blue, 3 green)

Rules measured in-game (2026-12-22):
  * the number of ￥ boxes per file must not change (adding boxes -> Script Error)
  * lines per box may change; 3 lines fill the box
  * usable line width ~232 font px; advance = CWDH charWidth + 2
  * half-width ',' renders blank; the full-width '，' renders as comma+space, so
    ", " -> "，" at build time (game_text())
  * half-width spaces next to a colour tag are dropped -> become full-width spaces
  * '~' renders as a raised mark -> '～' ; '|' renders as a broken bar (avoid)
  * choice options (・ lines): one line, max 15 characters shown (bottom-screen
    buttons truncate); more than 30 bytes -> Script Error
  * fine: letters digits . ' : ! ? - " ( ) ; & % ☆ ♪ ～ and the ＠Name nameplate
    override (except the protagonist, whose plate always shows the player name)

Repo files (translation/<dir>/<file>.json) hold only ids, a hash of the Japanese
unit, and English. Japanese text and scene sheets stay in work/ (git-ignored).
"""
import hashlib
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

SCRIPT_DIRS = ["script/main", "script/sub", "script/system", "script/99other"]
NEAT_WIDTH = 226  # wider lines touch the frame of the text box
MAX_WIDTH = 232
MAX_LINES = 3
CHOICE_MAX_CHARS = 15  # game shows at most 15 characters per choice; >30 bytes = Script Error
TAG_RE = re.compile("＜[０-９]＞")

# ---------------------------------------------------------------- parsing


def read_lines(path):
    """Lines without terminators; read_eols() gives the matching terminators."""
    return read_lines_eols(path)[0]


def read_lines_eols(path):
    text = open(path, "rb").read().decode("cp932")
    parts = re.split(r"(\r\n|\n)", text)  # some files mix CRLF and LF
    lines = parts[0::2]
    eols = parts[1::2] + [""]
    return lines, eols


SPECIAL = ("￥", "・", "＠", "__", "【", "［", "//", "/*", "*/")


CMD_PARAM = re.compile(r"^[a-z_]+\[")


def is_text(line):
    """Displayed text line: usually tab-indented, but a few originals omit the tab.
    Excludes indented commands/comments and continuation lines of multi-line commands."""
    body = line.lstrip(" \t\u3000")
    if not body:
        return False
    if body.startswith(SPECIAL) or CMD_PARAM.match(body) or body.startswith(";"):
        return False
    return True


def parse(lines):
    """Return list of units. Each unit: dict(kind, start, end, speaker, ctx, branch, ja)."""
    units = []
    in_block = False
    pending = None  # ('box', speaker) or ('choice', label)
    ctx = []
    branch = ""
    head_idx = None
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if in_block:
            if "*/" in line:  # may close at the end of a line of commands
                in_block = False
            i += 1
            continue
        if line.startswith("/*"):
            in_block = "*/" not in line[2:]
            i += 1
            continue
        if line.startswith("//") or not line.strip():
            i += 1
            continue
        if line.startswith("￥"):
            pending = ("box", line[1:])
            head_idx = i
            i += 1
            continue
        if line.startswith("・"):
            pending = ("choice", line[1:])
            i += 1
            continue
        if line.startswith("＠"):
            label = line[1:].strip()
            if label != "選択肢":
                branch = label
            pending = None
            i += 1
            continue
        if line.startswith("__") or line.startswith("【") or line.startswith("［"):
            ctx.append(line.strip())
            if line.startswith("［ＥＮＤ"):
                branch = ""
            i += 1
            continue
        if is_text(line):
            j = i
            while j < n and is_text(lines[j]):
                j += 1
            kind, head = pending if pending else ("other", "")
            units.append(dict(kind=kind, start=i, end=j, head=head, ctx=ctx[-12:], branch=branch,
                              head_idx=head_idx if kind == "box" else None,
                              ja=[l.lstrip("\t") for l in lines[i:j]]))
            ctx = []
            if kind == "box":
                pending = None
            i = j
            continue
        # indented command or other
        ctx.append(line.strip())
        i += 1
    return units


def split_speaker(head):
    """'天城　桜＠？？？' -> (key, narration, display)"""
    key, _, display = head.partition("＠")
    narration = "（地の文）" in key
    key = key.replace("（地の文）", "").strip()
    return key, narration, display


def unit_hash(u):
    return hashlib.sha1("\n".join(u["ja"]).encode("utf-8")).hexdigest()[:12]


def iter_scripts(romfs):
    for d in SCRIPT_DIRS:
        base = os.path.join(romfs, d)
        for fn in sorted(os.listdir(base)):
            if fn.endswith(".txt"):
                yield d.split("/", 1)[1], fn, os.path.join(base, fn)


# ---------------------------------------------------------------- font metrics


_WIDTHS = None


def widths():
    global _WIDTHS
    if _WIDTHS is None:
        sys.path.insert(0, os.path.dirname(__file__))
        from bcfnt_info import parse as fparse

        root = os.path.join(os.path.dirname(__file__), "..", "work", "extracted", "romfs", "font")
        info, mp, wd = fparse(open(os.path.join(root, "font01_Shift_JIS.bcfnt"), "rb").read())
        _WIDTHS = (mp, wd)
    return _WIDTHS


def text_width(s):
    """Width in font px of one displayed line (tags removed)."""
    mp, wd = widths()
    s = TAG_RE.sub("", s)
    w = 0
    for ch in s:
        try:
            b = ch.encode("cp932")
        except UnicodeEncodeError:
            b = b"?"
        code = b[0] if len(b) == 1 else (b[0] << 8) | b[1]
        g = mp.get(code)
        cw = wd[g][2] if g is not None and g in wd else 9
        w += cw + 2
    return w


# ---------------------------------------------------------------- English handling

ASCII_MAP = {
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2014": "--", "\u2013": "-",
    "\u2026": "...", "\u00e9": "e", "\u00e8": "e", "\u00e0": "a", "\u00a0": " ",
}


def normalise(s):
    for k, v in ASCII_MAP.items():
        s = s.replace(k, v)
    return s


def game_text(s):
    """English as the game must receive it (see in-game rules in the module doc)."""
    s = s.replace(", ", "，").replace(",", "，")
    s = s.replace("~", "～")
    s = re.sub(r" (＜[０-９]＞)", "　\\1", s)
    s = re.sub(r"(＜[０-９]＞) ", "\\1　", s)
    return s


def wrap(text, max_width=MAX_WIDTH):
    """Greedy word wrap honouring explicit newlines. Returns list of lines."""
    out = []
    for para in text.split("\n"):
        words = para.split(" ")
        line = ""
        for w in words:
            cand = w if not line else line + " " + w
            if text_width(game_text(cand)) <= max_width or not line:
                line = cand
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def en_to_lines(en):
    """Wrap at NEAT_WIDTH, so letters stay off the frame. A box that would then need a 4th line uses more width."""
    for width in (NEAT_WIDTH, NEAT_WIDTH + 3, MAX_WIDTH):
        lines = wrap(normalise(en), width)
        if len(lines) <= MAX_LINES and max(text_width(game_text(l.rstrip())) for l in lines) <= width:
            break
    return [game_text(l.rstrip()) for l in lines]


# ---------------------------------------------------------------- commands


def cmd_extract(romfs, scenes_out, trans_out):
    total = 0
    for d, fn, path in iter_scripts(romfs):
        lines = read_lines(path)
        units = parse(lines)
        stem = fn[:-4]
        sheet = []
        tmpl = {"file": f"{d}/{fn}", "units": []}
        for k, u in enumerate(units):
            uid = f"{stem}#{k:04d}"
            key, narr, disp = split_speaker(u["head"]) if u["kind"] == "box" else ("", False, "")
            rec = dict(id=uid, kind=u["kind"], speaker=key, narration=narr, display=disp,
                       choice=u["head"] if u["kind"] == "choice" else "", branch=u["branch"],
                       ctx=u["ctx"], ja=u["ja"], hash=unit_hash(u))
            sheet.append(rec)
            tmpl["units"].append(dict(id=uid, hash=rec["hash"], en=""))
        total += len(units)
        os.makedirs(os.path.join(scenes_out, d), exist_ok=True)
        json.dump({"file": f"{d}/{fn}", "units": sheet},
                  open(os.path.join(scenes_out, d, stem + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        tp = os.path.join(trans_out, d, stem + ".json")
        if not os.path.exists(tp):  # never overwrite work in progress
            os.makedirs(os.path.dirname(tp), exist_ok=True)
            json.dump(tmpl, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("units extracted:", total)


_PLATES = None


def default_nameplate(head):
    """English nameplate from glossary/nameplates.json, or None (protagonist / unknown)."""
    global _PLATES
    if _PLATES is None:
        p = os.path.join(os.path.dirname(__file__), "..", "glossary", "nameplates.json")
        _PLATES = json.load(open(p, encoding="utf-8"))
    key, _narr, display = split_speaker(head)
    if key.startswith("○○○○○○"):
        return None
    if display:
        return _PLATES["display"].get(display)
    return _PLATES["speaker"].get(key)


def rebuild(path, en_by_id=None, name_by_id=None):
    """Return new file bytes.
    en_by_id:   {uid: english text}  (missing/empty -> keep Japanese)
    name_by_id: {uid: english nameplate} -> written as the ＠display override on the
                box's ￥ speaker line; the internal speaker key is never changed.
                (The protagonist's plate always shows the player's name.)"""
    lines, eols = read_lines_eols(path)
    lines = list(lines)
    units = parse(lines)
    stem = os.path.basename(path)[:-4]
    for k, u in enumerate(units):
        name = (name_by_id or {}).get(f"{stem}#{k:04d}")
        if name is None and name_by_id is not None and u["kind"] == "box":
            name = default_nameplate(u["head"])
        if name and u["head_idx"] is not None:
            key = lines[u["head_idx"]].split("＠")[0]
            lines[u["head_idx"]] = key + "＠" + normalise(name)
    out = []
    pos = 0
    for k, u in enumerate(units):
        uid = f"{stem}#{k:04d}"
        out.extend(a + b for a, b in zip(lines[pos:u["start"]], eols[pos:u["start"]]))
        en = (en_by_id or {}).get(uid)
        if en:
            eol = eols[u["start"]] or "\r\n"
            new = en_to_lines(en)
            for m, l in enumerate(new):
                last = m == len(new) - 1
                out.append("\t" + l + (eols[u["end"] - 1] if last else eol))
        else:
            out.extend(a + b for a, b in zip(lines[u["start"]:u["end"]], eols[u["start"]:u["end"]]))
        pos = u["end"]
    out.extend(a + b for a, b in zip(lines[pos:], eols[pos:]))
    return "".join(out).encode("cp932")


def cmd_roundtrip(romfs):
    bad = 0
    n = 0
    for d, fn, path in iter_scripts(romfs):
        n += 1
        if rebuild(path) != open(path, "rb").read():
            bad += 1
            print("MISMATCH", d, fn)
    print(f"round-trip: {n - bad}/{n} files byte-identical")
    return bad == 0


def load_translation(trans_dir, d, stem, names=False):
    p = os.path.join(trans_dir, d, stem + ".json")
    if not os.path.exists(p):
        return ({}, {}, {}) if names else ({}, {})
    t = json.load(open(p, encoding="utf-8"))
    en = {u["id"]: u.get("en", "") for u in t["units"]}
    hs = {u["id"]: u["hash"] for u in t["units"]}
    if names:
        return en, hs, {u["id"]: u["name"] for u in t["units"] if u.get("name")}
    return en, hs


_TERMS = None


def terms():
    global _TERMS
    if _TERMS is None:
        p = os.path.join(os.path.dirname(__file__), "..", "glossary", "terms.json")
        _TERMS = json.load(open(p, encoding="utf-8"))["terms"] if os.path.exists(p) else {}
    return _TERMS


def check_file(path, en, hashes):
    """Yield (uid, problem) for one script."""
    lines = read_lines(path)
    units = parse(lines)
    stem = os.path.basename(path)[:-4]
    for k, u in enumerate(units):
        uid = f"{stem}#{k:04d}"
        if uid in hashes and hashes[uid] != unit_hash(u):
            yield uid, "hash mismatch: source changed or units shifted"
        e = en.get(uid)
        if not e:
            continue
        try:
            normalise(e).encode("cp932")
        except UnicodeEncodeError as x:
            yield uid, f"character not encodable: {x.object[x.start:x.end]!r}"
        if u["kind"] == "choice":
            shown = TAG_RE.sub("", game_text(normalise(e)))
            if "\n" in e or len(shown) > CHOICE_MAX_CHARS:
                yield uid, f"choice is {len(shown)} chars (max {CHOICE_MAX_CHARS}, one line): {shown!r}"
            continue
        ls = en_to_lines(e)
        if len(ls) > MAX_LINES:
            yield uid, f"{len(ls)} lines (max {MAX_LINES})"
        for l in ls:
            w = text_width(l)
            if w > MAX_WIDTH:
                yield uid, f"line {w}px > {MAX_WIDTH}: {l!r}"
        if "|" in e:
            yield uid, "'|' renders as a broken bar in-game"
        ja = "".join(u["ja"])
        low = e.lower()
        for jp, forms in terms().items():
            if jp in ja and not any(f.lower() in low for f in forms):
                yield uid, f"glossary (soft): {jp} -> expected {' / '.join(forms)}"
    # structural: box count can't change by construction (one unit -> one block)


def live_text_lines(path):
    """Independent count of displayed lines: strip all comments first, then count text.
    Guards against the parser silently skipping live dialogue."""
    text = "\n".join(read_lines(path))
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return sum(1 for l in text.split("\n") if is_text(l))


def cmd_check(romfs, trans_dir, show=50):
    problems = 0
    for d, fn, path in iter_scripts(romfs):
        units = parse(read_lines(path))
        n, live = sum(u["end"] - u["start"] for u in units), live_text_lines(path)
        if n != live:
            problems += 1
            print(f"{d}/{fn}: parser covers {n} text lines, the script has {live}")
        tp = os.path.join(trans_dir, d, fn[:-4] + ".json")
        have = len(json.load(open(tp, encoding="utf-8"))["units"]) if os.path.exists(tp) else 0
        if have != len(units):
            problems += 1
            print(f"{d}/{fn}: translation file has {have} units, the script has {len(units)}")
    done = total = 0
    for d, fn, path in iter_scripts(romfs):
        en, hashes = load_translation(trans_dir, d, fn[:-4])
        total += len(parse(read_lines(path)))
        done += sum(1 for v in en.values() if v)
        for uid, msg in check_file(path, en, hashes):
            problems += 1
            if problems <= show:
                print(f"{d}/{uid}: {msg}")
    print(f"translated units: {done}/{total}; problems: {problems}")
    return problems == 0


def cmd_build(romfs, trans_dir, out):
    tid = "00040000000FA600"
    n = 0
    for d, fn, path in iter_scripts(romfs):
        en, _, names = load_translation(trans_dir, d, fn[:-4], names=True)
        if not any(en.values()) and not names:
            continue
        data = rebuild(path, en, names)
        for base in (f"azahar/{tid}/romfs", f"luma/titles/{tid}/romfs"):
            p = os.path.join(out, base, "script", d, fn)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(data)
        n += 1
    print("scripts written:", n)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "extract":
        cmd_extract(*sys.argv[2:5])
    elif c == "roundtrip":
        sys.exit(0 if cmd_roundtrip(sys.argv[2]) else 1)
    elif c == "check":
        show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 50
        sys.exit(0 if cmd_check(sys.argv[2], sys.argv[3], show) else 1)
    elif c == "build":
        cmd_build(*sys.argv[2:5])
