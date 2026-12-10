// Render tanda logo putih (brand/digestra-mark-small-white.svg, dari brand/make_logo.py) ke PNG 1024 px
// transparan: tools/logo-1024.png. Lalu python tools/make_icons.py (latar biru DIGESTRA).
const path = require('path');
const pw = process.env.PLAYWRIGHT_CORE || 'C:/Users/Ilyas/projects/rasabandung/node_modules/playwright-core';
const { chromium } = require(pw);
(async () => {
  const b = await chromium.launch({ executablePath: process.env.LOCALAPPDATA + '/ms-playwright/chromium-1228/chrome-win64/chrome.exe' });
  const p = await b.newPage({ viewport: { width: 1024, height: 1024 } });
  const svg = require('fs').readFileSync(path.join(__dirname, '..', '..', 'brand', 'digestra-mark-small-white.svg'), 'utf8').replace('<svg ', '<svg width="1024" height="1024" ');
  await p.setContent(`<body style="margin:0;background:transparent">${svg}</body>`);
  await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(__dirname, 'logo-1024.png'), omitBackground: true });
  await b.close();
})();
