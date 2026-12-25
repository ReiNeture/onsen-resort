"""原始錄音 → audio_master/*.wav（48 kHz 24-bit 母帶）與 public/audio/*.ogg（Opus，網頁用）。
   pip install numpy scipy soundfile soxr av
   python tools/build_audio.py [音效名稱或候選 id …]     結果與檢查數值寫到 tools/audio_report.json
只做：選段、單聲道／立體聲、高通去轟鳴、去交流哼聲、接縫交叉淡化、響度、峰值。殘響、悶化、音量變化都留給播放端。"""
import json, os, sys, glob
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf, soxr
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H); RAW = os.environ.get('AUDIO_RAW', H + '/raw/audio')
SR, PAD, XF = 48000, .25, 3.0                       # PAD：網頁檔頭尾多留的一段，讓循環點落在編碼器穩定的地方；要和 audio.json 的 pad 相同
dB = lambda v: 20 * np.log10(np.abs(v).max() + 1e-12)

def load(p, a, b):
    try:
        with sf.SoundFile(p) as f:
            r = f.samplerate; f.seek(min(int(a * r), f.frames)); x = f.read(int((b - a) * r), dtype='float64', always_2d=True)
    except Exception:                                # 有些 Commons 的 ogg libsndfile 打不開
        import av
        c = av.open(p); s = c.streams.audio[0]; r = s.rate; o = []
        for f in c.decode(s):
            y = f.to_ndarray(); n = len(f.layout.channels); y = y / np.iinfo(y.dtype).max if y.dtype.kind == 'i' else y
            o.append(y.T if f.format.is_planar else y.reshape(-1, n))
        x = np.concatenate(o).astype('float64')[int(a * r):int(b * r)]
    return soxr.resample(x, r, SR, 'VHQ') if r != SR else x

def mono(x):
    """兩聲道很像就平均，不像就取一邊：分開的麥克風直接相加會有梳狀濾波。"""
    if x.shape[1] == 1: return x[:, :1]
    e = (x[:, :2] ** 2).mean(0) + 1e-15; rho = np.corrcoef(x[:, 0], x[:, 1])[0, 1]
    return x[:, :2].mean(1, keepdims=True) if rho > .85 and .5 < e[0] / e[1] < 2 else x[:, [int(e[1] > e[0])]]

def clean(x, e):
    if e.get('hp'): x = signal.sosfiltfilt(signal.butter(3, e['hp'], 'hp', fs=SR, output='sos'), x, axis=0)
    for f in e.get('notch', []): x = signal.filtfilt(*signal.iirnotch(f, 25, SR), x, axis=0)
    return x

KW = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585], [1, -2, 1, 1, -1.99004745483398, .99007225036621]])
def loud(x, momentary=False):
    """ITU-R BS.1770 響度（LUFS）；momentary 取 400 ms 視窗的最大值，給一次性音效用。"""
    y = signal.sosfilt(KW, np.r_[x, np.zeros((int(.4 * SR), x.shape[1]))] if momentary else x, axis=0); p = (y ** 2).sum(1); n, h = int(.4 * SR), int(.1 * SR); c = np.r_[0, np.cumsum(p)]
    z = np.array([(c[i + n] - c[i]) / n for i in range(0, max(1, len(p) - n), h)]) + 1e-15; l = -.691 + 10 * np.log10(z)
    if momentary: return l.max()
    z = z[l > -70]; l = l[l > -70]; g = -.691 + 10 * np.log10(z.mean()) - 10; return -.691 + 10 * np.log10(z[l > g].mean())

def limit(x, ceil):
    """透明的峰值限制（前看 5 ms），只動到個別尖峰。"""
    T = 10 ** (ceil / 20); a = np.abs(x).max(1); g = np.minimum(1, T / np.maximum(a, 1e-9)); w = int(.005 * SR) | 1
    return x * uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w)[:, None]

def steady(x):
    """把 4 秒以上的緩慢起伏拉平（最多 ±4 dB），循環才不會聽出週期。"""
    p = uniform_filter1d((signal.sosfilt(KW, x, axis=0) ** 2).mean(1), 4 * SR, mode='nearest') + 1e-14; g = np.sqrt(np.median(p) / p); return x * np.clip(g, .63, 1.58)[:, None]

