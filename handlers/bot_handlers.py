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
from services import osint_web, privacy, qr, tempmail


def _esc(text: str) -> str:
    return html.escape(str(text), quote=False)


def _main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("📧 Temp Mail", callback_data="menu_mail"),
                InlineKeyboardButton("📱 QR Studio", callback_data="menu_qr"),
            ],
            [
                InlineKeyboardButton("🧹 Clean Link", callback_data="menu_clean"),
                InlineKeyboardButton("🔐 Password Gen", callback_data="menu_pass"),
            ],
            [
                InlineKeyboardButton("🌐 Domain/IP Recon", callback_data="menu_recon"),
                InlineKeyboardButton("🖼️ Strip EXIF", callback_data="menu_exif"),
            ],
            [InlineKeyboardButton("❓ Help & Commands", callback_data="menu_help")],
        ]
    )


def _mail_keyboard(has_active: bool = True) -> InlineKeyboardMarkup:
    rows = []
    if has_active:
        rows.append(
            [
                InlineKeyboardButton("🔄 Check Inbox", callback_data="mail_check"),
                InlineKeyboardButton("🔥 Burn Inbox", callback_data="mail_burn"),
            ]
        )
    rows.append(
        [
            InlineKeyboardButton("➕ New Random", callback_data="mail_new"),
            InlineKeyboardButton("✏️ Custom Prefix", callback_data="mail_custom"),
        ]
    )
    rows.append(
        [
            InlineKeyboardButton("📂 Switch Inbox", callback_data="mail_list"),
            InlineKeyboardButton("🏠 Menu", callback_data="menu_home"),
        ]
    )
    return InlineKeyboardMarkup(rows)


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    db.set_user_mode(chat_id, "")
    db.increment_stat("start_commands")
    text = (
        "🛠️ <b>TheTtoolsBot</b> — Privacy &amp; Utility Suite\n\n"
        "Pick a tool below, or send a <b>QR photo</b> / <b>image file</b> anytime:"
    )
    if update.message:
        await update.message.reply_text(
            text, parse_mode=ParseMode.HTML, reply_markup=_main_menu_keyboard()
        )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "📖 <b>Commands</b>\n\n"
        "<b>Temp Mail</b>\n"
        "• <code>/newmail [prefix]</code> — Create disposable inbox\n"
        "• <code>/inbox</code> — Check inbox &amp; extract OTPs\n"
        "• <code>/burn</code> — Delete active inbox\n\n"
        "<b>QR Studio</b>\n"
        "• <code>/qr &lt;text or url&gt;</code> — Generate QR code\n"
        "• <code>/wifi &lt;ssid&gt; [password]</code> — Wi-Fi QR code\n"
        "• Send any <b>QR photo</b> to decode &amp; inspect safely\n\n"
        "<b>Privacy &amp; Recon</b>\n"
        "• <code>/clean &lt;url&gt;</code> — Unshorten &amp; strip trackers\n"
        "• <code>/pass [length]</code> — Auto-deleting password\n"
        "• <code>/recon &lt;domain|ip&gt;</code> — DNS, Geo/ASN &amp; headers\n"
        "• Send any image as a <b>File</b> to strip EXIF metadata"
    )
    await update.message.reply_text(
        text,
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("🏠 Main Menu", callback_data="menu_home")]]
        ),
    )


async def _send_new_mail(
    chat_id: int, reply_fn, prefix: str | None = None
) -> None:
    db.increment_stat("tempmail_created")
    try:
        inbox = await tempmail.create_inbox(prefix)
    except Exception as exc:
        await reply_fn(f"❌ Could not create temp mail: {_esc(exc)}", parse_mode=ParseMode.HTML)
        return

    db.save_mail_account(
        chat_id,
        inbox["address"],
        inbox["password"],
        inbox["token"],
        inbox["account_id"],
    )
    await reply_fn(
        f"📧 <b>New Temp Mail Ready!</b>\n\n"
        f"Address: <code>{_esc(inbox['address'])}</code>\n"
        f"<i>Tap the address to copy it. Click Check Inbox when your OTP arrives.</i>",
        parse_mode=ParseMode.HTML,
        reply_markup=_mail_keyboard(has_active=True),
    )


