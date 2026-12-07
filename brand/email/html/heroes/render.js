// Render each hero .svg in this folder to a 1200x400 .jpg with Chromium.
// node brand/email/html/heroes/render.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const dir = __dirname;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 400 } });
  for (const f of fs.readdirSync(dir).filter((n) => n.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(dir, f), 'utf8');
    await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    await page.screenshot({ path: path.join(dir, f.replace('.svg', '.jpg')), type: 'jpeg', quality: 86, clip: { x: 0, y: 0, width: 1200, height: 400 } });
    console.log('rendered', f);
  }
  await browser.close();
})();
