"""Test helper: make the prologue load another scene, so late scenes can be checked quickly.

  python make_scene_jump.py work/extracted/romfs OUTDIR [SCENE[+SCENE...]]

OUTDIR is the romfs folder of an installed patch. The first story slot always loads from
script/main, so a SCENE from another folder is also copied there (from the patch if it has
it, else from the source). Several scenes joined with + play one after
another. Running it again removes the copy of the previous run.

Writes OUTDIR/script/flow.tbl with the names of 00mainN010 and SCENE swapped. With no
SCENE it writes the original table back. flow.tbl ends in a string pool; the u16 array
before it holds the end offset of every string. The output is game data: never commit it,
and never leave it in the installed patch.
"""
import glob
import os
import shutil
import struct
import sys

FIRST = "00mainN010"


def split(f):
    pool = f.find(FIRST.encode())
    ends, at, limit = [], pool - 2, len(f) - pool
    while True:
        v = struct.unpack_from("<H", f, at)[0]
        if v > limit:
            break
        ends.append(v)
        limit = v
        at -= 2
        if v == 0:
            break
    ends.reverse()
    if ends[0] != 0:
        ends.insert(0, 0)
    return pool, ends


def main():
    src, out = sys.argv[1], sys.argv[2]
    f = open(os.path.join(src, "script/flow.tbl"), "rb").read()
    if len(sys.argv) > 3:
        pool, ends = split(f)
        assert ends[-1] == len(f) - pool, "string pool layout not understood"
        s = [f[pool + a:pool + b] for a, b in zip(ends, ends[1:])]
        i, j = s.index(FIRST.encode()), s.index(sys.argv[3].split('+')[0].encode())
        s[i], s[j] = s[j], s[i]
        new, n = [], 0
        for x in s:
            n += len(x)
            new.append(n)
        n_arr = len(new)
        f = f[:pool - 2 * n_arr] + struct.pack(f"<{n_arr}H", *new) + b"".join(s)
        print("strings", n_arr, "swapped", i, j, "size", len(f))
    p = os.path.join(out, "script")
    mark = os.path.join(p, "scene_jump_copy")
    if os.path.exists(mark):
        old = os.path.join(p, "main", open(mark).read())
        if os.path.exists(old):
            os.remove(old)
        os.remove(mark)
    if len(sys.argv) > 3:
        scenes = sys.argv[3].split("+")
        end = "\uff3b\uff25\uff2e\uff24\uff3d".encode("cp932")
        parts, folders = [], []
        for sc in scenes:
            hit = [h for root in (p, os.path.join(src, "script"))
                   for h in glob.glob(os.path.join(root, "*", sc + ".txt"))]
            parts.append(open(hit[0], "rb").read())
            folders.append(os.path.basename(os.path.dirname(hit[0])))
            print("from", hit[0])
        if folders != ["main"]:
            assert folders[0] != "main", "start a chain with a scene outside main"
            parts = [x.replace(end, b"") for x in parts[:-1]] + parts[-1:]
            os.makedirs(os.path.join(p, "main"), exist_ok=True)
            name = scenes[0] + ".txt"
            open(os.path.join(p, "main", name), "wb").write(b"\r\n".join(parts))
            open(mark, "w").write(name)
    os.makedirs(p, exist_ok=True)
    open(os.path.join(p, "flow.tbl"), "wb").write(f)


if __name__ == "__main__":
    main()
