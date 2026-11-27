"""FastAPI + python-telegram-bot webhook server for Render."""

from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI, HTTPException, Request
from telegram import BotCommand, Update
from telegram.ext import Application

import config
import db
from handlers.bot_handlers import register_handlers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("thettoolsbot")

ptb_app: Application | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global ptb_app
    if not config.TELEGRAM_BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable is required.")

    db.init_db()
    ptb_app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    register_handlers(ptb_app)

    await ptb_app.initialize()
    await ptb_app.start()

    await ptb_app.bot.set_my_commands(
        [
            BotCommand("start", "Open main tool menu"),
            BotCommand("newmail", "Create a disposable temp-mail"),
            BotCommand("inbox", "Check temp-mail inbox & OTPs"),
            BotCommand("burn", "Delete active temp-mail"),
            BotCommand("qr", "Generate a QR code"),
            BotCommand("wifi", "Generate a Wi-Fi QR code"),
            BotCommand("clean", "Unshorten & strip link trackers"),
            BotCommand("pass", "Generate an auto-deleting password"),
            BotCommand("secret", "Create a burn-after-reading note"),
            BotCommand("rate", "Convert fiat & crypto currencies"),
            BotCommand("recon", "Public DNS, Geo/ASN & header recon"),
            BotCommand("ssl", "Inspect SSL cert & crt.sh subdomains"),
            BotCommand("emailcheck", "Check MX, SPF, DMARC & disposable"),
            BotCommand("hash", "Compute MD5/SHA hashes"),
            BotCommand("jwt", "Decode a JWT token"),
            BotCommand("b64", "Base64 encode/decode"),
            BotCommand("help", "Show all commands"),
        ]
    )

    if config.WEBHOOK_URL:
        webhook_endpoint = f"{config.WEBHOOK_URL}/webhook"
        await ptb_app.bot.set_webhook(
            url=webhook_endpoint,
            secret_token=config.WEBHOOK_SECRET,
        )
        logger.info("Webhook set to %s", webhook_endpoint)

    yield

    if ptb_app:
        await ptb_app.stop()
        await ptb_app.shutdown()


app = FastAPI(title="TheTtoolsBot", lifespan=lifespan)


@app.get("/")
@app.get("/health")
async def health():
    return {"status": "ok", "service": "TheTtoolsBot"}


@app.post("/webhook")
async def telegram_webhook(request: Request):
    if not ptb_app:
        raise HTTPException(status_code=503, detail="Bot not initialized")

    secret_header = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if config.WEBHOOK_SECRET and secret_header != config.WEBHOOK_SECRET:
        raise HTTPException(status_code=403, detail="Invalid webhook secret")

    payload = await request.json()
    update = Update.de_json(payload, ptb_app.bot)
    await ptb_app.process_update(update)
    return {"ok": True}
