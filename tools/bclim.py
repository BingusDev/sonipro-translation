"""Decode 3DS BCLIM / raw CTR textures to PNG (and encode back later).

  python bclim.py topng file.bclim out.png
  python bclim.py dir   indir outdir      (all *.bclim under indir, mirrors tree)
"""
import os
import struct
import sys

import numpy as np
from PIL import Image

FMT = {0: "L8", 1: "A8", 2: "LA4", 3: "LA8", 4: "HILO8", 5: "RGB565", 6: "RGB8", 7: "RGBA5551",
       8: "RGBA4", 9: "RGBA8", 10: "ETC1", 11: "ETC1A4", 12: "L4", 13: "A4"}
BPP = {"L8": 8, "A8": 8, "LA4": 8, "LA8": 16, "HILO8": 16, "RGB565": 16, "RGB8": 24, "RGBA5551": 16,
       "RGBA4": 16, "RGBA8": 32, "ETC1": 4, "ETC1A4": 8, "L4": 4, "A4": 4}

# Morton order of an 8x8 tile: index -> (x, y)
MORTON = []
for i in range(64):
    x = (i & 1) | ((i >> 1) & 2) | ((i >> 2) & 4)
    y = ((i >> 1) & 1) | ((i >> 2) & 2) | ((i >> 3) & 4)
    MORTON.append((x, y))
MX = np.array([m[0] for m in MORTON])
MY = np.array([m[1] for m in MORTON])

ETC_MOD = [[2, 8], [5, 17], [9, 29], [13, 42], [18, 60], [24, 80], [33, 106], [47, 183]]


def read_footer(data):
    assert data[-0x28:-0x24] == b"CLIM", "no CLIM footer"
    imag = data[-0x14:]
    assert imag[:4] == b"imag"
    w, h = struct.unpack_from("<HH", imag, 8)
    fmt = struct.unpack_from("<I", imag, 12)[0]
    return w, h, FMT[fmt]


