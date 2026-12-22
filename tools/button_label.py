"""Replace the label on a 128x64 menu button tile (cui_storychoice_wNN) with English text.

  python button_label.py in.bclim out.bclim "CONTINUE" [style]

Styles: caps (matches the tiles that are English in the original game), title, round.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import bclim
import bclim_encode

FACE = (5, 161, 178, 204)  # flat tile colour behind the label
INK = (0, 60, 64, 255)
BAND = (22, 42, 104, 56)  # x0, y0, x1, y1 of the label area inside the frame
STYLES = {"caps": ("arialbd.ttf", 10.8, 0.0), "title": ("trebucbd.ttf", 12.0, 0.15), "round": ("comicbd.ttf", 11.5, 0.15)}
S = 8  # supersampling


def draw_label(tile, text, style="caps"):
    font, size, stroke = STYLES[style]
    im = np.asarray(tile.convert("RGBA")).copy()
    x0, y0, x1, y1 = BAND
    im[y0:y1, x0:x1] = FACE
    old = im[y0 - 4 : y0, x0:x1]  # tops of kanji reach above the band; icons there are lighter than the face
    old[(old[..., 1] < FACE[1] - 4) & (old[..., 0] < 60)] = FACE
    f = ImageFont.truetype(font, int(size * S))
    box = f.getbbox(text, stroke_width=round(stroke * S))
    m = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
    ImageDraw.Draw(m).text((-box[0], -box[1]), text, 255, font=f, stroke_width=round(stroke * S))
    room = (x1 - x0 - 4) * S
    if style == "caps" and m.width * 1.12 < room:  # original English labels are set wide
        m = m.resize((round(m.width * 1.12), m.height), Image.LANCZOS)
    if m.width > room:  # long labels are squeezed sideways, as the game does
        m = m.resize((room, m.height), Image.LANCZOS)
    full = Image.new("L", (128 * S, 64 * S), 0)
    base = 51.5 * S  # baseline of the original English labels
    cap = f.getbbox("H", stroke_width=round(stroke * S))
    top = base - (cap[3] - box[1])
    full.paste(m, (int((x0 + x1) / 2 * S - m.width / 2), int(top)))
    a = np.asarray(full.resize((128, 64), Image.LANCZOS)).astype(float)[..., None] / 255
    out = im * (1 - a) + np.array(INK) * a
    return Image.fromarray(np.where(a > 0.02, np.rint(out), im).clip(0, 255).astype("uint8"), "RGBA")


if __name__ == "__main__":
    data = open(sys.argv[1], "rb").read()
    img = draw_label(bclim.bclim_to_image(data)[0], sys.argv[3], *(sys.argv[4:5]))
    new, n = bclim_encode.encode_like(data, img)
    open(sys.argv[2], "wb").write(new)
    print("blocks encoded:", n)
