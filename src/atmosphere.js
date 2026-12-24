// 天空/月亮/雲、光照體積、蒸氣與谷霧（半解析度光線步進）、飄雪
import * as THREE from 'three/webgpu';
import { Fn, float, vec2, vec3, vec4, uniform, texture, texture3D, uv, positionWorld, positionLocal, mix, smoothstep, clamp, pow, exp, sin, cos, abs, max, min, fract, floor, hash, dot, cameraPosition, cameraProjectionMatrixInverse, cameraWorldMatrix, screenUV, screenCoordinate, interleavedGradientNoise, Loop, If, Break, instanceIndex, instancedBufferAttribute, varying, cameraViewMatrix, cameraProjectionMatrix, getViewPosition, normalize, length } from 'three/tsl';
import { U, exposure, env, topRT, worldUV } from './materials.js';
import { noise2, noise3 } from './noise.js'; export { noise2, noise3 };
// 月亮方向：由招牌畫面 (48%,6%) 反推
const pit = -2.65 * Math.PI / 180, mx = (.48 - .5) * 1080 / 800, my = (.5 - .06) * 864 / 800;
export const moonDir = new THREE.Vector3(mx, my, -1).applyAxisAngle(new THREE.Vector3(1, 0, 0), pit).normalize();
export const S = { moonI: uniform(1), sky: uniform(1), fog: uniform(1), steam: uniform(1), wisp: uniform(.50), edge: uniform(.12), layer: uniform(.25), wfreq: uniform(.66), snow: uniform(1), scat: uniform(1), nearN: uniform(1300), snowWarm: uniform(.85), snowCool: uniform(4.2) };
const mdir = vec3(moonDir.x, moonDir.y, moonDir.z);
export const skyColor = Fn(([d]) => {
  const h = clamp(d.y, 0, 1), md = max(dot(d, mdir), 0).toVar(); const base = mix(vec3(.058, .076, .118), vec3(.016, .026, .058), pow(h, .55)).toVar();
  const p = d.xz.div(max(d.y, .06).add(.12)).toVar(), w = vec2(U.t.mul(.0009), U.t.mul(.0004)); const wa = texture(noise2, p.mul(.11).add(w)).r.sub(.5);
  const n = texture(noise2, p.mul(vec2(.13, .21)).add(w.mul(1.6)).add(wa.mul(.16))).r.mul(.62).add(texture(noise2, p.mul(vec2(.42, .6)).sub(w).add(wa.mul(.2))).r.mul(.38)); 
  const hole = smoothstep(.99935, .9945, md); const dens = smoothstep(.40, .68, n).mul(mix(.16, 1, hole)).toVar();
  const halo = pow(md, 900).mul(.30).add(pow(md, 120).mul(.16)).add(pow(md, 14).mul(.06)); const lit = vec3(.60, .70, .88).mul(halo).mul(mix(.55, 2.1, dens));
  const cloud = mix(vec3(.075, .09, .125), vec3(.030, .040, .066), smoothstep(.45, .8, n)); base.assign(mix(base, cloud, dens.mul(.85))); base.addAssign(lit.mul(S.moonI));
  // 月面：半徑 0.62°（真實約 0.26° 的 2.4 倍）
  const R = Math.sin(.62 * Math.PI / 180); const rx = vec3(mdir.z.negate(), 0, mdir.x).normalize(), ry = rx.cross(mdir).negate(); const q = vec2(dot(d, rx), dot(d, ry)).div(R).toVar(), rr = q.length(); const disc = smoothstep(1.03, .95, rr);
  const maria = texture(noise2, q.mul(.085).add(vec2(.31, .62))).r, cr = texture(noise2, q.mul(.36).add(.2)).r; const alb = mix(.50, 1.0, smoothstep(.36, .62, maria)).mul(mix(.86, 1.08, cr)).mul(mix(1, .80, pow(rr.min(1), 3))); 
  base.assign(mix(base, vec3(.93, .93, .88).mul(alb).mul(1.5).mul(S.moonI), disc.mul(mix(1, .62, dens)).mul(step01(d.y))));
  return base.mul(S.sky);
});
const step01 = y => smoothstep(0, .02, y);
export function makeSky() { const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false }); m.colorNode = skyColor(positionWorld.sub(cameraPosition).normalize()); m.fog = false; const s = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 32), m); s.frustumCulled = false; s.renderOrder = -10; s.onBeforeRender = (r, sc, cam) => { }; return s; }
// ---- 光照體積：RGB=散射光，A=蒸氣密度遮罩
const VX = 112, VY = 28, VZ = 112, VB = { x: -32, y: -1.5, z: -45, w: 57, h: 12, d: 56 };
export const volData = new Uint16Array(VX * VY * VZ * 4), volTex = new THREE.Data3DTexture(volData, VX, VY, VZ); Object.assign(volTex, { format: THREE.RGBAFormat, type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true });
export function fillVolume(lights, steamAt) { const H = THREE.DataUtils.toHalfFloat, p = lights.map(l => { const v = l.getWorldPosition(new THREE.Vector3()); return [v.x, v.y, v.z, l.color.r * l.intensity, l.color.g * l.intensity, l.color.b * l.intensity, l.distance]; }); let o = 0;
  for (let k = 0; k < VZ; k++) for (let j = 0; j < VY; j++) for (let i = 0; i < VX; i++) { const x = VB.x + (i + .5) / VX * VB.w, y = VB.y + (j + .5) / VY * VB.h, z = VB.z + (k + .5) / VZ * VB.d; let r = 0, g = 0, b = 0; for (const q of p) { const dx = x - q[0], dy = y - q[1], dz = z - q[2], d2 = dx * dx + dy * dy + dz * dz; if (d2 > 90) continue; const w = 1 / (d2 + .22) * Math.max(0, 1 - d2 / 90) ** 2; r += q[3] * w; g += q[4] * w; b += q[5] * w; }
    volData[o++] = H(r); volData[o++] = H(g); volData[o++] = H(b); volData[o++] = H(steamAt(x, y, z)); } volTex.needsUpdate = true; }
