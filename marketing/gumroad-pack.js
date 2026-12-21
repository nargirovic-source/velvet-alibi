// Builds the Gumroad upload pack: covers, thumbnails and a "START HERE" access card per case.
const fs = require('fs');
const path = require('path');
const QR = require('qrcode');
const { chromium } = require('playwright');

const SP = process.env.SP; // folder holding promo/case.html and out/*.pdf
const OUT = path.join(SP, 'out/gumroad');
const src = fs.readFileSync(path.join(SP, 'promo/case.html'), 'utf8');
const EMB = new Function('return ' + src.match(/const EMB = (\{[\s\S]*?\n\});/)[1])();
const CASES = new Function('return ' + src.match(/const C = (\{[\s\S]*?\n\})\[id\];/)[1])();
const CODES = JSON.parse(process.env.GR_CODES);
const PLAY = 'https://nargirovic-source.github.io/velvet-alibi/play/';
const ORDER = ['bank', 'museum', 'jewelry', 'casino', 'train', 'wedding'];
const SLUG = { bank: 'centennial-gold', museum: 'midnight-masterpiece', jewelry: 'diamonds-at-closing-time', casino: 'the-last-chip', train: 'night-train-to-vienna', wedding: 'missing-wedding-cup' };
const strip = s => s.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();

const FONTS = `<link href="https://fonts.googleapis.com/css2?family=Special+Elite&family=Playfair+Display:wght@700;900&family=Inter:wght@400;600;800&display=block" rel="stylesheet">`;
const BASE = `*{box-sizing:border-box;margin:0;padding:0}body{background:#0b0a08;color:#ece3cf;font-family:Inter,sans-serif}
.bg{position:absolute;inset:0;background:radial-gradient(ellipse 60% 70% at 50% 40%,color-mix(in srgb,var(--acc) 28%,transparent),transparent 70%),#0b0a08}
.blinds{position:absolute;inset:0;background:repeating-linear-gradient(-28deg,transparent 0 60px,rgba(0,0,0,.22) 60px 100px)}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse 80% 75% at 50% 45%,transparent 50%,rgba(0,0,0,.85))}
svg.emb *{fill:none;stroke:var(--acc);stroke-width:7;stroke-linecap:round;stroke-linejoin:round}
svg.emb{filter:drop-shadow(0 0 22px color-mix(in srgb,var(--acc) 60%,transparent));overflow:visible}
.logo{font:700 22px 'Special Elite';letter-spacing:8px;color:#f1c86a;text-shadow:0 0 18px rgba(241,200,106,.5)}`;

function cover(c, w, h) {
  const sq = w === h;
  return `<html><head>${FONTS}<style>${BASE}:root{--acc:${c.acc}}
  .wrap{position:absolute;inset:0;display:flex;${sq ? 'flex-direction:column;justify-content:center' : 'justify-content:center;gap:70px'};align-items:center;padding:50px;text-align:${sq ? 'center' : 'left'}}
  .num{font:700 ${sq ? 20 : 24}px 'Special Elite';letter-spacing:6px;color:#a39780;margin:${sq ? '26px 0 8px' : '22px 0 10px'}}
  .t{font:900 ${sq ? 60 : 78}px/1.02 'Playfair Display';max-width:${sq ? 520 : 640}px}
  .g{font:600 ${sq ? 22 : 28}px Inter;color:var(--acc);margin-top:16px}
  .meta{font:600 ${sq ? 18 : 22}px Inter;color:#a39780;margin-top:${sq ? 14 : 26}px}</style></head><body>
  <div class="bg"></div><div class="blinds"></div>
  <div class="wrap"><svg class="emb" viewBox="0 0 200 200" width="${sq ? 190 : 330}" height="${sq ? 190 : 330}">${c.emb}</svg>
  <div><div class="logo">VELVET ALIBI</div><div class="num">${c.num}</div><div class="t">${c.title}</div><div class="g">${c.tag}</div><div class="meta">4–6 players · EN + SR · phone or print</div></div></div>
  <div class="vig"></div></body></html>`;
}

