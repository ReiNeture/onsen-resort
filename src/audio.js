// 環境音：所有數值都在 public/data/audio.json，這裡只有播放邏輯。
// 每個聲源：檔案(循環) → 音量(距離×遮蔽×讓位) → 低通(空氣+牆) → HRTF 定位 → 乾聲；另送一份到室內殘響。
const db = d => 10 ** (d / 20), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, hzMix = (a, b, t) => a * (b / a) ** t;
const rnd = () => crypto.getRandomValues(new Uint32Array(1))[0] / 4294967296; // 不碰 Math.random：場景把它換成固定種子，用了會改變畫面
const FILES = 'public/audio/';
let C, ctx, master, out, dry, wetIn, wet, bufs = {}, voices = [], events = [], one = null, lastEvent = -1e9, lastUpd = -1, started = false, muted = false, vol = 1, failed = [], log = [], mainInv = null, clearSet = new Set();
export const enabled = new URLSearchParams(location.search).get('audio') != '0';
const chosen = s => s.candidates.find(c => c.id == s.use);

/** 載入設定並掛上「第一次點擊才開始」與介面。inv：世界座標 → 本館座標 的矩陣（three.js uniform） */
export async function initAudio(inv) {
  if (!enabled) { document.getElementById('snd')?.remove(); return; }
  mainInv = inv; const r = await fetch('public/data/audio.json'); if (!r.ok) throw new Error('audio.json ' + r.status); C = await r.json(); const pick = new Map((new URLSearchParams(location.search).get('pick') || '').split(',').map(x => x.split(':'))); for (const s of C.sounds) { const k = pick.get(s.id); if (s.candidates.some(c => c.id == k)) s.use = k; } // ?pick=音效:候選,…：試聽頁帶著選擇開場景用
  for (const s of C.sounds) s.gain += (s.positions.length ? C.master.boost : C.master.bedBoost) || 0; // 整體加大；風聲與室內底噪只加一半
  for (const s of C.sounds) s.lu = chosen(s)?.lufs ?? -26; // 檔案本身的響度，讓不同檔案可以放在同一把尺上比
  const st = JSON.parse(localStorage.getItem('onsen_audio') || '{}'); muted = !!st.muted; vol = (st.v === C.master.settingsVersion ? st.vol : null) ?? C.master.volume; ui(); // 舊版記住的音量作廢，改用新的預設值
  const go = () => { for (const k of ['pointerup', 'click']) removeEventListener(k, go, true); begin().catch(e => { failed.push(String(e)); console.error('音效', e); }); };
  for (const k of ['pointerup', 'click']) addEventListener(k, go, true); // 觸控要到放開才算使用者操作
  document.addEventListener('visibilitychange', () => { if (!ctx) return; clearTimeout(visT); if (document.hidden) { level(C.master.hiddenFade); visT = setTimeout(() => document.hidden && ctx.suspend(), C.master.hiddenFade * 1000 + 200); } else ctx.resume().then(() => level(C.master.hiddenFade)); });
}
let visT = 0;
const level = t => { const g = master.gain, n = ctx.currentTime; g.cancelScheduledValues(n); g.setTargetAtTime(muted || document.hidden ? 0 : vol * vol, n, t / 4); }; // 音量滑桿用平方，手感較平均
function ui() {
  const b = document.getElementById('mute'), v = document.getElementById('vol'); if (!b) return;
  const show = () => { b.textContent = muted ? '開啟聲音' : '靜音'; b.setAttribute('aria-pressed', muted); v.value = Math.round(vol * 100); };
  const save = () => { localStorage.setItem('onsen_audio', JSON.stringify({ muted, vol, v: C.master.settingsVersion })); show(); if (ctx) level(C.master.muteFade); };
  b.onclick = () => { muted = !muted; save(); b.blur(); }; v.oninput = () => { vol = v.value / 100; muted = false; save(); }; v.onchange = () => v.blur(); show(); // blur：免得空白鍵又按到靜音鈕
}
async function begin() {
  if (started) return; started = true; ctx = new AudioContext({ latencyHint: 'playback' }); ctx.resume();
  master = ctx.createGain(); master.gain.value = 0; out = limiter(C.master.limiter); master.connect(out.input); dry = ctx.createGain(); dry.connect(master);
  const R = C.reverb; wetIn = ctx.createGain(); const cv = ctx.createConvolver(); cv.normalize = true; cv.buffer = room(R); wet = ctx.createGain(); wet.gain.value = 0; wetIn.connect(cv).connect(wet).connect(master);
  const load = C.sounds.filter(s => s.play !== false).map(async s => {
    const c = chosen(s); const B = await Promise.all(c.files.map(async f => { try { const r = await fetch(FILES + f); if (!r.ok) throw new Error(r.status); return bufs[f] = await ctx.decodeAudioData(await r.arrayBuffer()); } catch (e) { failed.push(f + ' ' + e.message); console.error('音效載入失敗', f, e); } }));
    if (!B.every(Boolean)) return; if (!s.loop) { events.push({ s, B, next: ctx.currentTime + s.interval[0] * rnd() + 4 }); return; }
    const P = s.positions.length ? s.positions : [{ name: '全區', p: null }], n = P.length, off0 = rnd() * B[0].duration; P.forEach((q, i) => voices.push(voice(s, q, B[0], off0 + (i + .5 * rnd()) / n * (B[0].duration - 2 * C.pad)))); // 同一檔案的聲源平均錯開起點
  });
  master.gain.setTargetAtTime(0, ctx.currentTime, .01); await Promise.all(load); level(C.master.fadeIn);
}
/** 最後一級：限制器把峰值壓住（makeup 抵銷瀏覽器自動補的增益），再用軟削波保證不超過 ceiling */
function limiter(o) { const k = new DynamicsCompressorNode(ctx, { threshold: o.threshold, knee: o.knee, ratio: o.ratio, attack: o.attack, release: o.release }), g = ctx.createGain(), w = ctx.createWaveShaper(), n = 4097, a = .75, c = o.ceiling, y = new Float32Array(n); for (let i = 0; i < n; i++) { const x = i / (n - 1) * 2 - 1, m = Math.abs(x); y[i] = Math.sign(x) * (m <= a ? m : a + (c - a) * Math.tanh((m - a) / (c - a))); } w.curve = y; g.gain.value = db(o.makeup); k.connect(g).connect(w).connect(ctx.destination); return { input: k, output: w }; }
/** 小木屋的短殘響：稀疏早期反射＋快速衰減的尾巴（只是空間處理，不是音源） */
function room(R) { const r = ctx.sampleRate, n = Math.ceil(R.seconds * 1.4 * r), b = ctx.createBuffer(2, n, r), pre = R.preDelay * r | 0; for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let y = 0; for (let i = pre; i < n; i++) { const t = (i - pre) / r, a = Math.exp(-2 * Math.PI * hzMix(R.toneHz, R.toneHz / 4, clamp(t / R.seconds)) / r); y = a * y + (1 - a) * (rnd() * 2 - 1); d[i] = y * 10 ** (-3 * t / R.seconds) * Math.min(1, t / .003); } } return b; }
function chain(bed) { const g = ctx.createGain(), f = ctx.createBiquadFilter(); g.gain.value = 0; f.type = 'lowpass'; f.Q.value = -3; f.frequency.value = 20000; g.connect(f); let p = null; if (bed) f.connect(dry); else { p = new PannerNode(ctx, { panningModel: 'HRTF', distanceModel: 'linear', rolloffFactor: 0 }); f.connect(p).connect(dry); p.connect(wetIn); } return { g, f, p, free() { for (const n of [g, f, p]) n?.disconnect(); } }; }
function voice(s, q, buf, off) { return { s, q, buf, off, src: null, ch: null, quiet: 0, duck: 0, L: -200 }; }
function play(v) { const v0 = v.ch = chain(!v.q.p); if (v.q.p) place(v0.p, v.q.p); const b = v.src = ctx.createBufferSource(), pad = C.pad, d = v.buf.duration - 2 * pad; b.buffer = v.buf; b.loop = true; b.loopStart = pad; b.loopEnd = pad + d; b.connect(v0.g); b.start(0, pad + (ctx.currentTime + v.off) % d); }
function stop(v) { v.src.stop(); v.src.disconnect(); v.ch.free(); v.src = v.ch = null; }
const place = (p, a) => { p.positionX.value = a[0]; p.positionY.value = a[1]; p.positionZ.value = a[2]; };

