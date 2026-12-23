"""Redraw the song title art in English, each in its own style, and Sonico's handwritten letter.

  python build_titles.py ROMFS_SRC OUT_ROMFS [PREVIEW_DIR] [--draft]

Titles are the official romanised ones (glossary). Uses fonts that come with Windows.
Archives already present in OUT_ROMFS are edited in place. Output is game data: never commit it.
"""
import glob, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import bclim
import bclim_encode
from build_labels import star, tool, wipe

S = 4
W = (255, 255, 255)


def font(name, px):
    return ImageFont.truetype(name + ".ttf", max(1, round(px * S)))


class Art:
    """Supersampled 256 x 128 picture. Each text call adds one line, middle at x, y."""

    def __init__(self, size=(256, 128)):
        self.size = size
        self.im = Image.new("RGBA", (size[0] * S, size[1] * S))

    def mask(self, text, x, y, name, px, width=None, turn=0, shear=0, stroke=0.0):
        f = font(name, px)
        L, T, R, B = f.getbbox(text, stroke_width=round(stroke * S))
        m = Image.new("L", (R - L + 8, B - T + 8))
        ImageDraw.Draw(m).text((4 - L, 4 - T), text, 255, font=f, stroke_width=round(stroke * S))
        if width:
            m = m.resize((round(width * S), m.height), Image.LANCZOS)
        if shear:
            e = round(abs(shear) * m.height)
            wide = Image.new("L", (m.width + e, m.height))
            wide.paste(m, (0, 0))
            m = wide.transform(wide.size, Image.AFFINE, (1, shear, -shear * m.height if shear > 0 else 0, 0, 1, 0), Image.BICUBIC)
        full = Image.new("L", self.im.size)
        full.paste(m, (round(x * S - m.width / 2), round(y * S - m.height / 2)))
        return full.rotate(turn, Image.BICUBIC, center=(x * S, y * S)) if turn else full

    def shape(self, points):
        m = Image.new("L", self.im.size)
        ImageDraw.Draw(m).polygon([(a * S, b * S) for a, b in points], fill=255)
        return m

    def star(self, x, y, size, turn=0):
        return self.shape([(x - size / 2 + a, y - size / 2 + b) for a, b in star(size)]).rotate(turn, center=(x * S, y * S))

    def paint(self, m, fill, lines=(), glow=None):
        """fill: colour or (top, bottom); lines: (px, colour) from inside to outside."""
        def over(mask, c):
            self.im.alpha_composite(Image.merge("RGBA", [Image.new("L", mask.size, v) for v in c] + [mask]))
        if glow:
            r, c = glow
            over(grow(m, r * 0.5).filter(ImageFilter.GaussianBlur(r * S * 0.55)), c)
        for r, c in reversed(list(lines)):
            over(grow(m, r), c)
        if isinstance(fill[0], tuple):
            y0, y1 = m.getbbox()[1], m.getbbox()[3]
            t = np.clip((np.arange(m.height) - y0) / (y1 - y0), 0, 1)[:, None]
            c = np.array(fill[0]) * (1 - t) + np.array(fill[1]) * t
            layer = np.broadcast_to(c[:, None], (m.height, m.width, 3)).astype("u1")
            self.im.alpha_composite(Image.merge("RGBA", [*Image.fromarray(layer.copy()).split(), m]))
        else:
            over(m, fill)

    def done(self):
        a = np.asarray(self.im).astype(float).reshape(self.size[1], S, self.size[0], S, 4)
        al = a[..., 3:] / 255
        cover = al.mean((1, 3))
        rgb = (a[..., :3] * al).mean((1, 3)) / np.maximum(cover, 1e-3)
        return Image.fromarray(np.rint(np.concatenate([rgb, cover * 255], 2)).astype("u1"), "RGBA")


def grow(m, r):
    """Outline: every pixel within r of the shape."""
    n = round(r * S)
    out = m
    while n > 0:  # alternate square and plus steps give a round shape
        k = min(n, 2)
        big = out.filter(ImageFilter.MaxFilter(3))
        plus = out
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            plus = ImageChops.lighter(plus, ImageChops.offset(out, *d))
        out = plus
        if k == 2:
            out = out.filter(ImageFilter.MaxFilter(3))
        n -= k
    return out


