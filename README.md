# Velvet Alibi – heist mystery party games

Six heist mysteries for 4–6 players, in English and Serbian. One of the players is the thief.

- `index.html` – the landing page (English). `sr/index.html` – the same page in Serbian, for the Serbian social accounts.
- `play/` – the game itself: catalog → unlock code → player count and character → secret role and evidence over 3 rounds → solution. It also has a printable A4 kit. `play/?lang=sr` opens it in Serbian.
- `play/cases/*.js` – the case contents, **encrypted** (AES-GCM). Without an unlock code they can't be read.
- `tools/mystery.mjs` – author tool, needs `MYSTERY_MASTER` in the environment:
  - `node tools/mystery.mjs verify <case>` – logic check for 4/5/6 players
  - `node tools/mystery.mjs seal <case>` – `private/<case>.mjs` → `play/cases/<case>.js`
  - `node tools/mystery.mjs open <case>` – decrypt back to `private/<case>.json`
  - `node tools/mystery.mjs codes <case>` – the 50 customer codes for a case
- `private/` is in `.gitignore`: readable case sources and the master passphrase never go into the repo.

## Settings on the landing page
At the top of the `<script>` in `index.html` **and** `sr/index.html` there is a `CONFIG` block. It holds the prices, the payment links per case and for the bundle, the Instagram/TikTok links (separate for EN and SR) and the email. A Buy button with no payment link scrolls to the "How to buy" section instead.

© Velvet Alibi. All rights reserved. The cases, texts and design may not be copied or resold.
