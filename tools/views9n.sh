#!/bin/sh
# sh tools/views9n.sh <資料夾>：六個主視角 + 植栽三近景（玄關松樹、小徑右側灌木、高台灌木），順序固定
exec node tools/shot.mjs "$1" "seed=1&time=20" _w=view:hero hero=view:hero@1080x864 path=view:path@1600x900 terrace=view:terrace hinoki=view:hinoki washitsu=view:washitsu irori=view:irori pine=cam:-1.2,3.4,-7.6,.4,3.75,-12.4,52@1200x1200 shrubp=cam:-20.3,1.55,-18.6,-18.5,1.2,-16.7,52@1400x1000 shrubt=cam:2.4,7.1,-36.7,.6,6.0,-34.9,46
