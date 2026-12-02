"""FastAPI + python-telegram-bot webhook server for Render."""

import asyncio
from contextlib import asynccontextmanager
import html
import logging
import time
from fastapi import FastAPI, HTTPException, Request
from telegram import BotCommand, Update
from telegram.constants import ParseMode
from telegram.ext import Application

import config
import db
from handlers.bot_handlers import register_handlers
from i18n import t

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("thettoolsbot")

ptb_app: Application | None = None


async def _reminder_worker(app_instance: Application) -> None:
    while True:
        try:
            due = db.get_due_reminders(int(time.time()))
            for item in due:
                lang = db.get_user_lang(item["chat_id"]) or "en"
                try:
                    await app_instance.bot.send_message(
                        chat_id=item["chat_id"],
                        text=t(lang, "remind_fired", note=html.escape(item["text"], quote=False)),
                        parse_mode=ParseMode.HTML,
                    )
                except Exception as exc:
                    logger.warning("Failed to send reminder %s: %s", item["id"], exc)
        except Exception as exc:
            logger.warning("Reminder worker error: %s", exc)
        await asyncio.sleep(10)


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
            BotCommand("merge", "Combine photos/PDFs into one PDF"),
            BotCommand("sticker", "Add a photo to your Telegram sticker pack"),
            BotCommand("convert", "Convert & compress images"),
            BotCommand("remind", "Set a reminder (e.g. /remind 30m check oven)"),
            BotCommand("tr", "Translate text (e.g. /tr fa hello)"),
            BotCommand("sum", "Summarize text or an article URL"),
            BotCommand("newmail", "Create a disposable temp-mail"),
            BotCommand("inbox", "Check temp-mail inbox & OTPs"),
            BotCommand("qr", "Generate a QR code"),
            BotCommand("clean", "Unshorten & strip link trackers"),
            BotCommand("pass", "Generate an auto-deleting password"),
            BotCommand("secret", "Create a burn-after-reading note"),
            BotCommand("rate", "Convert fiat & crypto currencies"),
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

    reminder_task = asyncio.create_task(_reminder_worker(ptb_app))

    yield

    reminder_task.cancel()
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