export const volUVW = p => vec3(p.x.sub(VB.x).div(VB.w), p.y.sub(VB.y).div(VB.h), p.z.sub(VB.z).div(VB.d));
export const volAt = p => texture3D(volTex, volUVW(p)).level(0);
// 體積步進：回傳 vec4(inscatter, transmittance)
export function volumeNode(depthNode, camera) {
  const pInv = uniform(camera.projectionMatrixInverse), cw = uniform(camera.matrixWorld), cp = uniform(new THREE.Vector3()); 
  const node = Fn(() => {
    const suv = screenUV; const dep = depthNode.sample(suv).r; const vp = getViewPosition(suv, dep, pInv); const wp = cw.mul(vec4(vp, 1)).xyz; const ray = wp.sub(cp).toVar(), len = ray.length().toVar(); const d = ray.div(len).toVar();
    const bx = screenCoordinate.x.floor().mod(4), by = screenCoordinate.y.floor().mod(4); const jit = bx.mul(4).add(by).mul(7).mod(16).add(.5).div(16).toVar(); const far = min(len, 46).toVar(); const T = float(1).toVar(), I = vec3(0).toVar(); const STEPS = +(new URLSearchParams(location.search).get('steps') || 40); const t0 = float(.15);
    const wind = vec3(U.t.mul(.05), U.t.mul(-.085), U.t.mul(.022)).toVar();
    Loop(STEPS, ({ i }) => { const a = float(i).add(jit).div(STEPS), b = a.mul(a).mul(.65).add(a.mul(.35)); const t = t0.add(far.sub(t0).mul(b)); const dt = far.sub(t0).div(STEPS).mul(a.mul(1.3).add(.35)); const p = cp.add(d.mul(t)).toVar();
      const v = volAt(p).toVar(); const wrp = texture3D(noise3, p.mul(.11).add(wind.mul(.35))).level(0).r.sub(.5); const n = texture3D(noise3, p.mul(vec3(.27, .17, .27)).add(wind).add(wrp.mul(.34))).level(0).r.mul(.66).add(texture3D(noise3, p.mul(vec3(.85, .5, .85)).add(wind.mul(2.3)).add(wrp.mul(.5))).level(0).r.mul(.34)).toVar();
      // 蒸氣：遮罩越濃（貼近水面）門檻越低 → 水面是連續薄層；往上只剩被上升氣流拉長的絲縷
      const st = float(0).toVar(); If(v.a.greaterThan(.012), () => { const wsp = texture3D(noise3, vec3(p.x, p.y.mul(.36), p.z).mul(S.wfreq).add(vec3(U.t.mul(.035), U.t.mul(-.135), U.t.mul(.016))).add(wrp.mul(1.1))).level(0).r; const nn = n.mul(.38).add(wsp.mul(.62)).toVar(), lay = smoothstep(.12, .9, v.a);
        st.assign(v.a.mul(mix(smoothstep(S.wisp, S.wisp.add(S.edge), nn), smoothstep(.36, .7, nn), lay.mul(S.layer))).mul(.36).mul(smoothstep(.6, 3.2, t)).mul(S.steam)); }); const gm = exp(max(p.y.add(.4), 0).mul(-.55)).mul(smoothstep(.32, .7, n)).mul(.016).add(.0022).mul(S.fog); const sig = st.add(gm).toVar();
      const L = mix(v.rgb, vec3(dot(v.rgb, vec3(.42, .46, .12))), st.div(sig).mul(.30)).mul(.040).mul(S.scat).add(vec3(.034, .043, .064).mul(U.skyI).mul(.40)).toVar(); const Ts = exp(sig.mul(dt).negate()); I.addAssign(L.mul(float(1).sub(Ts)).mul(T).mul(Math.PI)); T.mulAssign(Ts); If(T.lessThan(.02), () => { Break(); }); });
    // 遠景空氣透視 + 谷霧
    const isSky = dep.greaterThanEqual(.99999); const L2 = max(len.sub(18), 0).mul(isSky.select(0, 1)); const hy = exp(max(wp.y, 0).mul(-.030)); const den = L2.mul(.0011).add(L2.mul(.0086).mul(hy).mul(mix(.5, 1.35, texture(noise2, wp.xz.mul(.0045).add(U.t.mul(.0006))).r))).mul(S.fog); const Tf = exp(den.negate()); const hz = mix(vec3(.050, .062, .090), vec3(.066, .080, .112), hy).mul(1.25);
    I.addAssign(hz.mul(float(1).sub(Tf)).mul(T)); T.mulAssign(Tf); return vec4(I, T);
  })();
  return { node, update() { camera.getWorldPosition(cp.value); } };
}
// ---- 飄雪：三層循環盒（近/中/遠），頂點 shader 計算；受光照體積照亮；屋頂下不出現
// 大小照透視縮放；遠處小於 2.4 px 的改用固定像素大小並降低不透明度，否則不到一個像素會整片消失
export function makeSnow(count = 28000) {
  const g = new THREE.PlaneGeometry(1, 1), m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, premultipliedAlpha: true }); m.fog = false; const cp = uniform(new THREE.Vector3()), px = uniform(.00125);
  const id = float(instanceIndex), r1 = hash(id), r2 = hash(id.add(1e5)), r3 = hash(id.add(2e5)), r4 = hash(id.add(3e5)), r5 = hash(id.add(4e5)), L0 = id.lessThan(S.nearN), L1 = id.lessThan(9500);
  const box = L0.select(vec3(7, 5, 7), L1.select(vec3(20, 13, 20), vec3(52, 22, 52))); const sp = mix(.42, .78, r4), ph = r5.mul(6.283), w1 = mix(.5, 1.1, r1);
  const drift = vec3(U.t.mul(mix(.14, .30, r2)).add(sin(U.t.mul(w1).add(ph)).mul(.17)), U.t.mul(sp).negate(), U.t.mul(mix(.02, .12, r3)).add(cos(U.t.mul(w1.mul(.83)).add(ph.mul(1.7))).mul(.17)));
  const p0 = vec3(r1, r2, r3).mul(box).add(drift).sub(cp), wrapd = fract(p0.div(box)).sub(.5).mul(box), wp = wrapd.add(cp).toVar(), dist = wrapd.length().toVar();
  const vp = cameraViewMatrix.mul(vec4(wp, 1)).toVar(); const coc = smoothstep(2.0, .75, dist).mul(L0.select(1, 0)); const real = mix(.0095, .024, r5.mul(r5)), minS = dist.mul(px).mul(mix(2.5, 3.7, r4)), size = max(real.mul(mix(1, 1.9, coc)), minS); const thin = clamp(real.div(minS), .52, 1);
  const fade = L0.select(smoothstep(.9, 1.5, dist).mul(smoothstep(3.5, 2.7, dist)), L1.select(smoothstep(2.4, 3.4, dist).mul(smoothstep(10, 8, dist)), smoothstep(7.5, 10, dist).mul(smoothstep(26, 19, dist))));
  m.vertexNode = cameraProjectionMatrix.mul(vec4(vp.xy.add(positionLocal.xy.mul(size)), vp.zw)); const vis = exposure(wp, float(.02));
  const alpha = varying(vis.mul(fade).mul(thin).mul(mix(.95, .34, coc)).mul(S.snow)), L = varying(volAt(wp).rgb.mul(S.snowWarm).min(vec3(4)).add(vec3(.30, .36, .45).mul(S.snowCool)).mul(mix(1, .42, smoothstep(3.5, 9, size.div(dist.mul(px)))))), cc = varying(coc), rr = varying(ph);
  const q = uv().sub(.5).mul(2), fl = texture(noise2, uv().mul(.055).add(vec2(rr.mul(.37), rr.mul(.71)))).r.sub(.5), fr = q.length().add(fl.mul(1.5)), a = smoothstep(.95, mix(.25, .5, cc), fr).mul(smoothstep(1, .8, q.length())).mul(mix(1, float(1).add(fl.mul(1.2)), .8)).clamp(0, 1).mul(alpha); m.colorNode = vec4(L.mul(a), a.mul(mix(.9, .45, cc)));
  const s = new THREE.InstancedMesh(g, m, count); s.frustumCulled = false; s.renderOrder = 20; const I = new THREE.Matrix4(); for (let i = 0; i < count; i++) s.setMatrixAt(i, I); s.userData.update = cam => { cam.getWorldPosition(cp.value); px.value = 2 * Math.tan(cam.fov * Math.PI / 360) / Math.max(400, innerHeight); }; return s;
}
