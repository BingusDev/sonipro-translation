"""Build code.ips with all menu text (translation/ui/menu/*.txt) and check it.

  python build_menu_text.py translation/ui/menu code.bin OUT.ips [REVIEW.txt]

Line format: `0xOFFSET [0xOFFSET ...] | English`, `\\n` = line break.
Text at 0x20b000 or above is reached through pointers, so it can move: all old text space is
pooled, the English is packed into it and the pointers are updated. Text inside the program
(below 0x20b000) stays in place and must fit. The patch holds only our own text and new
pointers. REVIEW.txt (Japanese next to English, local use only) must stay in work/.
"""
import hashlib
import collections, glob, os, re, struct, sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from scripts import text_width, game_text

BASE, RO, RO_END, DATA = 0x100000, 0x20B000, 0x24F4F8, 0x250000


def width(s):
    return text_width(s)


# Words the script reader compares with script text: two background commands and the name of
# the main character. Translating them stops every scene with "Script Error".
KEEP = {0x249DD8, 0x249DDF, 0x23FC21}

# Program changes: (address, original instruction, new one). The mail screen breaks a row after
# 12 characters; these five make it 48, so the rows made by build_mail.py stay whole.
CODE = [
    (0x189B94, 0xE280000B, 0xE280002F), (0x189BB4, 0xE1A010C0, 0xE1A011C0), (0x205798, 0x1261500C, 0x12615030),
    (0x205890, 0xE3A0500C, 0xE3A05030), (0x2058A8, 0xE350000C, 0xE3500030),
]

# UTF-16 text (the name entry of a new game): (offset, start of the md5 of the Japanese, English).
# It stays in place, same length or shorter. Offsets may be odd multiples of 2: check the md5.
WIDE = [(0x24DCE6, "14b7d780", "Enter name (max 6)"), (0x1AF874, "21b96e5d", "Use the name\n[%ls]?")]

# Text boxes, measured from the layouts: (width px, character spacing, font scale, lines).
# "# @kind" in a text file sets the kind for the lines after it.
KINDS = {
    "popup": (258, 1, 1, 7), "save": (218, 1, 1, 4), "page": (276, 1, 1, 10), "help": (192, 0, 1, 1),
    "keys": (640, 1, 1, 1), "key": (208, 1, 1, 1), "place": (205, 1, 1, 1), "card": (228, 0.2, 0.9, 1),
    "label": (78, 0, 0.8, 1), "value": (168, 0, 1, 1), "item": (194, 1, 1, 1), "about": (256, 1, 1, 2),
    "song": (243, 1, 1, 1), "banner": (246, 1, 1, 2), "outfit": (194, 1, 1, 1), "free": (400, 1, 1, 9),
}


def box_width(s, cs, scale):
    """Drawn width: letters are 17 * 0.7 px for a 12 px font, plus the spacing and 0.8 px (measured in-game)."""
    s = game_text(s)
    return (text_width(s) - 2 * len(s)) * scale + (cs + 0.8) * len(s)


def wrap(s, px, cs=2, scale=1):
    out = []
    for para in s.split("\n"):
        line = ""
        for w in para.split(" "):
            cand = line + " " + w if line else w
            if line and box_width(cand, cs, scale) > px:
                out.append(line)
                line = w
            else:
                line = cand
        out.append(line)
    return out


def load(folder):
    rows = []
    for p in sorted(glob.glob(os.path.join(folder, "*.txt"))):
        kind = "free"
        for n, l in enumerate(open(p, encoding="utf-8"), 1):
            l = l.rstrip("\n")
            if l.startswith("# @"):
                kind = l[3:].split()[0]
            if not l.strip() or l.startswith("#"):
                continue
            head, en = l.split(" | ", 1)
            for h in head.split():
                rows.append((kind, n, int(h, 16), en.replace("\\n", "\n")))
    return rows


