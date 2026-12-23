"""Redraw the Japanese words that are part of menu pictures.

  python build_labels.py translation/ui/labels.txt work/extracted/romfs OUT_ROMFS [PREVIEW_DIR]

Table format:
  @texture[:md5start] [archive ...]     picture to edit, everywhere it appears (or only in those archives)
  x0,y0,x1,y1 | style | text            clear that rectangle and draw the text in it
  x0,y0,x1,y1+x0,y0,x1,y1 | ...         a label the game joins from two pieces
  x0,y0,x1,y1 | ticket... | text       here the points are the two ends of the middle of a slanted line
  "/" starts a new line, "*" draws a star. "-" as text only clears.

Rectangles come from the picture panes of the layouts. Archives already present in OUT_ROMFS
are edited in place. Output is game data: never commit it.
"""
import collections
import glob
import hashlib
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import bclim
import bclim_encode

HERE = os.path.dirname(os.path.abspath(__file__))
S = 6  # supersampling
W, K = (255, 255, 255), (0, 0, 0)
BLUE = ((0, 120, 255), (100, 170, 255))
# font, letter height px, fill (top, bottom), outlines [(px, colour)] inside to outside, glow (px, colour), extras
STYLES = {
    "deco": dict(font="Candarab.ttf", cap=14, fill=(W, W), lines=[(1, (40, 40, 40))], first=(255, 0, 200), narrow=0.6),
    "note": dict(font="trebucbd.ttf", cap=8, fill=(W, W), lines=[(1, (50, 50, 60))], align="l"),
    "bubble": dict(font="tahomabd.ttf", cap=8.5, fill=((20, 40, 20),) * 2, bg="row"),
    "pink": dict(font="ariblk.ttf", cap=11, fill=(W, W), lines=[(0.7, (190, 20, 110))], bg="flat"),
    "pinkup": dict(font="ariblk.ttf", cap=11, fill=(W, W), lines=[(0.7, (190, 20, 110))], bg="flat", turn=90),
    "blue": dict(font="ariblk.ttf", cap=12, fill=BLUE, lines=[(1.6, W)]),
    "bluebig": dict(font="ariblk.ttf", cap=17, fill=BLUE, lines=[(2, W)]),
    "bluesmall": dict(font="ariblk.ttf", cap=8.5, fill=BLUE, lines=[(1.2, W)], align="l"),
    "whitesmall": dict(font="ariblk.ttf", cap=8.5, fill=(W, W), lines=[(1.2, (40, 90, 190))], align="l"),
    "sky": dict(font="ariblk.ttf", cap=16, fill=((190, 240, 255), (40, 170, 225)), lines=[(1.2, W), (2.4, (90, 200, 235))]),
    "skydown": dict(font="ariblk.ttf", cap=14, fill=((190, 240, 255), (40, 170, 225)), lines=[(1, W), (2, (90, 200, 235))], turn=-90),
    "theme": dict(font="ariblk.ttf", cap=11, fill=(W, W), lines=[(1.5, (50, 110, 210))], align="l"),
    "place": dict(font="ariblk.ttf", cap=11, fill=(W, (225, 235, 255)), lines=[(1.5, (50, 110, 210))]),
    "plain": dict(font="ariblk.ttf", cap=12, fill=(W, W), align="l"),
    "tab": dict(font="trebucbd.ttf", cap=8, fill=(W, W), lines=[(0.8, (20, 60, 70))], bg="row", align="l"),
    "steel": dict(font="ariblk.ttf", cap=17, fill=(W, (165, 165, 170)), lines=[(2, (70, 70, 70)), (3.4, W)], narrow=0.62),
    "gyroon": dict(font="ariblk.ttf", cap=7.5, fill=(W, W), lines=[(0.8, (0, 215, 225))], bg="row", align="l"),
    "gyrooff": dict(font="ariblk.ttf", cap=7.5, fill=((140, 150, 150),) * 2, lines=[(0.8, (60, 85, 90))], bg="row", align="l"),
    "bestpos": dict(font="trebucbd.ttf", cap=7.5, fill=(W, W), bg="row", align="l"),
    "bestang": dict(font="ariblk.ttf", cap=8.5, fill=(W, W), lines=[(1, (215, 200, 0))], bg="row", align="l"),
    "tilt": dict(font="ariblk.ttf", cap=12, fill=(W, W), lines=[(1.5, (60, 115, 200))], first=(255, 225, 0), turn=13),
    "camera": dict(font="ariblk.ttf", cap=12, fill=(W, W), lines=[(1.5, (60, 115, 200))]),
    "tagwhite": dict(font="ariblk.ttf", cap=11, fill=(W, W), bg="flat"),
    "tagblack": dict(font="ariblk.ttf", cap=11, fill=((15, 15, 20),) * 2, bg="flat"),
    "question": dict(font="ariblk.ttf", cap=9, fill=(W, W), lines=[(1, (20, 110, 120))]),
    "card": dict(font="ariblk.ttf", cap=8.5, fill=(W, W), bg="row", align="l"),
    "glowblack": dict(font="ariblk.ttf", cap=13, fill=(W, W), glow=(3.5, (25, 25, 25))),
    "glowpink": dict(font="ariblk.ttf", cap=13, fill=(W, W), glow=(3.5, (255, 80, 140))),
    "glowcyan": dict(font="ariblk.ttf", cap=13, fill=(W, W), glow=(3.5, (0, 195, 225))),
    "glowred": dict(font="ariblk.ttf", cap=13, fill=(W, W), glow=(3.5, (255, 90, 75))),
    "glowblue": dict(font="ariblk.ttf", cap=13, fill=(W, W), glow=(3.5, (60, 90, 255))),
    "glowsky": dict(font="ariblk.ttf", cap=13, fill=(W, W), glow=(3.5, (50, 150, 255))),
    "glowgold": dict(font="ariblk.ttf", cap=13, fill=(W, W), glow=(3.5, (235, 160, 0))),
    "down": dict(font="ariblk.ttf", cap=13, fill=((225, 230, 255), (140, 150, 185)), glow=(3.5, (40, 60, 165))),
    "live": dict(font="ariblk.ttf", cap=10, fill=((205, 170, 0),) * 2, lines=[(1.6, W)], glow=(3, (225, 210, 0))),
    "livegrey": dict(font="ariblk.ttf", cap=10, fill=((135, 135, 135),) * 2, lines=[(1.6, W)], glow=(3, (170, 170, 170))),
    "bought": dict(font="ariblk.ttf", cap=8, fill=((205, 255, 40),) * 2, bg="flat"),
    "shop": dict(font="arialbd.ttf", cap=7.5, fill=((0, 25, 40),) * 2, bg="row"),
    "direct": dict(font="ariblk.ttf", cap=15, fill=((30, 30, 30),) * 2, lines=[(2, W)], glow=(2.5, (0, 160, 170))),
    "tiny": dict(font="tahomabd.ttf", cap=7.5, fill=(W, W), lines=[(0.7, (40, 90, 100))], narrow=0.62),
    "part": dict(font="ariblk.ttf", cap=10, fill=(W, W), lines=[(1, (60, 150, 170))], narrow=0.6),
    "mail": dict(font="ariblk.ttf", cap=10.5, fill=(W, W), lines=[(1.4, (20, 125, 140))], align="l"),
    "call": dict(font="trebucbd.ttf", cap=8, fill=(W, W), lines=[(0.8, (20, 125, 140))], align="l"),
    "sender": dict(font="ariblk.ttf", cap=8, fill=(W, W), lines=[(1.2, (45, 45, 45))], bg=(48, 64, 66)),
    "legal": dict(font="segoeui.ttf", cap=7.6, fill=((60, 60, 60),) * 2, bg="flat"),
    "legalred": dict(font="segoeuib.ttf", cap=10, fill=((235, 0, 0),) * 2, bg="flat"),
    "legalhead": dict(font="ariblk.ttf", cap=9, fill=((255, 200, 0),) * 2, lines=[(1, (20, 20, 20))], bg="flat"),
    # small words inside the tutorial screenshots
    "caphead": dict(font="ariblk.ttf", cap=8.5, fill=(W, W), bg=(16, 122, 255), align="l", narrow=0.6),
    "caphelp": dict(font="tahoma.ttf", cap=5.2, fill=(W, W), bg=(16, 122, 255), narrow=0.6),
    "capbtn": dict(font="arialbd.ttf", cap=5.2, fill=((0, 60, 64),) * 2, bg="fill", narrow=0.55),
    "caplit": dict(font="arialbd.ttf", cap=5.2, fill=((0, 130, 145),) * 2, bg="fill", narrow=0.55),
    "captilt": dict(font="ariblk.ttf", cap=6.5, fill=(W, W), turn=13, bg="fill", narrow=0.55),
    "capbar": dict(font="ariblk.ttf", cap=7, fill=(W, W), bg=(16, 122, 255)),
    "capsky": dict(font="ariblk.ttf", cap=8.5, fill=((190, 240, 255), (40, 170, 225)), lines=[(0.8, W)], bg="fill"),
    "caprow": dict(font="trebucbd.ttf", cap=5.5, fill=(W, W), lines=[(0.5, (20, 60, 70))], bg="fill", align="l"),
    "capbest": dict(font="ariblk.ttf", cap=5, fill=(W, W), bg="fill", narrow=0.6),
    "capcam": dict(font="ariblk.ttf", cap=6, fill=((205, 170, 0),) * 2, lines=[(1, W)], bg="fill", narrow=0.55),
    "capblue": dict(font="ariblk.ttf", cap=6.8, fill=(W, W), glow=(1.8, (60, 90, 255)), bg="fill"),
    "capgold": dict(font="ariblk.ttf", cap=6.8, fill=(W, W), glow=(1.8, (235, 160, 0)), bg="fill"),
    "capred": dict(font="ariblk.ttf", cap=6.8, fill=(W, W), glow=(1.8, (255, 90, 75)), bg="fill"),
    "capdown": dict(font="ariblk.ttf", cap=6.8, fill=((225, 230, 255), (160, 170, 205)), glow=(1.8, (40, 60, 165)), bg="fill"),
    "cappink": dict(font="ariblk.ttf", cap=6.8, fill=(W, W), glow=(1.8, (255, 80, 140)), bg="fill"),
    "capcyan": dict(font="ariblk.ttf", cap=6.8, fill=(W, W), glow=(1.8, (0, 195, 225)), bg="fill"),
    "capblack": dict(font="ariblk.ttf", cap=6.8, fill=(W, W), glow=(1.8, (25, 25, 25)), bg="fill"),
    "song": dict(font="ariblk.ttf", cap=12, fill=((45, 130, 255),) * 2, lines=[(1.6, W)]),
    "songtag": dict(font="ariblk.ttf", cap=7.5, fill=((45, 130, 255),) * 2, lines=[(1.2, W)]),
    # slanted lines on the concert tickets of the ending: band = height of the old text
    "ticket": dict(font="ariblk.ttf", cap=11, fill=(W, (235, 230, 215)), lines=[(1.8, (75, 45, 30))], align="l", band=24),
    "ticketsub": dict(font="arialbd.ttf", cap=6.6, fill=(W, W), lines=[(1.5, (75, 45, 30))], align="l", band=17),
    "poster": dict(font="arialbd.ttf", cap=7.8, fill=((0, 60, 64),) * 2, bg="flat"),
}


