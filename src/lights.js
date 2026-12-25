// 叢集式多燈 + 每盞燈一格八面體靜態陰影圖集（全部燈籠都有真陰影，載入時算一次，不會跳動）
import * as THREE from 'three/webgpu';
import { Fn, If, Loop, Break, int, float, vec2, vec3, vec4, ivec2, uniform, texture, cubeTexture, positionView, normalView, positionWorld, normalWorldGeometry, screenCoordinate, directPointLight, dot, smoothstep, textureLoad, max, abs, sign, select, clamp, mix, sin, cos, interleavedGradientNoise, diffuseColor } from 'three/tsl';
import ClusteredLightsNode from 'three/addons/tsl/lighting/ClusteredLightsNode.js';
import { ClusteredLighting } from 'three/addons/lighting/ClusteredLighting.js';
export const TILE = 512, GRID = 11, RANGE = 20;
export const atlasRT = new THREE.RenderTarget(TILE * GRID, TILE * GRID, { type: THREE.HalfFloatType, format: THREE.RedFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
export const shadowOn = uniform(1), lampSize = uniform(.36), lowQ = uniform(0); // lowQ=1：畫倒影時燈影只取 4 點（倒影會被波紋打散，看不出差別）
const octEnc = Fn(([d]) => { const n = d.div(abs(d.x).add(abs(d.y)).add(abs(d.z))).toVar(); const p = n.xz.toVar(); If(n.y.lessThan(0), () => { const q = vec2(1).sub(abs(p.yx)); p.assign(vec2(select(p.x.greaterThanEqual(0), q.x, q.x.negate()), select(p.y.greaterThanEqual(0), q.y, q.y.negate()))); }); return p.mul(.5).add(.5); });
const octDec = Fn(([uv]) => { const f = uv.mul(2).sub(1).toVar(); const y = float(1).sub(abs(f.x)).sub(abs(f.y)).toVar(); const p = f.toVar(); If(y.lessThan(0), () => { const q = vec2(1).sub(abs(f.yx)); p.assign(vec2(select(f.x.greaterThanEqual(0), q.x, q.x.negate()), select(f.y.greaterThanEqual(0), q.y, q.y.negate()))); }); return vec3(p.x, y, p.y).normalize(); }).setLayout({ name: 'octDec', type: 'vec3', inputs: [{ name: 'uv', type: 'vec2' }] });
const NT = Math.max(4, +(new URLSearchParams(location.search).get('ns') || 8)); // 每盞燈的柔影取樣數
// 受光面多半是斜的：偏移後的取樣點本來就離燈比較遠或近，要拿「該方向打到同一平面的距離」去比，否則整片木面都會誤判成半影而出現網點
export const lampShadow = Fn(([idx, toFrag, dist, N0]) => {
  const uv = octEnc(toFrag).toVar(), i = int(idx), o = vec2(float(i.mod(GRID)), float(i.div(GRID))).toVar(); const a = interleavedGradientNoise(screenCoordinate.xy).mul(6.283).toVar(); const s = float(0).toVar();
  const h = dot(toFrag, N0).toVar(), N = N0.mul(select(h.greaterThan(0), float(-1), float(1))).toVar(), hh = abs(h).negate().toVar(), e = 3 / TILE; const pd = du => hh.div(dot(octDec(uv.add(du)), N).min(-.05)); const p0 = pd(vec2(0)).toVar(), gr = clamp(vec2(pd(vec2(e, 0)).sub(p0), pd(vec2(0, e)).sub(p0)).div(e), -16, 16).toVar();
  const bias = float(.018).add(dist.mul(.012)).toVar(), blur = mix(float(1.8), float(4.6), smoothstep(.15, 2.2, dist)).div(TILE).toVar(); // 離燈越遠影子越軟
  const n = float(0).toVar(); // 先取內外兩圈固定的 8 點（不隨像素旋轉，相鄰像素才會做同樣決定）：全亮或全暗就結束，否則再加 NT 個旋轉取樣一起平均
  Loop(NT + 8, ({ i: k }) => { If(k.equal(8).and(s.lessThan(.04).or(s.greaterThan(7.96))), () => { Break(); }); If(k.equal(4).and(lowQ.greaterThan(0)), () => { Break(); }); const pr = k.lessThan(8), ou = k.greaterThan(3), kk = float(k.sub(8)); const r = select(pr, select(ou, float(1.12), float(.55)), kk.add(.5).div(NT).max(0).sqrt()).mul(blur), t = select(pr, float(k).mul(1.5708).add(select(ou, float(1.185), float(.4))), kk.mul(2.39996).add(a)); const off = vec2(cos(t), sin(t)).mul(r).toVar(); const p = clamp(uv.add(off), 1.2 / TILE, 1 - 1.2 / TILE).add(o).div(GRID); const z = texture(atlasRT.texture, p).level(0).r.mul(RANGE); s.addAssign(clamp(z.sub(dist.add(dot(gr, off))).add(bias).div(bias.mul(.6)).add(.2), 0, 1)); n.addAssign(1); });
  return s.div(n);
});
class ShadowedLightsNode extends ClusteredLightsNode {
  _updateLightsTexture(camera) { super._updateLightsTexture(camera); const t = this._lightsTexture, d = t.image.data, w = t.image.width * 4; for (let i = 0; i < Math.min(this.clusteredLights.length, this.maxLights); i++) { const l = this.clusteredLights[this._lightSortOrder[i]]; d[w + i * 4 + 3] = l.userData.shadow ?? -1; } t.needsUpdate = true; }
  setupLights(builder, lightNodes) {
    this._initGrid(builder.renderer); const rl = builder.context.reflectedLight; rl.directDiffuse.toStack(); rl.directSpecular.toStack();
    for (const n of lightNodes) n.build(builder);
    const trans = builder.material?.userData?.trans; // 只有植栽針葉有：背光時透過來的光
    Fn(() => { Loop(this.maxLightsPerCluster, ({ i }) => {
      const li = this._getTile(i); If(li.equal(int(0)), () => { Break(); });
      const ix = li.sub(1), A = textureLoad(this._lightsTexture, ivec2(ix, 0)), B = textureLoad(this._lightsTexture, ivec2(ix, 1)), S = textureLoad(this._lightsTexture, ivec2(ix, 2));
      const vp = this._cameraViewMatrix.mul(vec4(A.xyz, 1)).xyz, lv = vp.sub(positionView).toVar(), d2 = dot(lv, lv).toVar();
const ct = max(B.r, B.g).div(d2.add(.045)).mul(float(1).sub(d2.div(A.w.mul(A.w)))).toVar(); /* 貢獻極小的燈平滑淡出後略過，省時間又不會在雪面留下邊界 */ 
      If(d2.lessThan(A.w.mul(A.w)).and(ct.greaterThan(.05)).and(trans ? d2.greaterThan(0) : dot(normalView, lv).greaterThan(0)), () => { /* 背光面照不到，整盞略過 */
        const toF = positionWorld.sub(A.xyz).add(normalWorldGeometry.mul(.015)).toVar(), dist = toF.length().toVar(); const sh = float(1).toVar();
        If(B.w.greaterThanEqual(0).and(shadowOn.greaterThan(0)), () => { sh.assign(lampShadow(B.w, toF, dist, normalWorldGeometry)); });
        const soft = A.w.greaterThan(5.4).and(A.w.lessThan(5.6)).select(float(.30), A.w.greaterThan(6).and(A.w.lessThan(7.2)).select(lampSize, float(.045))); /* 5.5=炭火：發光的是一整堆炭，不是懸在炭上的一個點 */ /* 紙燈籠是發光的面不是點：貼近時亮度有上限，不會比紙面還亮 */ const spot = smoothstep(0, 1, dot(toF.normalize().negate(), S.xyz).sub(S.w));
        if (trans) { const nl = dot(normalView, lv.normalize()), fwd = dot(positionView.normalize(), lv.normalize()).max(0); /* 視線正對著燈時（逆光）最亮 */ rl.directDiffuse.addAssign(diffuseColor.rgb.mul(B.rgb).mul(sh).mul(spot).mul(ct.div(max(B.r, B.g))).mul(d2.div(d2.add(soft))).mul(smoothstep(.35, -.5, nl)).mul(fwd.mul(fwd).mul(1.6).add(.35)).mul(trans)); }
        If(sh.mul(spot).greaterThan(.003), () => { builder.lightsNode.setupDirectLight(builder, this, directPointLight({ color: B.rgb.mul(sh).mul(spot).mul(smoothstep(.05, .11, ct)).mul(d2.div(d2.add(soft))), lightVector: lv, cutoffDistance: A.w, decayExponent: float(2) })); });
      });
    }); }, 'void')();
  }
}
export class ShadowedLighting extends ClusteredLighting { createNode(l = []) { return new ShadowedLightsNode(this.maxLights, this.tileSize, this.zSlices, this.maxLightsPerCluster).setLights(l); } }
export function buildAtlas(renderer, scene, lights, onP) {
  const cubeRT = new THREE.CubeRenderTarget(TILE, { type: THREE.HalfFloatType }), lp = uniform(new THREE.Vector3()), tile = uniform(new THREE.Vector2());
  const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide, blending: THREE.NoBlending }); m.colorNode = vec4(vec3(positionWorld.sub(lp).length().div(RANGE).min(1)), 1); m.fog = false;
  const cam = new THREE.CubeCamera(.03, RANGE, cubeRT); cam.layers.set(1); cam.children.forEach(c => c.layers.set(1));
  const q = new THREE.NodeMaterial(); q.blending = THREE.NoBlending; q.depthTest = q.depthWrite = false; q.fragmentNode = Fn(() => { const p = screenCoordinate.xy.sub(tile.mul(TILE)); p.x.lessThan(0).or(p.y.lessThan(0)).or(p.x.greaterThanEqual(TILE)).or(p.y.greaterThanEqual(TILE)).discard(); return vec4(cubeTexture(cubeRT.texture, octDec(p.div(TILE))).level(0).r, 0, 0, 1); })();
  const quad = new THREE.QuadMesh(q), cc = new THREE.Color(), ca = renderer.getClearAlpha(); renderer.getClearColor(cc); const bg = scene.background, ov = scene.overrideMaterial, ac = renderer.autoClear;
  scene.background = null; scene.overrideMaterial = m; renderer.setClearColor(0xffffff, 1);
  return (async () => {
    renderer.setRenderTarget(atlasRT); renderer.clear(); renderer.setRenderTarget(null);
    let i = 0; for (const l of lights) { if (i >= GRID * GRID) break; l.userData.shadow = i; l.getWorldPosition(lp.value); cam.position.copy(lp.value); cam.updateMatrixWorld(true);
      scene.overrideMaterial = m; cam.update(renderer, scene); scene.overrideMaterial = null; tile.value.set(i % GRID, Math.floor(i / GRID)); renderer.autoClear = false; renderer.setRenderTarget(atlasRT); quad.render(renderer); renderer.setRenderTarget(null); renderer.autoClear = ac; i++;
      if (i % 6 == 0) { onP?.(i / lights.length); await new Promise(r => setTimeout(r)); } }
    scene.background = bg; scene.overrideMaterial = ov; renderer.setClearColor(cc, ca); cubeRT.dispose();
  })();
}
export function kelvin(k) { const t = k / 100; let g = 99.4708 * Math.log(t) - 161.1196, b = t <= 19 ? 0 : 138.5177 * Math.log(t - 10) - 305.0448; const c = new THREE.Color().setRGB(1, Math.min(1, Math.max(0, g / 255)), Math.min(1, Math.max(0, b / 255)), THREE.SRGBColorSpace); return c; }