def pixels_linear(raw, fmt, n):
    a = np.frombuffer(raw, dtype=np.uint8)
    out = np.zeros((n, 4), dtype=np.uint8)
    if fmt == "RGBA8":
        p = a[: n * 4].reshape(n, 4)
        out[:] = p[:, ::-1]
    elif fmt == "RGB8":
        p = a[: n * 3].reshape(n, 3)
        out[:, :3] = p[:, ::-1]
        out[:, 3] = 255
    elif fmt in ("RGB565", "RGBA5551", "RGBA4", "LA8", "HILO8"):
        v = np.frombuffer(raw[: n * 2], dtype="<u2").astype(np.uint32)
        if fmt == "RGB565":
            out[:, 0] = ((v >> 11) & 31) * 255 // 31
            out[:, 1] = ((v >> 5) & 63) * 255 // 63
            out[:, 2] = (v & 31) * 255 // 31
            out[:, 3] = 255
        elif fmt == "RGBA5551":
            out[:, 0] = ((v >> 11) & 31) * 255 // 31
            out[:, 1] = ((v >> 6) & 31) * 255 // 31
            out[:, 2] = ((v >> 1) & 31) * 255 // 31
            out[:, 3] = (v & 1) * 255
        elif fmt == "RGBA4":
            out[:, 0] = ((v >> 12) & 15) * 17
            out[:, 1] = ((v >> 8) & 15) * 17
            out[:, 2] = ((v >> 4) & 15) * 17
            out[:, 3] = (v & 15) * 17
        elif fmt == "LA8":
            out[:, 0] = out[:, 1] = out[:, 2] = (v >> 8) & 255
            out[:, 3] = v & 255
        else:  # HILO8
            out[:, 0] = (v >> 8) & 255
            out[:, 1] = v & 255
            out[:, 3] = 255
    elif fmt in ("L8", "A8", "LA4"):
        v = a[:n]
        if fmt == "L8":
            out[:, 0] = out[:, 1] = out[:, 2] = v
            out[:, 3] = 255
        elif fmt == "A8":
            out[:, :3] = 255
            out[:, 3] = v
        else:
            out[:, 0] = out[:, 1] = out[:, 2] = (v >> 4) * 17
            out[:, 3] = (v & 15) * 17
    elif fmt in ("L4", "A4"):
        v = a[: (n + 1) // 2]
        nib = np.empty(len(v) * 2, dtype=np.uint8)
        nib[0::2] = v & 15
        nib[1::2] = v >> 4
        nib = nib[:n] * 17
        if fmt == "L4":
            out[:, 0] = out[:, 1] = out[:, 2] = nib
            out[:, 3] = 255
        else:
            out[:, :3] = 255
            out[:, 3] = nib
    return out


def etc1_block(color64, alpha64=None):
    blk = np.zeros((4, 4, 4), dtype=np.uint8)  # [y][x]
    hi = color64 >> 32
    lo = color64 & 0xFFFFFFFF
    flip = (hi >> 0) & 1
    diff = (hi >> 1) & 1
    t1 = (hi >> 5) & 7
    t2 = (hi >> 2) & 7
    if diff:
        r = (hi >> 27) & 31
        g = (hi >> 19) & 31
        b = (hi >> 11) & 31
        dr = ((hi >> 24) & 7)
        dg = ((hi >> 16) & 7)
        db = ((hi >> 8) & 7)
        dr = dr - 8 if dr >= 4 else dr
        dg = dg - 8 if dg >= 4 else dg
        db = db - 8 if db >= 4 else db
        c1 = [(c << 3) | (c >> 2) for c in (r, g, b)]
        c2 = [((c + d) << 3) | ((c + d) >> 2) for c, d in ((r, dr), (g, dg), (b, db))]
    else:
        c1 = [((hi >> s) & 15) * 17 for s in (28, 20, 12)]
        c2 = [((hi >> s) & 15) * 17 for s in (24, 16, 8)]
    for x in range(4):
        for y in range(4):
            i = x * 4 + y
            sub = (y >= 2) if flip else (x >= 2)
            base = c2 if sub else c1
            tbl = ETC_MOD[t2 if sub else t1]
            msb = (lo >> (16 + i)) & 1
            lsb = (lo >> i) & 1
            m = tbl[lsb]
            if msb:
                m = -m
            blk[y, x, :3] = [max(0, min(255, c + m)) for c in base]
            if alpha64 is None:
                blk[y, x, 3] = 255
            else:
                blk[y, x, 3] = ((alpha64 >> (i * 4)) & 15) * 17
    return blk


def decode_etc(raw, w, h, has_alpha):
    img = np.zeros((h, w, 4), dtype=np.uint8)
    pos = 0
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            for by, bx in ((0, 0), (0, 4), (4, 0), (4, 4)):
                a = None
                if has_alpha:
                    a = struct.unpack_from("<Q", raw, pos)[0]
                    pos += 8
                c = struct.unpack_from("<Q", raw, pos)[0]
                pos += 8
                y0, x0 = ty + by, tx + bx
                if y0 < h and x0 < w:
                    img[y0 : y0 + 4, x0 : x0 + 4] = etc1_block(c, a)[: h - y0, : w - x0]
    return img


def decode(raw, w, h, fmt):
    """w,h are the texture (power-of-two padded) dims."""
    if fmt in ("ETC1", "ETC1A4"):
        return decode_etc(raw, w, h, fmt == "ETC1A4")
    px = pixels_linear(raw, fmt, w * h)
    img = np.zeros((h, w, 4), dtype=np.uint8)
    tiles_x = w // 8
    idx = 0
    for ty in range(h // 8):
        for tx in range(tiles_x):
            t = px[idx : idx + 64]
            img[ty * 8 + MY, tx * 8 + MX] = t
            idx += 64
    return img


def pot(n):
    p = 8
    while p < n:
        p *= 2
    return p


def bclim_to_image(data):
    w, h, fmt = read_footer(data)
    tw, th = pot(w), pot(h)
    body = data[:-0x28]
    # some images are stored with the padded dims; infer from data size
    need = tw * th * BPP[fmt] // 8
    if len(body) < need:
        tw, th = w, h
    img = decode(body, tw, th, fmt)[:h, :w]
    return Image.fromarray(img, "RGBA"), fmt


if __name__ == "__main__":
    if sys.argv[1] == "topng":
        im, fmt = bclim_to_image(open(sys.argv[2], "rb").read())
        im.save(sys.argv[3])
        print(fmt, im.size)
    elif sys.argv[1] == "dir":
        src, dst = sys.argv[2], sys.argv[3]
        for dp, dn, fns in os.walk(src):
            for fn in fns:
                if fn.endswith(".bclim"):
                    p = os.path.join(dp, fn)
                    o = os.path.join(dst, os.path.relpath(p, src))[:-6] + ".png"
                    os.makedirs(os.path.dirname(o), exist_ok=True)
                    try:
                        im, fmt = bclim_to_image(open(p, "rb").read())
                        im.save(o)
                    except Exception as e:
                        print("FAIL", p, e)
