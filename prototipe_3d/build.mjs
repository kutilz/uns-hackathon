// Bundel src/main.js (+ three.js) ke dalam satu HTML mandiri: bisa dibuka offline dengan klik dua kali.
import { build } from 'esbuild';
import { readFileSync, writeFileSync } from 'node:fs';

const out = await build({
  entryPoints: ['src/main.js'],
  bundle: true,
  format: 'iife',
  minify: true,
  write: false,
  target: 'es2020',
  legalComments: 'none',
  loader: { '.jpg': 'dataurl', '.svg': 'dataurl' },
});
const js = out.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const html = readFileSync('src/index.html', 'utf8').replace('<script>/*BUNDLE*/</script>', () => `<script>${js}</script>`);
writeFileSync('digestra_prototipe_3d.html', html);
console.log(`digestra_prototipe_3d.html ${(html.length / 1024).toFixed(0)} KB`);
