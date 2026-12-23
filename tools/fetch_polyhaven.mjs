// 用 Poly Haven 官方 API 下載 CC0 素材。node tools/fetch_polyhaven.mjs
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
const only = process.argv[2];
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
if (only !== 'models') for (const [name, id] of Object.entries(textures)) jobs.push((async () => {
  const f = await files(id);
  const pick = (k) => { for (const kk of k) if (f[kk]) { const r = f[kk]['2k'] || f[kk]['1k']; return (r.jpg || r.png).url; } };
  const d = pick(['Diffuse', 'diffuse', 'col']), n = pick(['nor_gl']), a = pick(['arm', 'Rough']);
  if (!d || !n || !a) console.log('MISSING', id, Object.keys(f));
  await Promise.all([d && get(d, `${TEX}/${name}_d.jpg`), n && get(n, `${TEX}/${name}_n.jpg`), a && get(a, `${TEX}/${name}_a.jpg`)]);
  console.log('tex', name);
})());
if (only !== 'textures') for (const id of models) jobs.push((async () => {
  const f = await files(id); const g = (f.gltf?.['1k'] || f.gltf?.['2k'])?.gltf; if (!g) { console.log('NOGLTF', id); return; }
  await get(g.url, `${RAW}/${id}/${id}.gltf`);
  await Promise.all(Object.entries(g.include).map(([p, v]) => get(v.url, `${RAW}/${id}/${p}`)));
  console.log('model', id);
})());
await Promise.all(jobs);
