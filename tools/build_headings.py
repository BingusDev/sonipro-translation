"""Build the English screen headings (white text sheets in layout_paneltitle).

  python build_headings.py translation/ui/headings.txt work/extracted/romfs OUT_ROMFS [PREVIEW.png]

Also raises the help line under the headings from 16 to 32 characters. Output is game data:
never commit it.
"""
import glob
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import bclim
import bclim_encode

HERE = os.path.dirname(os.path.abspath(__file__))
CELL_W, CELL_H, ROOM, S = 136, 24, 129, 8


def tool(name, *a):
    subprocess.run([sys.executable, os.path.join(HERE, name), *a], check=True, capture_output=True)


def draw(im, col, row, text):
    x, y = col * CELL_W, row * CELL_H
    im[y:y + CELL_H, x:x + CELL_W] = (255, 255, 255, 0)
    f = ImageFont.truetype("ariblk.ttf", 18 * S)
    left, _, right, _ = f.getbbox(text)
    m = Image.new("L", (right - left, CELL_H * S), 0)
    ImageDraw.Draw(m).text((-left, 18.5 * S), text, 255, font=f, anchor="ls")
    w = min(ROOM, (right - left) / S)
    m = m.resize((round(w), CELL_H), Image.LANCZOS)
    im[y:y + CELL_H, x + 3:x + 3 + m.width, 3] = np.asarray(m)
    return (right - left) / S / w


def main():
    sheets, cur = {}, None
    for line in open(sys.argv[1], encoding="utf-8"):
        line = line.strip()
        if line.startswith("@"):
            cur = sheets.setdefault(line[1:], [])
        elif line and line[0] != "#":
            cur.append(line)
    rel = "ui_menu/layout_paneltitle.arc"
    arc, out = os.path.join(sys.argv[2], rel), os.path.join(sys.argv[3], rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    prev = []
    with tempfile.TemporaryDirectory() as tmp:
        tool("darc.py", "x", arc, tmp)
        for name, rows in sheets.items():
            assert len(rows) == 30, (name, len(rows))
            t = glob.glob(tmp + "/**/%s.bclim" % name, recursive=True)[0]
            data = open(t, "rb").read()
            im = np.asarray(bclim.bclim_to_image(data)[0].convert("RGBA")).copy()
            for i, text in enumerate(rows):
                if text != "-":
                    q = draw(im, i // 10, i % 10, text)
                    if q > 1.25:
                        print("squeezed %.2f: %s" % (q, text))
            new, n = bclim_encode.encode_like(data, Image.fromarray(im, "RGBA"))
            assert len(new) == len(data)
            open(t, "wb").write(new)
            print(name, "blocks", n)
            prev.append(bclim.bclim_to_image(new)[0].convert("RGBA"))
        tool("darc.py", "build", tmp, tmp + ".arc", "--like", arc)
        tool("text_limits.py", "set", tmp + ".arc", out, "helptext_00=32")
        os.remove(tmp + ".arc")
    if len(sys.argv) > 4:
        sh = Image.new("RGBA", (420 * 3, 250), (20, 110, 230, 255))
        for i, p in enumerate(prev):
            sh.alpha_composite(p.crop((0, 0, 416, 250)), (i * 420, 0))
        sh.save(sys.argv[4])


if __name__ == "__main__":
    main()