def star(size):
    a = np.arange(10) * np.pi / 5 - np.pi / 2
    r = np.where(np.arange(10) % 2, 0.42, 1.0) * size / 2
    return [(size / 2 + x, size / 2 + y) for x, y in zip(np.cos(a) * r, np.sin(a) * r)]


def line_mask(text, st):
    """Hi-res mask of one line (cap height = st cap), and the x where the first letter ends."""
    px = st["cap"] * S
    f = ImageFont.truetype(st["font"], 200)
    box = f.getbbox("H")
    size = 200 * px / (box[3] - box[1])
    f = ImageFont.truetype(st["font"], round(size))
    H = f.getbbox("H")
    x, parts = 0, []
    for i, t in enumerate(text.split("*")):
        if i:
            parts.append((x, None)); x += px * 1.15
        if t:
            parts.append((x, t)); x += f.getlength(t)
    im = Image.new("L", (int(x) + 8, int(px * 1.9)), 0)
    d = ImageDraw.Draw(im)
    for x0, t in parts:
        if t is None:
            d.polygon([(x0 + a, b + px * 0.25) for a, b in star(px * 1.1)], fill=255)
        else:
            d.text((x0, px * 0.3 - H[1]), t, 255, font=f)
    first = int(f.getlength(text[0]))
    bb = im.getbbox()
    return im.crop((bb[0], 0, bb[2], im.height)), first - bb[0]


