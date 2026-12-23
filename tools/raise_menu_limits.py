"""Raise the text limits of all menu layouts so that English fits.

  python raise_menu_limits.py ROMFS_SRC OUT_ROMFS

English needs about twice as many characters as Japanese in the same width, so each limit
is doubled (the choice buttons get 30). Dialogue windows, names, prices and lyrics are left
alone. A layout already in OUT_ROMFS (for example the translated headings) is used as the
source, so run this after the other layout tools.
"""
import glob, os, re, struct, sys

sys.path.insert(0, os.path.dirname(__file__))
from text_limits import panes

SKIP_ARC = re.compile(r"talkwindow|backlog|livegame|monolog|staffcg")
SKIP_PANE = re.compile(r"price|^name$")

src, out = sys.argv[1:3]
arcs = n = 0
for p in sorted(glob.glob(os.path.join(src, "ui*", "*.arc"))):
    if SKIP_ARC.search(os.path.basename(p)):
        continue
    orig = open(p, "rb").read()
    dst = os.path.join(out, os.path.relpath(p, src))
    data = bytearray(open(dst, "rb").read() if os.path.exists(dst) else orig)
    base = {(name, i): buf for i, (o, name, buf) in enumerate(panes(orig))}
    hit = 0
    for i, (o, name, buf) in enumerate(list(panes(bytes(data)))):
        old = base[(name, i)] // 2 - 1
        if SKIP_PANE.search(name) or old < 6:
            continue
        want = 30 if name.startswith("choicetext") else old * 2 + 2
        if want * 2 + 2 > buf:
            struct.pack_into("<H", data, o + 0x4C, want * 2 + 2)
            hit += 1
    if hit:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(data)
        arcs, n = arcs + 1, n + hit
        assert len(data) == len(orig) or os.path.exists(dst)
print("layouts:", arcs, "text boxes raised:", n)
