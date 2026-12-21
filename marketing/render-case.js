const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [lang, outDir, timesArg] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, 'case.html') + '?lang=' + lang + '&case=' + process.argv[5]);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(800);
  const total = await p.evaluate(() => window.TOTAL);
  const fps = 30;
  const times = timesArg ? timesArg.split(',').map(Number) : Array.from({ length: Math.round(total * fps) }, (_, i) => i / fps);
  for (let i = 0; i < times.length; i++) {
    await p.evaluate(t => window.seek(t), times[i]);
    await p.screenshot({ path: `${outDir}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  console.log(process.argv[5], lang, times.length, 'frames', errs.length ? 'ERR ' + errs.join(';') : 'no errors');
  await b.close();
})();