// ---- 空間：聽者在各房間的比重、通往室外的開放程度
const V = [0, 0, 0]; function toMain(p) { const e = mainInv.value.elements; V[0] = e[0] * p[0] + e[4] * p[1] + e[8] * p[2] + e[12]; V[1] = -(e[2] * p[0] + e[6] * p[1] + e[10] * p[2] + e[14]); V[2] = e[1] * p[0] + e[5] * p[1] + e[9] * p[2] + e[13]; return V; }
export function where(p, doorOpen = 1) { const [x, d, z] = toMain(p), e = C.zoneEdge, w = {}; let sum = 0; for (const o of C.zones) { const b = o.box, m = clamp(.5 + Math.min(x - b[0], b[1] - x, d - b[2], b[3] - d, z - b[4], b[5] - z) / e); if (m > 0) { w[o.name] = m; sum += m; } } const inside = Math.min(1, sum); let open = 1 - inside; for (const o of C.zones) if (w[o.name]) { w[o.name] *= inside / sum; open += w[o.name] * (o.openShut === undefined ? o.open : mix(o.openShut, o.open, doorOpen)); } return { w, inside, open }; }
/** 聲源 → 聽者 的通透度 0～1 */
function through(s, q, W) { if (s.space == 'outdoor') return W.open; const z = C.zones.find(z => z.name == (q.zone || '')); if (!z) return W.inside; const same = W.w[z.name] || 0, inHouse = Math.max(0, W.inside - same); return same + inHouse * C.occlusion.nextRoom + (1 - W.inside) * z.open * C.occlusion.nextRoom; }
export const distGain = (s, d) => { if (d <= s.ref) return 1; if (d >= s.max) return 0; const t = (d - s.ref) / (s.max - s.ref); return s.ref / d * (1 - t * t) ** 2; };
/** 某位置聽到某聲源的響度 L（LUFS，未乘主音量）與低通頻率；播放與檢查工具共用 */
function hear(s, q, pos, W) { const O = C.occlusion, t = clamp(through(s, q, W)), wall = mix(O.closedDb, 0, t ** O.curve), wz = hzMix(O.closedHz, 20000, t); if (!q.p) return { L: s.lu + s.gain + (s.space == 'indoor' ? 20 * Math.log10(Math.max(1e-6, W.inside)) : wall), hz: s.space == 'indoor' ? 20000 : wz, d: 0 }; const d = Math.hypot(pos[0] - q.p[0], pos[1] - q.p[1], pos[2] - q.p[2]), g = distGain(s, d); return { L: g > 0 ? s.lu + s.gain + 20 * Math.log10(g) + wall : -200, hz: Math.min(wz, Math.max(C.air.minHz, 20000 * Math.exp(-d / C.air.metres))), d }; }
/** 同時清楚的聲音最多 maxClear 種：排名之外的壓到最大聲那種以下 clearWithinDb */
function mixdown(list) { const K = {}, M = C.master, bed = {}; for (const v of list) if (v.L > M.floorDb) { K[v.s.kind] = (K[v.s.kind] || 0) + 10 ** (v.L / 10); bed[v.s.kind] = !v.q.p; } const rank = ([k, l]) => l + (clearSet.has(k) ? 2 : 0) - (bed[k] ? M.bedYield : 0); // 全區背景先讓位給附近的水聲與炭火
  const R = Object.entries(K).map(([k, e]) => [k, 10 * Math.log10(e)]).sort((a, b) => rank(b) - rank(a)); clearSet = new Set(R.slice(0, M.maxClear).map(r => r[0])); const top = R.length ? Math.max(...R.map(r => r[1])) : 0, out = {}; R.forEach(([k, l], i) => out[k] = i < M.maxClear ? 0 : Math.max(bed[k] ? -M.bedDuckMax : -99, Math.min(0, top - M.clearWithinDb - l))); return { rank: R, duck: out }; }

