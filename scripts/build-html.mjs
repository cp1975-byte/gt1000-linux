#!/usr/bin/env node
// Combines src/app.html + data/gt1000map.json into a single file: dist/gt1000-editor.html
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const tpl = readFileSync(join(root, 'src/app.html'), 'utf8');
const map = readFileSync(join(root, 'data/gt1000map.json'), 'utf8');
JSON.parse(map); // falha cedo se o JSON estiver estragado

const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'));
const marker = '/*MAP*/null';
if (!tpl.includes(marker)) throw new Error('marker ' + marker + ' not found in src/app.html');

const out = tpl
  .replace(marker, () => map)
  .replace('<meta name="generator" content="gt1000-editor">',
           `<meta name="generator" content="gt1000-editor ${pkg.version}">`);

mkdirSync(join(root, 'dist'), { recursive: true });
writeFileSync(join(root, 'dist/gt1000-editor.html'), out);
console.log(`dist/gt1000-editor.html (${(out.length / 1024).toFixed(0)} KB, v${pkg.version})`);
