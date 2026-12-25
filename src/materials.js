// 共用材質：依 public/data/materials.json（與 Blender 同一張表）產生 TSL PBR 材質；含積雪、潮濕、天空遮蔽、烘焙間接光
import * as THREE from 'three/webgpu'; import { nse, noise2, noise3, ripple2, grainTex } from './noise.js';
import { transformNormalToView, normalLocal, texture3D, Fn, float, vec2, vec3, vec4, uniform, texture, uv, positionWorld, normalWorld, normalWorldGeometry, positionLocal, normalMap, attribute, mix, smoothstep, clamp, pow, exp, sin, cos, abs, max, min, fract, floor, hash, time, dot, cameraPosition, screenCoordinate, instanceIndex, varying, Loop, If, color, frontFacing, fwidth, cameraViewMatrix, normalViewGeometry, faceDirection, positionView, normalView, textureSize, dFdx, dFdy, log2 } from 'three/tsl';
const TL = new THREE.TextureLoader(), cache = {}; export const pending = [];
export function tex(url, srgb = false, wrap = true) { return cache[url] ??= (() => { let res; pending.push(new Promise(r => res = r)); const t = TL.load(url, () => res(), undefined, () => { console.warn('缺貼圖', url); res(); }); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; })(); }
// 共用資料貼圖
export const env = { x0: -32, z0: -45, w: 57, d: 56 };
export const siteTex = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); siteTex.minFilter = siteTex.magFilter = THREE.LinearFilter; siteTex.needsUpdate = true;
export const topRT = new THREE.RenderTarget(1024, 1024, { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
export const U = { akaY: uniform(new THREE.Vector3(-99, -99, -99)), sky: uniform(new THREE.Color(.125, .165, .25)), skyI: uniform(1.45), indoorI: uniform(.5), gi: uniform(1), wash: uniform(.66), shoji: uniform(.52), flick: uniform(1), t: uniform(0), moon: uniform(.26), twig: uniform(.012), snowLump: uniform(9), snowCrust: uniform(.9), snowGrain: uniform(.42), snowTone: uniform(.2), ashGrain: uniform(.30) };
export const worldUV = p => vec2(p.x.sub(env.x0).div(env.w), p.z.sub(env.z0).div(env.d));
const topH = p => texture(topRT.texture, worldUV(p)).level(0).r.mul(40).sub(5);
export const exposure = Fn(([p, soft]) => smoothstep(soft.negate(), 0, p.y.sub(topH(p)).add(.06)));
export const skyVis = Fn(([p]) => { const s = float(0).toVar(); for (const [r, n, b] of [[.4, 3, .1], [1.4, 4, .7], [3., 4, 1.9]]) for (let i = 0; i < n; i++) { const a = i / n * 6.283 + r; const q = p.add(vec3(Math.cos(a) * r, 0, Math.sin(a) * r)); s.addAssign(smoothstep(b * 2 + .5, b * .3, topH(q).sub(p.y))); } const inb = smoothstep(0, .02, worldUV(p).x).mul(smoothstep(1, .98, worldUV(p).x)).mul(smoothstep(0, .02, worldUV(p).y)).mul(smoothstep(1, .98, worldUV(p).y)); return mix(float(1), s.div(11), inb); });
// 室內盒（本館本地座標）→ 室內反彈光
export const mainInv = uniform(new THREE.Matrix4());
export const indoor = Fn(([p]) => { const q = mainInv.mul(vec4(p, 1)).xyz; return smoothstep(-3.6, -3.3, q.x).mul(smoothstep(10.1, 9.9, q.x)).mul(smoothstep(.05, -.35, q.z)).mul(smoothstep(-8.2, -7.9, q.z)).mul(smoothstep(3.2, 3.05, q.y)); });
export const ambient = Fn(([n, hasGI]) => {
  const p = positionWorld, vis = skyVis(p).toVar(), sk = U.sky.mul(U.skyI).mul(mix(.35, 1, n.y.mul(.5).add(.5))).mul(vis);
  if (GI.a && GI.b) return sk.add(giAt(p, n).mul(U.gi)).mul(Math.PI);
  const ind = indoor(p), bounce = vec3(1, .55, .25).mul(U.indoorI).mul(mix(1.15, .55, smoothstep(-.6, 1, n.y)));
  return sk.add(bounce.mul(ind)).mul(Math.PI);
});
export const P = {};
// 烘焙好的間接光：兩個 3D 探針體積（室內 a、全區 b），每點 6 個方向（ambient cube），由 Cycles 路徑追蹤算出
export const GI = {}; const half = b => new Uint16Array(b);
async function loadGI() { const r = await fetch('public/data/gi.json').catch(() => null); if (!r?.ok) return; const j = await r.json(); for (const k of ['a', 'b']) { if (!j[k]) continue; const [x, y, z] = j[k].n, d = half(await (await fetch(`public/data/gi_${k}.bin`)).arrayBuffer()); if (d.length != x * y * z * 24) { console.warn('GI 尺寸不符', k, d.length); continue; } const t = new THREE.Data3DTexture(d, x, y, z * 6); Object.assign(t, { format: THREE.RGBAFormat, type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true }); GI[k] = { t, n: [x, y, z], min: j[k].min, max: j[k].max }; } }
const giVol = (v, p, n) => { const N = vec3(...v.n), c = clamp(p.sub(vec3(...v.min)).div(vec3(...v.max).sub(vec3(...v.min))).mul(N.sub(1)).add(.5), vec3(.5), N.sub(.5)).toVar(); const q = n.mul(n).toVar(); const s = d => texture3D(v.t, vec3(c.x.div(N.x), c.y.div(N.y), c.z.add(d.mul(N.z)).div(N.z.mul(6)))).level(0).rgb; return s(n.x.lessThan(0).select(float(1), float(0))).mul(q.x).add(s(n.y.lessThan(0).select(float(3), float(2))).mul(q.y)).add(s(n.z.lessThan(0).select(float(5), float(4))).mul(q.z)); };
export const giAt = (p, n) => { if (!GI.a || !GI.b) return vec3(0); const q = mainInv.mul(vec4(p, 1)).xyz.add(mainInv.mul(vec4(n, 0)).xyz.mul(.10)), ln = mainInv.mul(vec4(n, 0)).xyz; const e = p.sub(vec3(...GI.b.min)), f = vec3(...GI.b.max).sub(p), inb = smoothstep(-.5, 1.5, min(min(min(e.x, e.z), min(f.x, f.z)), min(f.y, e.y.add(2)))); return mix(giVol(GI.b, p.add(n.mul(.28)), n).mul(inb), giVol(GI.a, q, ln), indoor(p)); };
export async function loadDefs() { await loadGI(); Object.assign(P, await (await fetch('public/data/materials.json')).json()); }
const NOSNOW = /washi|shoji|ember|flame|glass|ice|tatami|fabric|lacquer|ceramic|screen|food|flower|charcoal|ash|plaster|brass|text|snow/;
const mats = {};
// 枝葉卡片：掃描小枝（leaf=1）與同輪廓的積雪（leaf=2），RGBA 貼圖＋alpha test。法線已在模型裡往樹冠外撐開；遠處依 mip 層補回 alpha，細針葉才不會消失。
function cardMaterial(name, o) {
  const key = name + JSON.stringify(o); if (mats[key]) return mats[key]; const d = P[name], m = new THREE.MeshStandardNodeMaterial(); m.name = name; m.side = THREE.DoubleSide; m.alphaTest = .45; mats[key] = m;
  const q = vec2(uv().x, uv().y.oneMinus()), map = tex(`public/tex/${d.tex}_d.png`, true, false), t = texture(map, q).toVar(), px = q.mul(vec2(textureSize(texture(map), 0))), lod = max(log2(max(dFdx(px).length(), dFdy(px).length()).add(1e-5)), 0).min(6), a = t.a.mul(lod.mul(d.tex == 'leaf_shrub' ? .10 : d.leaf == 1 ? .26 : .08).add(1)), wp = positionWorld;
  if (d.leaf == 1) { const vc = o.vc ? attribute('color', 'vec4') : vec4(1); m.colorNode = vec4(mix(vec3(dot(t.rgb, vec3(.3, .59, .11))), t.rgb, d.sat ?? 1).mul(vec3(...d.tint)).mul(vc.rgb), a); m.userData.trans = .22; m.roughnessNode = float(d.rough); const n = normalMap(texture(tex(`public/tex/${d.tex}_n.jpg`), q), vec2(d.nrm)); m.normalNode = normalViewGeometry.mul(.8).add(n.mul(.45)).normalize(); }
  else { m.colorNode = vec4(t.rgb.mul(vec3(.88, .93, 1)).mul(mix(.45, 1, faceDirection.mul(.5).add(.5))), a); m.roughnessNode = float(d.rough); m.normalNode = normalViewGeometry; } // 明暗已畫在貼圖裡
  m.metalnessNode = float(0); m.lightMapNode = ambient(normalWorldGeometry, false);
  // 先用這個便宜的材質畫一次深度，正式上色就只算最前面那層葉子（鏤空材質自己寫深度時，每層重疊的葉子都會跑完整光照）
  const z = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide, alphaTest: .45, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 }); z.fog = false; z.colorNode = vec4(0, 0, 0, a); m.depthWrite = false; m.userData.pre = z; return m;
}
// 真實幾何針葉（leaf=3）：單根掃描針葉的顏色，降飽和；針葉薄，燈在背後時會透光並勾出邊緣（userData.trans，見 lights.js）
/** 針葉與枝上的雪一層疊一層：先只畫深度，被擋住的就不用再算光照。只為效能，外觀不變。 */
function prepass(m) { const z = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 }); z.fog = false; m.userData.pre = z; return m; }
function needleMaterial(name, o) {
  const key = name + JSON.stringify(o); if (mats[key]) return mats[key]; const d = P[name], m = new THREE.MeshStandardNodeMaterial(); m.name = name; m.side = THREE.DoubleSide; mats[key] = m;
  const c = texture(tex('public/tex/needle_d.jpg', true, false), vec2(uv().x, uv().y.oneMinus())).rgb, vc = o.vc ? attribute('color', 'vec4') : vec4(1); m.colorNode = mix(vec3(dot(c, vec3(.3, .59, .11))), c, d.sat).mul(vec3(...d.tint)).mul(vc.rgb); m.roughnessNode = float(d.rough); m.metalnessNode = float(0); m.normalNode = normalViewGeometry; m.lightMapNode = ambient(normalWorldGeometry, false).mul(vc.r.mul(.6).add(.4)); m.userData.trans = d.trans; return prepass(m);
}
// 掃描材質：貼圖原色 × 小幅色調 × 頂點色（rgb=深淺、a=乾燥度）。做法刻意和 Unity 的 Standard/Lit＋頂點色一致，搬過去不用重寫；
// 只有「朝上處的薄雪」是這裡疊的。UV 還原成 v 向上（glTF 匯出時翻過），法線貼圖方向才正確。
function scanMaterial(name, o) {
  const key = name + JSON.stringify(o); if (mats[key]) return mats[key]; const d = P[name], m = new THREE.MeshStandardNodeMaterial(); m.name = name; m.side = THREE.DoubleSide; mats[key] = m;
  const q = vec2(uv().x, uv().y.oneMinus()).div(vec2(...d.size)), T = (s, srgb) => texture(tex(`public/tex/${d.tex}_${s}.jpg`, srgb), q), a = T('a'), vc = o.vc ? attribute('color', 'vec4') : vec4(1), wp = positionWorld;
  const u2 = o.dt ? attribute('uv1', 'vec2').div(.62) : null, dH = o.dt ? q2 => texture(tex('public/tex/rock_b_d.jpg', true), q2).g : null; // 岩石細節層：第二組 UV（公尺）
  let c = (d.soft ? mix(texture(tex(`public/tex/${d.tex}_d.jpg`, true), q).bias(7).rgb, T('d', true).rgb, d.soft) : T('d', true).rgb).mul(vec3(...d.tint)).mul(o.tint ? vec3(...o.tint) : 1).mul(vc.rgb).mul(mix(1, a.r, .7)), r = clamp(a.g.mul(d.rough[1]).add(d.rough[0]), .06, 1); if (/^wood|hinoki/.test(name)) r = max(r, .42);
  if (o.dt) c = c.mul(dH(u2).div(.095).clamp(.35, 2.1).mul(.55).add(.45));
  r = mix(r.mul(.24).add(.05), r, vc.a); if (/^wood|hinoki/.test(name)) r = max(r, .30);
  let sm = null; if (o.dry) c = c.mul(.62); /* 踏石：常有人走、雪已掃開，被融雪浸深 */ if (o.outdoor !== false && !o.dry && !/floor|ceramic/.test(name)) { const e = exposure(wp, float(.12)), warm = texture(siteTex, worldUV(wp)).level(0).r.mul(smoothstep(2.3, 1.9, wp.y).max(smoothstep(4.5, 5.2, wp.y).mul(smoothstep(6.8, 6.2, wp.y)))), f = normalWorldGeometry.y.mul(.8).add(normalWorld.y.mul(.2)).add(nse(wp.mul(7)).mul(.22)).add(nse(wp.mul(31)).mul(.16)).sub(e.oneMinus().mul(.9)).sub(vc.a.oneMinus().mul(.8)).sub(warm.mul(.9)).toVar(); sm = smoothstep(.76, .81, f).toVar(); /* 池邊被熱氣烘著，不積雪；雪緣是清楚的邊，外側一圈融水把石頭浸深 */ const melt = smoothstep(.60, .76, f).mul(sm.oneMinus()); c = c.mul(melt.mul(-.38).add(1)); r = mix(r, r.mul(.55), melt); c = mix(c, vec3(.72, .76, .82), sm); r = mix(r, .75, sm); }
  m.colorNode = c; m.roughnessNode = r; m.metalnessNode = float(0); let N = normalMap(T('n'), vec2(d.nrm * (o.dt ? .75 : 1)));
  if (o.dt) { const uv2 = attribute('uv1', 'vec2'), dn = texture(tex('public/tex/rock_b_n.jpg'), u2).xy.mul(2).sub(1), P0 = positionView, px = dFdx(P0), py = dFdy(P0), ux = dFdx(uv2), uy = dFdy(uv2), k = ux.x.mul(uy.y).sub(ux.y.mul(uy.x)).sign(), t1 = px.mul(uy.y).sub(py.mul(ux.y)).mul(k), t2 = py.mul(ux.x).sub(px.mul(uy.x)).mul(k); N = N.add(t1.div(t1.length().add(1e-9)).mul(dn.x).add(t2.div(t2.length().add(1e-9)).mul(dn.y)).mul(.75)).normalize(); }
  if (sm) N = mix(N, normalView, sm.mul(.8)).normalize();
  m.normalNode = N; m.lightMapNode = ambient(normalWorld, false); return m;
}
export function material(name, o = {}) {
  if (P[name]?.scan) return scanMaterial(name, o); if (P[name]?.leaf == 3) return needleMaterial(name, o); if (P[name]?.leaf) return cardMaterial(name, o);
  const key = name + JSON.stringify(o); if (mats[key]) return mats[key]; const d = P[name] || P.wood_dark; const m = new THREE.MeshStandardNodeMaterial(); m.name = name; m.side = THREE.DoubleSide; mats[key] = m;
  const col = vec3(...d.color).mul(o.tint ? vec3(...o.tint) : 1), u = uv().div(d.size); const out = o.outdoor !== false; let c, r, metal = float(0), nm = null;
  const wp = positionWorld, big = nse(wp.mul(.9)).mul(.5).add(.5), mid = nse(wp.mul(vec3(5, 5, 5))).mul(.5).add(.5);
  if (d.tex) { const t = texture(tex(`public/tex/${d.tex}_d.jpg`, true), u), a = texture(tex(`public/tex/${d.tex}_a.jpg`), u); const rel = t.rgb.div(vec3(...d.avg)), lm = dot(t.rgb, vec3(.3, .59, .11)).div(d.avg[0] * .3 + d.avg[1] * .59 + d.avg[2] * .11); c = pow(max(mix(vec3(lm), rel, .3), .02), vec3(d.contrast)).mul(col); r = mix(float(d.rough[0]), float(d.rough[1]), a.g); nm = normalMap(texture(tex(`public/tex/${d.tex}_n.jpg`), u), vec2(d.nrm)); c = c.mul(mix(1, a.r, .7)); }
  else { c = col; r = mix(float(d.rough[0]), float(d.rough[1]), mid); }
  if (!/ceramic|lacquer|glass|ice|snow|washi|shoji|flame|ember|text/.test(name)) { c = c.mul(mix(.72, 1.22, big)).mul(mix(.86, 1.1, mid)); r = clamp(r.add(big.sub(.5).mul(.2)), .04, 1); }
  if (/brass|copper/.test(name)) metal = float(.95); if (name == 'iron') metal = float(.5);
  if (name == 'tatami') { const g = uv(); const w = fract(g.y.mul(170)), fade = smoothstep(.75, .22, fwidth(g.y.mul(170))), strand = mix(float(.62), smoothstep(0, .25, w).mul(smoothstep(1, .75, w)), fade); const h1 = mix(float(.5), hash(floor(g.y.mul(170)).add(floor(g.x.mul(3)).mul(17))), fade); const weft = mix(float(.85), smoothstep(.0, .15, abs(fract(g.x.mul(62)).sub(.5))), smoothstep(.8, .25, fwidth(g.x.mul(62)))); c = mix(col.mul(.62), col.mul(1.12), strand.mul(.75).add(h1.mul(.25))).mul(mix(.85, 1, weft)).mul(mix(.85, 1.1, big)); r = mix(.5, .8, h1); }
  if (/^wood|hinoki|stone|bark|bamboo|kawara|straw|leaf|soil|pebbles|mineral/.test(name) && out) {
    const site = texture(siteTex, worldUV(wp)).level(0), wet = site.r.mul(smoothstep(2.3, 1.9, wp.y).max(smoothstep(4.5, 5.2, wp.y).mul(smoothstep(6.8, 6.2, wp.y)))).max(/wet/.test(name) ? .85 : 0).max(smoothstep(-.25, -.5, wp.y)).toVar();
    c = c.mul(mix(1, /wet/.test(name) ? .85 : .58, wet)); r = mix(r, r.mul(.32).add(.03), wet);
    if (!/leaf|pebbles|mineral|floor/.test(name)) { const e = exposure(wp, float(.12)); const sm = smoothstep(.55, .9, normalWorld.y.add(nse(wp.mul(7)).mul(.28)).add(nse(wp.mul(26)).mul(.12))).mul(e).mul(float(1).sub(wet)).toVar(); c = mix(c, vec3(.72, .76, .82), sm); r = mix(r, .75, sm); }
  }
  if (name == 'mineral') { // 赤湯池緣：水線上一層層米白到赭黃的結垢，往外是鐵鏽流痕；只有水線那一圈是濕亮的
    const h = d => wp.y.sub(d), hs = [h(U.akaY.x), h(U.akaY.y), h(U.akaY.z)], mx = f => hs.map(f).reduce((a, b) => max(a, b)); const n1 = nse(wp.mul(2.3)).mul(.5).add(.5), n2 = nse(wp.mul(8.5)).mul(.5).add(.5), n3 = nse(wp.mul(31)).mul(.5).add(.5), st = nse(wp.mul(vec3(19, 1.5, 19)).add(nse(wp.mul(5)).mul(.7))).mul(.5).add(.5).toVar(), dn = hs.map(x => x.negate().add(smoothstep(-.0001, .0001, x).mul(9))).reduce((a, b) => min(a, b)).toVar(), ly = nse(vec3(wp.x.mul(2.2), wp.y.mul(95), wp.z.mul(2.2)).add(n2.mul(1.6))).mul(.5).add(.5).toVar();
    const top = smoothstep(.25, .75, normalWorldGeometry.y), cr = mx(x => smoothstep(-.014, .002, x).mul(smoothstep(n1.mul(.055).add(n2.mul(.030)).add(.012), n1.mul(.02).add(.002), x))).mul(smoothstep(.16, .5, n2.mul(.45).add(n3.mul(.55))).mul(.7).add(.3)).toVar(), wl = mx(x => smoothstep(-.05, -.004, x).mul(smoothstep(.012, .0, x)));
    const lum = dot(c, vec3(.6, .3, .1)).div(.13).clamp(.35, 1.9); let q = mix(vec3(.130, .052, .022), vec3(.330, .150, .056), smoothstep(.25, .8, st.mul(.5).add(n1.mul(.3)).add(ly.mul(.2)))); q = mix(q, mix(vec3(.62, .43, .27), vec3(.46, .21, .070), smoothstep(.02, .15, dn)), smoothstep(.34, .02, dn.sub(st.sub(.5).mul(.34))).mul(top.oneMinus()).mul(.8)); /* 溢流從水線往下：乳白、赭黃、鐵鏽紅 */ q = mix(q, vec3(.075, .038, .024), smoothstep(.60, .82, n2.mul(.5).add(st.oneMinus().mul(.5))).mul(mix(.42, .12, top)));
    q = mix(q, mix(vec3(.50, .230, .105), vec3(.74, .53, .38), ly.mul(.6).add(n3.mul(.4))), cr.mul(.92).max(top.mul(smoothstep(.20, .75, n1.mul(.6).add(n3.mul(.4)))).mul(.62))); const gr = nse(wp.mul(88)).mul(.5).add(.5), ps = smoothstep(.70, .86, nse(wp.mul(47)).mul(.5).add(.5)); q = q.mul(mix(.70, 1.24, gr)).mul(mix(1, .62, ps)).mul(mix(.86, 1.10, ly)); /* 結垢的細顆粒、氣孔與層紋 */ c = q.mul(lum.mul(.8).add(.2)).mul(mix(1, .60, wl)); r = mix(.92, .80, n2).mul(mix(1, .62, smoothstep(.72, .9, st).mul(top.oneMinus()))).mul(mix(1, .38, wl)); }
  if (name == 'mineral_bed') { const n1 = nse(wp.mul(3.1)).mul(.5).add(.5), n2 = nse(wp.mul(12)).mul(.5).add(.5); c = mix(vec3(.40, .150, .055), vec3(.58, .27, .115), n2.mul(.6).add(n1.mul(.4))); r = float(.6); } // 水下的鐵華
  if (name == 'stone_rust') { const n1 = nse(wp.mul(3.4)).mul(.5).add(.5), st = nse(wp.mul(vec3(15, 3, 15))).mul(.5).add(.5), k = smoothstep(.36, .66, n1.mul(.5).add(st.mul(.5))); c = mix(c.mul(vec3(1.5, 1.32, 1.12)), c.mul(vec3(2.5, 1.25, .62)).add(vec3(.018, .007, .003)), k.mul(.75)); r = max(r, .5); } // 被鐵鏽水染色的石頭
  if (name == 'snow_twig') { // 枝葉上的雪：立體雜訊做出鬆散的碎粒，否則近看像棉花糖
    const s = snowShade(wp, .66, .6), near = smoothstep(7, 1.5, cameraPosition.sub(wp).length()), F = p => texture3D(noise3, p.mul(5.5)).level(0).r.mul(.62).add(texture3D(noise3, p.mul(15)).level(0).r.mul(.38)); const e = .0022, f0 = F(wp).toVar(), gr = vec3(F(wp.add(vec3(e, 0, 0))).sub(f0), F(wp.add(vec3(0, e, 0))).sub(f0), F(wp.add(vec3(0, 0, e))).sub(f0)).div(e).mul(U.twig).mul(near.mul(.8).add(.2));
    c = s.c.mul(mix(1, smoothstep(.30, .62, f0).mul(.34).add(.72), near)); r = s.r; nm = s.n.sub(cameraViewMatrix.mul(vec4(gr, 0)).xyz).normalize(); m.emissiveNode = s.spark; prepass(m); }
  if (name == 'snow') { const s = snowShade(wp, .66, o.fine ? .16 : .5); c = s.c; r = s.r; nm = s.n; m.emissiveNode = s.spark; }
  if (name == 'washi' || name == 'shoji') {
    const g = uv(), fib = texture(tex('public/tex/linen_n.jpg'), g.mul(o.unitUV ? 1.4 : 2.2)).r.sub(.5), fib2 = nse(wp.mul(vec3(38, 38, 90))).mul(.5).add(nse(wp.mul(14)).mul(.5)); let e;
    if (name == 'washi') { const f = o.unitUV ? exp(vec2(g.x.sub(.5).mul(1.55), g.y.sub(.36).mul(1.7)).dot(vec2(g.x.sub(.5).mul(1.55), g.y.sub(.36).mul(1.7))).mul(-2.6)) : float(.8); e = mix(vec3(.95, .23, .035), vec3(1, .47, .135), f).mul(f.mul(1.25).add(.16)).mul(float(1).add(fib2.mul(.20)).add(fib.mul(.35))).mul(U.wash).mul(U.flick).mul(o.power ?? 1).mul(mix(.42, 1.12, pow(abs(dot(normalWorld, cameraPosition.sub(wp).normalize())), .8))); }
    else { const lp = positionLocal, wx = hash(floor(lp.x.div(1.82)).add(floor(lp.y.div(2.6)).mul(7)).add(40)); const v = fract(lp.y.sub(.3).div(2.9)); const g2 = mix(.55, 1.1, wx).mul(mix(.7, 1.15, nse(vec3(lp.x.mul(1.1), lp.y.mul(1.3), lp.z)).mul(.5).add(.5))).mul(mix(1.12, .72, v)); e = mix(vec3(.85, .26, .055), vec3(1, .46, .15), g2.sub(.35)).mul(g2).mul(float(1).add(fib2.mul(.07))).mul(U.shoji).mul(o.power ?? 1); }
    c = col.mul(.34); m.emissiveNode = e; r = float(.9);
  }
  if (name == 'ember') { const n = nse(wp.mul(30).add(vec3(0, U.t.mul(.25), 0))).mul(.5).add(.5); m.emissiveNode = mix(vec3(.55, .03, 0), vec3(5.5, 1.05, .12), n.mul(n)).mul(1.15); c = vec3(.02); }
  if (name == 'flame') { m.emissiveNode = vec3(14, 6.5, 1.8).mul(U.flick); c = vec3(0); }
  if (name == 'glass') { m.transparent = true; m.opacityNode = float(.10); c = vec3(.02); r = float(.05); m.depthWrite = false; }
  if (name == 'ice') { m.transparent = true; m.opacityNode = float(.62); c = vec3(.45, .55, .66); r = float(.08); }
  if (name == 'charcoal') { // 炭：表面黑灰、朝上積一層白灰；紅光只從裂縫和下層透出來
    const hot = indoor(wp).mul(smoothstep(.40, .10, mainInv.mul(vec4(wp, 1)).xyz.sub(vec3(-.9, .27, -6)).length())); const n = nse(wp.mul(21).add(vec3(0, U.t.mul(.16), 0))).mul(.5).add(.5), ck = smoothstep(.13, .01, abs(nse(wp.mul(vec3(46, 46, 46))))).toVar(); const up = smoothstep(.15, .9, normalWorldGeometry.y.add(nse(wp.mul(60)).mul(.6)));
    c = mix(c.mul(.8), vec3(.17, .165, .16), up.mul(.55)); m.emissiveNode = mix(vec3(.9, .06, .004), vec3(4.6, .85, .08), n).mul(ck.mul(smoothstep(.30, .62, n)).add(smoothstep(.62, .92, n).mul(.55))).mul(hot).mul(1.7); }
  if (/^stone_(wet|dark)/.test(name)) c = c.mul(1.75);
  if (name == 'text_white') c = c.mul(1.5);
  if (/^fabric/.test(name)) { const fz = pow(float(1).sub(abs(dot(normalWorld, cameraPosition.sub(wp).normalize()))), 3); c = c.mul(/navy|green/.test(name) ? 2.9 : 1.9).add(vec3(.012, .013, .017)).mul(fz.mul(1.6).add(1)); 
    // 織紋：經線與緯線各有粗細不勻（拉長的雜訊），不是整片斑駁；遠了由 mipmap 自然變平
    const q = uv(), wa = texture(noise2, q.mul(vec2(26, 1.6))).r, we = texture(noise2, q.mul(vec2(1.6, 26)).add(.37)).r; c = c.mul(mix(.62, 1.36, wa.mul(.5).add(we.mul(.5)))).mul(mix(.92, 1.06, mid));
    if (/zabu/.test(name)) { const ln = (x, k, w) => { const f = fract(x.mul(k)).sub(.5).abs(), aa = fwidth(x.mul(k)); return smoothstep(float(w).add(aa), float(w).sub(aa.mul(.2)), f).mul(float(w * 2).div(float(w * 2).add(aa)).min(1)); }; const th = mix(.55, 1.2, we); // 縞（藍）與格子（紅）的織入線，跟著布面起伏彎曲
      const pt = /navy/.test(name) ? max(ln(q.x, 21, .045), ln(q.x.add(.0085), 21, .02).mul(.7)) : max(ln(q.x, 14, .03), ln(q.y, 14, .03)).mul(.75); c = mix(c, /navy/.test(name) ? vec3(.30, .33, .36) : vec3(.42, .22, .12), pt.mul(th).mul(.55)); }
    r = float(1); } // 布：不反光、邊緣有絨毛光
  if (name == 'ash') { // 灰粉：粗細兩層圓粒疊在世界座標法線上，凹處偏暗，夾雜少許炭屑
    const q = wp.xz, ga = texture(grainTex, q.mul(6.5)).toVar(), gb = texture(grainTex, q.mul(2.2).add(.3)).toVar(), sp = texture(grainTex, q.mul(3.1).add(.61)).b; const nw = normalWorldGeometry.add(vec3(ga.r, 0, ga.g).mul(U.ashGrain)).add(vec3(gb.r, 0, gb.g).mul(U.ashGrain.mul(.7))).normalize();
    c = vec3(.40, .395, .39).mul(mix(.90, 1.05, mid)).mul(mix(.70, 1.12, smoothstep(.35, 1.2, ga.b.mul(.55).add(gb.b.mul(.45))))); c = mix(c, vec3(.07, .065, .06), smoothstep(1.28, 1.5, sp).mul(.7)); r = float(1); nm = cameraViewMatrix.mul(vec4(nw, 0)).xyz.normalize(); }
  if (o.dry) r = max(r, .5);
  if (/ceramic|lacquer/.test(name)) { r = mix(r, r.add(.15), mid); }
  if (name == 'sign_text') { c = vec3(.012); r = float(.95); }
  if (/^leaf/.test(name)) c = c.mul(mix(.5, 1.3, hash(floor(wp.x.mul(30)).add(floor(wp.z.mul(30)).mul(57)))));
  if (/copper/.test(name)) r = max(r, .20); if (/^wood|hinoki/.test(name)) r = max(r, .40); // 濕木頭不可像鏡子一樣反出燈的亮斑
  m.colorNode = c; m.roughnessNode = r; m.metalnessNode = metal; if (nm) m.normalNode = nm;
  const amb = ambient(normalWorld, false); m.lightMapNode = amb;
  return m;
}
// 雪面：起伏與顆粒直接在世界座標疊到法線上（地形沒有 UV，用切線空間的法線貼圖會完全失效而變成光滑塑膠）
export function snowShade(wp, th = .68, k = 1) { // k：起伏強度；枝頭與屋頂的雪比地面平滑
  const N = normalWorldGeometry, side = N.y.add(nse(wp.mul(5)).mul(.07)).lessThan(th), ax = abs(N.x).greaterThan(abs(N.z)); const q = side.select(vec2(ax.select(wp.z, wp.x), wp.y), wp.xz).toVar(), A = side.select(ax.select(vec3(0, 0, 1), vec3(1, 0, 0)), vec3(1, 0, 0)).toVar(), B = side.select(vec3(0, 1, 0), vec3(0, 0, 1)).toVar();
  const near = smoothstep(16, 2.5, cameraPosition.sub(wp).length()).toVar(); const nm = (k, o) => texture(tex('public/tex/snow_n.jpg'), q.mul(k).add(o)).xy.sub(vec2(.576, .577)).mul(2);
  const lump = texture(ripple2, q.mul(.23)).rg.mul(U.snowLump), crust = nm(.62, 0).mul(.55).add(nm(2.3, .37).mul(.55)).mul(U.snowCrust), gt = texture(grainTex, q.mul(2.5)).toVar(), gt2 = texture(grainTex, q.mul(.95).add(.5)).toVar(), grain = texture(ripple2, q.mul(.83).add(.31)).rg.mul(U.snowLump).mul(.8).add(gt.rg.mul(near).add(gt2.rg.mul(.38)).mul(U.snowGrain)); const g0 = lump.add(crust).add(grain).mul(k).toVar();
  // 斜坡上投影方向的起伏會被法線吃掉一部分，只剩橫向 → 變成順坡直拉絲；依坡度補回來
  const dh = N.xz.div(N.xz.length().max(.02)), sl = N.xz.length(); const g = side.select(vec2(g0.x, g0.y.div(sl.max(.45)).mul(1.15)), g0.add(dh.mul(dot(g0, dh)).mul(float(1.25).div(N.y.max(.5)).sub(1).mul(smoothstep(.1, .5, sl))))).toVar();
  const nw = N.add(A.mul(g.x)).add(B.mul(g.y)).normalize(); const h1 = gt.b.mul(.6).add(gt2.b.mul(.4)), h0 = texture(noise2, q.mul(.23)).r; // 與 grain/lump 同一份高度：凹處稍暗
  const lum = texture(tex('public/tex/snow_d.jpg', true), q.mul(.62)).g.div(.42).clamp(.7, 1.15); const cav = mix(1, smoothstep(.45, 1.15, h1).mul(.26).add(.76), near).mul(mix(.90, 1.04, h0));
  const under = k < 1 ? mix(float(.42), float(1), smoothstep(-.75, .15, N.y)) : float(1); // 枝頭積雪的底面貼著枝葉，照不到天光
  const c = vec3(.80, .845, .90).mul(under).mul(mix(1, lum, U.snowTone)).mul(cav); const cell = floor(wp.mul(210)), h = hash(cell.x.add(cell.y.mul(131)).add(cell.z.mul(1973))); const vd = cameraPosition.sub(wp).normalize(); const tw = hash(floor(dot(vd, vec3(1, 1.3, .7)).mul(60)).add(h.mul(977)));
  const spark = vec3(.75, .85, 1).mul(smoothstep(.9965, 1, h).mul(smoothstep(.55, 1, tw)).mul(smoothstep(14, 2, cameraPosition.sub(wp).length())).mul(.10));
  return { c, r: float(.92), n: cameraViewMatrix.mul(vec4(nw, 0)).xyz.normalize(), spark, q };
}
