# Selling plan – Velvet Alibi

## Prices
- 7 € per case (≈ 820 din) · bundle of all 6: 29 € (≈ 3.400 din, instead of 42 €)

## Payment: Gumroad (Apple Pay, Google Pay, card, PayPal)
Lemon Squeezy is closed to new sellers (Nov 2026) and Stripe doesn't accept sellers from Serbia, so we use
Gumroad: it takes the payment, emails the files to the buyer and handles EU VAT, and pays you out
(to PayPal when a bank payout isn't available – USD, 2% fee; it also has a Payoneer help page).

### Setup
1. Create a Gumroad account → Settings → Payments: set up the payout (PayPal).
   ✔ Check that Serbia is accepted for payouts and that a PayPal withdrawal to your card works.
2. Create 7 products: 6 cases at 7 € + the "Complete Collection" bundle at 29 €.
   Each product contains:
   - the PDF print kit (EN and/or SR),
   - a text file with the unlock code and the game link (…/play/).
3. Copy the product links → put them in the bio (bundle or your Gumroad profile) and in the saved DM reply.
4. Put the links in `CONFIG.buy` in `index.html` and `sr/index.html`.
5. Test: open the link on an iPhone in **Safari** → the Apple Pay button should appear.
   Make one test purchase with a 100% discount code and check the email.

### Notes
- Instagram/TikTok in-app browsers sometimes hide Apple Pay → in your DM reply:
  "If you don't see Apple Pay: tap ⋯ → Open in Safari."
  SR: "Ako ne vidiš Apple Pay: tapni ⋯ → Otvori u Safariju."
- Fee: Gumroad ≈ 10% + a small fixed amount per sale, + 2% PayPal payout → you keep ~5.5–6 € of 7 €.
- Every buyer of one product gets the same code. If a code leaks: re-seal the case without that code,
  put a new code in the Gumroad file.
- Serbian buyers who don't want to pay by card: IPS QR / payment to a dinar account, then send the files by hand.
- When sales become regular: preduzetnik (paušalac) + an accountant.

## Social media
- 4 accounts: Instagram + TikTok in English, Instagram + TikTok in Serbian.
- EN bio → the site, SR bio → `/sr/`.
- Saved DM reply (EN):
  "Hi! 🕵️ Each case is 7 €, all 6 are 29 €. Pay here (Apple Pay / card): <link>. You'll get the PDF kit + unlock code by email right away."
- Saved DM reply (SR):
  "Ćao! 🕵️ Jedan slučaj je 7 €, svih 6 je 29 €. Plaćanje ovde (Apple Pay / kartica): <link>. Odmah ti stiže PDF kit + kod na mejl."
