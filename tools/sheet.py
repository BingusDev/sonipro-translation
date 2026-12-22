"""Render a readable scene sheet (Japanese + context) for drafting/review.

  python tools/sheet.py work/scenes/main/00mainN010.json [translation/main/00mainN010.json] > sheet.txt

Each unit: id, speaker [narration] [＠display], voice flag, stage directions since
the previous unit (expressions, motions, background, music, effects), then the text.
Output stays in work/ (contains Japanese).
"""
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
scene = json.load(open(sys.argv[1], encoding="utf-8"))
en = {}
if len(sys.argv) > 2:
    en = {u["id"]: u for u in json.load(open(sys.argv[2], encoding="utf-8"))["units"]}


def short(c):
    m = re.match(r"__(\w+):(.*);?$", c)
    if not m:
        return c
    cmd, args = m.groups()
    kv = dict(re.findall(r"(\w+)\[([^\]]*)\]", args))
    if cmd.startswith("voice"):
        return None
    if cmd.startswith(("face", "icon")):
        return f"{kv.get('cast', '?')}:表情={kv.get('face', '?')}"
    if cmd.startswith("motion"):
        return f"{kv.get('cast', '?')}:動作={kv.get('motion', '?')}"
    if cmd.startswith("screen") and "screen" in kv:
        return f"{kv.get('cast', '?')}:{'登場' if kv['screen'] == 'on' else '退場'}"
    if cmd in ("bgm", "se", "se_f"):
        return f"{cmd}={kv.get('bgm_name', kv.get('se_name', ''))}"
    if cmd in ("eventcg", "effect_scr", "game_song", "cos"):
        return f"{cmd}:{','.join(kv.values())}"
    return None


print(f"# {scene['file']}")
for u in scene["units"]:
    dirs = [d for d in (short(c) for c in u["ctx"] if c.startswith("__")) if d]
    bgs = [c for c in u["ctx"] if c.startswith("【")]
    voiced = any(c.startswith("__voice") for c in u["ctx"])
    head = u["speaker"] if u["kind"] == "box" else f"[選択肢 {u['choice']}]"
    if u.get("narration"):
        head += "（地の文）"
    if u.get("display"):
        head += f" 表示名={u['display']}"
    if u["branch"]:
        head += f"  <分岐{u['branch']}>"
    for b in bgs:
        print(f"    {b}")
    if dirs:
        print("    (" + "; ".join(dict.fromkeys(dirs)) + ")")
    print(f"{u['id'][-4:]} {head}{' 🔊' if voiced else ''}")
    for l in u["ja"]:
        print(f"     {l}")
    e = en.get(u["id"], {}).get("en")
    if e:
        print(f"  EN {e}")
