// 共用材質：依 public/data/materials.json（與 Blender 同一張表）產生 TSL PBR 材質；含積雪、潮濕、天空遮蔽、烘焙間接光
import * as THREE from 'three/webgpu'; import { nse } from './noise.js';
import { transformNormalToView, normalLocal, texture3D, Fn, float, vec2, vec3, vec4, uniform, texture, uv, positionWorld, normalWorld, normalWorldGeometry, positionLocal, normalMap, attribute, mix, smoothstep, clamp, pow, exp, sin, cos, abs, max, min, fract, floor, hash, time, dot, cameraPosition, screenCoordinate, instanceIndex, varying, Loop, If, color, frontFacing, fwidth } from 'three/tsl';
const TL = new THREE.TextureLoader(), cache = {}; export const pending = [];
export function tex(url, srgb = false, wrap = true) { return cache[url] ??= (() => { let res; pending.push(new Promise(r => res = r)); const t = TL.load(url, () => res(), undefined, () => { console.warn('缺貼圖', url); res(); }); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; })(); }
// 共用資料貼圖
export const env = { x0: -32, z0: -45, w: 57, d: 56 };
export const siteTex = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); siteTex.minFilter = siteTex.magFilter = THREE.LinearFilter; siteTex.needsUpdate = true;
export const topRT = new THREE.RenderTarget(1024, 1024, { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
export const U = { sky: uniform(new THREE.Color(.125, .165, .25)), skyI: uniform(1.45), indoorI: uniform(.5), gi: uniform(1), wash: uniform(.66), shoji: uniform(.52), flick: uniform(1), t: uniform(0), moon: uniform(.26) };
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
export function material(name, o = {}) {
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
  if (name == 'snow') { const sq = normalWorldGeometry.y.add(nse(wp.mul(5)).mul(.07)).lessThan(.66).select(vec2(abs(normalWorldGeometry.x).greaterThan(abs(normalWorldGeometry.z)).select(wp.z, wp.x), wp.y), wp.xz).mul(.75); const s = snowShade(sq, wp); c = s.c; r = s.r; nm = s.n; m.emissiveNode = s.spark; }
  if (name == 'washi' || name == 'shoji') {
    const g = uv(), fib = texture(tex('public/tex/linen_n.jpg'), g.mul(o.unitUV ? 1.4 : 2.2)).r.sub(.5), fib2 = nse(wp.mul(vec3(38, 38, 90))).mul(.5).add(nse(wp.mul(14)).mul(.5)); let e;
    if (name == 'washi') { const f = o.unitUV ? exp(vec2(g.x.sub(.5).mul(1.55), g.y.sub(.36).mul(1.7)).dot(vec2(g.x.sub(.5).mul(1.55), g.y.sub(.36).mul(1.7))).mul(-2.6)) : float(.8); e = mix(vec3(.95, .23, .035), vec3(1, .47, .135), f).mul(f.mul(1.25).add(.16)).mul(float(1).add(fib2.mul(.20)).add(fib.mul(.35))).mul(U.wash).mul(U.flick).mul(o.power ?? 1).mul(mix(.42, 1.12, pow(abs(dot(normalWorld, cameraPosition.sub(wp).normalize())), .8))); }
    else { const lp = positionLocal, wx = hash(floor(lp.x.div(1.82)).add(floor(lp.y.div(2.6)).mul(7)).add(40)); const v = fract(lp.y.sub(.3).div(2.9)); const g2 = mix(.55, 1.1, wx).mul(mix(.7, 1.15, nse(vec3(lp.x.mul(1.1), lp.y.mul(1.3), lp.z)).mul(.5).add(.5))).mul(mix(1.12, .72, v)); e = mix(vec3(.85, .26, .055), vec3(1, .46, .15), g2.sub(.35)).mul(g2).mul(float(1).add(fib2.mul(.07))).mul(U.shoji).mul(o.power ?? 1); }
    c = col.mul(.34); m.emissiveNode = e; r = float(.9);
  }
  if (name == 'ember') { const n = nse(wp.mul(30).add(vec3(0, U.t.mul(.25), 0))).mul(.5).add(.5); m.emissiveNode = mix(vec3(.55, .03, 0), vec3(5.5, 1.05, .12), n.mul(n)).mul(1.6); c = vec3(.02); }
  if (name == 'flame') { m.emissiveNode = vec3(14, 6.5, 1.8).mul(U.flick); c = vec3(0); }
  if (name == 'glass') { m.transparent = true; m.opacityNode = float(.10); c = vec3(.02); r = float(.05); m.depthWrite = false; }
  if (name == 'ice') { m.transparent = true; m.opacityNode = float(.62); c = vec3(.45, .55, .66); r = float(.08); }
  if (name == 'charcoal') { const hot = indoor(wp).mul(smoothstep(.62, .20, mainInv.mul(vec4(wp, 1)).xyz.sub(vec3(-.9, .42, -6)).length())); const n = nse(wp.mul(26).add(vec3(0, U.t.mul(.2), 0))).mul(.5).add(.5); m.emissiveNode = mix(vec3(.02, 0, 0), vec3(4.2, .55, .05), smoothstep(.42, .85, n)).mul(hot); }
  if (/^stone_(wet|dark)/.test(name)) c = c.mul(1.75);
  if (name == 'text_white') c = c.mul(1.5);
  if (/^fabric/.test(name)) { const fz = pow(float(1).sub(abs(dot(normalWorld, cameraPosition.sub(wp).normalize()))), 3); c = c.mul(/navy|green/.test(name) ? 2.9 : 1.9).add(vec3(.012, .013, .017)).mul(fz.mul(1.6).add(1)); c = c.mul(mix(.72, 1.22, nse(wp.mul(95)).mul(.5).add(.5))); r = float(1); } // 布：不反光、邊緣有絨毛光
  if (name == 'ash') { c = vec3(.40, .375, .345).mul(mix(.86, 1.08, mid)); r = float(.97); nm = transformNormalToView(mix(normalLocal, vec3(0, 1, 0), .85)); }
  if (o.dry) r = max(r, .5);
  if (/ceramic|lacquer/.test(name)) { r = mix(r, r.add(.15), mid); }
  if (name == 'sign_text') { c = vec3(.012); r = float(.95); }
  if (/^leaf/.test(name)) c = c.mul(mix(.5, 1.3, hash(floor(wp.x.mul(30)).add(floor(wp.z.mul(30)).mul(57)))));
  if (/copper/.test(name)) r = max(r, .20); if (/^wood|hinoki/.test(name)) r = max(r, .40); // 濕木頭不可像鏡子一樣反出燈的亮斑
  m.colorNode = c; m.roughnessNode = r; m.metalnessNode = metal; if (nm) m.normalNode = nm;
  const amb = ambient(normalWorld, false); m.lightMapNode = amb;
  return m;
}
export function snowShade(xz, wp) {
  const n1 = texture(tex('public/tex/snow_n.jpg'), xz.mul(.62)).xyz, n2 = texture(tex('public/tex/snow_n.jpg'), xz.mul(2.3).add(.37)).xyz; const nn = vec3(n1.xy.mul(.6).add(n2.xy.mul(.4)), 1);
  const a = texture(tex('public/tex/snow_a.jpg'), xz.mul(.62)); const lum = texture(tex('public/tex/snow_d.jpg', true), xz.mul(.62)).g.div(.42).clamp(.7, 1.15);
  const c = vec3(.80, .845, .90).mul(mix(1, lum, .35)); const cell = floor(wp.mul(210)), h = hash(cell.x.add(cell.y.mul(131)).add(cell.z.mul(1973))); const vd = cameraPosition.sub(wp).normalize(); const tw = hash(floor(dot(vd, vec3(1, 1.3, .7)).mul(60)).add(h.mul(977)));
  const near = smoothstep(14, 2, cameraPosition.sub(wp).length()); const spark = vec3(.75, .85, 1).mul(smoothstep(.9965, 1, h).mul(smoothstep(.55, 1, tw)).mul(near).mul(.10));
  return { c, r: mix(.55, .85, a.g), n: normalMap(vec4(nn, 1), vec2(.75)), spark };
}
