"""Fixed-record Shift-JIS text tables: costumes/accessories, staff credits, lyrics.

  python tools/bintext.py extract work/extracted/romfs work/bintext translation/bin
  python tools/bintext.py roundtrip work/extracted/romfs
  python tools/bintext.py check  work/extracted/romfs translation/bin
  python tools/bintext.py build  work/extracted/romfs translation/bin build/patch

Formats (see notes/findings.md):
  textbin/<x>text.bin  u16 count, u16 kind, 12 pad; count x 0x80 records:
                       +0 u16 ?, u16 id, u32 ?; +0x08 name[0x20]; +0x28 desc[0x58] ("\\n" = line break)
  textbin/staffname*.bin  u16 count, 14 pad; count x 0x50: +0x00 params[0x10]; +0x10 text[0x40]
  lyrics/cdNN_lyrics.bin  u32 count, 12 pad; count x 0x30: u16 time; text[0x2E]
Every text field is NUL-terminated cp932; the last byte must stay NUL.
Translation units: id "<table>#<record>.<field>", hash of the Japanese, en.
"""
import glob
import hashlib
import json
import os
import struct
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(__file__))

TID = "00040000000FA600"


def tables(romfs):
    """Yield (table_name, relpath, header_size, record_size, [(field, offset, size)])."""
    for p in sorted(glob.glob(os.path.join(romfs, "textbin", "*text.bin"))):
        yield os.path.basename(p)[:-4], "textbin/" + os.path.basename(p), 0x10, 0x80, [("name", 0x08, 0x20), ("desc", 0x28, 0x58)]
    for p in sorted(glob.glob(os.path.join(romfs, "textbin", "staffname*.bin"))):
        yield os.path.basename(p)[:-4], "textbin/" + os.path.basename(p), 0x10, 0x50, [("text", 0x10, 0x40)]
    for p in sorted(glob.glob(os.path.join(romfs, "lyrics", "*.bin"))):
        yield os.path.basename(p)[:-4], "lyrics/" + os.path.basename(p), 0x10, 0x30, [("text", 0x02, 0x2E)]


def count_of(data, rel):
    return struct.unpack_from("<I" if rel.startswith("lyrics") else "<H", data, 0)[0]


def read_field(data, off, size):
    raw = data[off:off + size].split(b"\0")[0]
    return raw.decode("cp932")


def units(romfs):
    for name, rel, hs, rs, fields in tables(romfs):
        data = open(os.path.join(romfs, rel), "rb").read()
        n = count_of(data, rel)
        assert hs + n * rs == len(data), (rel, n, len(data))
        for i in range(n):
            base = hs + i * rs
            for fname, off, size in fields:
                ja = read_field(data, base + off, size)
                yield name, rel, i, fname, base + off, size, ja


def h(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]


def cmd_extract(romfs, work_out, trans_out):
    by = {}
    for name, rel, i, fname, off, size, ja in units(romfs):
        by.setdefault((name, rel), []).append(dict(id=f"{name}#{i:04d}.{fname}", size=size, ja=ja))
    os.makedirs(work_out, exist_ok=True)
    os.makedirs(trans_out, exist_ok=True)
    total = nonempty = 0
    for (name, rel), us in by.items():
        json.dump({"file": rel, "units": us}, open(os.path.join(work_out, name + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        tp = os.path.join(trans_out, name + ".json")
        if not os.path.exists(tp):
            json.dump({"file": rel, "units": [dict(id=u["id"], hash=h(u["ja"]), en="") for u in us if u["ja"]]},
                      open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        total += len(us)
        nonempty += sum(1 for u in us if u["ja"])
    print(f"tables: {len(by)}; fields: {total}; with text: {nonempty}")


def encode_field(en, size):
    from scripts import normalise, game_text
    s = game_text(normalise(en)).replace("\\n", "\n")
    b = s.encode("cp932")
    if len(b) > size - 1:
        raise ValueError(f"{len(b)} bytes > {size - 1}")
    return b + b"\0" * (size - len(b))


def rebuild(romfs, rel, en_by_id):
    data = bytearray(open(os.path.join(romfs, rel), "rb").read())
    for name, r, i, fname, off, size, ja in units(romfs):
        if r != rel:
            continue
        en = en_by_id.get(f"{name}#{i:04d}.{fname}")
        if en:
            data[off:off + size] = encode_field(en, size)
    return bytes(data)


def load(trans_dir, name):
    p = os.path.join(trans_dir, name + ".json")
    if not os.path.exists(p):
        return {}, {}
    t = json.load(open(p, encoding="utf-8"))
    return {u["id"]: u.get("en", "") for u in t["units"]}, {u["id"]: u["hash"] for u in t["units"]}


def cmd_roundtrip(romfs):
    rels = sorted({rel for _, rel, *_ in tables(romfs)})
    bad = [rel for rel in rels if rebuild(romfs, rel, {}) != open(os.path.join(romfs, rel), "rb").read()]
    print(f"round-trip: {len(rels) - len(bad)}/{len(rels)} identical", bad)
    return not bad


def cmd_check(romfs, trans_dir):
    problems = done = total = 0
    cache = {}
    for name, rel, i, fname, off, size, ja in units(romfs):
        if not ja:
            continue
        total += 1
        if name not in cache:
            cache[name] = load(trans_dir, name)
        en, hs = cache[name]
        uid = f"{name}#{i:04d}.{fname}"
        if uid in hs and hs[uid] != h(ja):
            problems += 1
            print(uid, "hash mismatch")
        e = en.get(uid)
        if not e:
            continue
        done += 1
        try:
            encode_field(e, size)
        except (ValueError, UnicodeEncodeError) as x:
            problems += 1
            print(uid, x)
    print(f"translated fields: {done}/{total}; problems: {problems}")
    return problems == 0


def cmd_build(romfs, trans_dir, out):
    n = 0
    for name, rel, *_ in tables(romfs):
        en, _ = load(trans_dir, name)
        if not any(en.values()):
            continue
        data = rebuild(romfs, rel, en)
        for base in (f"azahar/{TID}/romfs", f"luma/titles/{TID}/romfs"):
            p = os.path.join(out, base, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(data)
        n += 1
    print("tables written:", n)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "extract":
        cmd_extract(*sys.argv[2:5])
    elif c == "roundtrip":
        sys.exit(0 if cmd_roundtrip(sys.argv[2]) else 1)
    elif c == "check":
        sys.exit(0 if cmd_check(sys.argv[2], sys.argv[3]) else 1)
    elif c == "build":
        cmd_build(*sys.argv[2:5])
