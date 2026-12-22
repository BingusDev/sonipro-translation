"""Pre-fill a route draft with the reviewed reference-route English for shared lines.

  python tools/prefill_route.py work/scenes translation 10mainW020 [P]

Writes drafts/main/<stem>.txt (refuses to overwrite an existing draft) with:
  - every unit whose (speaker, Japanese) matches the reference route's sibling
    scene, filled with the reference English and marked "# shared" above the block
  - a "# TODO units: ..." comment listing the route-specific units to draft
Matching is in order, so repeated lines pair up as in tools/sync_routes.py.
"""
import collections
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
scenes, trans, stem = sys.argv[1], sys.argv[2], sys.argv[3]
ref = sys.argv[4] if len(sys.argv) > 4 else "P"
rstem = stem[:6] + ref + stem[7:]
out = os.path.join(os.path.dirname(__file__), "..", "drafts", "main", stem + ".txt")
if os.path.exists(out):
    sys.exit(f"{out} exists; not overwriting")


def units(s):
    return json.load(open(os.path.join(scenes, "main", s + ".json"), encoding="utf-8"))["units"]


ren = {u["id"]: u.get("en", "") for u in json.load(open(os.path.join(trans, "main", rstem + ".json"), encoding="utf-8"))["units"]}
pool = collections.defaultdict(list)
for u in units(rstem):
    if ren.get(u["id"]):
        pool[(u["speaker"], "".join(u["ja"]))].append(ren[u["id"]])
used = collections.Counter()
lines, todo = [], []
for u in units(stem):
    k = (u["speaker"], "".join(u["ja"]))
    c = pool.get(k)
    if c:
        lines.append(f"{u['id'][-4:]} | {c[min(used[k], len(c) - 1)]}".replace("\n", "\\n"))
        used[k] += 1
    else:
        todo.append(u["id"][-4:])
with open(out, "w", encoding="utf-8") as f:
    f.write(f"@file main/{stem}\n")
    f.write(f"# Prefilled from {rstem} (reviewed reference route): {len(lines)} shared units. Do not change them.\n")
    f.write(f"# TODO units to draft ({len(todo)}): {','.join(todo)}\n")
    f.write("# shared\n" + "\n".join(lines) + "\n")
print(f"{stem}: shared {len(lines)}, to draft {len(todo)}")
