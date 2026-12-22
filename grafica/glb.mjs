import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { join, weld, quantize, dedup, prune, flatten } from '@gltf-transform/functions'; import fs from 'fs';
const [, , da, a] = process.argv; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); fs.mkdirSync(a, { recursive: true }); let tot = 0;
for (const f of fs.readdirSync(da).filter(f => f.endsWith('.glb'))) { const d = await io.read(da + '/' + f); await d.transform(dedup(), flatten(), join({ keepNamed: false }), weld(), prune(), quantize({ quantizePosition: 13, quantizeNormal: 8 })); await io.write(a + '/' + f, d); const k = fs.statSync(a + '/' + f).size; tot += k; console.log(f, Math.round(fs.statSync(da + '/' + f).size / 1024), '→', Math.round(k / 1024), 'KB', d.getRoot().listMeshes().length, 'mesh'); }
console.log('totale', Math.round(tot / 1024), 'KB');
