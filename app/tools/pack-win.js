// Paket Windows: dist/DIGESTRA-win32-x64/DIGESTRA.exe (portable, tanpa installer).
const { packager } = require('@electron/packager');
const path = require('path');
const root = path.join(__dirname, '..');
const keep = /^\/(package\.json|electron(\/|$)|www(\/|$))/;
packager({
  dir: root, out: path.join(root, 'dist'), name: 'DIGESTRA', platform: 'win32', arch: 'x64',
  overwrite: true, icon: path.join(root, 'electron', 'icon.ico'), asar: true, prune: true,
  ignore: (p) => p !== '' && !keep.test(p.replace(/\\/g, '/')),
  win32metadata: { CompanyName: 'Tim DIGESTRA', FileDescription: 'DIGESTRA', ProductName: 'DIGESTRA' },
}).then((p) => console.log('ok', p)).catch((e) => { console.error(e); process.exit(1); });