def grow(m, r):
    r = round(r * S)
    if r < 1:
        return m
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    pts = np.argwhere(x * x + y * y <= r * r) - r
    a = np.asarray(m)
    p = np.pad(a, r)
    out = np.zeros_like(a)
    edge = [(dy, dx) for dy, dx in pts if (dy * dy + dx * dx) >= (r - 1.5) ** 2 or (dy, dx) == (0, 0)]
    for dy, dx in edge:
        out = np.maximum(out, p[r + dy:r + dy + a.shape[0], r + dx:r + dx + a.shape[1]])
    return Image.fromarray(out)


def render(text, st, w, h, log):
    """RGBA float picture (h, w, 4), premultiplied, of the text fitted into w x h."""
    turn = st.get("turn", 0)
    pad = (max([l[0] for l in st.get("lines", [])] + [st["glow"][0] * 0.8 if "glow" in st else 0]) + 0.5)
    cw, ch = (h, w) if abs(turn) == 90 else (w, h)
    rows = text.split("/")
    if turn and abs(turn) != 90:
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        rw, rh = cw / c - 2, (ch - cw * s * 0.8) / c + 6 * (len(rows) - 1)
    else:
        rw, rh = cw, ch
    st = dict(st)
    gap = 1.22
    top = (rh - 2 * pad) / (1 + gap * (len(rows) - 1)) / (1.0 if text.upper() == text else 1.08)
    st["cap"] = min(st["cap"], top)
    narrow = st.get("narrow", 0.7)
    masks = [line_mask(t, st) for t in rows]
    wide = max(m.width for m, _ in masks) / S
    room = rw - 2 * pad
    if wide * narrow > room:  # still too long: smaller letters as well
        st["cap"] *= room / (wide * narrow)
        masks = [line_mask(t, st) for t in rows]
        wide = max(m.width for m, _ in masks) / S
    q = min(1, room / wide)
    log.append((st["cap"], q))
    big = Image.new("L", (round(cw * S), round(ch * S)), 0)
    one = Image.new("L", big.size, 0)
    capx = st["cap"] * S
    y = (ch * S - capx * (1 + gap * (len(rows) - 1))) / 2
    for m, fx in masks:
        nw = max(1, round(m.width * q))
        m = m.resize((nw, m.height), Image.LANCZOS)
        x = pad * S if st.get("align") == "l" else (cw * S - nw) / 2
        x, yy = round(x), round(y - capx * 0.3)
        big.paste(m, (x, yy), m)
        if "first" in st:
            a = np.asarray(m).copy()
            a[:, round(fx * q):] = 0
            if not one.getbbox():
                fm = Image.fromarray(a)
                one.paste(fm, (x, yy), fm)
        y += capx * gap
    if turn:
        if abs(turn) == 90:
            big, one = (i.transpose(Image.ROTATE_90 if turn > 0 else Image.ROTATE_270) for i in (big, one))
        else:
            big, one = (i.rotate(turn, Image.BICUBIC) for i in (big, one))
    out = np.zeros((big.height, big.width, 4))

    def over(mask, colour):
        nonlocal out
        a = np.asarray(mask).astype(float)[..., None] / 255
        c = np.concatenate([np.broadcast_to(colour, a.shape[:2] + (3,)), np.full(a.shape, 255.0)], 2)
        out = out * (1 - a) + c * a

    if "glow" in st:
        r, c = st["glow"]
        g = grow(big, r * 0.45).filter(ImageFilter.GaussianBlur(r * 0.38 * S))
        over(g.point(lambda v: min(255, int(v * 1.7))), c)
    for r, c in reversed(st.get("lines", [])):
        over(grow(big, r), c)
    t = np.linspace(0, 1, big.height)
    if turn == 0:
        a0, a1 = (ch * S - capx) / 2, (ch * S + capx) / 2
        t = np.clip((np.arange(big.height) - a0) / (a1 - a0), 0, 1) if len(rows) == 1 else t
        ramp = np.array(st["fill"][0]) * (1 - t[:, None]) + np.array(st["fill"][1]) * t[:, None]
        fill = np.broadcast_to(ramp[:, None], (big.height, big.width, 3))
    elif abs(turn) == 90:
        t = np.linspace(0, 1, big.width) if turn > 0 else np.linspace(1, 0, big.width)
        ramp = np.array(st["fill"][0]) * (1 - t[:, None]) + np.array(st["fill"][1]) * t[:, None]
        fill = np.broadcast_to(ramp[None], (big.height, big.width, 3))
    else:
        fill = np.broadcast_to(np.array(st["fill"][0], float), (big.height, big.width, 3))
    over(big, fill)
    if "first" in st:
        over(one, st["first"])
    return out.reshape(h, S, w, S, 4).mean((1, 3))


