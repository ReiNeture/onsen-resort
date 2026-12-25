#!/bin/sh
# sh tools/plants.sh shr1 ced1 ...：同時重建指定植栽（各自一個行程），杉樹接著產生遠景版
for k in "$@"; do tools/pyenv/Scripts/python.exe tools/build_plants.py --noshot $k 2>&1 | grep "TRIS\|Error\|^B" & done; tools/pyenv/Scripts/python.exe tools/mats.py; wait; tools/pyenv/Scripts/python.exe tools/lod.py 2>&1 | grep "EXPORT\|Error"; exit 0
