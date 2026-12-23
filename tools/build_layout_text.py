"""Put English into the labels stored inside the layouts (translation/ui/layout_text.txt).

  python build_layout_text.py layout_text.txt ROMFS_SRC OUT_ROMFS [REVIEW]

A text box section (txt1) is made longer when the English needs it, then the archive is
rebuilt. Run after the button and heading tools and before raise_menu_limits.py. Placeholder
text is never touched: a box is only changed if its Japanese is a real label (listed boxes).
"""
import os, re, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_menu_text import box_width
from raise_menu_limits import NARROW

JA = re.compile("[ぁ-んァ-ヶ一-龠]")


def boxes(d):
    """(offset, name, text) of every txt1 section of one layout file."""
    o = struct.unpack_from("<H", d, 6)[0]
    for _ in range(struct.unpack_from("<I", d, 16)[0]):
        size = struct.unpack_from("<I", d, o + 4)[0]
        if d[o:o + 4] == b"txt1":
            cur = struct.unpack_from("<H", d, o + 0x4E)[0]
            to = struct.unpack_from("<I", d, o + 0x58)[0]
            yield o, d[o + 12:o + 28].split(b"\0")[0].decode(), d[o + to:o + to + cur].decode("utf-16le").rstrip("\0")
        o += size


def put(d, o, en):
    size = struct.unpack_from("<I", d, o + 4)[0]
    to = struct.unpack_from("<I", d, o + 0x58)[0]
    raw = en.encode("utf-16le") + b"\0\0"
    buf = max(struct.unpack_from("<H", d, o + 0x4C)[0], len(raw))
    sec = bytearray(d[o:o + to]) + raw
    sec += bytes(-len(sec) % 4)
    # same letter width as the other menu texts, and a box wide enough for one line
    fx, cs = struct.unpack_from("<f", sec, 0x64)[0], struct.unpack_from("<f", sec, 0x6C)[0]
    if fx > 13:
        fx *= NARROW
        struct.pack_into("<f", sec, 0x64, fx)
    need = max(box_width(l, cs, fx / 12) for l in en.split("\n")) + 4
    if struct.unpack_from("<f", sec, 0x44)[0] < need:
        struct.pack_into("<f", sec, 0x44, need)
    struct.pack_into("<HH", sec, 0x4C, buf, len(raw))
    struct.pack_into("<I", sec, 4, len(sec))
    new = bytearray(d[:o]) + sec + d[o + size:]
    struct.pack_into("<I", new, 12, len(new))
    return bytes(new)


def main():
    table, src, out = sys.argv[1:4]
    want = {}
    for l in open(table, encoding="utf-8"):
        if l.strip() and not l.startswith("#"):
            head, en = l.rstrip("\n").split(" | ", 1)
            h = head.split()
            want.setdefault(h[0], []).append((h[1], en.replace("\\n", "\n")))
    review = []
    for arc, items in want.items():
        rel = next(os.path.join(s, arc + ".arc") for s in ("ui", "ui_menu") if os.path.exists(os.path.join(src, s, arc + ".arc")))
        dst = os.path.join(out, rel)
        base = dst if os.path.exists(dst) else os.path.join(src, rel)
        with tempfile.TemporaryDirectory() as t:
            subprocess.run([sys.executable, os.path.join(HERE, "darc.py"), "x", base, t + "/x"], check=True, capture_output=True)
            files = [os.path.join(r, f) for r, _, fs in os.walk(t + "/x") for f in fs if f.endswith(".bclyt")]
            done = set()
            for f in sorted(files):
                d = open(f, "rb").read()
                assert d[:4] == b"CLYT"
                for o, name, ja in sorted(boxes(d), reverse=True):
                    # labels only: Japanese that is not placeholder kana
                    if not JA.search(ja) or re.search("(.)\\1\\1\\1", ja):
                        continue
                    for k, (n, en) in enumerate(items):
                        if n == name:
                            d = put(d, o, en)
                            done.add(k)
                            review.append((arc, name, ja, en))
                assert all(1 for _ in boxes(d))
                open(f, "wb").write(d)
            miss = [items[k][:1] for k in range(len(items)) if k not in done]
            assert not miss, "not found: %s %s" % (arc, miss)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            subprocess.run([sys.executable, os.path.join(HERE, "darc.py"), "build", t + "/x", dst + ".new", "--like", base], check=True, capture_output=True)
            os.replace(dst + ".new", dst)
    print("labels:", len(review), "layouts:", len(want))
    if len(sys.argv) > 4:
        with open(sys.argv[4], "w", encoding="utf-8") as fh:
            for r in review:
                fh.write("%s %s: %s => %s\n" % r)


if __name__ == "__main__":
    main()
