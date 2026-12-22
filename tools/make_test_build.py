"""Build the one-line English test mod (LayeredFS) from the user's own extracted RomFS.

  python make_test_build.py work/extracted/romfs build/test

Output layout works for both targets:
  build/test/azahar/00040000000FA600/romfs/...   -> %APPDATA%/Azahar/load/mods/
  build/test/luma/titles/00040000000FA600/romfs/... -> SD card root
Game files in build/ are never committed (see .gitignore).
"""
import os
import sys

TID = "00040000000FA600"
SRC, OUT = sys.argv[1], sys.argv[2]

rel = "script/main/00mainN010.txt"
text = open(os.path.join(SRC, rel), "rb").read().decode("cp932")

# Test 1: first three text boxes of the prologue in English (ASCII, half-width).
# Test 2: a 3-line box with a deliberately long line to probe width handling.
edits = [
    ("\tはぁ〜〜〜……。", "\tHaaah......"),
    ("\tため息をついたところで、なにもはじまらない。",
     "\tSighing won't get anything started."),
    ("\tそれはわかっているはずなのに、\r\n\tついついため息がこぼれてしまう。",
     "\tI know that perfectly well, and yet\r\n\tthe sighs just keep slipping out."),
    ("\tまた社長と揉めてしまった……。",
     "\tI got into it with the President again..."),
]
for old, new in edits:
    old = old.encode("shift_jis").decode("cp932")  # 〜 etc. map to cp932 code points
    assert text.count(old) == 1, old
    text = text.replace(old, new)

data = text.encode("cp932")
for base in (f"azahar/{TID}/romfs", f"luma/titles/{TID}/romfs"):
    p = os.path.join(OUT, base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(data)
    print("wrote", p)