def main():
    folder, codep, out = sys.argv[1:4]
    c = open(codep, "rb").read()
    a = np.frombuffer(c[: len(c) // 4 * 4], dtype="<u4")
    ptr = collections.defaultdict(list)
    for i in np.nonzero((a >= BASE + RO) & (a < BASE + RO_END))[0]:
        ptr[int(a[i]) - BASE].append(int(i) * 4)
    rows, problems, review = load(folder), [], []
    offs = {r[2] for r in rows}
    if len(offs) != len(rows):
        problems.append("duplicate offsets: %s" % [hex(o) for o, k in collections.Counter(r[2] for r in rows).items() if k > 1])
    new, free, pack = bytearray(c), [], []
    for addr, old, ins in CODE:
        assert struct.unpack_from("<I", c, addr - BASE)[0] == old, hex(addr)
        struct.pack_into("<I", new, addr - BASE, ins)
    for o, md5, en in WIDE:
        end = next(i for i in range(o, len(c), 2) if c[i : i + 2] == b"\0\0")
        assert hashlib.md5(c[o:end]).hexdigest().startswith(md5), "wrong place %#x" % o
        raw = en.encode("utf-16le")
        assert len(raw) <= end - o, "UTF-16 text too long"
        new[o:end] = raw.ljust(end - o, b"\0")
    for f, n, o, en in rows:
        if o in KEEP:
            problems.append("%s:%d %#x is a script keyword and must stay Japanese" % (f, n, o))
        end = c.index(b"\0", o)
        ja = c[o:end].decode("cp932")
        fmt = re.compile(r"%[0-9]*[ds]")
        if fmt.findall(ja) != fmt.findall(en):
            problems.append("%s:%d placeholders differ: %r %r" % (f, n, ja, en))
        px, cs, scale, limit = KINDS[f]
        lines = wrap(en, px, cs, scale)
        for l in lines:
            if box_width(l, cs, scale) > px:
                problems.append("%s:%d %#x: %d px of %d: %s" % (f, n, o, box_width(l, cs, scale), px, l))
        if len(lines) > limit:
            problems.append("%s:%d %#x: %d lines of %d" % (f, n, o, len(lines), limit))
        txt = "\n".join(game_text(l) for l in lines)  # the plain comma draws blank
        if len(txt) > 250:  # the game cuts pages after about 255 characters
            problems.append("%s:%d %#x: %d characters of 250" % (f, n, o, len(txt)))
        raw = txt.encode("cp932")
        review.append((f, o, ja, txt, max(map(width, lines))))
        if o < RO:
            room = end - o
            while c[o + room] == 0 and (o + room + 1) % 4:
                room += 1
            if c[o + room] != 0:
                room -= 1
            if len(raw) > room:
                problems.append("%s:%d %#x: %d bytes, room %d: %s" % (f, n, o, len(raw), room, txt))
            else:
                new[o : o + max(len(raw), end - o)] = raw.ljust(end - o, b"\0")
            continue
        if not ptr[o]:
            problems.append("%s:%d %#x: no pointer" % (f, n, o))
        if c[o - 1] == 0:
            free.append([o, end + 1])
        pack.append((o, raw + b"\0"))
    # keep any slot that another, untranslated pointer still uses
    keep = []
    for s in free:
        users = [p for p in ptr if s[0] < p < s[1] and p not in offs and ptr[p] and all(r >= DATA or True for r in ptr[p])]
        users = [p for p in users if any(r >= DATA for r in ptr[p])]
        if users:
            keep.append((hex(s[0]), [hex(u) for u in users]))
            s[1] = s[0]
    free = [s for s in free if s[1] > s[0]]
    free.sort()
    merged = []
    for s in free:
        if merged and merged[-1][1] == s[0]:
            merged[-1][1] = s[1]
        else:
            merged.append(list(s))
    merged.append([RO_END + 8, DATA])  # unused end of the read-only page
    assert not any(c[RO_END + 8 : DATA])
    total = sum(e - s for s, e in merged)
    for s, e in merged:
        new[s:e] = bytes(e - s)
    done, moved = {}, 0
    for o, raw in sorted(pack, key=lambda x: -len(x[1])):
        if raw not in done:
            fit = [m for m in merged if m[1] - m[0] >= len(raw)]
            if not fit:
                problems.append("no room for %#x (%d bytes)" % (o, len(raw)))
                continue
            m = min(fit, key=lambda m: m[1] - m[0])
            new[m[0] : m[0] + len(raw)] = raw
            done[raw] = m[0]
            m[0] += len(raw)
        for r in ptr[o]:
            struct.pack_into("<I", new, r, done[raw] + BASE)
            moved += 1
    # patch records
    ips, i, n = b"PATCH", 0, len(c)
    diff = np.nonzero(np.frombuffer(c, "u1") != np.frombuffer(bytes(new), "u1"))[0]
    runs = []
    for d in diff.tolist():
        if runs and d - runs[-1][1] <= 6 and d - runs[-1][0] < 0xF000:
            runs[-1][1] = d + 1
        else:
            runs.append([d, d + 1])
    for s, e in runs:
        if s == 0x454F46:
            s -= 1
        ips += s.to_bytes(3, "big") + (e - s).to_bytes(2, "big") + bytes(new[s:e])
    ips += b"EOF"
    from code_patch import apply

    assert apply(c, ips) == bytes(new)
    # every pointer must reach the intended text
    want = {o: raw for o, raw in pack}
    for o, raw in want.items():
        for r in ptr[o]:
            t = struct.unpack_from("<I", new, r)[0] - BASE
            assert bytes(new[t : t + len(raw)]) == raw
    print("texts:", len(rows), "pointers:", moved, "room left:", sum(m[1] - m[0] for m in merged), "of", total)
    print("slots kept for other users:", keep[:12])
    print("problems:", len(problems))
    for p in problems:
        print("  ", p)
    if problems:
        sys.exit(1)
    open(out, "wb").write(ips)
    if len(sys.argv) > 4:
        with open(sys.argv[4], "w", encoding="utf-8") as fh:
            for f, o, ja, en, w in review:
                fh.write("[%s] %#x (%dpx)\nJA: %s\nEN: %s\n\n" % (f, o, w, ja.replace("\n", " / "), en.replace("\n", " / ")))


if __name__ == "__main__":
    main()
