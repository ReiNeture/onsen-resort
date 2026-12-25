#!/bin/sh
# sh tools/views9.sh <資料夾>：六個主視角 + 三個近景，順序固定（曝光會自動適應，順序不同亮度會差）
exec node tools/shot.mjs "$1" "seed=1&time=20" _w=view:hero hero=view:hero@1080x864 path=view:path@1600x900 terrace=view:terrace hinoki=view:hinoki washitsu=view:washitsu irori=view:irori rock=cam:-.35,2.0,-4.9,.75,1.15,-6.5,46 tub=cam:8.71,3.0,-.21,10.18,2.27,.33,46 lantern=cam:.75,1.85,-2.6,1.73,1.55,-3.75,46
