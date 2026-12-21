# Promo videos (1080×1920)
- `promo.html` – main 23 s video (`?lang=en|sr`); `case.html` – 14 s per case (`?lang=…&case=bank|museum|jewelry|casino|train|wedding`).
- Frames: `node render.js en frames/` or `node render-case.js sr frames/ "" bank` (Playwright).
- Sound: `python3 sfx.py main out.wav` / `python3 sfx.py case out.wav` (numpy, all sounds synthesized).
- Assemble: `ffmpeg -framerate 30 -i frames/f%04d.jpg -i out.wav -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest video.mp4`
- Gumroad pack (covers, thumbnails, START-HERE cards): `SP=<work dir> GR_CODES='{"bank":"…",…}' node gumroad-pack.js` (needs `npm i qrcode`; shop code = code #10 per case).
