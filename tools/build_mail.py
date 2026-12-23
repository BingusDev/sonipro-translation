"""Phone mails, challenge texts and the titles in script/flow.tbl.

  python build_mail.py translation/ui ROMFS_SRC OUT_ROMFS [REVIEW]

Reads mail.txt, challenge.txt and flow.txt from the first folder, checks that everything fits
and writes the game files. The original files give the structure (comment lines, reply labels,
end mark). REVIEW (Japanese next to English, local use only) must stay in work/.

Rules, read from code.bin:
- The mail screen shows 7 rows and breaks a row after 12 characters. build_menu_text.py patches
  that to ROW characters, so rows broken here by pixel width stay as they are.
- A row is stored in 64 bytes; the 7 rows on screen and a challenge text hold 255 characters.
- A reply over 30 bytes is a "Mail Script Error".
- flow.tbl ends in a string pool; the u16 array before it holds the end offset of every string.
"""
import hashlib, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_menu_text import box_width
from make_scene_jump import split
from scripts import game_text

ROW = 48
ICONS = {
    "smile": "笑顔・大", "grin": "笑顔・小", "sparkle": "キラキラ", "heart": "ハート・大", "hearts": "ハート・複数",
    "peace": "チョキ", "fist": "グー", "dash": "ダッシュ", "tears": "涙", "zzz": "ＺＺＺ", "down": "下向き矢印",
    "up": "上向き矢印", "swirl": "渦", "note": "音符", "sweat": "汗",
}
ICON = re.compile(r"\{(\w+)\}")
# table columns, and the pixel size, spacing and scale of the box that shows the text
FLOW_KINDS = {"mail": (190, 1, 1), "title": (190, 0, 0.9), "task": (250, 1, 1.1)}


def px(s, cs=1, scale=1):
    return box_width(ICON.sub("WW", s), cs, scale)


def wrap(text, width, cs=1):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            cand = line + " " + w if line else w
            if line and px(cand, cs) > width:
                out.append(line)
                line = w
            else:
                line = cand
        out.append(line)
    return out


def raw(s):
    s = ICON.sub(lambda m: "[" + ICONS[m[1]] + "]", game_text(s))
    return s.encode("cp932")


def blocks(path):
    out, name = {}, None
    for l in open(path, encoding="utf-8").read().split("\n"):
        if l.startswith("#"):
            continue
        if l.startswith("@"):
            name = l[1:].strip()
            assert name not in out, name
            out[name] = []
        elif name:
            out[name].append(l.rstrip())
    for v in out.values():
        while v and not v[-1]:
            v.pop()
    return out


def main():
    folder, src, out = sys.argv[1:4]
    bad, review = [], []

    def save(rel, data):
        p = os.path.join(out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(data)

    for kind in ("mail", "challenge"):
        texts = blocks(os.path.join(folder, kind + ".txt"))
        names = {f[:-4] for f in os.listdir(os.path.join(src, kind)) if f.endswith(".txt")}
        bad += [f"{kind}: missing {n}" for n in sorted(names - set(texts))]
        bad += [f"{kind}: unknown {n}" for n in sorted(set(texts) - names)]
        for n in sorted(names & set(texts)):
            lines = open(os.path.join(src, kind, n + ".txt"), "rb").read().decode("cp932").split("\r\n")
            body = [l for l in texts[n] if not re.match(r"\d \| ", l)]
            replies = [l.split(" | ", 1)[1] for l in texts[n] if re.match(r"\d \| ", l)]
            while body and not body[-1]:
                body.pop()
            width = 190 if kind == "mail" else 274
            rows = wrap("\n".join(body), width)
            for r in rows:
                if px(r) > width or len(raw(r)) > 60 or len(raw(r).decode("cp932")) > ROW:
                    bad.append(f"{n}: row too long: {r}")
            window = 7 if kind == "mail" else len(rows)
            if kind == "challenge" and len(rows) > 7:
                bad.append(f"{n}: {len(rows)} rows of 7")
            for i in range(max(1, len(rows) - window + 1)):
                size = sum(len(game_text(ICON.sub("1234567", r))) + 1 for r in rows[i : i + window])
                if size > 250:
                    bad.append(f"{n}: {size} characters on one screen")
            is_text = lambda l: l.strip() and not l.startswith(("//", "［", "＠"))
            stop = next((i for i, l in enumerate(lines) if l.startswith(("＠", "［"))), len(lines))
            idx = [i for i in range(stop) if is_text(lines[i])]
            tail = lines[idx[-1] + 1 :]
            slots = [i for i, l in enumerate(tail) if l.startswith("\t")]
            if len(slots) != len(replies):
                bad.append(f"{n}: {len(replies)} replies, game has {len(slots)}")
                continue
            ja = "\n".join(lines[idx[0] : idx[-1] + 1])
            review.append(f"@{n}\nJA: {ja}\nEN: " + "\n".join(body))
            for i, r in zip(slots, replies):
                review.append(f"  reply {tail[i - 1]} {tail[i].strip()} => {r}")
                if len(raw(r)) > 30 or len(r) > 22:
                    bad.append(f"{n}: reply too long ({len(r)}): {r}")
                tail[i] = "\t" + r
            new = [l.encode("cp932") for l in lines[: idx[0]]] + [raw(r) for r in rows]
            new += [raw(l) if i in slots else l.encode("cp932") for i, l in enumerate(tail)]
            save(f"{kind}/{n}.txt", b"\r\n".join(new))

    f = open(os.path.join(src, "script/flow.tbl"), "rb").read()
    pool, ends = split(f)
    strings = [f[pool + a : pool + b] for a, b in zip(ends, ends[1:])]
    kind, seen = None, set()
    for l in open(os.path.join(folder, "flow.txt"), encoding="utf-8"):
        l = l.rstrip("\n")
        if l.startswith("# @"):
            kind = l[3:].split()[0]
        if l.startswith("#") or not l:
            continue
        i, en = l.split(" | ", 1)
        i = int(i)
        width, cs, scale = FLOW_KINDS[kind]
        ja = strings[i].decode("cp932")
        if i in seen or not re.search("[^\0-\x7f]", ja):
            bad.append(f"flow {i}: used twice or not Japanese")
        seen.add(i)
        if px(en, cs, scale) > width:
            bad.append(f"flow {i}: {px(en, cs, scale):.0f} px of {width}: {en}")
        review.append(f"[{kind}] {i} {ja} => {en}")
        strings[i] = raw(en)
    left = [f"{i} {s.decode('cp932')}" for i, s in enumerate(strings) if i not in seen and re.search(rb"[\x80-\xff]", s)]
    new_ends, pos = [0], 0
    for s in strings:
        pos += len(s)
        new_ends.append(pos)
    assert pos < 0x10000 and len(new_ends) == len(ends)
    table = f[: pool - 2 * len(ends)] + struct.pack("<%dH" % len(ends), *new_ends)
    assert len(table) == pool
    assert split(f)[1] == ends and b"".join(f[pool + a : pool + b] for a, b in zip(ends, ends[1:])) == f[pool:]
    save("script/flow.tbl", table + b"".join(strings))
    print("left in Japanese:", left)
    print("problems:", len(bad))
    for b in bad:
        print("  ", b)
    if len(sys.argv) > 4:
        open(sys.argv[4], "w", encoding="utf-8").write("\n".join(review))
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
