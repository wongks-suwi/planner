// Render an A4 HTML page to a vector PDF plus PNG previews.
// usage: node render.js <page.html> <outBaseName>
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const [src, outBase] = process.argv.slice(2);
  const url = 'file://' + path.resolve(src);
  const browser = await chromium.launch();

  for (const scale of [1, 2]) {
    const page = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: scale });
    await page.goto(url, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: `${outBase}@${scale}x.png`, fullPage: false });
    if (scale === 1) {
      await page.pdf({ path: `${outBase}.pdf`, preferCSSPageSize: true, printBackground: true });
      // list fonts that actually loaded, to catch silent fallbacks
      const loaded = await page.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => `${f.family} ${f.weight} ${f.style}`));
      console.log('fonts loaded:', [...new Set(loaded)].join(' | '));
    }
    await page.close();
  }
  await browser.close();
})();
