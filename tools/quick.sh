#!/bin/sh
# sh tools/quick.sh <資料夾> 名稱...：略過預熱、只拍指定視角，調整時用（定稿仍用 views9n.sh）
d=$1; shift; J="_w=view:hero"; for n in "$@"; do J="$J $(tr ' ' '\n' < tools/views9n.sh | grep "^$n=")"; done
exec node tools/shot.mjs "$d" "seed=1&time=20&nocompile=1" $J
