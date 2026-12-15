// Render index.html -> vector PDF + per-page PNG previews, then run layout checks.
// usage: NODE_PATH=$(npm root -g) node render.js [out-base-name]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const base = process.argv[2] || 'start-planner-trial-v0.1';
  const outDir = path.join(__dirname, 'out');
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 559, height: 794 }, deviceScaleFactor: 1.5 });
  await page.goto('file://' + path.join(__dirname, 'index.html'), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);

  // ---- layout checks (px; 1mm = 3.7795px)
  const issues = await page.evaluate(() => {
    const mm = 3.7795, out = [];
    document.querySelectorAll('.page').forEach(pg => {
      const pr = pg.getBoundingClientRect();
      const limitB = pr.top + 196.5 * mm, limitR = pr.left + (148 - 10) * mm + 1, limitL = pr.left + 10 * mm;
      pg.querySelectorAll('*').forEach(el => {
        if (el.closest('.ftr') || el.closest('.fr') || el.classList.contains('fr') || el.classList.contains('fr2')) return;
        if (el.closest('svg') && el.tagName !== 'svg') return;
        const r = el.getBoundingClientRect();
        if (!r.width || !r.height) return;
        if (!pg.classList.contains('cover') && (r.bottom > limitB + 1 || r.right > limitR + 1 || r.left < limitL - 1))
          out.push(`${pg.id}: <${el.tagName.toLowerCase()} class="${el.className && el.className.baseVal === undefined ? el.className : ''}"> overflows (bottom ${((r.bottom - pr.top) / mm).toFixed(1)}mm, right ${((r.right - pr.left) / mm).toFixed(1)}mm)`);
      });
      // text clipped inside fixed boxes
      pg.querySelectorAll('td,th,.boxh,.dh,.tab,.lab,.fld,.cr').forEach(el => {
        if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).display !== 'inline')
          out.push(`${pg.id}: text wider than box in <${el.tagName.toLowerCase()} class="${el.className}"> "${el.textContent.trim().slice(0, 30)}"`);
      });
    });
    const used = [...document.fonts].filter(f => f.status === 'loaded').map(f => `${f.family} ${f.weight}`);
    return { out, used: [...new Set(used)] };
  });
  console.log('fonts loaded:', issues.used.join(' | '));
  console.log(issues.out.length ? 'LAYOUT ISSUES:\n' + issues.out.slice(0, 40).join('\n') : 'layout: no overflow found');

  // ---- previews
  const pages = await page.$$('.page');
  for (let i = 0; i < pages.length; i++) {
    await pages[i].screenshot({ path: path.join(outDir, `${base}-p${i + 1}.png`) });
  }
  // ---- PDF
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: path.join(outDir, `${base}.pdf`), preferCSSPageSize: true, printBackground: true, outline: true, tagged: true });
  await browser.close();
  console.log('pages:', pages.length);
})();