def slant_zone(im, line, st):
    x0, y0, x1, y1 = line
    n = float(np.hypot(x1 - x0, y1 - y0))
    yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]
    along = ((xx - x0) * (x1 - x0) + (yy - y0) * (y1 - y0)) / n
    off = ((yy - y0) * (x1 - x0) - (xx - x0) * (y1 - y0)) / n
    return (along > -3) & (along < n + 3) & (abs(off) < st["band"] / 2) & (xx < 400) & (yy < 240)


def wipe(im, hole):
    """Replace the marked pixels by a smooth blend of what surrounds them (picture area 400 x 240)."""
    a = im[:240, :400].astype(float)
    hole = hole[:240, :400]
    known = ~hole

    def around(v):
        q = np.pad(v, ((1, 1), (1, 1)) + ((0, 0),) * (v.ndim - 2), mode="edge")
        return q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]

    while not known.all():
        num, den = around(a * known[..., None]), around(known.astype(float))
        new = ~known & (den > 0)
        a[new] = (num / np.maximum(den, 1)[..., None])[new]
        known = known | new
    for _ in range(300):
        a[hole] = (around(a) / 4)[hole]
    im[:240, :400] = np.clip(np.rint(a), 0, 255).astype(np.uint8)


def put_slanted(im, line, st, text, log):
    """Draw text along a slanted line; its left end and middle height are the first point."""
    x0, y0, x1, y1 = line
    w, h = int(round(np.hypot(x1 - x0, y1 - y0))), int(st["band"] + 6)
    canvas = np.zeros((h + 2 * w, 2 * w, 4))  # rotate about the left end of the line
    canvas[w:w + h, w:] = render(text, st, w, h, log)
    t = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGBA").rotate(
        np.degrees(np.arctan2(y0 - y1, x1 - x0)), Image.BICUBIC, center=(w, w + h / 2))
    full = Image.new("RGBA", (im.shape[1], im.shape[0]))
    full.paste(t, (x0 - w, int(round(y0 - w - h / 2))))
    new = np.asarray(full).astype(float)
    al = new[..., 3:] / 255
    im[..., :3] = np.clip(np.rint(im[..., :3] * (1 - al) + new[..., :3]), 0, 255).astype(np.uint8)


