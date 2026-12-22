// usage: node render-page.js <page.html> "<query>" <outDir> [times]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [page, query, outDir, timesArg] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, page) + '?' + query);
  await p.waitForFunction(() => window.READY === true, null, { timeout: 30000 });
  await p.waitForTimeout(300);
  const total = await p.evaluate(() => window.TOTAL);
  const times = timesArg ? timesArg.split(',').map(Number) : Array.from({ length: Math.round(total * 30) }, (_, i) => i / 30);
  for (let i = 0; i < times.length; i++) {
    await p.evaluate(t => window.seek(t), times[i]);
    await p.screenshot({ path: `${outDir}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  console.log(query, times.length, 'frames', errs.length ? 'ERR ' + errs.join(';') : 'ok');
  await b.close();
})();