function card(c, code, qr) {
  const half = (lang) => {
    const en = lang === 'en';
    const L = c[lang];
    return `<section>
      <div class="lang">${en ? 'ENGLISH' : 'SRPSKI'}</div>
      <h2>${en ? 'Your unlock code' : 'Tvoj kod za otključavanje'}</h2>
      <div class="code">${code}</div>
      <ol>${(en ? [
        `On each player's phone open <b>${PLAY.replace('https://', '')}</b> (or scan the QR code).`,
        `Choose <b>${strip(L[2])}</b> and enter the code above.`,
        'Pick the number of players and your character, then follow the screen. Never show your phone to the others!',
        'Prefer paper? Print the PDF kit (A4) – the host guide inside explains everything.',
      ] : [
        `Na telefonu svakog igrača otvori <b>${PLAY.replace('https://', '')}</b> (ili skeniraj QR kod).`,
        `Izaberi <b>${strip(L[2])}</b> i unesi kod iznad.`,
        'Izaberi broj igrača i svog lika, pa prati ekran. Nikad ne pokazuj svoj telefon drugima!',
        'Više voliš papir? Odštampaj PDF kit (A4) – vodič za domaćina unutra objašnjava sve.',
      ]).map(x => `<li>${x}</li>`).join('')}</ol>
      <p class="note">${en ? 'This code is for your group. Please don’t post it publicly.' : 'Ovaj kod je za tvoje društvo. Molimo te da ga ne objavljuješ javno.'}</p>
    </section>`;
  };
  return `<html><head>${FONTS}<style>@page{size:A4;margin:0}${BASE}:root{--acc:${c.acc}}
  body{width:210mm;height:297mm;position:relative;overflow:hidden}
  .page{position:absolute;inset:0;padding:14mm 16mm;display:flex;flex-direction:column}
  header{display:flex;align-items:center;gap:18px;border-bottom:1px solid #3a3226;padding-bottom:10mm}
  header .t{font:900 30px/1.05 'Playfair Display'} header .s{font:600 14px Inter;color:#a39780;margin-top:6px}
  header img{margin-left:auto;width:34mm;height:34mm;border-radius:8px;background:#fff;padding:6px}
  section{padding:8mm 0 6mm;border-bottom:1px dashed #3a3226}
  .lang{font:700 11px Inter;letter-spacing:4px;color:var(--acc)}
  h2{font:700 22px 'Playfair Display';margin-top:6px}
  .code{font:700 34px 'Special Elite';letter-spacing:4px;color:#f1c86a;border:2px solid #d6a84a;border-radius:10px;padding:10px 16px;display:inline-block;margin:10px 0 8px;text-shadow:0 0 14px rgba(241,200,106,.35)}
  ol{margin:6px 0 0 20px;font:400 13.5px/1.55 Inter} li{margin:3px 0} b{color:#f1c86a;font-weight:600}
  .note{font:600 12px Inter;color:#a39780;margin-top:8px}
  footer{margin-top:auto;font:600 11px Inter;color:#6f6553;text-align:center}</style></head><body>
  <div class="bg"></div><div class="blinds"></div>
  <div class="page">
    <header><svg class="emb" viewBox="0 0 200 200" width="70" height="70">${c.emb}</svg>
      <div><div class="logo">VELVET ALIBI</div><div class="t">${strip(c.en[2])}</div><div class="s">${strip(c.sr[2])} · ${c.num}</div></div>
      <img src="${qr}"></header>
    ${half('en')}${half('sr')}
    <footer>START HERE · POČNI OVDE · © Velvet Alibi</footer>
  </div></body></html>`;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage();
  const shot = async (html, w, h, file) => {
    await p.setViewportSize({ width: w, height: h });
    await p.setContent(html, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: file });
  };
  const qr = await QR.toDataURL(PLAY, { margin: 1, width: 400 });
  for (let i = 0; i < ORDER.length; i++) {
    const id = ORDER[i], C = CASES[id];
    const dir = path.join(OUT, `0${i + 1}-${SLUG[id]}`);
    fs.mkdirSync(dir, { recursive: true });
    const c = { acc: C.acc, emb: EMB[id], num: `CASE #0${C.n}`, title: C.en[2], tag: C.en[0], en: C.en, sr: C.sr };
    await shot(cover(c, 1280, 720), 1280, 720, path.join(dir, 'cover-1280x720.png'));
    await shot(cover(c, 600, 600), 600, 600, path.join(dir, 'thumbnail-600x600.png'));
    await p.setContent(card(c, CODES[id], qr), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(dir, `START-HERE-${SLUG[id]}.pdf`), format: 'A4', printBackground: true });
    for (const l of ['en', 'sr']) fs.copyFileSync(path.join(SP, `out/${SLUG[id]}-print-kit-${l}.pdf`), path.join(dir, `${SLUG[id]}-print-kit-${l}.pdf`));
    console.log('ok', id);
  }
  // bundle cover
  const dir = path.join(OUT, '07-complete-collection');
  fs.mkdirSync(dir, { recursive: true });
  const grid = ORDER.map(id => `<svg class="emb" viewBox="0 0 200 200" width="SZ" height="SZ" style="--acc:${CASES[id].acc}">${EMB[id]}</svg>`).join('');
  const bundle = (w, h) => {
    const sq = w === h, sz = sq ? 92 : 110;
    return `<html><head>${FONTS}<style>${BASE}:root{--acc:#d6a84a}
    .wrap{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:${sq ? 18 : 22}px}
    .icons{display:grid;grid-template-columns:repeat(${sq ? 3 : 6},${sz}px);gap:${sq ? 26 : 34}px}
    .icons svg *{stroke:var(--acc)}
    .t{font:900 ${sq ? 46 : 66}px/1.05 'Playfair Display'} .logo{font-size:${sq ? 22 : 28}px}
    .g{font:600 ${sq ? 19 : 26}px Inter;color:#a39780}</style></head><body><div class="bg"></div><div class="blinds"></div>
    <div class="wrap"><div class="logo">VELVET ALIBI</div><div class="t">The Complete Collection</div><div class="icons">${grid.replaceAll('SZ', sz)}</div><div class="g">6 heist mysteries · 4–6 players · EN + SR</div></div><div class="vig"></div></body></html>`;
  };
  await shot(bundle(1280, 720), 1280, 720, path.join(dir, 'cover-1280x720.png'));
  await shot(bundle(600, 600), 600, 600, path.join(dir, 'thumbnail-600x600.png'));
  console.log('ok bundle');
  await b.close();
})();
