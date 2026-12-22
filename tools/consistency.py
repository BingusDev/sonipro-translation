"""Find identical Japanese units that were translated differently.

  python tools/consistency.py work/scenes translation [--min-chars 8] [--show 40]

Groups units by (speaker, Japanese text). If a group has more than one distinct
English rendering, it is reported. Short interjections (fewer than --min-chars
Japanese characters) are skipped, since "はい" can legitimately vary with context.
Twin scenes and the Pink/White/Black routes share many lines, which should
normally read the same.
"""
import collections
import glob
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
scenes, trans = sys.argv[1], sys.argv[2]
min_chars = int(sys.argv[sys.argv.index("--min-chars") + 1]) if "--min-chars" in sys.argv else 8
show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 40

groups = collections.defaultdict(list)
for sp in sorted(glob.glob(os.path.join(scenes, "*", "*.json"))):
    d, stem = sp.replace("\\", "/").split("/")[-2], os.path.basename(sp)[:-5]
    tp = os.path.join(trans, d, stem + ".json")
    if not os.path.exists(tp):
        continue
    en = {u["id"]: u.get("en", "") for u in json.load(open(tp, encoding="utf-8"))["units"]}
    for u in json.load(open(sp, encoding="utf-8"))["units"]:
        ja = "".join(u["ja"])
        e = en.get(u["id"], "")
        if not e or len(ja) < min_chars:
            continue
        groups[(u.get("speaker", ""), ja)].append((u["id"], e))

bad = [(k, v) for k, v in groups.items() if len({e for _, e in v}) > 1]
bad.sort(key=lambda kv: -len(kv[1]))
print(f"identical-Japanese groups: {sum(1 for v in groups.values() if len(v) > 1)}; inconsistent: {len(bad)}")
for (speaker, ja), v in bad[:show]:
    print(f"\n[{speaker}] {ja}")
    by = collections.defaultdict(list)
    for uid, e in v:
        by[e].append(uid)
    for e, ids in by.items():
        print(f"   {', '.join(ids)}\n      -> {e}")
