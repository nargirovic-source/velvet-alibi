# Promo videos (1080×1920)
- `promo.html` – main 23 s video (`?lang=en|sr`); `case.html` – 14 s per case (`?lang=…&case=bank|museum|jewelry|casino|train|wedding`).
- Frames: `node render.js en frames/` or `node render-case.js sr frames/ "" bank` (Playwright).
- Sound: `python3 sfx.py main out.wav` / `python3 sfx.py case out.wav` (numpy, all sounds synthesized).
- Assemble: `ffmpeg -framerate 30 -i frames/f%04d.jpg -i out.wav -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest video.mp4`
- Gumroad pack (covers, thumbnails, START-HERE cards), one per language: `SP=<work dir> GR_LANG=en|sr GR_CODES='{"bank":"…",…}' node gumroad-pack.js` (needs `npm i qrcode`; shop code = code #10 of that language: `node tools/mystery.mjs codes <case> en|sr`).
- Social shorts: `shorts.html?kind=secret|thief|pq|pa&p=A-D&lang=en|sr` → `node render-page.js shorts.html "kind=pq&p=A&lang=en" frames/`; sound: `python3 sfx.py secret|thief|pq|pa out.wav`.
