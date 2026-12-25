// 用 Poly Haven 與 ambientCG 官方 API 下載 CC0 素材。node tools/fetch_polyhaven.mjs [textures|models|scan] [只抓名稱含此字的 scan 素材]
// scan：岩石、木紋、花崗岩、陶釉、枝葉的原始貼圖放進 tools/raw/scan，之後由 pack_tex.py、pack_leaves.py 整理成 public/tex
import fs from 'node:fs'; import path from 'node:path';
const UA = { 'User-Agent': 'onsen-scene-builder/1.0' };
const RAW = path.resolve('tools/raw');
const TEX = path.resolve('public/tex');
const textures = {
  cedar_planks: 'japanese_cedar_planks', hinoki: 'hinoki_planks', dark_wood: 'dark_wood', fine_wood: 'fine_grained_wood',
  weathered: 'weathered_planks', wooden_wall: 'japanese_wooden_wall', snow: 'snow_02', snow_b: 'snow_04',
  rock: 'rock_surface', granite: 'granite_wall', pebbles: 'ganges_river_pebbles', slate: 'slate_floor',
  clay: 'clay_plaster', plaster: 'white_plaster_rough_01', linen: 'rough_linen', hessian: 'hessian_230',
  cedar_bark: 'japanese_cedar_bark', pine_bark: 'pine_bark', bamboo: 'bamboo_veneer', rockface: 'rock_boulder_dry',
};
const models = ['rock_moss_set_01', 'rock_moss_set_02', 'boulder_01', 'namaqualand_boulder_02', 'namaqualand_boulder_03', 'namaqualand_boulder_04',
  'namaqualand_boulder_05', 'namaqualand_boulder_06', 'rock_07', 'rock_09', 'stone_01', 'coast_rocks_01', 'coast_rocks_05', 'namaqualand_stones_01',
  'tea_set_01', 'antique_ceramic_vase_01', 'fir_sapling_medium', 'dry_branches_medium_01', 'dead_tree_trunk', 'wicker_basket_01'];
// 掃描貼圖：[素材, 解析度]；ambientCG 直接下載 zip
const scanPH = { boulder_01: '2k', namaqualand_boulder_03: '2k', namaqualand_boulder_04: '2k', namaqualand_boulder_05: '2k', namaqualand_boulder_06: '2k', namaqualand_stones_01: '2k', rock_07: '2k', rock_09: '2k', stone_01: '2k', rock_moss_set_01: '4k', rock_moss_set_02: '4k', fir_tree_01: '2k', pine_tree_01: '2k', searsia_lucida: '2k' };
const scanACG = { Rock030: '2K', Rock032: '2K', Granite002B: '2K', Wood049: '2K', Wood051: '2K', Wood059: '2K', Wood066: '2K', Wood076: '2K', Wood077: '2K', Wood095: '2K', Clay005: '1K', Clay007: '1K', GlazedTerracotta002: '1K', GlazedTerracotta003: '1K' };
const only = process.argv[2], filt = process.argv[3] || '';
async function get(url, out) {
  if (fs.existsSync(out) && fs.statSync(out).size > 0) return;
  fs.mkdirSync(path.dirname(out), { recursive: true });
  for (let i = 0; i < 3; i++) { try {
    const r = await fetch(url, { headers: UA }); if (!r.ok) throw new Error(r.status + ' ' + url);
    fs.writeFileSync(out, Buffer.from(await r.arrayBuffer())); return;
  } catch (e) { if (i == 2) console.log('FAIL', e.message); } }
}
const files = async id => (await fetch('https://api.polyhaven.com/files/' + id, { headers: UA })).json();
const jobs = [];
if (!only || only == 'textures') for (const [name, id] of Object.entries(textures)) jobs.push((async () => {
  const f = await files(id);
  const pick = (k) => { for (const kk of k) if (f[kk]) { const r = f[kk]['2k'] || f[kk]['1k']; return (r.jpg || r.png).url; } };
  const d = pick(['Diffuse', 'diffuse', 'col']), n = pick(['nor_gl']), a = pick(['arm', 'Rough']);
  if (!d || !n || !a) console.log('MISSING', id, Object.keys(f));
  await Promise.all([d && get(d, `${TEX}/${name}_d.jpg`), n && get(n, `${TEX}/${name}_n.jpg`), a && get(a, `${TEX}/${name}_a.jpg`)]);
  console.log('tex', name);
})());
if (!only || only == 'models') for (const id of models) jobs.push((async () => {
  const f = await files(id); const g = (f.gltf?.['1k'] || f.gltf?.['2k'])?.gltf; if (!g) { console.log('NOGLTF', id); return; }
  await get(g.url, `${RAW}/${id}/${id}.gltf`);
  await Promise.all(Object.entries(g.include).map(([p, v]) => get(v.url, `${RAW}/${id}/${p}`)));
  console.log('model', id);
})());
if (!only || only == 'scan') {
  for (const [id, res] of Object.entries(scanPH)) if (id.includes(filt)) jobs.push((async () => {
    const f = await files(id), urls = new Set(); for (const [k, v] of Object.entries(f)) { const m = v?.[res]; if (!m || /^(bark|trunk|branch|cone)/i.test(k) || !/^(diffuse|diff|nor_gl|arm|rough|alpha)/i.test(k) && !/_(diff|nor_gl|arm|rough|alpha)$/i.test(k)) continue; const u = (/alpha/i.test(k) ? m.png || m.jpg : m.jpg || m.png)?.url; if (u) urls.add(u); }
    await Promise.all([...urls].map(u => get(u, `${RAW}/scan/${id}/${u.split('/').pop()}`))); console.log('scan', id, urls.size);
  })());
  for (const [id, res] of Object.entries(scanACG)) if (id.includes(filt)) jobs.push((async () => { // 解壓縮用 pack_tex.py（只取 zip 最上層的 jpg）
    await get(`https://ambientcg.com/get?file=${id}_${res}-JPG.zip`, `${RAW}/scan/${id}/${id}.zip`); console.log('scan', id);
  })());
}
await Promise.all(jobs);