def put(im, rects, style, text, log):
    st = STYLES[style]
    if "band" in st:
        return put_slanted(im, rects[0], st, text, log)
    w, h = sum(r[2] - r[0] for r in rects), rects[0][3] - rects[0][1]
    pic = render(text, st, w, h, log) if text != "-" else np.zeros((h, w, 4))
    x = 0
    for x0, y0, x1, y1 in rects:
        new = pic[:, x:x + x1 - x0]
        x += x1 - x0
        reg = im[y0:y1, x0:x1].astype(float)
        bg = st.get("bg", "clear")
        if bg == "clear":
            edge = (st["glow"][1] if "glow" in st else st["lines"][-1][1] if "lines" in st else st["fill"][0])
            base = np.zeros_like(reg)
            base[..., :3] = edge
            a = new[..., 3:] / 255
            rgb = np.where(a > 0.01, new[..., :3] / np.maximum(a, 0.01), base[..., :3])
            res = np.concatenate([rgb, a * 255], 2)
        else:
            if bg == "row":  # blend across from the untouched columns on both sides
                t = np.linspace(0, 1, x1 - x0)[None, :, None]
                left = im[y0:y1, max(x0 - 1, 0)].astype(float)[:, None]
                right = im[y0:y1, min(x1, im.shape[1] - 1)].astype(float)[:, None]
                base = left * (1 - t) + right * t
            elif isinstance(bg, tuple):  # plain colour
                base = np.broadcast_to(np.array(bg + (255,), float), reg.shape).copy()
            elif bg == "fill":  # smooth fill from all four sides
                box = im[max(y0 - 1, 0):y1 + 1, max(x0 - 1, 0):x1 + 1].astype(float)
                oy, ox = y0 - max(y0 - 1, 0), x0 - max(x0 - 1, 0)
                inside = np.s_[oy:oy + y1 - y0, ox:ox + x1 - x0]
                box[inside] = np.median(np.concatenate([box[0], box[-1]]), axis=0)
                for _ in range(400):
                    q = np.pad(box, ((1, 1), (1, 1), (0, 0)), mode="edge")
                    box[inside] = ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)[inside]
                base = box[inside]
            else:
                ring = np.concatenate([reg[0], reg[-1]])
                base = np.broadcast_to(np.median(ring, axis=0), reg.shape).copy()
            a = new[..., 3:] / 255
            res = base.copy()
            res[..., :3] = base[..., :3] * (1 - a) + new[..., :3]
            res[..., 3:] = np.maximum(base[..., 3:], a * 255)
        im[y0:y1, x0:x1] = np.clip(np.rint(res), 0, 255).astype(np.uint8)


