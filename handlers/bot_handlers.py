"""Telegram command, callback, message, and inline handlers for TheTtoolsBot."""

import asyncio
import html
from io import BytesIO
import json
import time
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputSticker,
    InputTextMessageContent,
    Update,
)
from telegram.constants import ParseMode
from telegram.error import BadRequest
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    InlineQueryHandler,
    MessageHandler,
    filters,
)

import config
import db
from i18n import LANG_LABELS, SUPPORTED_LANGS, t
from services import (
    ai_tools,
    dev_tools,
    media_tools,
    osint_web,
    pdf_tools,
    privacy,
    qr,
    rates,
    reminders,
    tempmail,
)


def _esc(text: str) -> str:
    return html.escape(str(text), quote=False)


def _lang(chat_id: int) -> str:
    return db.get_user_lang(chat_id) or "en"


def _language_picker_keyboard(back_to_settings: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(LANG_LABELS["en"], callback_data="set_lang:en"),
            InlineKeyboardButton(LANG_LABELS["fa"], callback_data="set_lang:fa"),
        ],
        [
            InlineKeyboardButton(LANG_LABELS["ru"], callback_data="set_lang:ru"),
            InlineKeyboardButton(LANG_LABELS["es"], callback_data="set_lang:es"),
        ],
    ]
    if back_to_settings:
        rows.append([InlineKeyboardButton("⬅️", callback_data="menu_settings")])
    return InlineKeyboardMarkup(rows)


def _main_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(t(lang, "btn_merge"), callback_data="menu_merge"),
                InlineKeyboardButton(t(lang, "btn_sticker"), callback_data="menu_sticker"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_imgconv"), callback_data="menu_imgconv"),
                InlineKeyboardButton(t(lang, "btn_remind"), callback_data="menu_remind"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_translate"), callback_data="menu_translate"),
                InlineKeyboardButton(t(lang, "btn_summarize"), callback_data="menu_summarize"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_mail"), callback_data="menu_mail"),
                InlineKeyboardButton(t(lang, "btn_qr"), callback_data="menu_qr"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_more_tools"), callback_data="menu_more"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_settings"), callback_data="menu_settings"),
                InlineKeyboardButton(t(lang, "btn_help"), callback_data="menu_help"),
            ],
        ]
    )


def _more_tools_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(t(lang, "btn_clean"), callback_data="menu_clean"),
                InlineKeyboardButton(t(lang, "btn_pass"), callback_data="menu_pass"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_secret"), callback_data="menu_secret"),
                InlineKeyboardButton(t(lang, "btn_rate"), callback_data="menu_rate"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_recon"), callback_data="menu_recon"),
                InlineKeyboardButton(t(lang, "btn_ssl"), callback_data="menu_ssl"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_emailcheck"), callback_data="menu_emailcheck"),
                InlineKeyboardButton(t(lang, "btn_devtools"), callback_data="menu_devtools"),
            ],
            [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")],
        ]
    )


def _merge_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(t(lang, "merge_done_btn"), callback_data="merge_done"),
                InlineKeyboardButton(t(lang, "merge_clear_btn"), callback_data="merge_clear"),
            ],
            [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")],
        ]
    )


def _mail_keyboard(lang: str, has_active: bool = True) -> InlineKeyboardMarkup:
    rows = []
    if has_active:
        rows.append(
            [
                InlineKeyboardButton(t(lang, "btn_check_inbox"), callback_data="mail_check"),
                InlineKeyboardButton(t(lang, "btn_burn_inbox"), callback_data="mail_burn"),
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(t(lang, "btn_new_random"), callback_data="mail_new"),
            InlineKeyboardButton(t(lang, "btn_custom_prefix"), callback_data="mail_custom"),
        ]
    )
    rows.append(
        [
            InlineKeyboardButton(t(lang, "btn_switch_inbox"), callback_data="mail_list"),
            InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home"),
        ]
    )
    return InlineKeyboardMarkup(rows)


def _devtools_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(t(lang, "btn_hash"), callback_data="dev_hash"),
                InlineKeyboardButton(t(lang, "btn_jwt"), callback_data="dev_jwt"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_b64_enc"), callback_data="dev_b64_enc"),
                InlineKeyboardButton(t(lang, "btn_b64_dec"), callback_data="dev_b64_dec"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_pdf"), callback_data="dev_pdf"),
                InlineKeyboardButton(t(lang, "btn_exif"), callback_data="menu_exif"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_forward_info"), callback_data="dev_forward"),
                InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home"),
            ],
        ]
    )


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    db.set_user_mode(chat_id, "")
    db.increment_stat("start_commands")

    if context.args and context.args[0].startswith("sec_"):
        token = context.args[0][4:]
        lang = _lang(chat_id)
        db.increment_stat("secrets_opened")
        content = db.consume_secret_note(token)
        if content is not None:
            await update.message.reply_text(
                t(lang, "secret_opened", content=_esc(content)),
                parse_mode=ParseMode.HTML,
            )
        else:
            await update.message.reply_text(t(lang, "secret_missing"), parse_mode=ParseMode.HTML)
        return

    saved_lang = db.get_user_lang(chat_id)
    if not saved_lang:
        if update.message:
            await update.message.reply_text(
                t("en", "choose_lang"),
                parse_mode=ParseMode.HTML,
                reply_markup=_language_picker_keyboard(back_to_settings=False),
            )
        return

    if update.message:
        await update.message.reply_text(
            t(saved_lang, "main_menu"),
            parse_mode=ParseMode.HTML,
            reply_markup=_main_menu_keyboard(saved_lang),
        )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang(update.effective_chat.id)
    await update.message.reply_text(
        t(lang, "help_text"),
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def merge_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    pdf_tools.clear_merge_items(chat_id)
    db.set_user_mode(chat_id, "await_merge")
    await update.message.reply_text(
        t(lang, "merge_start"),
        parse_mode=ParseMode.HTML,
        reply_markup=_merge_keyboard(lang),
    )


async def sticker_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    db.set_user_mode(chat_id, "await_sticker")
    await update.message.reply_text(t(lang, "sticker_ask"), parse_mode=ParseMode.HTML)


async def convert_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    await update.message.reply_text(
        t(lang, "imgconv_menu"),
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("JPG (Compressed)", callback_data="imgfmt:JPEG"),
                    InlineKeyboardButton("PNG", callback_data="imgfmt:PNG"),
                    InlineKeyboardButton("WEBP", callback_data="imgfmt:WEBP"),
                ],
                [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")],
            ]
        ),
    )


