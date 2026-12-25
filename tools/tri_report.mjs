// node tools/tri_report.mjs [對照資料夾]：列出 public/models 每個模型的三角形數（可與備份比較）
import fs from 'node:fs';
const cnt = p => { if (!fs.existsSync(p)) return null; const b = fs.readFileSync(p), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))); let n = 0; for (const m of j.meshes) for (const q of m.primitives) n += j.accessors[q.indices].count / 3; return n; };
const old = process.argv[2], f = n => n == null ? '—' : n.toLocaleString('en-US'); console.log('| 模型 | 修改前 | 修改後 |\n|---|---:|---:|'); let a = 0, b = 0;
for (const x of fs.readdirSync('public/models').filter(x => x.endsWith('.glb')).sort()) { const o = old ? cnt(`${old}/${x}`) : null, n = cnt(`public/models/${x}`); a += o || 0; b += n; console.log(`| ${x.slice(0, -4)} | ${f(o)} | ${f(n)} |`); } console.log(`| 合計 | ${f(a)} | ${f(b)} |`);
