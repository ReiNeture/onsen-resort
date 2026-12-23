// 可重複噪聲貼圖（取代昂貴的程式噪聲）
import * as THREE from 'three/webgpu';
import { texture3D } from 'three/tsl';
const rnd = (s => () => (s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296))(12345);
function perlinTile(N, oct, dim) { // 可無縫重複的 fbm（值噪聲+smooth）
  const size = dim == 3 ? N * N * N : N * N, out = new Float32Array(size);
  for (const [f, amp] of oct) { const g = new Float32Array(dim == 3 ? f * f * f : f * f).map(() => rnd()); const S = t => t * t * t * (t * (t * 6 - 15) + 10);
    for (let k = 0; k < (dim == 3 ? N : 1); k++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = i / N * f, y = j / N * f, z = k / N * f, x0 = x | 0, y0 = y | 0, z0 = z | 0, fx = S(x - x0), fy = S(y - y0), fz = S(z - z0), x1 = (x0 + 1) % f, y1 = (y0 + 1) % f, z1 = (z0 + 1) % f; let v; const L = (a, b, t) => a + (b - a) * t;
      if (dim == 3) { const G = (a, b, c) => g[(c * f + b) * f + a]; v = L(L(L(G(x0, y0, z0), G(x1, y0, z0), fx), L(G(x0, y1, z0), G(x1, y1, z0), fx), fy), L(L(G(x0, y0, z1), G(x1, y0, z1), fx), L(G(x0, y1, z1), G(x1, y1, z1), fx), fy), fz); }
      else { const G = (a, b) => g[b * f + a]; v = L(L(G(x0, y0), G(x1, y0), fx), L(G(x0, y1), G(x1, y1), fx), fy); }
      out[(k * N + j) * N + i] += (v - .5) * amp; } }
  return out;
}
const N3 = 64, n3 = perlinTile(N3, [[4, 1], [8, .55], [16, .3], [32, .16]], 3), n3b = new Uint8Array(n3.length).map((_, i) => Math.max(0, Math.min(255, (n3[i] / 1.1 + .5) * 255)));
export const noise3 = new THREE.Data3DTexture(n3b, N3, N3, N3); Object.assign(noise3, { format: THREE.RedFormat, type: THREE.UnsignedByteType, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, wrapR: THREE.RepeatWrapping, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true });
const N2 = 512, n2 = perlinTile(N2, [[4, 1], [8, .6], [16, .36], [32, .2], [64, .11], [128, .06]], 2), n2b = new Uint8Array(N2 * N2).map((_, i) => Math.max(0, Math.min(255, (n2[i] / 1.3 + .5) * 255)));
export const noise2 = new THREE.DataTexture(n2b, N2, N2, THREE.RedFormat); Object.assign(noise2, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, needsUpdate: true });
const gr = new Uint16Array(N2 * N2 * 4), HF = THREE.DataUtils.toHalfFloat; for (let j = 0; j < N2; j++) for (let i = 0; i < N2; i++) { const g = (a, b) => n2[((b + N2) % N2) * N2 + (a + N2) % N2], o = (j * N2 + i) * 4; gr[o] = HF((g(i + 1, j) - g(i - 1, j)) * .58); gr[o + 1] = HF((g(i, j + 1) - g(i, j - 1)) * .58); gr[o + 3] = HF(1); }
export const ripple2 = new THREE.DataTexture(gr, N2, N2, THREE.RGBAFormat, THREE.HalfFloatType); Object.assign(ripple2, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: 4, needsUpdate: true });
/** 約 [-1,1] 的 3D 噪聲；p 的頻率單位與 mx_noise 相近 */
export const nse = p => texture3D(noise3, p.div(8)).level(0).r.sub(.5).mul(2.7);
