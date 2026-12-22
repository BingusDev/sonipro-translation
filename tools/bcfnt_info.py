"""Print BCFNT info: glyph size, sheet format, and which ASCII / half-width codes are mapped.

  python bcfnt_info.py font.bcfnt
"""
import struct
import sys

sys.stdout.reconfigure(encoding="utf-8")


def parse(data):
    assert data[:4] in (b"CFNT", b"CFNU")
    hlen = struct.unpack_from("<H", data, 6)[0]
    finf = hlen
    assert data[finf : finf + 4] == b"FINF"
    (ftype, linefeed, altidx, dleft, dglyph, dchar, enc, tglp, cwdh, cmap, height, width,
     ascent) = struct.unpack_from("<BBHbBBBIIIBBB", data, finf + 8)
    info = dict(type=ftype, height=height, width=width, ascent=ascent, linefeed=linefeed,
                default_width=(dleft, dglyph, dchar), encoding=enc)
    t = tglp - 8
    cw, ch, bl, mw, ss, nsheets, fmt, cols, rows, sw, sh, soff = struct.unpack_from(
        "<BBBBIHHHHHHI", data, t + 8)
    info.update(cell=(cw, ch), baseline=bl, max_width=mw, sheets=nsheets, sheet_fmt=fmt,
                sheet=(sw, sh), grid=(cols, rows))
    mapping = {}
    off = cmap
    while off:
        o = off - 8
        cbeg, cend, mtype, _, nxt = struct.unpack_from("<HHHHI", data, o + 8)
        p = o + 0x14
        if mtype == 0:
            ind = struct.unpack_from("<H", data, p)[0]
            for c in range(cbeg, cend + 1):
                mapping[c] = ind + c - cbeg
        elif mtype == 1:
            for c in range(cbeg, cend + 1):
                g = struct.unpack_from("<H", data, p + 2 * (c - cbeg))[0]
                if g != 0xFFFF:
                    mapping[c] = g
        else:
            n = struct.unpack_from("<H", data, p)[0]
            for i in range(n):
                c, g = struct.unpack_from("<HH", data, p + 2 + 4 * i)
                mapping[c] = g
        off = nxt
    widths = {}
    off = cwdh
    while off:
        o = off - 8
        s, e, nxt = struct.unpack_from("<HHI", data, o + 8)
        for i in range(e - s + 1):
            widths[s + i] = struct.unpack_from("<bBB", data, o + 0x10 + 3 * i)
        off = nxt
    return info, mapping, widths


if __name__ == "__main__":
    data = open(sys.argv[1], "rb").read()
    info, mapping, widths = parse(data)
    print(info)
    print("mapped codes:", len(mapping))
    asc = [c for c in range(0x20, 0x7F) if c in mapping]
    print("ASCII 0x20-0x7E mapped:", len(asc), "of 95")
    print("ASCII advance widths:", "".join(
        f"{chr(c)}={widths.get(mapping[c], ('?',) * 3)[2]} " for c in asc[:95]))
    fw = [c for c in mapping if 0x8140 <= c <= 0x84FF or 0xFF01 <= c <= 0xFF5E]
    print("full-width sample glyph width:", widths.get(mapping.get(0x8260) or mapping.get(0xFF21)))
