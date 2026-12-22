"""Write an edited PNG back into a BCLIM of the same size and format (ETC1 / ETC1A4).

  python bclim_encode.py original.bclim edited.png out.bclim

Only 4x4 blocks whose pixels differ from the original are encoded again; every other
block keeps its original bytes, so an unedited image gives back the identical file.
"""
import struct
import sys

import numpy as np
from PIL import Image

import bclim

MOD = np.array(bclim.ETC_MOD, dtype=np.int32)  # [table][small, large]
# selector order used below: +small, +large, -small, -large -> (msb, lsb)
DELTA = np.stack([MOD[:, 0], MOD[:, 1], -MOD[:, 0], -MOD[:, 1]], axis=1)  # [table][4]


def _fit(px, wt, base):
    """Best table + selectors for the pixels px (n,3), weights wt (n,), colour base (3,)."""
    pal = np.clip(base[None, None, :] + DELTA[:, :, None], 0, 255)  # [8][4][3]
    err = ((px[None, None, :, :] - pal[:, :, None, :]) ** 2).sum(3) * wt[None, None, :]
    sel = err.argmin(1)
    tot = err.min(1).sum(1)
    t = int(tot.argmin())
    return tot[t], t, sel[t]


def _candidates(px, wt, bits):
    """Quantised base colours near the weighted mean of a sub-block."""
    top = (1 << bits) - 1
    mean = (px * wt[:, None]).sum(0) / max(wt.sum(), 1e-6)
    q = np.clip(np.rint(mean * top / 255), 0, top).astype(int)
    out = {tuple(np.clip(q + d, 0, top)) for d in (-2, -1, 0, 1, 2)}
    return [np.array(c) for c in out]


def encode_color(blk):
    """blk [y][x][rgba] -> 64-bit ETC1 colour word."""
    px = blk[..., :3].astype(np.float64)
    wt = blk[..., 3].astype(np.float64) / 255 + 0.002  # hidden pixels hardly matter
    best = None
    yy, xx = np.mgrid[0:4, 0:4]
    for flip in (0, 1):
        half = (yy >= 2) if flip else (xx >= 2)
        subs = [(px[half == h], wt[half == h]) for h in (False, True)]
        for diff in (0, 1):
            bits = 5 if diff else 4
            fits = []
            for p, w in subs:
                rows = []
                for q in _candidates(p, w, bits):
                    base = (q << 3) | (q >> 2) if diff else q * 17
                    rows.append((*_fit(p, w, base), q))
                fits.append(sorted(rows, key=lambda r: r[0]))
            for a in fits[0]:
                for b in fits[1]:
                    d = b[3] - a[3]
                    if diff and (d.min() < -4 or d.max() > 3):
                        continue
                    e = a[0] + b[0]
                    if best is None or e < best[0]:
                        best = (e, flip, diff, a, b, half)
    _, flip, diff, a, b, half = best
    hi = 0
    for s, (c1, c2) in zip((24, 16, 8), zip(a[3], b[3])):
        c1, c2 = int(c1), int(c2)
        hi |= ((c1 << 3) | ((c2 - c1) & 7) if diff else (c1 << 4) | c2) << s
    hi |= (a[1] << 5) | (b[1] << 2) | (diff << 1) | flip
    sel = np.zeros((4, 4), dtype=int)
    sel[~half], sel[half] = a[2], b[2]
    lo = 0
    for x in range(4):
        for y in range(4):
            i = x * 4 + y
            lo |= (int(sel[y, x]) >> 1) << (16 + i) | (int(sel[y, x]) & 1) << i
    return (hi << 32) | lo


def encode_alpha(blk):
    v = 0
    for x in range(4):
        for y in range(4):
            v |= int(round(int(blk[y, x, 3]) / 17)) << ((x * 4 + y) * 4)
    return v


def encode_like(orig, img):
    w, h, fmt = bclim.read_footer(orig)
    assert fmt in ("ETC1", "ETC1A4"), "unsupported format " + fmt
    assert img.size == (w, h), "size must stay %dx%d" % (w, h)
    tw, th = bclim.pot(w), bclim.pot(h)
    if len(orig) - 0x28 < tw * th * bclim.BPP[fmt] // 8:
        tw, th = w, h
    old = bclim.decode(orig[:-0x28], tw, th, fmt)
    new = old.copy()
    new[:h, :w] = np.asarray(img.convert("RGBA"))
    raw = bytearray(orig)
    pos = changed = 0
    for ty in range(0, th, 8):
        for tx in range(0, tw, 8):
            for by, bx in ((0, 0), (0, 4), (4, 0), (4, 4)):
                s = np.s_[ty + by : ty + by + 4, tx + bx : tx + bx + 4]
                dirty = not np.array_equal(old[s], new[s])
                changed += dirty
                if fmt == "ETC1A4":
                    if dirty:
                        struct.pack_into("<Q", raw, pos, encode_alpha(new[s]))
                    pos += 8
                if dirty:
                    struct.pack_into("<Q", raw, pos, encode_color(new[s]))
                pos += 8
    assert len(raw) == len(orig)
    return bytes(raw), changed


if __name__ == "__main__":
    data, n = encode_like(open(sys.argv[1], "rb").read(), Image.open(sys.argv[2]))
    open(sys.argv[3], "wb").write(data)
    print("blocks encoded:", n)
