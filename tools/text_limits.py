"""Raise the character limits of layout text boxes (BCLYT txt1 panes) inside a DARC archive.

  python text_limits.py list ARC...
  python text_limits.py set IN.arc OUT.arc PANE=CHARS [PANE=CHARS...]

Each text pane stores a buffer size: 2 bytes per character plus a final zero. The game cuts
longer text at that size. Only that number is changed, so the file keeps its size. PANE is
the pane name; every pane with that name in the archive is raised. Limits are never lowered.
"""
import re
import struct
import sys


def panes(data):
    for m in re.finditer(b"txt1", data):
        o = m.start()
        name = data[o + 12:o + 28].split(b"\0")[0].decode("ascii", "replace")
        buf, cur = struct.unpack_from("<HH", data, o + 0x4C)
        if cur <= buf and buf % 2 == 0:
            yield o, name, buf


def main():
    if sys.argv[1] == "list":
        for p in sys.argv[2:]:
            for o, name, buf in panes(open(p, "rb").read()):
                print(p, name, buf // 2 - 1)
        return
    data = bytearray(open(sys.argv[2], "rb").read())
    want = {k: int(v) for k, v in (a.split("=") for a in sys.argv[4:])}
    done = set()
    for o, name, buf in list(panes(bytes(data))):
        if name in want and want[name] * 2 + 2 > buf:
            struct.pack_into("<H", data, o + 0x4C, want[name] * 2 + 2)
            done.add(name)
            print(name, buf // 2 - 1, "->", want[name])
    assert done == set(want), "not found or already larger: %s" % (set(want) - done)
    open(sys.argv[3], "wb").write(data)


if __name__ == "__main__":
    main()
