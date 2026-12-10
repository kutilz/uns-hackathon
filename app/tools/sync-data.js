// Salin data & font ke www/ sebelum build. Sumber data: ../dashboard/data/dataset.js
// (dibuat oleh dashboard/tools/build_dataset.py). UI tetap satu: www/.
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..');
const www = path.join(root, 'www');

const src = path.join(root, '..', 'dashboard', 'data', 'dataset.js');
fs.mkdirSync(path.join(www, 'data'), { recursive: true });
fs.copyFileSync(src, path.join(www, 'data', 'dataset.js'));
const head = fs.readFileSync(src, 'utf8').slice(0, 120).match(/"label":"(\w+)","dibuat":"([^"]+)"/);
console.log('data  :', src, head ? `(label ${head[1]}, dibuat ${head[2]})` : '');

const fdir = path.join(root, 'node_modules', '@fontsource-variable', 'plus-jakarta-sans');
fs.mkdirSync(path.join(www, 'fonts'), { recursive: true });
let css = '';
for (const sub of ['latin', 'latin-ext']) {
  const f = `plus-jakarta-sans-${sub}-wght-normal.woff2`;
  fs.copyFileSync(path.join(fdir, 'files', f), path.join(www, 'fonts', f));
  const block = fs.readFileSync(path.join(fdir, 'index.css'), 'utf8')
    .split('/* ').find((b) => b.startsWith(`plus-jakarta-sans-${sub}-wght-normal */`));
  css += '/* ' + block.replace('./files/', './');
}
fs.writeFileSync(path.join(www, 'fonts', 'font.css'), css);
console.log('font  : Plus Jakarta Sans (latin, latin-ext) -> www/fonts');