def tool(name, *a):
    subprocess.run([sys.executable, os.path.join(HERE, name), *a], check=True, capture_output=True)


def read_table(path):
    out, cur = [], None
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if line.startswith("@"):
            p = line[1:].split()
            name, _, md5 = p[0].partition(":")
            cur = (name, md5, p[1:], [])
            out.append(cur)
        elif line and line[0] != "#":
            r, style, text = (x.strip() for x in line.split("|"))
            assert style in STYLES, (n, style)
            assert all(ord(c) < 128 for c in text), (n, "ASCII only")
            cur[3].append(([tuple(map(int, q.split(","))) for q in r.split("+")], style, text))
    return out


def draw_picture(job):
    """One picture: original bytes and table rows in, new bytes and notes out."""
    name, data, rows, png, encode = job
    im = np.asarray(bclim.bclim_to_image(data)[0].convert("RGBA")).copy()
    notes = []
    slanted = [slant_zone(im, r[0], STYLES[s]) for r, s, _ in rows if "band" in STYLES[s]]
    if slanted:
        wipe(im, np.any(slanted, axis=0))
    for rects, style, text in rows:
        log = []
        put(im, rects, style, text, log)
        if log and (log[0][0] < 6.5 or log[0][1] < 0.66):
            notes.append("small: %s '%s' height %.1f width %.2f" % (name, text, *log[0]))
    img = Image.fromarray(im, "RGBA")
    if encode:
        data = bclim_encode.encode_like(data, img)[0]
        img = bclim.bclim_to_image(data)[0]
    if png:
        img.save(png)
    return data, notes


def main():
    args = [a for a in sys.argv[1:] if a != "--draft"]
    encode = "--draft" not in sys.argv  # --draft: previews only, no game files written
    table, src, dst = read_table(args[0]), args[1], args[2]
    prev = args[3] if len(args) > 3 else None
    if prev:
        os.makedirs(prev, exist_ok=True)
    keys = {(t[0] + ".bclim").encode("utf-16le") for t in table}
    hits = [a for a in glob.glob(src + "/**/*.arc", recursive=True) if any(k in open(a, "rb").read() for k in keys)]
    jobs, places = {}, []
    with tempfile.TemporaryDirectory() as tmp:
        def unpack(k):
            out = os.path.join(dst, os.path.relpath(hits[k], src))
            cur = out if os.path.exists(out) else hits[k]
            tool("darc.py", "x", cur, os.path.join(tmp, str(k)))
            return out, cur

        def pack(k):
            os.makedirs(os.path.dirname(where[k][0]), exist_ok=True)
            new = os.path.join(tmp, "%d.arc" % k)
            tool("darc.py", "build", os.path.join(tmp, str(k)), new, "--like", where[k][1])
            open(where[k][0], "wb").write(open(new, "rb").read())

        with ThreadPoolExecutor(6) as ex:
            where = list(ex.map(unpack, range(len(hits))))
        for k, arc in enumerate(hits):
            stem = os.path.basename(arc)[:-4]
            for i, (name, md5, only, rows) in enumerate(table):
                if only and stem not in only:
                    continue
                for p in glob.glob(os.path.join(tmp, str(k)) + "/**/%s.bclim" % name, recursive=True):
                    data = open(p, "rb").read()
                    h = hashlib.md5(data).hexdigest()
                    if h.startswith(md5):
                        png = prev and os.path.join(prev, "%s_%s.png" % (name, h[:4]))
                        jobs[i, h] = (name, data, rows, png, encode)
                        places.append((k, p, (i, h)))
        for i, t in enumerate(table):
            assert any(j[0] == i for j in jobs), ("picture not found (or already English)", t[0], t[1])
        with ProcessPoolExecutor(8) as ex:
            done = dict(zip(jobs, ex.map(draw_picture, jobs.values())))
        print("\n".join(n for _, notes in done.values() for n in notes))
        if encode:
            for k, p, j in places:
                open(p, "wb").write(done[j][0])
            with ThreadPoolExecutor(6) as ex:
                list(ex.map(pack, sorted({k for k, _, _ in places})))
    print("labels:", sum(len(t[3]) for t in table), "pictures:", len(jobs), "places:", len(places),
          "archives:", len({k for k, _, _ in places}))


if __name__ == "__main__":
    main()
