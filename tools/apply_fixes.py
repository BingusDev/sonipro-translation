"""Apply reviewer fixes to draft files, then reload them.

  python tools/apply_fixes.py work/fixes/<batch>.txt

Fix file format (one per line; # comments allowed):
  01mainN020 0035 | D-do you really think so...?
The unit's line in drafts/<dir>/<file>.txt is replaced (an existing @Name is kept).
Afterwards run: python tools/scripts.py check work/extracted/romfs translation
"""
import glob
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.join(os.path.dirname(__file__), "..")

fixes = {}
for raw in open(sys.argv[1], encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line.strip() or line.startswith("#"):
        continue
    m = re.match(r"^(\S+)\s+(\d{4})\s*\|\s?(.*)$", line)
    if not m:
        raise SystemExit(f"cannot parse: {line!r}")
    fixes.setdefault(m.group(1), []).append((m.group(2), m.group(3)))

touched = []
for stem, items in fixes.items():
    paths = glob.glob(os.path.join(ROOT, "drafts", "*", stem + ".txt"))
    if len(paths) != 1:
        raise SystemExit(f"draft not found for {stem}")
    p = paths[0]
    s = open(p, encoding="utf-8").read()
    for uid, text in items:
        pat = re.compile(rf"^{uid}( @[^|]*?)?\s*\|.*$", re.M)
        found = pat.findall(s)
        if len(found) != 1:
            raise SystemExit(f"{stem} {uid}: expected one line, found {len(found)}")
        s = pat.sub(lambda mm: f"{uid}{mm.group(1) or ''} | {text}", s)
    open(p, "w", encoding="utf-8").write(s)
    touched.append(p)
    print(f"{stem}: {len(items)} fixes")
subprocess.run([sys.executable, os.path.join(ROOT, "tools", "fill.py"), *touched], check=True)
