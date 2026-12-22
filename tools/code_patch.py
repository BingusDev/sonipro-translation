"""Build code.ips for text inside code.bin. The patch holds only our own bytes, never game code.

  python code_patch.py build strings.txt code.bin code.ips
  python code_patch.py verify strings.txt code.bin code.ips

strings.txt: `0xOFFSET SLOT | English` per line. SLOT = bytes the original text takes, without its
final zero. English must fit in the slot; the rest is filled with zeros. `\\n` = line break.
"""
import sys


def load(path):
    out = []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        head, text = line.split("|", 1)
        off, slot = head.split()
        raw = text.strip().replace("\\n", "\n").encode("ascii")
        off, slot = int(off, 16), int(slot)
        assert len(raw) <= slot, "line %d: %d bytes, slot %d" % (n, len(raw), slot)
        out.append((off, slot, raw))
    return out


def check_slots(rows, code):
    for off, slot, _ in rows:
        old = code[off : off + slot]
        assert off and code[off - 1] == 0 and code[off + slot] == 0 and 0 not in old, "bad slot at %#x" % off
        old.decode("cp932")


def make(rows):
    ips = b"PATCH"
    for off, slot, raw in sorted(rows):
        assert off != 0x454F46  # would read as the "EOF" marker
        ips += off.to_bytes(3, "big") + slot.to_bytes(2, "big") + raw.ljust(slot, b"\0")
    return ips + b"EOF"


def apply(code, ips):
    assert ips[:5] == b"PATCH"
    out, p = bytearray(code), 5
    while ips[p : p + 3] != b"EOF":
        off, n = int.from_bytes(ips[p : p + 3], "big"), int.from_bytes(ips[p + 3 : p + 5], "big")
        assert n, "RLE records not used here"
        out[off : off + n] = ips[p + 5 : p + 5 + n]
        p += 5 + n
    return bytes(out)


if __name__ == "__main__":
    cmd, src, codep, ipsp = sys.argv[1:5]
    rows, code = load(src), open(codep, "rb").read()
    check_slots(rows, code)
    if cmd == "build":
        open(ipsp, "wb").write(make(rows))
    new = apply(code, open(ipsp, "rb").read())
    assert len(new) == len(code)
    for off, slot, raw in rows:
        assert new[off : off + slot + 1] == raw.ljust(slot + 1, b"\0")
    diff = [i for i in range(len(code)) if code[i] != new[i]]
    assert all(any(o <= i < o + s for o, s, _ in rows) for i in diff)
    print("strings:", len(rows), "bytes changed:", len(diff), "OK")