async def _handle_remind(chat_id: int, reply_fn, raw_text: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("reminders_created")
    try:
        delay_sec, note = reminders.parse_reminder(raw_text)
    except Exception as exc:
        await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return
    db.add_reminder(chat_id, note, int(time.time()) + delay_sec)
    await reply_fn(
        t(lang, "remind_set", delay=reminders.format_duration(delay_sec), note=_esc(note)),
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def remind_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_remind")
        await update.message.reply_text(t(lang, "remind_ask"), parse_mode=ParseMode.HTML)
        return
    await _handle_remind(chat_id, update.message.reply_text, " ".join(context.args))


async def _handle_translate(chat_id: int, reply_fn, target_lang: str, text: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("translations")
    try:
        translated = await ai_tools.translate_text(text, target_lang)
    except Exception as exc:
        await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return
    await reply_fn(
        t(lang, "tr_result", lang=_esc(target_lang.upper()), text=_esc(translated[:3500])),
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def tr_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_tr")
        await update.message.reply_text(
            t(lang, "tr_ask", lang=LANG_LABELS.get(lang, lang)),
            parse_mode=ParseMode.HTML,
        )
        return
    first = context.args[0].lower()
    if len(context.args) >= 2 and first in ai_tools.LANG_NAMES:
        await _handle_translate(chat_id, update.message.reply_text, first, " ".join(context.args[1:]))
    else:
        await _handle_translate(chat_id, update.message.reply_text, lang, " ".join(context.args))


async def _handle_summarize(chat_id: int, reply_fn, content: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("summaries")
    try:
        summary = await ai_tools.summarize_input(content, output_lang=lang)
    except Exception as exc:
        await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return
    await reply_fn(
        t(lang, "sum_result", text=_esc(summary[:3500])),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def sum_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_sum")
        await update.message.reply_text(t(lang, "sum_ask"), parse_mode=ParseMode.HTML)
        return
    await _handle_summarize(chat_id, update.message.reply_text, " ".join(context.args))


async def _add_to_sticker_pack(bot, user_id: int, chat_id: int, reply_fn, image_bytes: bytes) -> None:
    lang = _lang(chat_id)
    db.increment_stat("stickers_created")
    png_bytes = media_tools.prepare_sticker_png(image_bytes)
    bot_username = bot.username or "tahatoolsbot"
    pack_name = f"ttools_{user_id}_by_{bot_username}"
    sticker = InputSticker(sticker=png_bytes, emoji_list=["✨"], format="static")

    try:
        await bot.add_sticker_to_set(user_id=user_id, name=pack_name, sticker=sticker)
    except BadRequest as exc:
        if "STICKERSET_INVALID" in str(exc).upper() or "not found" in str(exc).lower():
            await bot.create_new_sticker_set(
                user_id=user_id,
                name=pack_name,
                title=f"TheTtools Pack",
                stickers=[sticker],
            )
        else:
            await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
            return

    pack_link = f"https://t.me/addstickers/{pack_name}"
    await reply_fn(
        t(lang, "sticker_done", link=pack_link),
        parse_mode=ParseMode.HTML,
    )


async def _send_new_mail(chat_id: int, reply_fn, prefix: str | None = None) -> None:
    lang = _lang(chat_id)
    db.increment_stat("tempmail_created")
    try:
        inbox = await tempmail.create_inbox(prefix)
    except Exception as exc:
        await reply_fn(t(lang, "mail_err_create", err=_esc(exc)), parse_mode=ParseMode.HTML)
        return

    db.save_mail_account(
        chat_id,
        inbox["address"],
        inbox["password"],
        inbox["token"],
        inbox["account_id"],
    )
    await reply_fn(
        t(lang, "mail_ready", addr=_esc(inbox["address"])),
        parse_mode=ParseMode.HTML,
        reply_markup=_mail_keyboard(lang, has_active=True),
    )


async def newmail_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    prefix = context.args[0] if context.args else None
    await _send_new_mail(update.effective_chat.id, update.message.reply_text, prefix)


async def _check_inbox(chat_id: int, reply_fn) -> None:
    lang = _lang(chat_id)
    active = db.get_active_mail(chat_id)
    if not active:
        await reply_fn(t(lang, "mail_none_active"), reply_markup=_mail_keyboard(lang, has_active=False))
        return

    db.increment_stat("tempmail_checked")
    try:
        messages = await tempmail.fetch_messages(active["token"])
    except Exception as exc:
        await reply_fn(
            t(lang, "mail_err_fetch", addr=_esc(active["address"]), err=_esc(exc)),
            parse_mode=ParseMode.HTML,
            reply_markup=_mail_keyboard(lang, has_active=True),
        )
        return

    if not messages:
        await reply_fn(
            t(lang, "mail_empty", addr=_esc(active["address"])),
            parse_mode=ParseMode.HTML,
            reply_markup=_mail_keyboard(lang, has_active=True),
        )
        return

    lines = [t(lang, "mail_inbox_header", addr=_esc(active["address"]), count=len(messages))]
    buttons = []
    for idx, msg in enumerate(messages[:5], start=1):
        sender = msg.get("from", {}).get("address", "unknown")
        subject = msg.get("subject", "(No subject)")
        intro = msg.get("intro", "")
        codes, links = tempmail.extract_otps_and_links(f"{subject}\n{intro}")
        lines.append(f"<b>{idx}. {_esc(subject)}</b>")
        lines.append(f"From: <code>{_esc(sender)}</code>")
        if codes:
            lines.append("🔑 OTP: " + ", ".join(f"<code>{_esc(c)}</code>" for c in codes))
        if links:
            lines.append(f"🔗 Link: {_esc(links[0])}")
        elif intro:
            lines.append(f"<i>{_esc(intro[:140])}</i>")
        lines.append("")
        buttons.append(
            [
                InlineKeyboardButton(
                    t(lang, "mail_read_btn", idx=idx, subj=subject[:20]),
                    callback_data=f"mail_read:{msg['id']}",
                )
            ]
        )

    buttons.append(
        [
            InlineKeyboardButton(t(lang, "btn_refresh"), callback_data="mail_check"),
            InlineKeyboardButton(t(lang, "btn_burn"), callback_data="mail_burn"),
            InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home"),
        ]
    )
    await reply_fn(
        "\n".join(lines),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def inbox_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _check_inbox(update.effective_chat.id, update.message.reply_text)


async def _burn_inbox(chat_id: int, reply_fn) -> None:
    lang = _lang(chat_id)
    burned = db.burn_active_mail(chat_id)
    if not burned:
        await reply_fn(t(lang, "mail_none_burn"), reply_markup=_mail_keyboard(lang, has_active=False))
        return
    try:
        await tempmail.delete_account(burned["token"], burned["account_id"])
    except Exception:
        pass
    await reply_fn(
        t(lang, "mail_burned", addr=_esc(burned["address"])),
        parse_mode=ParseMode.HTML,
        reply_markup=_mail_keyboard(lang, has_active=False),
    )


async def burn_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _burn_inbox(update.effective_chat.id, update.message.reply_text)


async def _send_qr(reply_photo_fn, payload: str, caption: str) -> None:
    db.increment_stat("qr_generated")
    png_bytes = qr.generate_qr_png(payload)
    bio = BytesIO(png_bytes)
    bio.name = "qrcode.png"
    await reply_photo_fn(photo=bio, caption=caption, parse_mode=ParseMode.HTML)


async def qr_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_qr")
        await update.message.reply_text(t(lang, "qr_ask_text"))
        return
    payload = " ".join(context.args)
    await _send_qr(
        update.message.reply_photo,
        payload,
        t(lang, "qr_caption", payload=_esc(payload[:300])),
    )


async def wifi_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_wifi")
        await update.message.reply_text(t(lang, "wifi_ask"), parse_mode=ParseMode.HTML)
        return
    ssid = context.args[0]
    password = " ".join(context.args[1:]) if len(context.args) > 1 else ""
    payload = qr.build_wifi_payload(ssid, password)
    await _send_qr(
        update.message.reply_photo,
        payload,
        t(lang, "wifi_caption", ssid=_esc(ssid)),
    )


async def _run_clean_url(chat_id: int, reply_fn, raw_url: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("links_cleaned")
    try:
        res = await privacy.clean_url(raw_url)
    except Exception as exc:
        await reply_fn(t(lang, "clean_err", err=_esc(exc)), parse_mode=ParseMode.HTML)
        return

    removed = ", ".join(res["removed_params"]) if res["removed_params"] else t(lang, "clean_none")
    text = t(
        lang,
        "clean_result",
        cleaned=_esc(res["cleaned"]),
        hops=res["hops"],
        removed=_esc(removed),
    )
    kb = [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
    if len(res["cleaned"].encode("utf-8")) <= 55:
        kb.insert(
            0,
            [InlineKeyboardButton(t(lang, "btn_make_qr"), callback_data=f"make_qr:{res['cleaned']}")],
        )
    await reply_fn(
        text,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(kb),
    )


async def clean_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_clean")
        await update.message.reply_text(t(lang, "clean_ask"))
        return
    await _run_clean_url(chat_id, update.message.reply_text, context.args[0])


async def _delete_later(bot, chat_id: int, message_id: int, delay: int = 60) -> None:
    await asyncio.sleep(delay)
    try:
        await bot.delete_message(chat_id=chat_id, message_id=message_id)
    except Exception:
        pass


async def _send_password(bot, chat_id: int, reply_fn, length: int = 16) -> None:
    lang = _lang(chat_id)
    db.increment_stat("passwords_generated")
    pw = privacy.generate_password(length)
    phrase = privacy.generate_passphrase(4)
    msg = await reply_fn(
        t(
            lang,
            "pass_result",
            length=max(8, min(length, 64)),
            pw=_esc(pw),
            phrase=_esc(phrase),
        ),
        parse_mode=ParseMode.HTML,
    )
    asyncio.create_task(_delete_later(bot, chat_id, msg.message_id, 60))


async def pass_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    length = 16
    if context.args:
        try:
            length = int(context.args[0])
        except ValueError:
            pass
    await _send_password(context.bot, update.effective_chat.id, update.message.reply_text, length)


async def _create_secret(bot, chat_id: int, reply_fn, content: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("secrets_created")
    token = db.create_secret_note(chat_id, content)
    bot_username = bot.username or "tahatoolsbot"
    link = f"https://t.me/{bot_username}?start=sec_{token}"
    await reply_fn(
        t(lang, "secret_created", link=_esc(link)),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def secret_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_secret")
        await update.message.reply_text(t(lang, "secret_ask"), parse_mode=ParseMode.HTML)
        return
    await _create_secret(context.bot, chat_id, update.message.reply_text, " ".join(context.args))


async def _run_rate(chat_id: int, reply_fn, query_text: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("rate_queries")
    try:
        res = await rates.convert_currency(query_text)
    except Exception as exc:
        await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return

    val = res["result"]
    formatted = f"{val:,.6f}".rstrip("0").rstrip(".") if val < 1 else f"{val:,.2f}"
    await reply_fn(
        t(lang, "rate_result", amount=res["amount"], src=res["from"], result=formatted, dst=res["to"]),
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def rate_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_rate")
        await update.message.reply_text(t(lang, "rate_ask"), parse_mode=ParseMode.HTML)
        return
    await _run_rate(chat_id, update.message.reply_text, " ".join(context.args))


async def _run_recon(chat_id: int, reply_fn, target: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("recon_queries")
    try:
        info = await osint_web.recon_target(target)
    except Exception as exc:
        await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return

    lines = [f"🌐 <b>Recon:</b> <code>{_esc(info['target'])}</code>\n"]
    if info["dns"]:
        lines.append("<b>DNS Records</b>")
        for rtype, vals in info["dns"].items():
            lines.append(f"• <b>{rtype}:</b> <code>{_esc(', '.join(vals[:3]))}</code>")
        lines.append("")

    if info["geo"]:
        g = info["geo"]
        loc = ", ".join(p for p in [g.get("city"), g.get("regionName"), g.get("country")] if p)
        lines.append("<b>IP / Network</b>")
        lines.append(f"• IP: <code>{_esc(g.get('query', ''))}</code>")
        if loc:
            lines.append(f"• Location: {_esc(loc)}")
        if g.get("isp"):
            lines.append(f"• ISP: {_esc(g['isp'])}")
        if g.get("as"):
            lines.append(f"• ASN: <code>{_esc(g['as'])}</code>")
        lines.append("")

    if info["headers"]:
        lines.append(f"<b>HTTPS Headers</b> (HTTP {info.get('http_status', '')})")
        for k, v in info["headers"].items():
            lines.append(f"• <code>{_esc(k)}</code>: {_esc(v[:80])}")

    if len(lines) == 1:
        lines.append(t(lang, "recon_none"))

    await reply_fn(
        "\n".join(lines),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def recon_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_recon")
        await update.message.reply_text(t(lang, "recon_ask"), parse_mode=ParseMode.HTML)
        return
    await _run_recon(chat_id, update.message.reply_text, context.args[0])


async def _run_ssl(chat_id: int, reply_fn, domain: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("ssl_queries")
    try:
        info = await osint_web.inspect_ssl(domain)
    except Exception as exc:
        await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return

    c = info["cert"]
    days = f"{c['days_left']} days" if c["days_left"] is not None else "N/A"
    lines = [
        f"🔒 <b>SSL &amp; Subdomains:</b> <code>{_esc(info['domain'])}</code>\n",
        f"• <b>Issuer:</b> {_esc(c['issuer'])}",
        f"• <b>Common Name:</b> <code>{_esc(c['subject'])}</code>",
        f"• <b>Expires:</b> {_esc(c['not_after'])} (<b>{days}</b>)",
    ]
    if c["sans"]:
        lines.append(f"• <b>SANs:</b> <code>{_esc(', '.join(c['sans'][:6]))}</code>")
    if info["subdomains"]:
        lines.append(f"\n<b>crt.sh Subdomains ({len(info['subdomains'])})</b>")
        lines.append("<code>" + _esc("\n".join(info["subdomains"])) + "</code>")

    await reply_fn(
        "\n".join(lines),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def ssl_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_ssl")
        await update.message.reply_text(t(lang, "ssl_ask"), parse_mode=ParseMode.HTML)
        return
    await _run_ssl(chat_id, update.message.reply_text, context.args[0])


async def _run_emailcheck(chat_id: int, reply_fn, target: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("emailcheck_queries")
    try:
        res = await osint_web.check_email_hygiene(target)
    except Exception as exc:
        await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return

    disp = "⚠️ YES (Disposable)" if res["disposable"] else "✅ No"
    mx = ", ".join(res["mx"][:3]) if res["mx"] else "❌ None"
    spf = res["spf"][0][:120] if res["spf"] else "❌ Missing"
    dmarc = res["dmarc"][0][:120] if res["dmarc"] else "❌ Missing"

    text = (
        f"📨 <b>Email Hygiene:</b> <code>{_esc(res['domain'])}</code>\n\n"
        f"• <b>Disposable Domain:</b> {disp}\n"
        f"• <b>MX Records:</b> <code>{_esc(mx)}</code>\n"
        f"• <b>SPF:</b> <code>{_esc(spf)}</code>\n"
        f"• <b>DMARC:</b> <code>{_esc(dmarc)}</code>"
    )
    await reply_fn(
        text,
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def emailcheck_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_emailcheck")
        await update.message.reply_text(t(lang, "emailcheck_ask"), parse_mode=ParseMode.HTML)
        return
    await _run_emailcheck(chat_id, update.message.reply_text, context.args[0])


async def _run_hash(chat_id: int, reply_fn, raw_text: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("hash_queries")
    h = dev_tools.hash_bytes(raw_text.encode("utf-8"))
    await reply_fn(
        t(lang, "hash_result", **h),
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def hash_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_hash")
        await update.message.reply_text(t(lang, "hash_ask"), parse_mode=ParseMode.HTML)
        return
    await _run_hash(chat_id, update.message.reply_text, " ".join(context.args))


async def _run_jwt(chat_id: int, reply_fn, token: str) -> None:
    lang = _lang(chat_id)
    db.increment_stat("jwt_queries")
    try:
        res = dev_tools.decode_jwt(token)
    except Exception as exc:
        await reply_fn(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return

    status = ""
    if res["expired"] is True:
        status = f"\n• <b>Expired:</b> ⚠️ YES ({res['exp_str']})"
    elif res["expired"] is False:
        status = f"\n• <b>Expires:</b> ✅ {res['exp_str']}"

    hdr = json.dumps(res["header"], indent=2, ensure_ascii=False)
    pay = json.dumps(res["payload"], indent=2, ensure_ascii=False)
    await reply_fn(
        f"🪪 <b>Decoded JWT</b>{status}\n\n"
        f"<b>Header</b>\n<code>{_esc(hdr[:800])}</code>\n\n"
        f"<b>Payload</b>\n<code>{_esc(pay[:2000])}</code>",
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
        ),
    )


async def jwt_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if not context.args:
        db.set_user_mode(chat_id, "await_jwt")
        await update.message.reply_text(t(lang, "jwt_ask"), parse_mode=ParseMode.HTML)
        return
    await _run_jwt(chat_id, update.message.reply_text, context.args[0])


async def b64_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    if len(context.args) < 2 or context.args[0].lower() not in {"enc", "dec"}:
        db.set_user_mode(chat_id, "await_b64_enc")
        await update.message.reply_text(t(lang, "b64_ask_enc"), parse_mode=ParseMode.HTML)
        return
    op = context.args[0].lower()
    val = " ".join(context.args[1:])
    try:
        out = dev_tools.b64_encode(val) if op == "enc" else dev_tools.b64_decode(val)
        await update.message.reply_text(f"<code>{_esc(out[:3500])}</code>", parse_mode=ParseMode.HTML)
    except Exception as exc:
        await update.message.reply_text(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang(update.effective_chat.id)
    if config.OWNER_CHAT_ID and update.effective_chat.id != config.OWNER_CHAT_ID:
        await update.message.reply_text(t(lang, "owner_only"))
        return
    stats = db.get_stats()
    lines = ["📊 <b>TheTtoolsBot Stats</b>\n"]
    for k, v in stats.items():
        lines.append(f"• <code>{_esc(k)}</code>: <b>{v}</b>")
    await update.message.reply_text("\n".join(lines), parse_mode=ParseMode.HTML)


async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    chat_id = query.message.chat_id
    lang = _lang(chat_id)

    if data.startswith("set_lang:"):
        chosen = data.split(":", 1)[1]
        if chosen in SUPPORTED_LANGS:
            db.set_user_lang(chat_id, chosen)
            lang = chosen
            await query.edit_message_text(
                t(lang, "lang_saved") + "\n\n" + t(lang, "main_menu"),
                parse_mode=ParseMode.HTML,
                reply_markup=_main_menu_keyboard(lang),
            )
    elif data == "menu_home":
        db.set_user_mode(chat_id, "")
        await query.edit_message_text(
            t(lang, "main_menu"),
            parse_mode=ParseMode.HTML,
            reply_markup=_main_menu_keyboard(lang),
        )
    elif data == "menu_more":
        await query.edit_message_text(
            t(lang, "more_tools_menu"),
            parse_mode=ParseMode.HTML,
            reply_markup=_more_tools_keyboard(lang),
        )
    elif data == "menu_merge":
        pdf_tools.clear_merge_items(chat_id)
        db.set_user_mode(chat_id, "await_merge")
        await query.message.reply_text(
            t(lang, "merge_start"),
            parse_mode=ParseMode.HTML,
            reply_markup=_merge_keyboard(lang),
        )
    elif data == "merge_clear":
        pdf_tools.clear_merge_items(chat_id)
        await query.message.reply_text(t(lang, "merge_empty"), reply_markup=_merge_keyboard(lang))
    elif data == "merge_done":
        db.set_user_mode(chat_id, "")
        items = pdf_tools.pop_merge_items(chat_id)
        if not items:
            await query.message.reply_text(t(lang, "merge_empty"))
            return
        db.increment_stat("pdfs_merged")
        try:
            merged_bytes = pdf_tools.merge_items_to_pdf(items)
        except Exception as exc:
            await query.message.reply_text(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
            return
        bio = BytesIO(merged_bytes)
        bio.name = "merged_ttools.pdf"
        await query.message.reply_document(
            document=bio,
            caption=t(lang, "merge_built", count=len(items)),
            parse_mode=ParseMode.HTML,
        )
    elif data == "menu_sticker":
        db.set_user_mode(chat_id, "await_sticker")
        await query.message.reply_text(t(lang, "sticker_ask"), parse_mode=ParseMode.HTML)
    elif data == "menu_imgconv":
        await query.edit_message_text(
            t(lang, "imgconv_menu"),
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton("JPG (Compressed)", callback_data="imgfmt:JPEG"),
                        InlineKeyboardButton("PNG", callback_data="imgfmt:PNG"),
                        InlineKeyboardButton("WEBP", callback_data="imgfmt:WEBP"),
                    ],
                    [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")],
                ]
            ),
        )
    elif data.startswith("imgfmt:"):
        fmt = data.split(":", 1)[1]
        db.set_user_mode(chat_id, f"await_imgconv:{fmt}")
        await query.message.reply_text(t(lang, "imgconv_ask", fmt=fmt), parse_mode=ParseMode.HTML)
    elif data == "menu_remind":
        db.set_user_mode(chat_id, "await_remind")
        await query.message.reply_text(t(lang, "remind_ask"), parse_mode=ParseMode.HTML)
    elif data == "menu_translate":
        db.set_user_mode(chat_id, "await_tr")
        await query.message.reply_text(
            t(lang, "tr_ask", lang=LANG_LABELS.get(lang, lang)),
            parse_mode=ParseMode.HTML,
        )
    elif data == "menu_summarize":
        db.set_user_mode(chat_id, "await_sum")
        await query.message.reply_text(t(lang, "sum_ask"), parse_mode=ParseMode.HTML)
    elif data == "menu_settings":
        await query.edit_message_text(
            t(lang, "settings_title", lang_label=LANG_LABELS.get(lang, lang)),
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(
                [
                    [InlineKeyboardButton(t(lang, "btn_change_lang"), callback_data="settings_lang")],
                    [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")],
                ]
            ),
        )
    elif data == "settings_lang":
        await query.edit_message_text(
            t(lang, "choose_lang"),
            parse_mode=ParseMode.HTML,
            reply_markup=_language_picker_keyboard(back_to_settings=True),
        )
    elif data == "menu_mail":
        active = db.get_active_mail(chat_id)
        if active:
            await query.edit_message_text(
                t(lang, "mail_menu_active", addr=_esc(active["address"])),
                parse_mode=ParseMode.HTML,
                reply_markup=_mail_keyboard(lang, has_active=True),
            )
        else:
            await query.edit_message_text(
                t(lang, "mail_menu_empty"),
                parse_mode=ParseMode.HTML,
                reply_markup=_mail_keyboard(lang, has_active=False),
            )
    elif data == "mail_new":
        await _send_new_mail(chat_id, query.message.reply_text)
    elif data == "mail_custom":
        db.set_user_mode(chat_id, "await_mail_prefix")
        await query.message.reply_text(t(lang, "mail_ask_prefix"), parse_mode=ParseMode.HTML)
    elif data == "mail_check":
        await _check_inbox(chat_id, query.message.reply_text)
    elif data == "mail_burn":
        await _burn_inbox(chat_id, query.message.reply_text)
    elif data == "mail_list":
        mails = db.list_user_mails(chat_id)
        if not mails:
            await query.message.reply_text(
                t(lang, "mail_no_saved"),
                reply_markup=_mail_keyboard(lang, has_active=False),
            )
            return
        kb = [
            [
                InlineKeyboardButton(
                    ("✅ " if m["is_active"] else "") + m["address"],
                    callback_data=f"mail_switch:{m['id']}",
                )
            ]
            for m in mails
        ]
        kb.append([InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")])
        await query.message.reply_text(
            t(lang, "mail_select"),
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(kb),
        )
    elif data.startswith("mail_switch:"):
        mail_id = int(data.split(":", 1)[1])
        switched = db.switch_active_mail(chat_id, mail_id)
        if not switched:
            await query.message.reply_text(t(lang, "mail_not_found"))
            return
        await query.message.reply_text(
            t(lang, "mail_switched", addr=_esc(switched["address"])),
            parse_mode=ParseMode.HTML,
            reply_markup=_mail_keyboard(lang, has_active=True),
        )
    elif data.startswith("mail_read:"):
        msg_id = data.split(":", 1)[1]
        active = db.get_active_mail(chat_id)
        if not active:
            await query.message.reply_text(t(lang, "mail_none_active"))
            return
        try:
            detail = await tempmail.fetch_message_detail(active["token"], msg_id)
            body = detail.get("text") or tempmail.strip_html("\n".join(detail.get("html", [])))
            codes, links = tempmail.extract_otps_and_links(body)
            header = (
                f"📨 <b>{_esc(detail.get('subject', '(No subject)'))}</b>\n"
                f"From: <code>{_esc(detail.get('from', {}).get('address', 'unknown'))}</code>\n\n"
            )
            if codes:
                header += "🔑 <b>OTP:</b> " + ", ".join(f"<code>{_esc(c)}</code>" for c in codes) + "\n\n"
            if links:
                header += "🔗 <b>Link:</b> " + _esc(links[0]) + "\n\n"
            snippet = _esc(body[:2800]) if body else "<i>(Empty)</i>"
            await query.message.reply_text(
                header + snippet,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
        except Exception as exc:
            await query.message.reply_text(t(lang, "mail_err_load", err=_esc(exc)))
    elif data == "menu_qr":
        await query.edit_message_text(
            t(lang, "qr_menu"),
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(t(lang, "btn_qr_text"), callback_data="qr_text"),
                        InlineKeyboardButton(t(lang, "btn_qr_wifi"), callback_data="qr_wifi"),
                    ],
                    [InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")],
                ]
            ),
        )
    elif data == "qr_text":
        db.set_user_mode(chat_id, "await_qr")
        await query.message.reply_text(t(lang, "qr_ask_text"))
    elif data == "qr_wifi":
        db.set_user_mode(chat_id, "await_wifi")
        await query.message.reply_text(t(lang, "wifi_ask"), parse_mode=ParseMode.HTML)
    elif data.startswith("make_qr:"):
        payload = data.split(":", 1)[1]
        await _send_qr(
            query.message.reply_photo,
            payload,
            t(lang, "qr_caption", payload=_esc(payload)),
        )
    elif data == "menu_clean":
        db.set_user_mode(chat_id, "await_clean")
        await query.message.reply_text(t(lang, "clean_ask"))
    elif data == "menu_pass":
        await _send_password(context.bot, chat_id, query.message.reply_text, 16)
    elif data == "menu_secret":
        db.set_user_mode(chat_id, "await_secret")
        await query.message.reply_text(t(lang, "secret_ask"), parse_mode=ParseMode.HTML)
    elif data == "menu_rate":
        db.set_user_mode(chat_id, "await_rate")
        await query.message.reply_text(t(lang, "rate_ask"), parse_mode=ParseMode.HTML)
    elif data == "menu_recon":
        db.set_user_mode(chat_id, "await_recon")
        await query.message.reply_text(t(lang, "recon_ask"), parse_mode=ParseMode.HTML)
    elif data == "menu_ssl":
        db.set_user_mode(chat_id, "await_ssl")
        await query.message.reply_text(t(lang, "ssl_ask"), parse_mode=ParseMode.HTML)
    elif data == "menu_emailcheck":
        db.set_user_mode(chat_id, "await_emailcheck")
        await query.message.reply_text(t(lang, "emailcheck_ask"), parse_mode=ParseMode.HTML)
    elif data == "menu_devtools":
        await query.edit_message_text(
            t(lang, "devtools_menu"),
            parse_mode=ParseMode.HTML,
            reply_markup=_devtools_keyboard(lang),
        )
    elif data == "dev_hash":
        db.set_user_mode(chat_id, "await_hash")
        await query.message.reply_text(t(lang, "hash_ask"), parse_mode=ParseMode.HTML)
    elif data == "dev_jwt":
        db.set_user_mode(chat_id, "await_jwt")
        await query.message.reply_text(t(lang, "jwt_ask"), parse_mode=ParseMode.HTML)
    elif data == "dev_b64_enc":
        db.set_user_mode(chat_id, "await_b64_enc")
        await query.message.reply_text(t(lang, "b64_ask_enc"), parse_mode=ParseMode.HTML)
    elif data == "dev_b64_dec":
        db.set_user_mode(chat_id, "await_b64_dec")
        await query.message.reply_text(t(lang, "b64_ask_dec"), parse_mode=ParseMode.HTML)
    elif data == "dev_pdf":
        await query.message.reply_text(t(lang, "pdf_info"), parse_mode=ParseMode.HTML)
    elif data == "dev_forward":
        await query.message.reply_text(t(lang, "forward_info_prompt"), parse_mode=ParseMode.HTML)
    elif data == "menu_exif":
        await query.message.reply_text(t(lang, "exif_info"), parse_mode=ParseMode.HTML)
    elif data == "menu_help":
        await query.edit_message_text(
            t(lang, "help_text"),
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton(t(lang, "btn_home"), callback_data="menu_home")]]
            ),
        )


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    text = update.message.text.strip()
    mode = db.get_user_mode(chat_id)
    db.set_user_mode(chat_id, "")

    if mode == "await_mail_prefix":
        await _send_new_mail(chat_id, update.message.reply_text, prefix=text)
    elif mode == "await_qr":
        await _send_qr(update.message.reply_photo, text, t(lang, "qr_caption", payload=_esc(text[:300])))
    elif mode == "await_wifi":
        parts = text.split(maxsplit=1)
        ssid = parts[0]
        password = parts[1] if len(parts) > 1 else ""
        payload = qr.build_wifi_payload(ssid, password)
        await _send_qr(update.message.reply_photo, payload, t(lang, "wifi_caption", ssid=_esc(ssid)))
    elif mode == "await_clean":
        await _run_clean_url(chat_id, update.message.reply_text, text)
    elif mode == "await_secret":
        await _create_secret(context.bot, chat_id, update.message.reply_text, text)
    elif mode == "await_rate":
        await _run_rate(chat_id, update.message.reply_text, text)
    elif mode == "await_remind":
        await _handle_remind(chat_id, update.message.reply_text, text)
    elif mode == "await_tr":
        await _handle_translate(chat_id, update.message.reply_text, lang, text)
    elif mode == "await_sum":
        await _handle_summarize(chat_id, update.message.reply_text, text)
    elif mode == "await_recon":
        await _run_recon(chat_id, update.message.reply_text, text)
    elif mode == "await_ssl":
        await _run_ssl(chat_id, update.message.reply_text, text)
    elif mode == "await_emailcheck":
        await _run_emailcheck(chat_id, update.message.reply_text, text)
    elif mode == "await_hash":
        await _run_hash(chat_id, update.message.reply_text, text)
    elif mode == "await_jwt":
        await _run_jwt(chat_id, update.message.reply_text, text)
    elif mode == "await_b64_enc":
        await update.message.reply_text(f"<code>{_esc(dev_tools.b64_encode(text)[:3500])}</code>", parse_mode=ParseMode.HTML)
    elif mode == "await_b64_dec":
        try:
            decoded = dev_tools.b64_decode(text)
            await update.message.reply_text(f"<code>{_esc(decoded[:3500])}</code>", parse_mode=ParseMode.HTML)
        except Exception as exc:
            await update.message.reply_text(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
    elif text.startswith(("http://", "https://")):
        await _run_clean_url(chat_id, update.message.reply_text, text)
    else:
        await update.message.reply_text(t(lang, "fallback_text"), reply_markup=_main_menu_keyboard(lang))


async def _send_converted_image(reply_doc_fn, lang: str, raw: bytes, fmt: str) -> None:
    db.increment_stat("images_converted")
    out_bytes, orig_size, new_size, ext = media_tools.convert_and_compress_image(raw, target_fmt=fmt)
    bio = BytesIO(out_bytes)
    bio.name = f"converted.{ext}"
    await reply_doc_fn(
        document=bio,
        caption=t(
            lang,
            "imgconv_done",
            fmt=fmt,
            orig=round(orig_size / 1024, 1),
            new=round(new_size / 1024, 1),
        ),
        parse_mode=ParseMode.HTML,
    )


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.photo:
        return
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    mode = db.get_user_mode(chat_id)

    photo = update.message.photo[-1]
    tg_file = await photo.get_file()
    raw = bytes(await tg_file.download_as_bytearray())

    if mode == "await_merge":
        try:
            count = pdf_tools.add_merge_item(chat_id, "image", raw)
            await update.message.reply_text(
                t(lang, "merge_added", count=count),
                parse_mode=ParseMode.HTML,
                reply_markup=_merge_keyboard(lang),
            )
        except Exception as exc:
            await update.message.reply_text(f"❌ {_esc(exc)}")
        return

    if mode == "await_sticker":
        db.set_user_mode(chat_id, "")
        await _add_to_sticker_pack(context.bot, update.effective_user.id, chat_id, update.message.reply_text, raw)
        return

    if mode.startswith("await_imgconv:"):
        fmt = mode.split(":", 1)[1]
        db.set_user_mode(chat_id, "")
        await _send_converted_image(update.message.reply_document, lang, raw, fmt)
        return

    db.increment_stat("qr_scanned")
    decoded = qr.decode_qr_from_bytes(raw)
    if not decoded:
        await update.message.reply_text(t(lang, "photo_no_qr"), parse_mode=ParseMode.HTML)
        return

    lines = [t(lang, "photo_qr_title")]
    for item in decoded[:3]:
        lines.append(f"<code>{_esc(item)}</code>")
        if item.startswith(("http://", "https://")):
            try:
                res = await privacy.clean_url(item)
                lines.append(f"🔗 <code>{_esc(res['cleaned'])}</code>")
            except Exception:
                pass
        lines.append("")

    await update.message.reply_text(
        "\n".join(lines),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


async def document_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.document:
        return
    chat_id = update.effective_chat.id
    lang = _lang(chat_id)
    mode = db.get_user_mode(chat_id)
    doc = update.message.document
    mime = (doc.mime_type or "").lower()
    fname = (doc.file_name or "file").lower()

    if doc.file_size and doc.file_size > 15 * 1024 * 1024:
        await update.message.reply_text(t(lang, "doc_too_large"))
        return

    is_pdf = mime == "application/pdf" or fname.endswith(".pdf")
    is_img = mime.startswith("image/")

    tg_file = await doc.get_file()
    raw = bytes(await tg_file.download_as_bytearray())

    if mode == "await_merge" and (is_pdf or is_img):
        try:
            count = pdf_tools.add_merge_item(chat_id, "pdf" if is_pdf else "image", raw)
            await update.message.reply_text(
                t(lang, "merge_added", count=count),
                parse_mode=ParseMode.HTML,
                reply_markup=_merge_keyboard(lang),
            )
        except Exception as exc:
            await update.message.reply_text(f"❌ {_esc(exc)}")
        return

    if mode == "await_sticker" and is_img:
        db.set_user_mode(chat_id, "")
        await _add_to_sticker_pack(context.bot, update.effective_user.id, chat_id, update.message.reply_text, raw)
        return

    if mode.startswith("await_imgconv:") and is_img:
        fmt = mode.split(":", 1)[1]
        db.set_user_mode(chat_id, "")
        await _send_converted_image(update.message.reply_document, lang, raw, fmt)
        return

    hashes = dev_tools.hash_bytes(raw)

    if is_pdf:
        db.increment_stat("pdf_processed")
        try:
            clean_pdf, removed = pdf_tools.strip_pdf_metadata(raw)
            extracted_text, page_count = pdf_tools.extract_pdf_text(raw, max_chars=2000)
        except Exception as exc:
            await update.message.reply_text(t(lang, "pdf_err", err=_esc(exc)), parse_mode=ParseMode.HTML)
            return

        tags_str = ", ".join(removed.keys()) if removed else t(lang, "doc_exif_none")
        bio = BytesIO(clean_pdf)
        bio.name = f"clean_{doc.file_name or 'document.pdf'}"
        await update.message.reply_document(
            document=bio,
            caption=t(
                lang,
                "pdf_done",
                pages=page_count,
                tags=_esc(tags_str[:200]),
                sha256=hashes["sha256"],
            ),
            parse_mode=ParseMode.HTML,
        )
        if extracted_text:
            await update.message.reply_text(
                f"📄 <b>Extracted Text Preview:</b>\n<code>{_esc(extracted_text[:2000])}</code>",
                parse_mode=ParseMode.HTML,
            )
        return

    if is_img:
        db.increment_stat("exif_stripped")
        decoded = qr.decode_qr_from_bytes(raw)
        clean_bytes, stripped_tags, ext = privacy.strip_exif_from_bytes(raw)

        bio = BytesIO(clean_bytes)
        bio.name = f"clean_image.{ext}"
        tag_summary = ", ".join(stripped_tags) if stripped_tags else t(lang, "doc_exif_none")
        caption = t(lang, "doc_exif_done", tags=_esc(tag_summary[:300]))
        caption += f"\nSHA-256: <code>{hashes['sha256']}</code>"
        if decoded:
            caption += t(lang, "doc_also_qr", qr=_esc(decoded[0][:200]))

        await update.message.reply_document(
            document=bio,
            caption=caption,
            parse_mode=ParseMode.HTML,
        )
        return

    db.increment_stat("hash_queries")
    await update.message.reply_text(t(lang, "hash_result", **hashes), parse_mode=ParseMode.HTML)


async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg:
        return
    lang = _lang(update.effective_chat.id)
    media = msg.voice or msg.video_note or msg.audio
    if not media:
        return

    db.increment_stat("voice_transcribed")
    tg_file = await media.get_file()
    raw = bytes(await tg_file.download_as_bytearray())
    mime = getattr(media, "mime_type", None) or ("video/mp4" if msg.video_note else "audio/ogg")

    try:
        transcript = await ai_tools.transcribe_audio(raw, mime_type=mime)
    except RuntimeError as exc:
        if "NO_AI_KEY" in str(exc):
            await msg.reply_text(t(lang, "voice_need_key"), parse_mode=ParseMode.HTML)
            return
        await msg.reply_text(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return
    except Exception as exc:
        await msg.reply_text(f"❌ {_esc(exc)}", parse_mode=ParseMode.HTML)
        return

    await msg.reply_text(
        t(lang, "voice_result", text=_esc(transcript[:3500])),
        parse_mode=ParseMode.HTML,
    )


async def inspect_forwarded_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg or not msg.forward_origin:
        return
    db.increment_stat("forward_inspected")
    origin = msg.forward_origin
    lines = ["🔎 <b>Forwarded Message Inspector</b>\n"]
    lines.append(f"• <b>Origin Type:</b> <code>{_esc(origin.type)}</code>")

    if hasattr(origin, "chat") and origin.chat:
        lines.append(f"• <b>Chat Title:</b> {_esc(origin.chat.title or '')}")
        lines.append(f"• <b>Chat ID:</b> <code>{origin.chat.id}</code>")
        if origin.chat.username:
            lines.append(f"• <b>Username:</b> @{_esc(origin.chat.username)}")
    if hasattr(origin, "sender_user") and origin.sender_user:
        u = origin.sender_user
        lines.append(f"• <b>User:</b> {_esc(u.full_name)} (<code>{u.id}</code>)")
        if u.username:
            lines.append(f"• <b>Username:</b> @{_esc(u.username)}")
    if hasattr(origin, "sender_user_name") and origin.sender_user_name:
        lines.append(f"• <b>Hidden User Name:</b> {_esc(origin.sender_user_name)}")
    if hasattr(origin, "message_id") and origin.message_id:
        lines.append(f"• <b>Original Msg ID:</b> <code>{origin.message_id}</code>")
    if origin.date:
        lines.append(f"• <b>Original Date:</b> <code>{origin.date.isoformat()}</code>")

    if msg.sticker:
        s = msg.sticker
        lines.append("\n<b>Sticker</b>")
        lines.append(f"• <b>file_id:</b> <code>{_esc(s.file_id)}</code>")
        if s.set_name:
            lines.append(f"• <b>Pack:</b> https://t.me/addstickers/{_esc(s.set_name)}")
    elif msg.document:
        d = msg.document
        lines.append("\n<b>Document</b>")
        lines.append(f"• <b>Name:</b> {_esc(d.file_name or 'N/A')}")
        lines.append(f"• <b>MIME:</b> <code>{_esc(d.mime_type or 'N/A')}</code>")
        lines.append(f"• <b>Size:</b> {d.file_size or 0} bytes")
        lines.append(f"• <b>file_id:</b> <code>{_esc(d.file_id)}</code>")
    elif msg.photo:
        p = msg.photo[-1]
        lines.append(f"\n<b>Photo</b> ({p.width}x{p.height})")
        lines.append(f"• <b>file_id:</b> <code>{_esc(p.file_id)}</code>")

    await msg.reply_text(
        "\n".join(lines),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


async def inline_query_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = (update.inline_query.query or "").strip()
    if not query:
        return

    results = []
    if query.startswith(("http://", "https://")):
        try:
            res = await privacy.clean_url(query, expand_redirects=False)
            results.append(
                InlineQueryResultArticle(
                    id="clean_link",
                    title="🧹 Send Cleaned Link",
                    description=res["cleaned"],
                    input_message_content=InputTextMessageContent(res["cleaned"]),
                )
            )
        except Exception:
            pass

    results.append(
        InlineQueryResultArticle(
            id="gen_pass",
            title="🔐 Insert Strong Password",
            description="Generate a 16-character random password",
            input_message_content=InputTextMessageContent(privacy.generate_password(16)),
        )
    )
    await update.inline_query.answer(results, cache_time=1)


def register_handlers(app: Application) -> None:
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("menu", start_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("merge", merge_cmd))
    app.add_handler(CommandHandler("sticker", sticker_cmd))
    app.add_handler(CommandHandler("convert", convert_cmd))
    app.add_handler(CommandHandler("remind", remind_cmd))
    app.add_handler(CommandHandler("tr", tr_cmd))
    app.add_handler(CommandHandler("sum", sum_cmd))
    app.add_handler(CommandHandler("newmail", newmail_cmd))
    app.add_handler(CommandHandler("inbox", inbox_cmd))
    app.add_handler(CommandHandler("burn", burn_cmd))
    app.add_handler(CommandHandler("qr", qr_cmd))
    app.add_handler(CommandHandler("wifi", wifi_cmd))
    app.add_handler(CommandHandler("clean", clean_cmd))
    app.add_handler(CommandHandler("pass", pass_cmd))
    app.add_handler(CommandHandler("secret", secret_cmd))
    app.add_handler(CommandHandler("rate", rate_cmd))
    app.add_handler(CommandHandler("recon", recon_cmd))
    app.add_handler(CommandHandler("ssl", ssl_cmd))
    app.add_handler(CommandHandler("emailcheck", emailcheck_cmd))
    app.add_handler(CommandHandler("hash", hash_cmd))
    app.add_handler(CommandHandler("jwt", jwt_cmd))
    app.add_handler(CommandHandler("b64", b64_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(InlineQueryHandler(inline_query_handler))
    app.add_handler(MessageHandler(filters.FORWARDED, inspect_forwarded_handler))
    app.add_handler(MessageHandler(filters.VOICE | filters.VIDEO_NOTE | filters.AUDIO, voice_handler))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    app.add_handler(MessageHandler(filters.Document.ALL, document_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
