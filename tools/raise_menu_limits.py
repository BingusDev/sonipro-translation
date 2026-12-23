"""Raise the text limits of all menu layouts so that English fits.

  python raise_menu_limits.py ROMFS_SRC OUT_ROMFS

English needs about twice as many characters as Japanese in the same width, so each limit
is doubled (the choice buttons get 30). The menus also draw letters about 1.4 times wider than
the font's own size, so the letters are narrowed to NARROW of their width (same height). Names and prices are left alone.
In the dialogue windows only the space between letters shrinks a little (TALK_SPACE), so full lines stay off the frame. The lyric line (22 characters) gets 45 and slightly narrower letters. A layout already in OUT_ROMFS (for example the translated headings) is used as the
source, so run this after the other layout tools.
"""
import glob, os, re, struct, sys

sys.path.insert(0, os.path.dirname(__file__))
from text_limits import panes

SKIP_ARC = re.compile(r"talkwindow|backlog|monolog|staffcg")
SKIP_PANE = re.compile(r"price|^name$")
NARROW = 0.7
TALK_SPACE = 1.8  # was 2; a full 232 px line becomes about 225 px
LYRIC = 0.86  # longest romaji line, 36 characters: 274 of 285 px


def tighten_talk(p, dst):
    data, hit = bytearray(open(dst if os.path.exists(dst) else p, "rb").read()), 0
    for o, name, buf in list(panes(bytes(data))):
        if buf > 100 and struct.unpack_from("<f", data, o + 0x6C)[0] == 2:
            struct.pack_into("<f", data, o + 0x6C, TALK_SPACE)
            hit += 1
    if hit:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(data)
    print(os.path.basename(p), "dialogue panes:", hit)
    return hit


def main():
    src, out = sys.argv[1:3]
    arcs = n = 0
    for p in sorted(glob.glob(os.path.join(src, "ui*", "*.arc"))):
        if SKIP_ARC.search(os.path.basename(p)):
            if "staffcg" not in p:
                arcs, n = arcs + 1, n + tighten_talk(p, os.path.join(out, os.path.relpath(p, src)))
            continue
        orig = open(p, "rb").read()
        dst = os.path.join(out, os.path.relpath(p, src))
        data = bytearray(open(dst, "rb").read() if os.path.exists(dst) else orig)
        base = {(name, i): buf for i, (o, name, buf) in enumerate(panes(orig))}
        sizes = {(name, i): struct.unpack_from("<f", orig, o + 0x64)[0] for i, (o, name, buf) in enumerate(panes(orig))}
        hit = 0
        for i, (o, name, buf) in enumerate(list(panes(bytes(data)))):
            old = base[(name, i)] // 2 - 1
            if SKIP_PANE.search(name) or old < 6:
                continue
            if sizes[(name, i)] > 11:
                narrow = LYRIC if name == "kashi_text" else NARROW if sizes[(name, i)] > 13 else 0.8  # small profile labels
                struct.pack_into("<f", data, o + 0x64, sizes[(name, i)] * narrow)
                if struct.unpack_from("<f", orig, list(panes(orig))[i][0] + 0x6C)[0] == 2:
                    struct.pack_into("<f", data, o + 0x6C, 1)  # wide spacing of the message windows
                hit += 1
            want = 30 if name.startswith("choicetext") else old * 2 + 2
            if name == "text_02" and "mail" in os.path.basename(p):
                want = max(want, 255)  # the mail text, 7 rows at once
            if want * 2 + 2 > buf:
                struct.pack_into("<H", data, o + 0x4C, want * 2 + 2)
                hit += 1
        if hit:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(data)
            arcs, n = arcs + 1, n + hit
            assert len(data) == len(orig) or os.path.exists(dst)
    print("layouts:", arcs, "changes:", n)


if __name__ == "__main__":
    main()
