"""Make lines shared between the Pink/White/Black routes read identically.

  python tools/sync_routes.py work/scenes translation P W B > work/fixes/route_sync.txt
  python tools/apply_fixes.py work/fixes/route_sync.txt

For each scene that exists in more than one route (e.g. 07mainP050 / 07mainW050 /
07mainB050, same chapter and number), every unit whose Japanese text and speaker
match a unit in the reference route (first letter given, default P) gets the
reference English. Units are matched in order, so repeated lines pair up correctly.
Output is a fix list for apply_fixes.py (drafts stay the source of truth).
Only differing lines are emitted.
"""
import collections
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
scenes, trans = sys.argv[1], sys.argv[2]
routes = sys.argv[3:] or ["P", "W", "B"]
ref, others = routes[0], routes[1:]


def load(stem):
    sp = os.path.join(scenes, "main", stem + ".json")
    tp = os.path.join(trans, "main", stem + ".json")
    if not (os.path.exists(sp) and os.path.exists(tp)):
        return None
    en = {u["id"]: u.get("en", "") for u in json.load(open(tp, encoding="utf-8"))["units"]}
    return [(u["id"], u.get("speaker", ""), "".join(u["ja"]), en.get(u["id"], ""))
            for u in json.load(open(sp, encoding="utf-8"))["units"]]


n = 0
for refpath in sorted(glob.glob(os.path.join(scenes, "main", f"??main{ref}???.json"))):
    rstem = os.path.basename(refpath)[:-5]
    rdata = load(rstem)
    if not rdata:
        continue
    pool = collections.defaultdict(list)
    for uid, sp, ja, en in rdata:
        if en:
            pool[(sp, ja)].append(en)
    for o in others:
        ostem = rstem[:6] + o + rstem[7:]
        odata = load(ostem)
        if not odata:
            continue
        used = collections.Counter()
        for uid, sp, ja, en in odata:
            cands = pool.get((sp, ja))
            if not cands or not en:
                continue
            k = used[(sp, ja)]
            used[(sp, ja)] += 1
            target = cands[min(k, len(cands) - 1)]
            if target != en:
                print(f"{ostem} {uid[-4:]} | {target}")
                n += 1
print(f"# {n} lines to sync from route {ref}", file=sys.stderr)
