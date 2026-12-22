"""Extract ExeFS and RomFS from a *decrypted* .3ds (NCSD) dump.

Usage: python extract_3ds.py "Soni Pro.3ds" work/extracted

Writes:
  <out>/ncch0_header.bin, exheader.bin
  <out>/exefs/<name>      (code.bin is decompressed to code.bin, raw kept as code.lz.bin)
  <out>/romfs/...         (full RomFS tree)
Only reads partition 0 (the game). Refuses encrypted NCCHs.
"""
import os
import struct
import sys

MU = 0x200


def read_at(f, off, size):
    f.seek(off)
    return f.read(size)


def lz_rev_decompress(data):
    """3DS ExeFS .code backwards LZ (BLZ) decompression."""
    buf_top_and_bottom, orig_bottom = struct.unpack_from("<II", data, len(data) - 8)
    top = buf_top_and_bottom & 0xFFFFFF
    bottom = buf_top_and_bottom >> 24
    out_size = len(data) + orig_bottom
    out = bytearray(out_size)
    out[: len(data)] = data
    src = len(data) - bottom
    dst = out_size
    end = len(data) - top
    while src > end:
        src -= 1
        flags = out[src]
        for i in range(8):
            if src <= end:
                break
            if flags & 0x80:
                src -= 2
                pair = out[src] | (out[src + 1] << 8)
                size = ((pair >> 12) & 0xF) + 3
                disp = (pair & 0xFFF) + 3
                for _ in range(size):
                    dst -= 1
                    out[dst] = out[dst + disp]
            else:
                src -= 1
                dst -= 1
                out[dst] = out[src]
            flags = (flags << 1) & 0xFF
    return bytes(out)


def extract_romfs(f, romfs_off, outdir):
    ivfc = read_at(f, romfs_off, 0x60)
    assert ivfc[:4] == b"IVFC", "RomFS IVFC magic missing (encrypted?)"
    master_hash_size = struct.unpack_from("<I", ivfc, 0x8)[0]
    lvl3_block_log = struct.unpack_from("<I", ivfc, 0x4C)[0]
    lvl3_off = 0x60 + master_hash_size
    blk = 1 << lvl3_block_log
    lvl3_off = (lvl3_off + blk - 1) & ~(blk - 1)
    base = romfs_off + lvl3_off
    hdr = read_at(f, base, 0x28)
    (hsize, dht_off, dht_len, dmt_off, dmt_len, fht_off, fht_len, fmt_off, fmt_len,
     data_off) = struct.unpack("<10I", hdr)
    dmt = read_at(f, base + dmt_off, dmt_len)
    fmt = read_at(f, base + fmt_off, fmt_len)
    count = 0
    total = 0

    def walk_dir(doff, path):
        nonlocal count, total
        parent, sibling, child, first_file, nxt, namelen = struct.unpack_from("<6I", dmt, doff)
        name = dmt[doff + 0x18 : doff + 0x18 + namelen].decode("utf-16le")
        here = os.path.join(path, name) if name else path
        os.makedirs(here, exist_ok=True)
        foff = first_file
        while foff != 0xFFFFFFFF:
            fparent, fsib, fdata, fsize, fnext, fnamelen = struct.unpack_from("<IIQQII", fmt, foff)
            fname = fmt[foff + 0x20 : foff + 0x20 + fnamelen].decode("utf-16le")
            with open(os.path.join(here, fname), "wb") as o:
                f.seek(base + data_off + fdata)
                remaining = fsize
                while remaining:
                    chunk = f.read(min(remaining, 1 << 22))
                    o.write(chunk)
                    remaining -= len(chunk)
            count += 1
            total += fsize
            foff = fsib
        coff = child
        while coff != 0xFFFFFFFF:
            walk_dir(coff, here)
            coff = struct.unpack_from("<I", dmt, coff + 4)[0]

    walk_dir(0, outdir)
    return count, total


def main(src, out):
    os.makedirs(out, exist_ok=True)
    with open(src, "rb") as f:
        ncsd = read_at(f, 0x100, 0x100)
        assert ncsd[:4] == b"NCSD"
        p0_off, p0_len = struct.unpack_from("<II", ncsd, 0x20)
        n0 = p0_off * MU
        ncch = read_at(f, n0, 0x200)
        assert ncch[0x100:0x104] == b"NCCH"
        flags = ncch[0x188:0x190]
        if not flags[7] & 0x04:
            sys.exit("NCCH is encrypted (NoCrypto flag not set); decrypt first.")
        open(os.path.join(out, "ncch0_header.bin"), "wb").write(ncch)
        print("product code:", ncch[0x150:0x160].rstrip(b"\0").decode())
        print("program id: %016X" % struct.unpack_from("<Q", ncch, 0x118)[0])
        exh_size = struct.unpack_from("<I", ncch, 0x180)[0]
        if exh_size:
            open(os.path.join(out, "exheader.bin"), "wb").write(read_at(f, n0 + 0x200, 0x800))
        exefs_off, exefs_len = struct.unpack_from("<II", ncch, 0x1A0)
        romfs_off, romfs_len = struct.unpack_from("<II", ncch, 0x1B0)
        exefs = n0 + exefs_off * MU
        eh = read_at(f, exefs, 0x200)
        os.makedirs(os.path.join(out, "exefs"), exist_ok=True)
        exh = open(os.path.join(out, "exheader.bin"), "rb").read() if exh_size else b""
        code_compressed = bool(exh and exh[0xD] & 1)
        for i in range(10):
            name = eh[i * 16 : i * 16 + 8].rstrip(b"\0").decode()
            if not name:
                continue
            off, size = struct.unpack_from("<II", eh, i * 16 + 8)
            data = read_at(f, exefs + 0x200 + off, size)
            fn = name.lstrip(".")
            if name == ".code":
                if code_compressed:
                    open(os.path.join(out, "exefs", "code.lz.bin"), "wb").write(data)
                    data = lz_rev_decompress(data)
                fn = "code.bin"
            open(os.path.join(out, "exefs", fn), "wb").write(data)
            print("exefs", name, size, "->", len(data))
        n, total = extract_romfs(f, n0 + romfs_off * MU, os.path.join(out, "romfs"))
        print("romfs files:", n, "bytes:", total)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
