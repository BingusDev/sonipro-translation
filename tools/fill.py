"""Write a draft file into translation/<dir>/<script>.json.

  python tools/fill.py drafts/main/00mainN010.txt

Draft format (English only, kept in the repo under drafts/):
  # comment                       ignored
  @file main/00mainN010           which script this draft belongs to (first line)
  0021 @??? | ~♪                  unit 0021, nameplate "???", text "~♪"
  0045 | I... I think I'm in love!
  0045 ! note for reviewers       stored as the unit's "note"
  \\n inside text forces a line break; otherwise the builder word-wraps.
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.join(os.path.dirname(__file__), "..")


def parse_draft(path):
    target = None
    units = {}
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        if line.startswith("@file "):
            target = line.split(None, 1)[1].strip()
            continue
        m = re.match(r"^(\d{4})\s*!\s?(.*)$", line)
        if m:
            units.setdefault(m.group(1), {})["note"] = m.group(2)
            continue
        m = re.match(r"^(\d{4})\s*(?:@([^|]*?))?\s*\|\s?(.*)$", line)
        if not m:
            raise SystemExit(f"{path}: cannot parse: {line!r}")
        uid, name, text = m.groups()
        u = units.setdefault(uid, {})
        u["en"] = text.replace("\\n", "\n")
        if name:
            u["name"] = name.strip()
    return target, units


def main(path):
    target, units = parse_draft(path)
    d, stem = target.split("/")
    tp = os.path.join(ROOT, "translation", d, stem + ".json")
    t = json.load(open(tp, encoding="utf-8"))
    by = {u["id"][-4:]: u for u in t["units"]}
    for k, v in units.items():
        if k not in by:
            raise SystemExit(f"unknown unit {k} in {target}")
        by[k].update(v)
    json.dump(t, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    done = sum(1 for u in t["units"] if u.get("en"))
    print(f"{target}: {len(units)} units from draft; {done}/{len(t['units'])} translated")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
