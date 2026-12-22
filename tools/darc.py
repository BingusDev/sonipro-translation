"""Nintendo DARC archive: list / extract / rebuild.

  python darc.py list  file.arc
  python darc.py x     file.arc outdir
  python darc.py build srcdir file.arc [--like original.arc]

Rebuild keeps the original's entry order and per-file alignment when --like is given.
"""
import os
import struct
import sys


def parse(data):
    assert data[:4] == b"darc", "not a darc"
    bom, hlen, ver, flen, tbl_off, tbl_len, data_off = struct.unpack_from("<HHIIIII", data, 4)
    root_count = struct.unpack_from("<I", data, tbl_off + 8)[0]
    names_off = tbl_off + root_count * 12

    def name_at(o):
        end = o
        while data[names_off + end : names_off + end + 2] != b"\0\0":
            end += 2
        return data[names_off + o : names_off + end].decode("utf-16le")

    entries = []
    stack = []  # (end_index, path)
    path = ""
    for i in range(root_count):
        nameoff, off, size = struct.unpack_from("<III", data, tbl_off + i * 12)
        is_dir = bool(nameoff & 0x01000000)
        name = name_at(nameoff & 0xFFFFFF)
        while stack and i >= stack[-1][0]:
            stack.pop()
        path = stack[-1][1] if stack else ""
        full = (path + "/" + name) if path else name
        if is_dir:
            stack.append((size, full))
            entries.append(("d", full, off, size))
        else:
            entries.append(("f", full, off, size))
    return entries


def extract(arc, outdir):
    data = open(arc, "rb").read()
    for kind, full, off, size in parse(data):
        p = os.path.join(outdir, full.lstrip("/").replace("/", os.sep) or ".")
        if kind == "d":
            os.makedirs(p, exist_ok=True)
        else:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(data[off : off + size])


def build(srcdir, out, like):
    """Rebuild using the original arc as template: same tree, same order, files replaced from srcdir."""
    orig = open(like, "rb").read()
    bom, hlen, ver, flen, tbl_off, tbl_len, data_off = struct.unpack_from("<HHIIIII", orig, 4)
    ents = parse(orig)
    table = bytearray(orig[tbl_off : tbl_off + tbl_len])
    file_ents = [(i, e) for i, e in enumerate(ents) if e[0] == "f"]
    # Alignment is per file: textures need 0x80, layouts usually less. Unchanged archives must
    # come back byte-identical, so each file keeps the original gap rule for its type.
    def align_of(ext):
        al = 0x80
        while al > 4 and any(e[2] % al for _, e in file_ents if os.path.splitext(e[1])[1] == ext):
            al //= 2
        return al

    aligns = {x: align_of(x) for x in {os.path.splitext(e[1])[1] for _, e in file_ents}}
    cur = data_off
    blobs = []
    for i, (_, full, off, size) in file_ents:
        p = os.path.join(srcdir, full.lstrip("/").replace("/", os.sep))
        blob = open(p, "rb").read() if os.path.exists(p) else orig[off : off + size]
        pad = (-cur) % aligns[os.path.splitext(full)[1]]
        cur += pad
        blobs.append((i, cur, blob, pad))
        cur += len(blob)
    head = bytearray(orig[:data_off])
    for i, newoff, blob, pad in blobs:
        struct.pack_into("<II", head, tbl_off + i * 12 + 4, newoff, len(blob))
    outb = bytearray(head)
    for i, newoff, blob, pad in blobs:
        outb += b"\0" * pad
        outb += blob
    struct.pack_into("<I", outb, 0xC, len(outb))
    open(out, "wb").write(outb)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "list":
        d = open(sys.argv[2], "rb").read()
        for e in parse(d):
            print(*e)
    elif cmd == "x":
        extract(sys.argv[2], sys.argv[3])
    elif cmd == "build":
        build(sys.argv[2], sys.argv[3], sys.argv[sys.argv.index("--like") + 1])
