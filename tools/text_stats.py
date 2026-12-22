"""Count translatable text in the extracted RomFS .txt scripts.

Usage: python text_stats.py work/extracted/romfs
Dialogue lines are the tab-indented lines; speaker lines start with ￥.
"""
import collections
import os
import re
import sys
sys.stdout.reconfigure(encoding="utf-8")

root = sys.argv[1]
stats = collections.defaultdict(lambda: collections.Counter())
speakers = collections.Counter()
cmds = collections.Counter()
tags = collections.Counter()
voiced_blocks = unvoiced_blocks = 0
for dp, dn, fns in os.walk(root):
    for fn in fns:
        if not fn.endswith(".txt"):
            continue
        p = os.path.join(dp, fn)
        rel = os.path.relpath(p, root).replace("\\", "/")
        group = "/".join(rel.split("/")[:2]) if rel.startswith("script/") else rel.split("/")[0]
        raw = open(p, "rb").read()
        try:
            txt = raw.decode("cp932")
        except UnicodeDecodeError:
            stats[group]["undecodable_files"] += 1
            continue
        s = stats[group]
        s["files"] += 1
        in_block = False
        block_voiced = False
        for line in txt.splitlines():
            if line.startswith("//") or not line.strip():
                continue
            if line.startswith("￥"):
                if in_block:
                    if block_voiced:
                        voiced_blocks += 1
                    else:
                        unvoiced_blocks += 1
                in_block = True
                block_voiced = False
                speakers[line[1:].split("＠")[0].split("（")[0]] += 1
                s["speaker_lines"] += 1
                continue
            if line.startswith("__"):
                cmds[line.split(":")[0]] += 1
                if line.startswith("__voice"):
                    block_voiced = True
                continue
            if line.startswith("【") or line.startswith("［"):
                cmds[line.split("：")[0].split("］")[0] + "】"] += 1
                continue
            if line.startswith("\t"):
                t = line.strip()
                for m in re.findall(r"＜[^＞]*＞", t):
                    tags[m] += 1
                s["text_lines"] += 1
                s["chars"] += len(re.sub(r"＜[^＞]*＞", "", t))
            else:
                s["other_lines"] += 1
                stats["_other_samples"][line[:30]] += 1
total = collections.Counter()
for g in sorted(stats):
    if g.startswith("_"):
        continue
    print(f"{g:22} {dict(stats[g])}")
    total.update(stats[g])
print("TOTAL", dict(total))
print("blocks voiced/unvoiced:", voiced_blocks, unvoiced_blocks)
print("\nTop speakers:", speakers.most_common(40))
print("\nCommands:", cmds.most_common(60))
print("\nInline tags:", tags.most_common(30))
print("\nUnclassified line samples:", stats["_other_samples"].most_common(25))