def both(*masks):
    out = masks[0]
    for m in masks[1:]:
        out = ImageChops.lighter(out, m)
    return out


PIXEL = {
    "M": "10001 11011 10101 10001 10001", "U": "1001 1001 1001 1001 0110", "S": "0111 1000 0110 0001 1110",
    "I": "1 1 1 1 1", "C": "0111 1000 1000 1000 0111", "F": "1111 1000 1110 1000 1000",
    "G": "0111 1000 1011 1001 0111", "H": "1001 1001 1111 1001 1001", "T": "111 010 010 010 010",
    "E": "1111 1000 1110 1000 1111", "R": "1110 1001 1110 1010 1001",
}


def happy(a):
    pink, m = (255, 120, 185), a.mask
    a.paint(both(m("HAPPY", 74, 41, "bahnschrift", 40, 108), a.star(143, 44, 24)), W, [(1.3, pink)])
    a.paint(both(m("LUCKY", 118, 84, "bahnschrift", 34, 88), m("STAR!", 200, 94, "bahnschrift", 34, 72)), W, [(1.3, pink)])
    a.paint(a.shape([(18, 65), (183, 65), (183, 67), (18, 67)]), W)


def love(a):
    p = (255, 100, 175)
    a.paint(both(a.mask("Love", 104, 36, "comicbd", 42, 88), a.mask("&", 176, 38, "comicbd", 42)), p, [(1.5, W)])
    a.paint(both(a.mask("Peace", 118, 90, "comicbd", 42, 112), a.mask("+", 192, 80, "comicbd", 30)), p, [(1.5, W)])


def kichijoji(a, x=0, y=0, k=1.0):
    c, l = (60, 90, 205), [(1.6 * k, W), (3 * k, (255, 125, 190)), (4 * k, W)]
    a.paint(a.mask("KICHIJOJI", x + 94 * k, y + 38 * k, "ariblk", 28 * k, 136 * k), c, l)
    a.paint(both(a.mask("SUPER", x + 132 * k, y + 70 * k, "ariblk", 28 * k, 100 * k, shear=0.25),
                 a.mask("SONIC", x + 166 * k, y + 99 * k, "ariblk", 28 * k, 100 * k, shear=0.25)), c, l)


def hatsukoi(a):
    pink = [(1.1, (255, 150, 200))]
    def heart(x, y, r):
        t = np.linspace(0, 2 * np.pi, 40)
        return a.shape([(x + r * np.sin(q) ** 3, y - r * (13 * np.cos(q) - 5 * np.cos(2 * q) - 2 * np.cos(3 * q) - np.cos(4 * q)) / 16) for q in t])
    a.paint(both(a.mask("Hatsukoi", 112, 40, "segoeui", 42, 158), a.mask("Flashlight", 146, 88, "segoeui", 42, 172)), W, pink)
    a.paint(both(heart(200, 26, 5), heart(212, 36, 7), heart(222, 22, 4)), W, pink)


def namida(a):
    blue = (20, 110, 235)
    a.paint(a.mask("Namida", 128, 68, "Inkfree", 60, stroke=0.3), W, [(1, blue)], (9, blue))


def runhigh(a):
    a.paint(a.mask("RUN\u00b7HIGH", 128, 65, "ariblk", 44, 208), (95, 165, 225), [(2, W)])


def thrill(a):
    for x, y, t in ((86, 38, -45), (164, 38, 45), (86, 98, 45), (164, 98, -45)):
        a.paint(a.mask("THRILL", x, y, "bahnschrift", 22, 60, turn=t), W)


def music(a):
    for text, top in (("MUSIC", 22), ("FIGHTER", 72)):
        rows = [PIXEL[c].split() for c in text]
        x = (256 - 6 * (sum(len(r[0]) + 1 for r in rows) - 1)) / 2
        cells = []
        for r in rows:
            cells += [(x + 6 * i, top + 6 * j) for j, l in enumerate(r) for i, b in enumerate(l) if b == "1"]
            x += 6 * (len(r[0]) + 1)
        box = lambda p, q, s: [(p, q), (p + s, q), (p + s, q + s), (p, q + s)]
        a.paint(both(*[a.shape(box(p, q, 6)) for p, q in cells]), (120, 90, 220), [(1, (120, 90, 220))], (3, (70, 90, 230)))
        for p, q in cells:
            t = abs(p - 128) / 90
            a.paint(a.shape(box(p + 0.3, q + 0.3, 4.6)), (int(225 + 25 * t), int(240 - 15 * t), 255))


