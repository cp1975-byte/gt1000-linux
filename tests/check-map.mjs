#!/usr/bin/env node
// Verificações rápidas do mapa de parâmetros (corre no CI, sem navegador).
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const M = JSON.parse(readFileSync(join(root, 'data/gt1000map.json'), 'utf8'));
let fails = 0;
const ok = (cond, msg) => { if (!cond) { console.error('FALHA:', msg); fails++; } };

// endereços conhecidos do documento
const sub = (area, name) => M.subs[area].find(s => s.name === name);
const off3 = (a, b, c) => (a * 128 + b) * 128 + c;
ok(sub('Patch', 'common').off === off3(0, 0, 0), 'common @ 00 00 00');
ok(sub('Patch', 'comp').off === off3(0, 0x12, 0), 'comp @ 00 12 00');
ok(sub('Patch', 'delay1').off === off3(0, 0x1d, 0), 'delay1 @ 00 1D 00');
ok(sub('Patch', 'fx1').off === off3(0, 0x23, 0), 'fx1 @ 00 23 00');
ok(sub('Patch', 'reverb').off === off3(0, 0x74, 0), 'reverb @ 00 74 00');
ok(sub('Patch3', 'fx4').off === off3(0, 0x01, 0), 'fx4 @ Patch3 00 01 00');
ok(M.subs.Patch.filter(s => s.def === 'Assign').length === 16, '16 assigns');
ok(M.fxTypes.length === 34, '34 tipos de FX');

// todas as definições referenciadas existem e os parâmetros cabem no bloco
for (const [area, list] of Object.entries(M.subs)) {
  for (const s of list) {
    const d = M.defs[s.def];
    ok(!!d, `definição ${s.def} (${area}/${s.name})`);
    if (!d) continue;
    for (const p of d.params) {
      if (p.min === undefined) continue;
      ok([1, 2, 3, 4, 8].includes(p.n), `${s.def}.${p.name}: n=${p.n}`);
      ok(p.min <= p.max, `${s.def}.${p.name}: min<=max`);
      if (p.labels && p.labels.length && !p.vals)
        ok(p.labels.length === p.max - p.min + 1, `${s.def}.${p.name}: ${p.labels.length} rótulos para ${p.max - p.min + 1} valores`);
    }
  }
}
// cadeia de efeitos
const chain = M.defs.PatchEfct.params.filter(p => p.chain);
ok(chain.length === 49, '49 elementos de cadeia');
ok(chain[0].labels.length === 49, 'tabela de cadeia com 49 entradas');

// checksum Roland: exemplo calculado à mão (endereço 10 00 12 00, dado 01)
const cs = b => (128 - (b.reduce((s, x) => s + x, 0) % 128)) % 128;
ok(cs([0x10, 0x00, 0x12, 0x00, 0x01]) === 0x5d, 'checksum');

if (fails) { console.error(`${fails} verificação(ões) falharam`); process.exit(1); }
console.log('mapa OK');
