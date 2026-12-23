"""Build the English menu buttons from the user's own extracted RomFS.

  python build_buttons.py translation/ui/buttons.txt work/extracted/romfs OUT_ROMFS [PREVIEW.png]

Writes OUT_ROMFS/ui_menu/panel/*.arc (only archives that change). The output holds game art:
never commit it.
"""
import glob
import multiprocessing as mp
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import bclim
import bclim_encode
import button_label

HERE = os.path.dirname(os.path.abspath(__file__))


def white_label(tile, text):
    im = np.asarray(tile.convert("RGBA")).copy()
    im[14:56, 23:104] = button_label.FACE
    im[6:14, 34:104] = button_label.FACE  # the star sits left of this
    s = button_label.S
    f = ImageFont.truetype("arialbd.ttf", int(16 * s))
    m = Image.new("L", (128 * s, 64 * s), 0)
    ImageDraw.Draw(m).text((64 * s, 32 * s), text, 255, font=f, anchor="mm")
    a = np.asarray(m.resize((128, 64), Image.LANCZOS)).astype(float)[..., None] / 255
    out = im * (1 - a) + np.array((255, 255, 255, 255)) * a
    return Image.fromarray(np.where(a > 0.02, np.rint(out), im).clip(0, 255).astype("uint8"), "RGBA")


def load(path):
    rows = {}
    for line in open(path, encoding="utf-8"):
        if line.strip() and line[0] != "#":
            key, text = (x.strip() for x in line.split("|", 1))
            rows[tuple(key.split())] = text
    return rows


def tool(*a):
    subprocess.run([sys.executable, os.path.join(HERE, "darc.py"), *a], check=True, capture_output=True)


def one(job):
    arc, rows, out = job
    short = os.path.basename(arc)[:-4]
    alias = {short, short.replace("layout_paneltex_", "")}
    used, prev = [], []
    with tempfile.TemporaryDirectory() as tmp:
        tool("x", arc, tmp)
        for t in sorted(glob.glob(tmp + "/**/cui_storychoice_w*.bclim", recursive=True)):
            num = re.search(r"_(w\d\d)", os.path.basename(t)).group(1)
            key = next((k for k in rows if k[0] == num and (len(k) == 1 or k[1] in alias)), None)
            if key is None:
                continue
            data = open(t, "rb").read()
            tile, text = bclim.bclim_to_image(data)[0], rows[key]
            if text.startswith("white: "):
                img = white_label(tile, text[7:])
            else:
                img = button_label.draw_label(tile, text)
            new, _ = bclim_encode.encode_like(data, img)
            assert len(new) == len(data)
            open(t, "wb").write(new)
            used.append(key)
            prev.append((f"{num} {short[-20:]}", bclim.bclim_to_image(new)[0].convert("RGBA")))
        if used:
            tool("build", tmp, os.path.join(out, os.path.basename(arc)), "--like", arc)
    return used, prev


def main():
    rows, src, out = load(sys.argv[1]), sys.argv[2], os.path.join(sys.argv[3], "ui_menu/panel")
    os.makedirs(out, exist_ok=True)
    arcs = sorted(glob.glob(os.path.join(src, "ui_menu/panel/*.arc")))
    with mp.Pool(min(8, os.cpu_count() or 1)) as pool:
        res = pool.map(one, [(a, rows, out) for a in arcs], chunksize=1)
    used = {k for u, _ in res for k in u}
    assert used == set(rows), "labels not used: %s" % sorted(set(rows) - used)
    prev = sorted((p for _, q in res for p in q), key=lambda p: p[0])
    print("tiles", len(prev), "archives", sum(bool(u) for u, _ in res))
    if len(sys.argv) > 4:
        w = 7
        sheet = Image.new("RGB", (w * 200, -(-len(prev) // w) * 116), "white")
        d = ImageDraw.Draw(sheet)
        for i, (n, im) in enumerate(prev):
            im = im.resize((192, 96))
            sheet.paste(im, (i % w * 200, i // w * 116), im)
            d.text((i % w * 200, i // w * 116 + 98), n, fill="black")
        sheet.save(sys.argv[4])


if __name__ == "__main__":
    main()
