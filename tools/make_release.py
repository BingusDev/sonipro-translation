"""Pack the finished build into ready-made folders for players.

  python tools/make_release.py VERSION BUILD_TITLE_DIR ORIGINAL_ROMFS ORIGINAL_EXEFS_CODE dist

BUILD_TITLE_DIR is the folder 00040000000FA600 with exefs/code.ips and romfs/. Writes one zip for
Azahar and one for a modded 3DS (Luma), SHA256SUMS.txt, and prints how much original data they hold.
The zips contain modified game files, so dist/ is git-ignored: never commit it.
"""
import collections
import hashlib
import os
import sys
import zipfile

TID = "00040000000FA600"
HERE = os.path.dirname(os.path.abspath(__file__))
STAMP = (2026, 12, 22, 0, 0, 0)  # fixed, so the same build gives the same zip


def files(root):
    for dp, _, fs in os.walk(root):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            yield os.path.relpath(p, root).replace("\\", "/"), p


def original_share(new, old, text):
    """Bytes of `new` that also occur in the original file: whole lines for text, 16-byte blocks otherwise."""
    if text:
        have = collections.Counter(old.split(b"\n"))
        same = 0
        for line in new.split(b"\n"):
            if have[line]:
                have[line] -= 1
                same += len(line) + 1
        return min(same, len(new))
    have = {old[i : i + 16] for i in range(0, len(old), 16)}
    return sum(len(new[i : i + 16]) for i in range(0, len(new), 16) if new[i : i + 16] in have)


def add(z, name, data):
    info = zipfile.ZipInfo(name, STAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    z.writestr(info, data)


def main():
    version, build, romfs, code, dist = sys.argv[1:6]
    os.makedirs(dist, exist_ok=True)
    data, stats = {}, collections.defaultdict(lambda: [0, 0, 0])
    for rel, p in files(build):
        b = open(p, "rb").read()
        if rel == "exefs/code.ips":
            assert b[:5] == b"PATCH" and len(b) < 200000
        else:
            assert rel.startswith("romfs/"), "unexpected file " + rel
            old = open(os.path.join(romfs, rel[6:]), "rb").read()  # every file must exist in the game
            if old == b:
                print("left out, unchanged:", rel)
                continue
            s = stats[rel.split("/")[1] + "/*" + os.path.splitext(rel)[1]]
            s[0] += 1
            s[1] += len(b)
            s[2] += original_share(b, old, rel.endswith((".txt", ".tbl")))
        data[rel] = b
    guide = open(os.path.join(HERE, "release_readme.txt"), encoding="utf-8").read().replace("@VERSION@", version)
    sums = []
    for kind, prefix in (("Azahar", TID + "/"), ("3DS-Luma", "luma/titles/" + TID + "/")):
        out = os.path.join(dist, "SoniPro-English-v%s-%s.zip" % (version, kind))
        with zipfile.ZipFile(out, "w", compresslevel=9) as z:
            add(z, "README.txt", guide.replace("\n", "\r\n").encode("utf-8"))
            for rel in sorted(data):
                # Luma reads code.ips next to romfs, Azahar reads it from exefs
                add(z, prefix + (rel[6:] if kind != "Azahar" and rel.startswith("exefs/") else rel), data[rel])
        with zipfile.ZipFile(out) as z:  # read back and compare with the build
            assert z.testzip() is None
            got = {n[len(prefix):]: z.read(n) for n in z.namelist() if n.startswith(prefix)}
            want = {(r[6:] if kind != "Azahar" and r.startswith("exefs/") else r): b for r, b in data.items()}
            assert got == want and len(z.namelist()) == len(want) + 1
        sums.append("%s  %s" % (hashlib.sha256(open(out, "rb").read()).hexdigest(), os.path.basename(out)))
        print(os.path.basename(out), len(data), "files,", os.path.getsize(out) // 1024, "KB, matches the build")
    open(os.path.join(dist, "SHA256SUMS.txt"), "w", newline="\n").write("\n".join(sums) + "\n")
    total = [0, 0]
    for k, (n, size, same) in sorted(stats.items()):
        print("%-22s %4d files %9d bytes, %3d%% also in the original" % (k, n, size, 100 * same // size))
        total[0] += size
        total[1] += same
    print("all: %d bytes, %d%% also in the original" % (total[0], 100 * total[1] // total[0]))


if __name__ == "__main__":
    main()