def dream(a):
    b, l = (10, 65, 205), [(1.4, W)]
    a.paint(both(a.mask("DREAM", 72, 66, "bahnschrift", 50, 92), a.mask("AGAIN", 193, 66, "bahnschrift", 50, 92)), b, l)
    a.paint(a.star(132, 66, 24, 8), (255, 230, 130), l)


def paradise(a):
    b, l = (0, 110, 245), [(1.4, W)]
    a.paint(a.mask("PARADISE", 98, 40, "bahnschrift", 44, 160), b, l)
    a.paint(a.mask("SUMMER", 160, 90, "bahnschrift", 44, 134), b, l)
    a.paint(a.star(70, 90, 32, 10), (255, 215, 0), l)


def tag(a):
    o = (255, 125, 20)
    a.paint(both(a.mask("Arrange ver", 211, 10, "ariblk", 10.5, 60), a.star(175, 10, 10), a.star(246, 10, 10)), W, [(1.8, o)])


def susume(im):
    """Only the small first word is Japanese; the new one covers the same spot over the big letters."""
    old = Image.new("L", im.size)
    ImageDraw.Draw(old).polygon([(39, 16), (52, 11), (70, 11), (93, 21), (93, 33), (78, 34), (62, 41), (50, 45), (39, 32)], fill=255)
    im.paste((0, 0, 0, 0), (0, 0), old)
    a = Art()
    a.paint(a.mask("Susume,", 66, 28, "segoeprb", 25, 64, turn=7, stroke=0.4), ((60, 150, 245), (170, 100, 215)), [(3, W)])
    im.alpha_composite(a.done())
    return im


LETTER = ["Dear Producer\u266a", "Congratulations on", 'clearing "SoniPro"!', "Did you enjoy seeing me change", "into all sorts of colors? Ehehe~\u266a",
          'Besides "Story Mode," there\'s', 'a "Free Mode" where you', "can play lots more, so", "please, please stay with", "me for a long time\u266a", "Super Sonico"]


def letter(im):
    a = np.asarray(im.convert("RGBA")).copy()
    zone = np.zeros(a.shape[:2], bool)
    for x0, y0, x1, y1 in ((3, 18, 147, 74), (3, 74, 193, 131), (3, 131, 158, 137), (3, 137, 149, 176), (3, 176, 127, 222)):
        zone[y0:y1, x0:x1] = True
    ink = zone & (a[..., 0] < 185) & (a[..., 1] > 90)
    wipe(a, (np.asarray(Image.fromarray((ink * 255).astype("u1")).filter(ImageFilter.MaxFilter(5))) > 0) & zone)
    art = Art(im.size)
    d, c, y = ImageDraw.Draw(art.im), (70, 140, 150, 255), 22
    for i, t in enumerate(LETTER):
        x = 10 * S
        for part in t.replace("\u266a", "|\u266a|").split("|"):
            f = font("seguisym" if part == "\u266a" else "comic", 13 if i in (0, 10) else 11)
            d.text((x, y * S), part, c, font=f, stroke_width=1, stroke_fill=c)
            x += d.textlength(part, font=f)
        assert x < 196 * S, t
        y += 17.5
    out = Image.fromarray(a, "RGBA")
    out.alpha_composite(art.done())
    return out


