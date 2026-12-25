"""下載 tools/audio_sources.json 的原始錄音到 tools/raw/audio/<id>/（不進版本庫）。已有的檔案會略過。
   python tools/fetch_audio.py      約 0.8 GB；環境變數 AUDIO_RAW 可改放別處"""
import json, os, sys, time, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); R = os.environ.get('AUDIO_RAW', H + '/raw/audio'); C = json.load(open(H + '/audio_sources.json', encoding='utf8')); bad = 0
for L in C['sounds'].values():
    for e in L:
        d = f"{R}/{e['id']}"; os.makedirs(d, exist_ok=True)
        if any(f.startswith('src.') for f in os.listdir(d)): continue
        p = f"{d}/src{os.path.splitext(e['recording'])[1].lower()}"; print(e['id'], '←', e['url'], flush=True)
        try:
            q = urllib.request.Request(urllib.parse.quote(e['url'], safe=':/%?=&'), headers={'User-Agent': 'onsen-audio-fetch/1.0'})
            with urllib.request.urlopen(q, timeout=60) as r, open(p + '.part', 'wb') as f:
                while b := r.read(1 << 20): f.write(b)
            os.replace(p + '.part', p); time.sleep(1.2)
        except Exception as x: bad += 1; print('  失敗', x)
sys.exit(bad > 0)
