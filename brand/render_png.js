// Render SVG di brand/ ke PNG (Chromium headless, screenshot statis).
//   node brand/render_png.js                 -> semua PNG standar ke brand/png/
//   node brand/render_png.js a.svg out.png W H [bg]  -> satu berkas
// Butuh playwright-core + Chromium; path bisa diganti lewat env PLAYWRIGHT_CORE / CHROME.
const fs = require('fs');
const path = require('path');
const pw = process.env.PLAYWRIGHT_CORE || 'C:/Users/Ilyas/projects/rasabandung/node_modules/playwright-core';
const chrome = process.env.CHROME || process.env.LOCALAPPDATA + '/ms-playwright/chromium-1228/chrome-win64/chrome.exe';
const { chromium } = require(pw);
const D = __dirname;

const JOBS = [
  ['digestra-lockup.svg', 'png/digestra-lockup-2000.png', 2000, 0],
  ['digestra-lockup-white.svg', 'png/digestra-lockup-white-2000.png', 2000, 0],
  ['digestra-mark.svg', 'png/digestra-mark-1024.png', 1024, 1024],
  ['digestra-mark-white.svg', 'png/digestra-mark-white-1024.png', 1024, 1024],
  ['digestra-icon.svg', 'png/digestra-icon-1024.png', 1024, 1024],
  ['digestra-mark-small.svg', 'png/digestra-mark-small-1024.png', 1024, 1024],
  ['digestra-mark-small-white.svg', 'png/digestra-mark-small-white-1024.png', 1024, 1024],
  ['preview-1280.svg', 'png/preview-1280.png', 1280, 640],
];

async function shot(page, src, out, w, h, bg) {
  let svg = fs.readFileSync(path.resolve(D, src), 'utf8');
  const vb = svg.match(/viewBox="([^"]+)"/)[1].split(/\s+/).map(Number);
  if (!h) h = Math.round(w * vb[3] / vb[2]);
  svg = svg.replace(/<svg [^>]*>/, (t) => t.replace(/ (width|height)="[^"]*"/g, '').replace('<svg ', `<svg width="${w}" height="${h}" `));
  await page.setViewportSize({ width: w, height: h });
  await page.setContent(`<body style="margin:0;background:${bg || 'transparent'}">${svg}</body>`);
  await page.screenshot({ path: path.resolve(D, out), omitBackground: !bg, clip: { x: 0, y: 0, width: w, height: h } });
  console.log(out, w + 'x' + h);
}

(async () => {
  const b = await chromium.launch({ executablePath: chrome });
  const p = await b.newPage();
  fs.mkdirSync(path.join(D, 'png'), { recursive: true });
  const a = process.argv.slice(2);
  if (a[0] === '--pdf') {           // node render_png.js --pdf cetak.html out.pdf  (ukuran dari @page)
    await p.goto('file:///' + path.resolve(a[1]).replace(/\\/g, '/'));
    await p.waitForLoadState('load');
    await p.pdf({ path: path.resolve(a[2]), preferCSSPageSize: true, printBackground: true });
    console.log(a[2]);
  } else if (a.length)await shot(p, path.resolve(a[0]), path.resolve(a[1]), +a[2], +(a[3] || 0), a[4]);
  else for (const j of JOBS) await shot(p, ...j);
  await b.close();
})();
