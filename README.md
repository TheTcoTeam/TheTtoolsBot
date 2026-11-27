# TheTtoolsBot

A free, fast Privacy & Utility Telegram Bot hosted on Render using FastAPI webhooks.

## Features
- **Temp-Mail+ (`mail.tm`):** Create disposable inboxes (`/newmail [prefix]`), switch between inboxes, auto-extract OTP codes & verification links (`/inbox`), and burn inboxes (`/burn`).
- **Smart QR Studio:** Generate QR codes (`/qr <text>`), Wi-Fi QR codes (`/wifi <ssid> [password]`), and scan/decode QR photos with safe URL preview.
- **Tracking-Link Cleaner (`/clean <url>`):** Safely unshorten redirects and strip `utm_*`, `fbclid`, `si`, `igshid`, and other trackers.
- **EXIF Metadata Scrubber:** Send any image as a **File/Document** to strip GPS, camera, and timestamp metadata.
- **Auto-Deleting Password Generator (`/pass [length]`):** Generates strong passwords & memorable passphrases and auto-deletes the message after 60 seconds.
- **Domain/IP Recon (`/recon <domain|ip>`):** Public DNS records (Google DoH), IP geolocation/ASN, and HTTPS security headers.
- **Owner Stats (`/stats`):** Usage metrics restricted to `OWNER_CHAT_ID`.

## Environment Variables
- `TELEGRAM_BOT_TOKEN` — Bot token from `@BotFather`
- `OWNER_CHAT_ID` — Telegram chat ID for `/stats`
- `WEBHOOK_URL` — Public Render URL (e.g. `https://thettoolsbot.onrender.com`)
- `WEBHOOK_SECRET` — Secret token for Telegram webhook verification
