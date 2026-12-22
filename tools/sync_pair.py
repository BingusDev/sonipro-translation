"""Copy English from one scene to a twin scene wherever the Japanese lines up.

  python tools/sync_pair.py work/scenes translation 10mainB040 10mainB050 > work/fixes/twin.txt
  python tools/apply_fixes.py work/fixes/twin.txt

Twin scenes (two versions of one scene, e.g. a good/bad outcome) share long runs of
identical lines at shifted unit numbers. The two unit sequences are aligned on
(speaker, Japanese) with difflib, and every matched unit in the target whose English
differs from the source gets the source English. Output is a fix list for apply_fixes.py.
"""
import difflib
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
scenes, trans, src, dst = sys.argv[1:5]


def load(stem):
    us = json.load(open(os.path.join(scenes, "main", stem + ".json"), encoding="utf-8"))["units"]
    en = {u["id"]: u.get("en", "") for u in json.load(open(os.path.join(trans, "main", stem + ".json"), encoding="utf-8"))["units"]}
    return [((u["speaker"], "".join(u["ja"])), u["id"][-4:], en.get(u["id"], "")) for u in us]


a, b = load(src), load(dst)
sm = difflib.SequenceMatcher(a=[k for k, _, _ in a], b=[k for k, _, _ in b], autojunk=False)
n = 0
for block in sm.get_matching_blocks():
    for i in range(block.size):
        _, _, ea = a[block.a + i]
        _, ub, eb = b[block.b + i]
        if ea and ea != eb:
            print(f"{dst} {ub} | {ea}")
            n += 1
print(f"# {n} lines to copy {src} -> {dst}", file=sys.stderr)
