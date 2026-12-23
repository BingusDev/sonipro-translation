#!/usr/bin/env bash
# Build the complete patch from a clean folder:  bash tools/build_all.sh OUTDIR
# Needs work/extracted (see README) and Python with numpy and pillow (set PY to choose the program).
# Result: OUTDIR/00040000000FA600 with romfs/ and exefs/code.ips. Installs nothing.
set -e
export PYTHONIOENCODING=utf-8
PY=${PY:-python}; O=${1:?usage: build_all.sh OUTDIR}; R=work/extracted/romfs; TID=00040000000FA600
[ -e "$O" ] && { echo "$O already exists; choose a new folder"; exit 1; }
D=$O/$TID; T=$O/tmp; mkdir -p "$D/romfs" "$D/exefs" "$T/ui"
$PY tools/scripts.py build $R translation "$T/scripts" | tail -n 1 & S=$!
$PY tools/build_menu_text.py translation/ui/menu work/extracted/exefs/code.bin "$D/exefs/code.ips" "$T/menu_review.txt" & B=$!
( $PY tools/bintext.py check $R translation/bin | tail -n 1; $PY tools/bintext.py build $R translation/bin "$T/tables" ) & C=$!
$PY tools/build_mail.py translation/ui $R "$T/mail" "$T/mail_review.txt" & M=$!
$PY tools/build_buttons.py translation/ui/buttons.txt $R "$T/ui" | tail -n 1
$PY tools/build_headings.py translation/ui/headings.txt $R "$T/ui" | tail -n 1
$PY tools/build_labels.py translation/ui/labels.txt $R "$T/ui" "$T/labels" | tail -n 1
$PY tools/build_layout_text.py translation/ui/layout_text.txt $R "$T/ui" "$T/layout_review.txt"
$PY tools/raise_menu_limits.py $R "$T/ui"
wait $S; wait $B; wait $C; wait $M
cp -r "$T/mail/." "$T/ui/"
$PY tools/build_titles.py $R "$T/ui" "$T/titles"
cp -r "$T/scripts/azahar/$TID/romfs/." "$T/ui/." "$T/tables/azahar/$TID/romfs/." "$D/romfs/"
find "$D" -type f | wc -l
