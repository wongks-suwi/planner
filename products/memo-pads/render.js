// usage: NODE_PATH=$(npm root -g) node render.js   (builds PDFs + PNGs for the memo pad)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const out = path.join(__dirname, 'out');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  async function open(file, vw, vh, dsf) {
    const p = await b.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: dsf });
    await p.goto('file://' + path.join(__dirname, file), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    return p;
  }
  // overflow check: anything inside a note that sticks out of it
  async function check(p, label) {
    const bad = await p.evaluate(() => {
      const r = [];
      document.querySelectorAll('.note').forEach(n => {
        const nb = n.getBoundingClientRect();
        n.querySelectorAll('*').forEach(el => {
          if (el.closest('svg') && el.tagName !== 'svg') return;
          const b = el.getBoundingClientRect();
          if (!b.width || !b.height) return;
          if (b.bottom > nb.bottom + 1 || b.right > nb.right + 1 || b.left < nb.left - 1)
            r.push(`<${el.tagName.toLowerCase()} class="${el.className && el.className.baseVal === undefined ? el.className : ''}"> sticks out`);
        });
        const used = n.querySelector('.ft').getBoundingClientRect();
        const last = n.querySelector('.done').getBoundingClientRect();
        if (last.bottom > used.top - 1) r.push('footer collides with last row');
      });
      return r;
    });
    console.log(label + ':', bad.length ? 'ISSUES ' + bad.slice(0, 10).join(' | ') : 'no overflow');
  }
  // A4 four-up
  let p = await open('index.html', 794, 1123, 1.5);
  await check(p, 'A4 sheet');
  await p.screenshot({ path: path.join(out, 'todo-pad-A4-sheet.png') });
  await p.emulateMedia({ media: 'print' });
  await p.pdf({ path: path.join(out, 'todo-pad-A4-sheet.pdf'), preferCSSPageSize: true, printBackground: true });
  await p.close();
  // single A6
  p = await open('solo.html', 397, 561, 3);
  await check(p, 'A6 solo');
  await p.screenshot({ path: path.join(out, 'note.png') });
  await p.emulateMedia({ media: 'print' });
  await p.pdf({ path: path.join(out, 'todo-pad-A6.pdf'), preferCSSPageSize: true, printBackground: true });
  await p.close();
  // desk mock-up
  p = await open('mock.html', 1400, 1100, 1);
  await p.screenshot({ path: path.join(out, 'todo-pad-mockup.png') });
  await b.close();
})();
