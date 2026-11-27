"""Telegram command, callback, message, and inline handlers for TheTtoolsBot."""

import asyncio
import html
from io import BytesIO
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQueryResultArticle,
    InputTextMessageContent,
    Update,
)
from telegram.constants import ParseMode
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
from services import osint_web, privacy, qr, tempmail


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
                InlineKeyboardButton(t(lang, "btn_mail"), callback_data="menu_mail"),
                InlineKeyboardButton(t(lang, "btn_qr"), callback_data="menu_qr"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_clean"), callback_data="menu_clean"),
                InlineKeyboardButton(t(lang, "btn_pass"), callback_data="menu_pass"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_recon"), callback_data="menu_recon"),
                InlineKeyboardButton(t(lang, "btn_exif"), callback_data="menu_exif"),
            ],
            [
                InlineKeyboardButton(t(lang, "btn_settings"), callback_data="menu_settings"),
                InlineKeyboardButton(t(lang, "btn_help"), callback_data="menu_help"),
            ],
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


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    db.set_user_mode(chat_id, "")
    db.increment_stat("start_commands")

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


async def _send_new_mail(
    chat_id: int, reply_fn, prefix: str | None = None
) -> None:
    lang = _lang(chat_id)
    db.increment_stat("tempmail_created")
    try:
        inbox = await tempmail.create_inbox(prefix)
    except Exception as exc:
        await reply_fn(
            t(lang, "mail_err_create", err=_esc(exc)),
            parse_mode=ParseMode.HTML,
        )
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
        await reply_fn(
            t(lang, "mail_none_active"),
            reply_markup=_mail_keyboard(lang, has_active=False),
        )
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
        await reply_fn(
            t(lang, "mail_none_burn"),
            reply_markup=_mail_keyboard(lang, has_active=False),
        )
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
    await _send_password(
        context.bot, update.effective_chat.id, update.message.reply_text, length
    )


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
    elif data == "menu_recon":
        db.set_user_mode(chat_id, "await_recon")
        await query.message.reply_text(t(lang, "recon_ask"), parse_mode=ParseMode.HTML)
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
        await _send_qr(
            update.message.reply_photo,
            text,
            t(lang, "qr_caption", payload=_esc(text[:300])),
        )
    elif mode == "await_wifi":
        parts = text.split(maxsplit=1)
        ssid = parts[0]
        password = parts[1] if len(parts) > 1 else ""
        payload = qr.build_wifi_payload(ssid, password)
        await _send_qr(
            update.message.reply_photo,
            payload,
            t(lang, "wifi_caption", ssid=_esc(ssid)),
        )
    elif mode == "await_clean":
        await _run_clean_url(chat_id, update.message.reply_text, text)
    elif mode == "await_recon":
        await _run_recon(chat_id, update.message.reply_text, text)
    elif text.startswith(("http://", "https://")):
        await _run_clean_url(chat_id, update.message.reply_text, text)
    else:
        await update.message.reply_text(
            t(lang, "fallback_text"),
            reply_markup=_main_menu_keyboard(lang),
        )


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.photo:
        return
    lang = _lang(update.effective_chat.id)
    db.increment_stat("qr_scanned")
    photo = update.message.photo[-1]
    tg_file = await photo.get_file()
    raw = bytes(await tg_file.download_as_bytearray())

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
    lang = _lang(update.effective_chat.id)
    doc = update.message.document
    mime = (doc.mime_type or "").lower()
    if not mime.startswith("image/"):
        await update.message.reply_text(t(lang, "doc_not_image"))
        return

    if doc.file_size and doc.file_size > 15 * 1024 * 1024:
        await update.message.reply_text(t(lang, "doc_too_large"))
        return

    db.increment_stat("exif_stripped")
    tg_file = await doc.get_file()
    raw = bytes(await tg_file.download_as_bytearray())

    decoded = qr.decode_qr_from_bytes(raw)
    clean_bytes, stripped_tags, ext = privacy.strip_exif_from_bytes(raw)

    bio = BytesIO(clean_bytes)
    bio.name = f"clean_image.{ext}"
    tag_summary = ", ".join(stripped_tags) if stripped_tags else t(lang, "doc_exif_none")
    caption = t(lang, "doc_exif_done", tags=_esc(tag_summary[:300]))
    if decoded:
        caption += t(lang, "doc_also_qr", qr=_esc(decoded[0][:200]))

    await update.message.reply_document(
        document=bio,
        caption=caption,
        parse_mode=ParseMode.HTML,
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
    app.add_handler(CommandHandler("newmail", newmail_cmd))
    app.add_handler(CommandHandler("inbox", inbox_cmd))
    app.add_handler(CommandHandler("burn", burn_cmd))
    app.add_handler(CommandHandler("qr", qr_cmd))
    app.add_handler(CommandHandler("wifi", wifi_cmd))
    app.add_handler(CommandHandler("clean", clean_cmd))
    app.add_handler(CommandHandler("pass", pass_cmd))
    app.add_handler(CommandHandler("recon", recon_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(InlineQueryHandler(inline_query_handler))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    app.add_handler(MessageHandler(filters.Document.IMAGE, document_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