async def newmail_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    prefix = context.args[0] if context.args else None
    await _send_new_mail(update.effective_chat.id, update.message.reply_text, prefix)


async def _check_inbox(chat_id: int, reply_fn) -> None:
    active = db.get_active_mail(chat_id)
    if not active:
        await reply_fn(
            "📭 You don't have an active temp mail yet.",
            reply_markup=_mail_keyboard(has_active=False),
        )
        return

    db.increment_stat("tempmail_checked")
    try:
        messages = await tempmail.fetch_messages(active["token"])
    except Exception as exc:
        await reply_fn(
            f"❌ Failed to fetch inbox for <code>{_esc(active['address'])}</code>: {_esc(exc)}",
            parse_mode=ParseMode.HTML,
            reply_markup=_mail_keyboard(has_active=True),
        )
        return

    if not messages:
        await reply_fn(
            f"📭 <b>Inbox empty</b> for <code>{_esc(active['address'])}</code>.\n"
            "Wait a few seconds and tap <b>🔄 Check Inbox</b> again.",
            parse_mode=ParseMode.HTML,
            reply_markup=_mail_keyboard(has_active=True),
        )
        return

    lines = [f"📬 <b>Inbox:</b> <code>{_esc(active['address'])}</code> ({len(messages)} msg)\n"]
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
            [InlineKeyboardButton(f"📖 Read #{idx}: {subject[:22]}", callback_data=f"mail_read:{msg['id']}")]
        )

    buttons.append(
        [
            InlineKeyboardButton("🔄 Refresh", callback_data="mail_check"),
            InlineKeyboardButton("🔥 Burn", callback_data="mail_burn"),
            InlineKeyboardButton("🏠 Menu", callback_data="menu_home"),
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
    burned = db.burn_active_mail(chat_id)
    if not burned:
        await reply_fn("No active inbox to burn.", reply_markup=_mail_keyboard(has_active=False))
        return
    try:
        await tempmail.delete_account(burned["token"], burned["account_id"])
    except Exception:
        pass
    await reply_fn(
        f"🔥 Burned <code>{_esc(burned['address'])}</code>.",
        parse_mode=ParseMode.HTML,
        reply_markup=_mail_keyboard(has_active=False),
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
    if not context.args:
        db.set_user_mode(update.effective_chat.id, "await_qr")
        await update.message.reply_text("📱 Send me any text or URL to turn into a QR code.")
        return
    payload = " ".join(context.args)
    await _send_qr(update.message.reply_photo, payload, f"📱 QR for:\n<code>{_esc(payload[:300])}</code>")


async def wifi_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        db.set_user_mode(update.effective_chat.id, "await_wifi")
        await update.message.reply_text(
            "📶 Send Wi-Fi details as:\n<code>NetworkName Password</code>\n"
            "(Omit password for open networks.)",
            parse_mode=ParseMode.HTML,
        )
        return
    ssid = context.args[0]
    password = " ".join(context.args[1:]) if len(context.args) > 1 else ""
    payload = qr.build_wifi_payload(ssid, password)
    await _send_qr(
        update.message.reply_photo,
        payload,
        f"📶 Wi-Fi QR for <b>{_esc(ssid)}</b>\n<i>Scan with any phone camera to connect.</i>",
    )


async def _run_clean_url(reply_fn, raw_url: str) -> None:
    db.increment_stat("links_cleaned")
    try:
        res = await privacy.clean_url(raw_url)
    except Exception as exc:
        await reply_fn(f"❌ Could not clean URL: {_esc(exc)}", parse_mode=ParseMode.HTML)
        return

    removed = ", ".join(res["removed_params"]) if res["removed_params"] else "None"
    text = (
        "🧹 <b>Cleaned URL</b>\n\n"
        f"<code>{_esc(res['cleaned'])}</code>\n\n"
        f"• Redirect hops followed: <b>{res['hops']}</b>\n"
        f"• Trackers stripped: <code>{_esc(removed)}</code>"
    )
    # Encode cleaned URL in callback only if short, otherwise user can copy
    kb = [[InlineKeyboardButton("🏠 Menu", callback_data="menu_home")]]
    if len(res["cleaned"].encode("utf-8")) <= 55:
        kb.insert(0, [InlineKeyboardButton("📱 Make QR", callback_data=f"make_qr:{res['cleaned']}")])
    await reply_fn(
        text,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(kb),
    )


async def clean_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        db.set_user_mode(update.effective_chat.id, "await_clean")
        await update.message.reply_text("🧹 Send me any URL to unshorten and strip tracking parameters.")
        return
    await _run_clean_url(update.message.reply_text, context.args[0])


async def _delete_later(bot, chat_id: int, message_id: int, delay: int = 60) -> None:
    await asyncio.sleep(delay)
    try:
        await bot.delete_message(chat_id=chat_id, message_id=message_id)
    except Exception:
        pass


async def _send_password(bot, chat_id: int, reply_fn, length: int = 16) -> None:
    db.increment_stat("passwords_generated")
    pw = privacy.generate_password(length)
    phrase = privacy.generate_passphrase(4)
    msg = await reply_fn(
        "🔐 <b>Generated Credentials</b>\n\n"
        f"Strong Password ({max(8, min(length, 64))} chars):\n<code>{_esc(pw)}</code>\n\n"
        f"Memorable Passphrase:\n<code>{_esc(phrase)}</code>\n\n"
        "<i>⏳ This message will auto-delete in 60 seconds for security.</i>",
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


async def _run_recon(reply_fn, target: str) -> None:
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
        lines.append("No public DNS or IP records found for that target.")

    await reply_fn(
        "\n".join(lines),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("🏠 Menu", callback_data="menu_home")]]
        ),
    )


async def recon_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        db.set_user_mode(update.effective_chat.id, "await_recon")
        await update.message.reply_text("🌐 Send a domain or public IP (e.g., <code>example.com</code>).", parse_mode=ParseMode.HTML)
        return
    await _run_recon(update.message.reply_text, context.args[0])


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if config.OWNER_CHAT_ID and update.effective_chat.id != config.OWNER_CHAT_ID:
        await update.message.reply_text("⛔ Owner only.")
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

    if data == "menu_home":
        db.set_user_mode(chat_id, "")
        await query.edit_message_text(
            "🛠️ <b>TheTtoolsBot</b> — Privacy &amp; Utility Suite\n\nPick a tool below:",
            parse_mode=ParseMode.HTML,
            reply_markup=_main_menu_keyboard(),
        )
    elif data == "menu_mail":
        active = db.get_active_mail(chat_id)
        if active:
            await query.edit_message_text(
                f"📧 <b>Temp Mail</b>\n\nActive inbox:\n<code>{_esc(active['address'])}</code>",
                parse_mode=ParseMode.HTML,
                reply_markup=_mail_keyboard(has_active=True),
            )
        else:
            await query.edit_message_text(
                "📧 <b>Temp Mail</b>\n\nCreate a disposable inbox to receive OTPs right here:",
                parse_mode=ParseMode.HTML,
                reply_markup=_mail_keyboard(has_active=False),
            )
    elif data == "mail_new":
        await _send_new_mail(chat_id, query.message.reply_text)
    elif data == "mail_custom":
        db.set_user_mode(chat_id, "await_mail_prefix")
        await query.message.reply_text("✏️ Send the username prefix you want (e.g., <code>alex99</code>):", parse_mode=ParseMode.HTML)
    elif data == "mail_check":
        await _check_inbox(chat_id, query.message.reply_text)
    elif data == "mail_burn":
        await _burn_inbox(chat_id, query.message.reply_text)
    elif data == "mail_list":
        mails = db.list_user_mails(chat_id)
        if not mails:
            await query.message.reply_text("📭 No saved inboxes yet.", reply_markup=_mail_keyboard(has_active=False))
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
        kb.append([InlineKeyboardButton("🏠 Menu", callback_data="menu_home")])
        await query.message.reply_text("📂 <b>Select an inbox:</b>", parse_mode=ParseMode.HTML, reply_markup=InlineKeyboardMarkup(kb))
    elif data.startswith("mail_switch:"):
        mail_id = int(data.split(":", 1)[1])
        switched = db.switch_active_mail(chat_id, mail_id)
        if not switched:
            await query.message.reply_text("❌ Inbox not found.")
            return
        await query.message.reply_text(
            f"📧 Switched active inbox to:\n<code>{_esc(switched['address'])}</code>",
            parse_mode=ParseMode.HTML,
            reply_markup=_mail_keyboard(has_active=True),
        )
    elif data.startswith("mail_read:"):
        msg_id = data.split(":", 1)[1]
        active = db.get_active_mail(chat_id)
        if not active:
            await query.message.reply_text("❌ No active inbox.")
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
                header += "🔑 <b>Detected OTP:</b> " + ", ".join(f"<code>{_esc(c)}</code>" for c in codes) + "\n\n"
            if links:
                header += "🔗 <b>Top Link:</b> " + _esc(links[0]) + "\n\n"
            snippet = _esc(body[:2800]) if body else "<i>(Empty body)</i>"
            await query.message.reply_text(
                header + snippet,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
        except Exception as exc:
            await query.message.reply_text(f"❌ Could not load email: {_esc(exc)}")
    elif data == "menu_qr":
        await query.edit_message_text(
            "📱 <b>Smart QR Studio</b>\n\nChoose an option or send any QR photo to scan it:",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton("📝 Text / URL QR", callback_data="qr_text"),
                        InlineKeyboardButton("📶 Wi-Fi QR", callback_data="qr_wifi"),
                    ],
                    [InlineKeyboardButton("🏠 Menu", callback_data="menu_home")],
                ]
            ),
        )
    elif data == "qr_text":
        db.set_user_mode(chat_id, "await_qr")
        await query.message.reply_text("📝 Send the text or URL you want to encode as a QR code:")
    elif data == "qr_wifi":
        db.set_user_mode(chat_id, "await_wifi")
        await query.message.reply_text(
            "📶 Send Wi-Fi details as:\n<code>NetworkName Password</code>",
            parse_mode=ParseMode.HTML,
        )
    elif data.startswith("make_qr:"):
        payload = data.split(":", 1)[1]
        await _send_qr(query.message.reply_photo, payload, f"📱 QR for:\n<code>{_esc(payload)}</code>")
    elif data == "menu_clean":
        db.set_user_mode(chat_id, "await_clean")
        await query.message.reply_text("🧹 Send any link (TikTok, Instagram, YouTube, bit.ly, etc.) to clean it:")
    elif data == "menu_pass":
        await _send_password(context.bot, chat_id, query.message.reply_text, 16)
    elif data == "menu_recon":
        db.set_user_mode(chat_id, "await_recon")
        await query.message.reply_text("🌐 Send a domain or public IP (e.g. <code>cloudflare.com</code>):", parse_mode=ParseMode.HTML)
    elif data == "menu_exif":
        await query.message.reply_text(
            "🖼️ <b>EXIF Metadata Scrubber</b>\n\n"
            "Send any image as a <b>File / Document</b> (not a compressed photo), "
            "and I'll strip GPS coordinates, camera info, and timestamps!",
            parse_mode=ParseMode.HTML,
        )
    elif data == "menu_help":
        await query.edit_message_text(
            "📖 <b>Commands</b>\n\n"
            "• <code>/newmail [prefix]</code> | <code>/inbox</code> | <code>/burn</code>\n"
            "• <code>/qr &lt;text&gt;</code> | <code>/wifi &lt;ssid&gt; [pass]</code>\n"
            "• <code>/clean &lt;url&gt;</code> | <code>/pass [len]</code> | <code>/recon &lt;domain|ip&gt;</code>\n\n"
            "💡 <i>Tip: Send a QR photo to decode it, or send an image as a File to strip EXIF!</i>",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menu", callback_data="menu_home")]]),
        )


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    chat_id = update.effective_chat.id
    text = update.message.text.strip()
    mode = db.get_user_mode(chat_id)
    db.set_user_mode(chat_id, "")

    if mode == "await_mail_prefix":
        await _send_new_mail(chat_id, update.message.reply_text, prefix=text)
    elif mode == "await_qr":
        await _send_qr(update.message.reply_photo, text, f"📱 QR for:\n<code>{_esc(text[:300])}</code>")
    elif mode == "await_wifi":
        parts = text.split(maxsplit=1)
        ssid = parts[0]
        password = parts[1] if len(parts) > 1 else ""
        payload = qr.build_wifi_payload(ssid, password)
        await _send_qr(update.message.reply_photo, payload, f"📶 Wi-Fi QR for <b>{_esc(ssid)}</b>")
    elif mode == "await_clean":
        await _run_clean_url(update.message.reply_text, text)
    elif mode == "await_recon":
        await _run_recon(update.message.reply_text, text)
    elif text.startswith(("http://", "https://")):
        # Auto-clean links pasted directly!
        await _run_clean_url(update.message.reply_text, text)
    else:
        await update.message.reply_text(
            "Use /start to pick a tool, or paste a URL to clean it automatically!",
            reply_markup=_main_menu_keyboard(),
        )


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.photo:
        return
    db.increment_stat("qr_scanned")
    photo = update.message.photo[-1]
    tg_file = await photo.get_file()
    raw = bytes(await tg_file.download_as_bytearray())

    decoded = qr.decode_qr_from_bytes(raw)
    if not decoded:
        await update.message.reply_text(
            "🔍 No QR code detected in that photo.\n"
            "<i>(Note: To strip EXIF metadata, send the image as a <b>File/Document</b> instead of a compressed photo.)</i>",
            parse_mode=ParseMode.HTML,
        )
        return

    lines = ["📱 <b>Decoded QR Code</b>\n"]
    for item in decoded[:3]:
        lines.append(f"Payload:\n<code>{_esc(item)}</code>")
        if item.startswith(("http://", "https://")):
            try:
                res = await privacy.clean_url(item)
                lines.append(f"🔗 Safe Preview: <code>{_esc(res['cleaned'])}</code>")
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
    doc = update.message.document
    mime = (doc.mime_type or "").lower()
    if not mime.startswith("image/"):
        await update.message.reply_text("📄 Send an image file (PNG/JPG/WEBP) to strip EXIF metadata.")
        return

    if doc.file_size and doc.file_size > 15 * 1024 * 1024:
        await update.message.reply_text("❌ Image is too large (max 15 MB).")
        return

    db.increment_stat("exif_stripped")
    tg_file = await doc.get_file()
    raw = bytes(await tg_file.download_as_bytearray())

    # Also check if it's a QR code!
    decoded = qr.decode_qr_from_bytes(raw)
    clean_bytes, stripped_tags, ext = privacy.strip_exif_from_bytes(raw)

    bio = BytesIO(clean_bytes)
    bio.name = f"clean_image.{ext}"
    tag_summary = ", ".join(stripped_tags) if stripped_tags else "None found (re-encoded clean)"
    caption = f"🖼️ <b>Metadata Stripped!</b>\nRemoved tags: <code>{_esc(tag_summary[:300])}</code>"
    if decoded:
        caption += f"\n\n📱 <b>Also found QR:</b> <code>{_esc(decoded[0][:200])}</code>"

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