def tutorial(im):
    """The Kichijoji title over a blue star on the tutorial picture."""
    out = im.convert("RGBA")
    big = Image.new("RGBA", (out.width * S, out.height * S))
    tips = np.array([(104.5, 25), (138, 57.5), (118, 98), (72.5, 92)])
    k = np.arange(4) * 2 * np.pi / 5
    # a regular star through the four visible tips
    A = np.array([r for q in k for r in ((1, 0, np.cos(q), -np.sin(q)), (0, 1, np.sin(q), np.cos(q)))])
    cx, cy, u, v = np.linalg.lstsq(A, tips.ravel(), rcond=None)[0]
    q = np.arange(10) * np.pi / 5
    r = np.where(np.arange(10) % 2, 0.42, 1)
    pts = [((cx + e * (u * np.cos(p) - v * np.sin(p))) * S, (cy + e * (u * np.sin(p) + v * np.cos(p))) * S) for p, e in zip(q, r)]
    px = np.asarray(out)
    ImageDraw.Draw(big).polygon(pts, fill=(10, 112, 178, 255))
    patch = Image.new("RGBA", out.size, tuple(px[24, 80]))
    patch.alpha_composite(big.resize(out.size, Image.LANCZOS))
    out.paste(patch.crop((46, 33, 150, 91)), (46, 33))
    art = Art(out.size)
    kichijoji(art, 24, 18, 0.56)
    out.alpha_composite(art.done())
    return out


NEW = {1: happy, 5: love, 6: kichijoji, 8: hatsukoi, 9: namida, 10: runhigh, 12: thrill, 19: music, 21: dream, 22: paradise}
NEW.update({2: happy, 7: kichijoji, 11: runhigh, 13: thrill, 20: music})
ARRANGED = (2, 4, 7, 9, 11, 13, 15, 18, 20)


def draw(name, im):
    if name == "evcg07_u":
        return letter(im)
    if name == "tuto_image_00":
        return tutorial(im)
    n = int(name[-2:])
    if n in NEW:
        a = Art()
        NEW[n](a)
        if n in ARRANGED:
            tag(a)
        return a.done()
    src = np.asarray(im.convert("RGBA")).copy()
    if n in (3, 4):
        src[104:, 88:162] = 0  # the title again in small Japanese letters
    if n in ARRANGED:
        src[:18, 170:] = 0
    out = Image.fromarray(src, "RGBA")
    if n == 16:
        out = susume(out)
    if n in ARRANGED:
        a = Art()
        tag(a)
        out.alpha_composite(a.done())
    return out


NAMES = ["free_song_title%02d" % i for i in sorted(set(NEW) | set(ARRANGED) | {3, 16})] + ["evcg07_u", "tuto_image_00"]


def job(args):
    name, path, prev, draft = args
    data = open(path, "rb").read()
    img = draw(name, bclim.bclim_to_image(data)[0].convert("RGBA"))
    if not draft:
        data = bclim_encode.encode_like(data, img)[0]
        open(path, "wb").write(data)
        img = bclim.bclim_to_image(data)[0]
    if prev:
        img.save(os.path.join(prev, name + ".png"))


def main():
    draft = "--draft" in sys.argv
    src, dst, *prev = [a for a in sys.argv[1:] if a != "--draft"]
    prev = prev[0] if prev else None
    if prev:
        os.makedirs(prev, exist_ok=True)
    keys = [(n + ".bclim").encode("utf-16le") for n in NAMES]
    hits = [p for p in glob.glob(src + "/**/*.arc", recursive=True) if any(k in open(p, "rb").read() for k in keys)]
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as th:
        outs = [os.path.join(dst, os.path.relpath(p, src)) for p in hits]
        cur = [o if os.path.exists(o) else p for o, p in zip(outs, hits)]
        dirs = [os.path.join(tmp, str(i)) for i in range(len(hits))]
        list(th.map(lambda i: tool("darc.py", "x", cur[i], dirs[i]), range(len(hits))))
        jobs = [(n, p, prev, draft) for d in dirs for n in NAMES for p in glob.glob(d + "/**/%s.bclim" % n, recursive=True)]
        missing = set(NAMES) - {j[0] for j in jobs}
        assert not missing, missing
        with ProcessPoolExecutor(6) as ex:
            list(ex.map(job, jobs))
        if not draft:
            def pack(i):
                new = dirs[i] + ".arc"
                tool("darc.py", "build", dirs[i], new, "--like", cur[i])
                os.makedirs(os.path.dirname(outs[i]), exist_ok=True)
                open(outs[i], "wb").write(open(new, "rb").read())
            list(th.map(pack, range(len(hits))))
    print("pictures:", len(jobs), "archives:", len(hits))


if __name__ == "__main__":
    main()