/** 每幀呼叫；實際每秒只更新 updateHz 次 */
export function updateAudio(cam, doorOpen) {
  if (!ctx || ctx.state != 'running' || ctx.currentTime - lastUpd < 1 / C.master.updateHz) return; const n = lastUpd = ctx.currentTime, e = cam.matrixWorld.elements, pos = [e[12], e[13], e[14]], tau = C.master.smooth, l = ctx.listener; const set = (p, v) => p.setTargetAtTime(v, n, .04);
  set(l.positionX, pos[0]); set(l.positionY, pos[1]); set(l.positionZ, pos[2]); set(l.forwardX, -e[8]); set(l.forwardY, -e[9]); set(l.forwardZ, -e[10]); set(l.upX, e[4]); set(l.upY, e[5]); set(l.upZ, e[6]);
  const W = where(pos, doorOpen); wet.gain.setTargetAtTime(C.reverb.outdoor + (C.reverb.indoor - C.reverb.outdoor) * W.inside, n, tau);
  for (const v of voices) { const h = hear(v.s, v.q, pos, W); v.L = h.L; v.hz = h.hz; } const X = mixdown(voices);
  for (const v of voices) { const a = v.L > C.master.floorDb; if (a && !v.src) play(v); if (!v.src) continue; v.quiet = a ? 0 : v.quiet + 1; if (v.quiet > C.master.updateHz * 4) { stop(v); continue; } const u = X.duck[v.s.kind] || 0; v.duck = v.src && v.on ? v.duck + (u - v.duck) * (1 - Math.exp(-1 / (C.master.updateHz * C.master.duckSmooth))) : u; v.on = a; v.ch.g.gain.setTargetAtTime(a ? db(v.L - v.s.lu + v.duck) : 0, n, tau); v.ch.f.frequency.setTargetAtTime(v.hz, n, tau); }
  if (one && n > one.end) { one.ch.free(); one = null; }
  for (const E of events) if (n >= E.next) { if (one || n - lastEvent < C.master.eventGap) { E.next = n + 1 + 3 * rnd(); continue; } fire(E, pos, W, n); }
}
function fire(E, pos, W, n) { const s = E.s, [a, b] = s.interval; E.next = n + a + (b - a) * rnd(); const P = s.positions.map(q => ({ q, h: hear(s, q, pos, W) })).filter(o => o.h.L > C.master.floorDb); if (!P.length) return; const { q, h } = P[P.length * rnd() | 0]; let i = E.B.length * rnd() | 0; if (i == E.last && E.B.length > 1) i = (i + 1) % E.B.length; E.last = i; // 不連續重複同一個變化
  const ch = chain(false); place(ch.p, q.p); ch.g.gain.value = db(h.L - s.lu - s.vary * rnd()); ch.f.frequency.value = h.hz; const src = ctx.createBufferSource(); src.buffer = E.B[i]; src.connect(ch.g); src.start(); one = { ch, end: n + E.B[i].duration + 1 }; lastEvent = n + E.B[i].duration; log.push({ t: n, id: s.id, i, at: q.name, L: +h.L.toFixed(1) }); }

// ---- 檢查工具用
window.__audio = { get cfg() { return C; }, get ctx() { return ctx; }, get master() { return master; }, get out() { return out?.output; }, bufs, failed, log, enabled, voices: () => voices.map(v => ({ id: v.s.id, at: v.q.name, on: !!v.src, L: v.L, duck: v.duck, hz: v.hz, off: v.off })), probe: (pos, door = 1) => { const W = where(pos, door), keep = clearSet, L = []; clearSet = new Set(); for (const s of C.sounds) if (s.loop && s.play !== false) for (const q of s.positions.length ? s.positions : [{ p: null }]) L.push({ s, q, ...hear(s, q, pos, W) }); const X = mixdown(L); clearSet = keep; return { open: W.open, inside: W.inside, zones: W.w, rank: X.rank.map(([k, l]) => [k, +(l + X.duck[k]).toFixed(1)]).sort((a, b) => b[1] - a[1]), sources: L.filter(v => v.L > C.master.floorDb).map(v => ({ id: v.s.id, at: v.q.name, d: v.d, L: v.L, hz: v.hz })) }; } };