def loop(x, e):
    """在乾淨範圍內找最平穩、頭尾最像的一段，再用等功率交叉淡化接起來。"""
    n = len(x); xf = min(XF, n / SR / 8); L = min(58., n / SR - xf); q = SR // 10; m = signal.sosfilt(KW, x, axis=0).mean(1)
    bands = [signal.sosfilt(signal.butter(2, b, 'bp', fs=SR, output='sos'), m) for b in ([100, 500], [500, 2000], [2000, 9000])]
    E = [10 * np.log10((b[:len(b) // q * q].reshape(-1, q) ** 2).mean(1) + 1e-14) for b in bands]; w, k = int(L * 10), int(xf * 10); best = (1e9, 0)
    for s in range(0, len(E[0]) - w - k + 1, 5):
        g = [v[s:s + w + k] for v in E]; cost = sum(abs(v[:k].mean() - v[w:w + k].mean()) * 1.5 + (np.percentile(v, 99.5) - np.median(v)) * .5 + np.std(np.convolve(v, np.ones(30) / 30, 'valid')) for v in g)
        if cost < best[0]: best = (cost, s)
    s = best[1] * q; N, K = int(L * SR), int(xf * SR); y = x[s:s + N].copy(); tail = x[s + N:s + N + K]; K = len(tail); t = np.linspace(0, 1, K)[:, None]
    rho = max(0., float(np.corrcoef(y[:K, 0], tail[:, 0])[0, 1])); a, b = np.sin(t * np.pi / 2), np.cos(t * np.pi / 2); y[:K] = (y[:K] * a + tail * b) / np.sqrt(1 + 2 * rho * a * b)
    return y, s / SR                                 # 結尾接回開頭時，開頭正好是原錄音接下去的內容

def fades(x, i, o):
    x = x.copy(); a, b = int(i * SR), int(o * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None] ** 2; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None] ** 2; return x

def steps(x, count):
    """切出一步一步：找起音，挑響度居中、前後夠安靜的。"""
    q = SR // 100; m = signal.sosfilt(KW, x, axis=0).mean(1); e = 10 * np.log10(uniform_filter1d((m[:len(m) // q * q].reshape(-1, q) ** 2).mean(1), 3) + 1e-14)
    P, _ = signal.find_peaks(uniform_filter1d(e, 9), distance=32, prominence=4); C = []
    for i, p in enumerate(P):
        lo = P[i - 1] if i else 0; hi = P[i + 1] if i + 1 < len(P) else len(e) - 1; a = lo + int(np.argmin(e[lo:p + 1])); b = p + int(np.argmin(e[p:hi + 1])); a = max(a, p - 25); b = min(b, p + 55)
        if a > 2 and b < len(e) - 2 and b - a > 14: C.append((e[p] - max(e[a], e[b]), e[p], a, b))
    med = np.median([c[1] for c in C]); C = sorted(C, key=lambda c: -(c[0] - 1.5 * abs(c[1] - med)))[:count]; return sorted([c[2] / 100, c[3] / 100] for c in C)

def sync(C, R):
    """把候選清單（檔名、來源、授權）寫進 public/data/audio.json；座標、音量、選用的候選都不動。"""
    p = ROOT + '/public/data/audio.json'
    if not os.path.exists(p): return
    A = json.load(open(p, encoding='utf8'))
    for s in A['sounds']:
        s['candidates'] = [{'id': e['id'], 'files': [r['file'] for r in R[s['id']][e['id']]], 'lufs': round(sum(r['lufs'] for r in R[s['id']][e['id']]) / len(R[s['id']][e['id']]), 1), **{k: e[k] for k in ('title', 'recording', 'author', 'license', 'page')}} for e in C['sounds'].get(s['id'], []) if e['id'] in R.get(s['id'], {})]
        if s.get('use') not in [c['id'] for c in s['candidates']]: s['use'] = s['candidates'][0]['id'] if s['candidates'] else None
    open(p, 'w', encoding='utf8', newline='\n').write(pretty(A))

def pretty(A):
    """短的物件與陣列留在同一行，方便人讀。"""
    def f(v, d):
        one = json.dumps(v, ensure_ascii=False); pad = ' ' * (d + 1)
        if len(one) < 150 or not isinstance(v, (dict, list)): return one
        if isinstance(v, dict): return '{\n' + ',\n'.join(f'{pad}{json.dumps(k, ensure_ascii=False)}: {f(x, d + 1)}' for k, x in v.items()) + '\n' + ' ' * d + '}'
        return '[\n' + ',\n'.join(pad + f(x, d + 1) for x in v) + '\n' + ' ' * d + ']'
    return f(A, 0) + '\n'

def stats(x): return {'peak': round(float(dB(x)), 2), 'sec': round(len(x) / SR, 3)}

def write(name, x, looped):
    """寫母帶與網頁檔；Opus 解碼後峰值若超過 -3 dBFS，兩邊一起降。"""
    for _ in range(4):
        n = int(PAD * SR); y = np.r_[x[-n:], x, x[:n]] if looped else x; p = f'{ROOT}/public/audio/{name}.ogg'
        with sf.SoundFile(p, 'w', SR, x.shape[1], format='OGG', subtype='OPUS', compression_level=.72) as f: f.write(y.astype('float32'))
        d, _r = sf.read(p, always_2d=True)
        if dB(d) <= -3.05: break
        x = x * 10 ** ((-3.3 - dB(d)) / 20)
    sf.write(f'{ROOT}/audio_master/{name}.wav', x, SR, subtype='PCM_24'); r = {**stats(x), 'oggPeak': round(float(dB(d)), 2), 'kB': round(os.path.getsize(p) / 1024), 'ch': x.shape[1]}
    r['lufs'] = round(float(loud(x, not looped)), 2)
    if looped:                                       # 接縫：把解碼後的檔案照播放端的方式接兩輪，和整段的樣本跳動、短時響度比
        n = int(PAD * SR); c = d[n:n + len(x)]; two = np.r_[c, c]; j = np.abs(np.diff(two, 2, axis=0)).max(1); S = len(c); at = j[S - 48:S + 48].max(); r['seamJump'] = round(float(at / np.percentile(j, 99.9)), 2)
        lv = lambda a: 10 * np.log10((a ** 2).mean() + 1e-14); q = SR // 10; all_ = np.array([lv(two[i:i + q]) for i in range(0, len(c), q)]); r['seamLevel'] = round(float(lv(two[S - q // 2:S + q // 2]) - np.median(all_)), 1); r['spread'] = round(float(np.percentile(all_, 99) - np.percentile(all_, 5)), 1)
    return r

def one(a):
    snd, e, ceil = a; p = [f for f in glob.glob(f"{RAW}/{e['id']}/src.*") if not f.endswith('.part')]
    if not p: return snd, e['id'], None
    out = []; mk = mono if e['ch'] == 1 else (lambda x: x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1))
    if e['mode'] == 'loop':
        a0, b0 = e['clean']; x = clean(mk(load(p[0], a0, b0)), e)[int(.05 * SR):-int(.05 * SR)]; x = steady(x) if e.get('level') else x; y, s = loop(x, e)
        for _ in range(3): y = limit(y * 10 ** ((e['lufs'] - loud(y)) / 20), ceil)
        n = f"{snd}__{e['id']}"; out.append({'file': n + '.ogg', 'from': round(a0 + .05 + s, 2), **write(n, y, True)})
    else:
        S = e.get('shots')
        if e['mode'] == 'steps':
            a0, b0 = e['clean']; S = [[a0 + u, a0 + v] for u, v in steps(clean(mono(load(p[0], a0, b0)), e), e['count'])]
        f = e.get('fade', .012)
        for i, (u, v) in enumerate(S):
            m = min(.3, u); x = clean(mk(load(p[0], u - m, v + .3)), e)[int(m * SR):int((m + v - u) * SR)]
            if len(x) < .1 * SR: print('!! 片段超出錄音', e['id'], u, v); continue
            x = fades(x, f, max(f, min(.25, (v - u) * .25)))
            for _ in range(3): x = limit(x * 10 ** ((e['lufs'] - loud(x, True)) / 20), ceil)
            n = f"{snd}__{e['id']}_{i + 1}"; out.append({'file': n + '.ogg', 'from': round(u, 2), **write(n, x, False)})
    return snd, e['id'], out

if __name__ == '__main__':
    C = json.load(open(H + '/audio_sources.json', encoding='utf8')); want = set(sys.argv[1:]); [os.makedirs(f'{ROOT}/{d}', exist_ok=True) for d in ('audio_master', 'public/audio')]
    J = [(s, e, C['ceiling']) for s, L in C['sounds'].items() for e in L if not want or s in want or e['id'] in want]; P = H + '/audio_report.json'
    R = json.load(open(P, encoding='utf8')) if want and os.path.exists(P) else {}
    with ProcessPoolExecutor(6) as ex:
        for s, k, o in ex.map(one, J):
            if o is None: print('缺原始檔，請先跑 fetch_audio.py：', k); continue
            R.setdefault(s, {})[k] = o
            for r in o: print(f"{r['file']:36s} {r['sec']:6.1f}s 響度{r['lufs']:6.1f} 峰值{r['peak']:6.1f}/{r['oggPeak']:6.1f} {r['kB']:4d}kB @{r['from']:<7}" + (f" 接縫 跳動×{r['seamJump']} 響度{r['seamLevel']:+} 起伏{r['spread']}" if 'spread' in r else ''), flush=True)
    sync(C, R); json.dump(R, open(P, 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=1)
