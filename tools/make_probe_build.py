"""Build text-box measurement probes (LayeredFS) from the user's own RomFS.

  python make_probe_build.py work/extracted/romfs build/probe

History (see notes/findings.md): v1-v4 inserted *new* boxes and all hit
"Script Error"; test 1 only replaced existing lines and worked.
Probe v5 (loaded OK): same box/line structure as the original (text replaced in place),
but the file is padded with a comment block so it is LARGER than the original.
  error  -> file size cap;   loads -> new boxes/lines are the problem.
Model: advance = CWDH charWidth + 2 px. 'M' = 10 px, '.' = 3 px, 'X' = 9 px.
"""
import os
import sys

TID = "00040000000FA600"
SRC, OUT = sys.argv[1], sys.argv[2]
rel = "script/main/00mainN010.txt"
orig = open(os.path.join(SRC, rel), "rb").read()
text = orig.decode("cp932")


def exact(px):
    """'M' run + '.' padding + final 'X', exactly px wide under the model."""
    m, rest = divmod(px - 9, 10)
    while rest % 3:
        m -= 1
        rest += 10
    return "M" * m + "." * (rest // 3) + "X"


# Probe v6: v5 loaded (so file size is fine; *adding boxes* is what fails).
# Now: change the number of lines inside existing boxes (1->3, 2->1, 1->2),
# plus punctuation/digits/colour tags/nameplate override.
edits = [
    ("￥○○○○○○\r\n\tはぁ〜〜〜……。",
     "￥○○○○○○＠Producer\r\n\tLine one of three: Hi! Really? 1-2-3\r\n\tLine two, it's fine.\r\n\tLine three."),
    ("\tため息をついたところで、なにもはじまらない。",
     "\tTags ＜１＞one＜１＞ ＜２＞two＜２＞ ＜３＞three＜３＞\r\n\tFull ＡＢＣ　Half ABC"),
    ("\tそれはわかっているはずなのに、\r\n\tついついため息がこぼれてしまう。",
     "\tTwo lines became one line here."),
]
for old, new in edits:
    old = old.encode("shift_jis").decode("cp932")
    assert text.count(old) == 1, old
    text = text.replace(old, new)

# pad: comment block after the header comments, making the file larger than the original
pad = "".join("//probe padding line %02d ................................\r\n" % i for i in range(16))
marker = "//0329_差分として桜昼、と記載させていただきました。\r\n"
assert text.count(marker) == 1
text = text.replace(marker, marker + pad)

data = text.encode("cp932")
print("original", len(orig), "probe", len(data))
assert len(data) > len(orig)
for base in (f"azahar/{TID}/romfs", f"luma/titles/{TID}/romfs"):
    p = os.path.join(OUT, base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(data)
    print("wrote", p)
