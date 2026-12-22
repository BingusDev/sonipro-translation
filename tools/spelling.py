"""Normalise British spellings to American in draft unit lines (comments untouched).

  python tools/spelling.py drafts/main/*.txt   -> rewrites files, prints changed files
"""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
RULES = [
    (r"\b([Rr])ealis(e|es|ed|ing|ation)\b", r"\1ealiz\2"),
    (r"\b([Aa])pologis(e|es|ed|ing)\b", r"\1pologiz\2"),
    (r"\b([Rr])ecognis(e|es|ed|ing)\b", r"\1ecogniz\2"),
    (r"\b([Oo])rganis(e|es|ed|ing|ation)\b", r"\1rganiz\2"),
    (r"\b([Pp])ractis(e|es|ed|ing)\b", r"\1ractic\2"),
    (r"\b([Cc])olour", r"\1olor"),
    (r"\b([Ff])avour", r"\1avor"),
    (r"\b([Hh])onour", r"\1onor"),
    (r"\b([Bb])ehaviour", r"\1ehavior"),
    (r"\b([Cc])entre\b", r"\1enter"),
    (r"\b([Tt])heatre\b", r"\1heater"),
    (r"\b([Mm])um\b", r"\1om"),
    (r"\b([Aa]gon|[Cc]ritic|[Ee]mphas|[Ss]ummar|[Mm]emor|[Ss]pecial|[Ss]ympath|[Mm]inim|[Mm]axim|[Pp]rior|[Ff]antas|[Cc]ategor|[Ss]tandard|[Ff]inal)is(e|es|ed|ing)\b", r"\1iz\2"),
    (r"\b([Dd])efence", r"\1efense"),
    (r"\b([Oo])ffence", r"\1ffense"),
    (r"\b([Ff])lavour", r"\1lavor"),
    (r"\b([Nn])eighbour", r"\1eighbor"),
    (r"\b([Hh])umour", r"\1umor"),
    (r"\b([Rr])umour", r"\1umor"),
    (r"\b([Ll])abour", r"\1abor"),
    (r"\b([Gg])rey\b", r"\1ray"),
    (r"\b([Tt])ravell(ed|ing|er)", r"\1ravel\2"),
    (r"\b([Cc])ancell(ed|ing)", r"\1ancel\2"),
    (r"\b([Pp])rogramme", r"\1rogram"),
    (r"\b([Cc])atalogue", r"\1atalog"),
]
for p in sys.argv[1:]:
    lines = open(p, encoding="utf-8").read().split("\n")
    changed = False
    for i, l in enumerate(lines):
        if re.match(r"^\d{4}( @[^|]*)?\s*\|", l):
            new = l
            for a, b in RULES:
                new = re.sub(a, b, new)
            if new != l:
                lines[i] = new
                changed = True
    if changed:
        open(p, "w", encoding="utf-8").write("\n".join(lines))
        print(p)
