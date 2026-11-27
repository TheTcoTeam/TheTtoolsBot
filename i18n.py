"""Multi-language translations (English, Persian, Russian, Spanish) for TheTtoolsBot."""

SUPPORTED_LANGS = ("en", "fa", "ru", "es")

LANG_LABELS = {
    "en": "🇺🇸 English",
    "fa": "🇮🇷 فارسی",
    "ru": "🇷🇺 Русский",
    "es": "🇪🇸 Español",
}

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "choose_lang": "🌐 <b>Welcome to TheTtoolsBot!</b>\nPlease choose your language:",
        "lang_saved": "✅ Language set to <b>🇺🇸 English</b>.",
        "settings_title": "⚙️ <b>Settings</b>\n\nCurrent language: <b>{lang_label}</b>\nChoose an option below:",
        "btn_change_lang": "🌐 Change Language",
        "main_menu": "🛠️ <b>TheTtoolsBot</b> — Privacy &amp; Utility Suite\n\nPick a tool below, or send a <b>QR photo</b> / <b>image file</b> anytime:",
        "btn_mail": "📧 Temp Mail",
        "btn_qr": "📱 QR Studio",
        "btn_clean": "🧹 Clean Link",
        "btn_pass": "🔐 Password Gen",
        "btn_recon": "🌐 Domain/IP Recon",
        "btn_exif": "🖼️ Strip EXIF",
        "btn_settings": "⚙️ Settings",
        "btn_help": "❓ Help & Commands",
        "btn_home": "🏠 Menu",
        "btn_check_inbox": "🔄 Check Inbox",
        "btn_burn_inbox": "🔥 Burn Inbox",
        "btn_new_random": "➕ New Random",
        "btn_custom_prefix": "✏️ Custom Prefix",
        "btn_switch_inbox": "📂 Switch Inbox",
        "btn_refresh": "🔄 Refresh",
        "btn_burn": "🔥 Burn",
        "btn_qr_text": "📝 Text / URL QR",
        "btn_qr_wifi": "📶 Wi-Fi QR",
        "btn_make_qr": "📱 Make QR",
        "btn_secret": "🤫 Secret Note",
        "btn_rate": "💱 Currency/Crypto",
        "btn_ssl": "🔒 SSL & Subdomains",
        "btn_emailcheck": "📨 Email Hygiene",
        "btn_devtools": "🧰 Dev & File Tools",
        "btn_hash": "#️⃣ Hash Text",
        "btn_jwt": "🪪 Decode JWT",
        "btn_b64_enc": "🔐 Base64 Encode",
        "btn_b64_dec": "🔓 Base64 Decode",
        "btn_pdf": "📄 PDF Tools",
        "btn_forward_info": "🔎 Forward-to-Inspect",
        "help_text": (
            "📖 <b>Commands</b>\n\n"
            "<b>Temp Mail</b>\n"
            "• <code>/newmail [prefix]</code> — Create disposable inbox\n"
            "• <code>/inbox</code> — Check inbox &amp; extract OTPs\n"
            "• <code>/burn</code> — Delete active inbox\n\n"
            "<b>QR &amp; Privacy</b>\n"
            "• <code>/qr &lt;text&gt;</code> | <code>/wifi &lt;ssid&gt; [pass]</code>\n"
            "• <code>/clean &lt;url&gt;</code> — Unshorten &amp; strip trackers\n"
            "• <code>/pass [len]</code> — Auto-deleting password\n"
            "• <code>/secret &lt;text&gt;</code> — Burn-after-reading note\n"
            "• Send an <b>Image</b> or <b>PDF File</b> to strip metadata\n\n"
            "<b>Recon, Dev &amp; Finance</b>\n"
            "• <code>/recon &lt;domain|ip&gt;</code> — DNS, Geo/ASN &amp; headers\n"
            "• <code>/ssl &lt;domain&gt;</code> — TLS cert &amp; crt.sh subdomains\n"
            "• <code>/emailcheck &lt;email|domain&gt;</code> — MX/SPF/DMARC check\n"
            "• <code>/hash &lt;text&gt;</code> | <code>/jwt &lt;token&gt;</code> | <code>/b64</code>\n"
            "• <code>/rate 100 usd eur</code> — Live fiat &amp; crypto rates\n"
            "• <b>Forward</b> any message/sticker/file to inspect IDs"
        ),
        "mail_err_create": "❌ Could not create temp mail: {err}",
        "mail_ready": "📧 <b>New Temp Mail Ready!</b>\n\nAddress: <code>{addr}</code>\n<i>Tap the address to copy it. Click Check Inbox when your OTP arrives.</i>",
        "mail_none_active": "📭 You don't have an active temp mail yet.",
        "mail_err_fetch": "❌ Failed to fetch inbox for <code>{addr}</code>: {err}",
        "mail_empty": "📭 <b>Inbox empty</b> for <code>{addr}</code>.\nWait a few seconds and tap <b>🔄 Check Inbox</b> again.",
        "mail_inbox_header": "📬 <b>Inbox:</b> <code>{addr}</code> ({count} msg)\n",
        "mail_read_btn": "📖 Read #{idx}: {subj}",
        "mail_none_burn": "No active inbox to burn.",
        "mail_burned": "🔥 Burned <code>{addr}</code>.",
        "mail_menu_active": "📧 <b>Temp Mail</b>\n\nActive inbox:\n<code>{addr}</code>",
        "mail_menu_empty": "📧 <b>Temp Mail</b>\n\nCreate a disposable inbox to receive OTPs right here:",
        "mail_ask_prefix": "✏️ Send the username prefix you want (e.g., <code>alex99</code>):",
        "mail_no_saved": "📭 No saved inboxes yet.",
        "mail_select": "📂 <b>Select an inbox:</b>",
        "mail_not_found": "❌ Inbox not found.",
        "mail_switched": "📧 Switched active inbox to:\n<code>{addr}</code>",
        "mail_err_load": "❌ Could not load email: {err}",
        "qr_ask_text": "📱 Send me any text or URL to turn into a QR code.",
        "qr_caption": "📱 QR for:\n<code>{payload}</code>",
        "wifi_ask": "📶 Send Wi-Fi details as:\n<code>NetworkName Password</code>\n(Omit password for open networks.)",
        "wifi_caption": "📶 Wi-Fi QR for <b>{ssid}</b>\n<i>Scan with any phone camera to connect.</i>",
        "qr_menu": "📱 <b>Smart QR Studio</b>\n\nChoose an option or send any QR photo to scan it:",
        "clean_ask": "🧹 Send me any URL to unshorten and strip tracking parameters.",
        "clean_err": "❌ Could not clean URL: {err}",
        "clean_result": "🧹 <b>Cleaned URL</b>\n\n<code>{cleaned}</code>\n\n• Redirect hops followed: <b>{hops}</b>\n• Trackers stripped: <code>{removed}</code>",
        "clean_none": "None",
        "pass_result": "🔐 <b>Generated Credentials</b>\n\nStrong Password ({length} chars):\n<code>{pw}</code>\n\nMemorable Passphrase:\n<code>{phrase}</code>\n\n<i>⏳ This message will auto-delete in 60 seconds for security.</i>",
        "recon_ask": "🌐 Send a domain or public IP (e.g., <code>example.com</code>).",
        "recon_none": "No public DNS or IP records found for that target.",
        "exif_info": "🖼️ <b>EXIF Metadata Scrubber</b>\n\nSend any image as a <b>File / Document</b> (not a compressed photo), and I'll strip GPS coordinates, camera info, and timestamps!",
        "fallback_text": "Use /start to pick a tool, or paste a URL to clean it automatically!",
        "photo_no_qr": "🔍 No QR code detected in that photo.\n<i>(Note: To strip EXIF metadata, send the image as a <b>File/Document</b> instead of a compressed photo.)</i>",
        "photo_qr_title": "📱 <b>Decoded QR Code</b>\n",
        "doc_not_image": "📄 Send an image file (PNG/JPG/WEBP) to strip EXIF metadata.",
        "doc_too_large": "❌ Image is too large (max 15 MB).",
        "doc_exif_done": "🖼️ <b>Metadata Stripped!</b>\nRemoved tags: <code>{tags}</code>",
        "doc_exif_none": "None found (re-encoded clean)",
        "doc_also_qr": "\n\n📱 <b>Also found QR:</b> <code>{qr}</code>",
        "owner_only": "⛔ Owner only.",
        "secret_ask": "🤫 Send the secret text. I'll generate a one-time link that self-destructs after being read:",
        "secret_created": "🤫 <b>Burn-After-Reading Link Ready</b>\n\nShare this link:\n<code>{link}</code>\n\n<i>⚠️ It permanently self-destructs the moment someone opens it.</i>",
        "secret_opened": "🤫 <b>Secret Note (Burned Now)</b>\n\n<code>{content}</code>\n\n<i>🔥 This note has been permanently deleted.</i>",
        "secret_missing": "💨 This secret note does not exist or has already been read and burned.",
        "rate_ask": "💱 Send conversion query (e.g. <code>100 usd eur</code> or <code>0.5 btc usd</code>):",
        "rate_result": "💱 <b>Conversion</b>\n\n<code>{amount} {src}</code> = <b><code>{result} {dst}</code></b>",
        "ssl_ask": "🔒 Send a domain to inspect its SSL certificate &amp; subdomains (e.g. <code>github.com</code>):",
        "emailcheck_ask": "📨 Send an email address or domain to check MX, SPF &amp; DMARC (e.g. <code>user@gmail.com</code>):",
        "devtools_menu": "🧰 <b>Dev &amp; File Tools</b>\n\nChoose a tool, send any <b>PDF/Image File</b> to strip metadata &amp; hash it, or <b>Forward</b> any message to inspect IDs:",
        "hash_ask": "#️⃣ Send any text to compute MD5, SHA-1, SHA-256 &amp; SHA-512:",
        "hash_result": "#️⃣ <b>Hashes</b> ({size} bytes)\n\n• <b>MD5:</b> <code>{md5}</code>\n• <b>SHA-1:</b> <code>{sha1}</code>\n• <b>SHA-256:</b> <code>{sha256}</code>",
        "jwt_ask": "🪪 Paste a JWT token to decode its header &amp; payload:",
        "b64_ask_enc": "🔐 Send text to Base64-encode:",
        "b64_ask_dec": "🔓 Send Base64 text to decode:",
        "pdf_info": "📄 <b>PDF Privacy &amp; Extractor</b>\n\nSend any <b>PDF file</b> to strip hidden author/software metadata and preview extracted text!",
        "pdf_done": "📄 <b>PDF Cleaned!</b> ({pages} pages)\nRemoved metadata: <code>{tags}</code>\nSHA-256: <code>{sha256}</code>",
        "pdf_err": "❌ Could not process PDF: {err}",
        "forward_info_prompt": "🔎 <b>Forward-to-Inspect</b>\n\nForward any message, channel post, sticker, or file to me and I'll reveal its Chat ID, File ID, and metadata.",
    },
    "fa": {
        "choose_lang": "🌐 <b>به TheTtoolsBot خوش آمدید!</b>\nلطفاً زبان خود را انتخاب کنید:",
        "lang_saved": "✅ زبان ربات به <b>🇮🇷 فارسی</b> تغییر یافت.",
        "settings_title": "⚙️ <b>تنظیمات</b>\n\nزبان فعلی: <b>{lang_label}</b>\nیک گزینه را انتخاب کنید:",
        "btn_change_lang": "🌐 تغییر زبان",
        "main_menu": "🛠️ <b>TheTtoolsBot</b> — مجموعه ابزار حریم خصوصی و کاربردی\n\nیک ابزار را انتخاب کنید یا هر زمان <b>عکس QR</b> / <b>فایل تصویر</b> بفرستید:",
        "btn_mail": "📧 ایمیل موقت",
        "btn_qr": "📱 استودیو QR",
        "btn_clean": "🧹 پاکسازی لینک",
        "btn_pass": "🔐 ساخت رمز عبور",
        "btn_recon": "🌐 بررسی دامنه/IP",
        "btn_exif": "🖼️ حذف EXIF",
        "btn_settings": "⚙️ تنظیمات",
        "btn_help": "❓ راهنما و دستورات",
        "btn_home": "🏠 منو",
        "btn_check_inbox": "🔄 بررسی صندوق",
        "btn_burn_inbox": "🔥 حذف ایمیل",
        "btn_new_random": "➕ ایمیل تصادفی",
        "btn_custom_prefix": "✏️ پیشوند دلخواه",
        "btn_switch_inbox": "📂 تغییر صندوق",
        "btn_refresh": "🔄 بروزرسانی",
        "btn_burn": "🔥 حذف",
        "btn_qr_text": "📝 QR متن / لینک",
        "btn_qr_wifi": "📶 QR وای‌فای",
        "btn_make_qr": "📱 ساخت QR",
        "btn_secret": "🤫 یادداشت محرمانه",
        "btn_rate": "💱 ارز و کریپتو",
        "btn_ssl": "🔒 بررسی SSL و ساب‌دامین",
        "btn_emailcheck": "📨 بررسی امنیت ایمیل",
        "btn_devtools": "🧰 ابزار فایل و برنامه‌نویسی",
        "btn_hash": "#️⃣ هش متن",
        "btn_jwt": "🪪 رمزگشایی JWT",
        "btn_b64_enc": "🔐 کدگذاری Base64",
        "btn_b64_dec": "🔓 رمزگشایی Base64",
        "btn_pdf": "📄 ابزار PDF",
        "btn_forward_info": "🔎 بررسی پیام فورواردشده",
        "help_text": (
            "📖 <b>دستورات ربات</b>\n\n"
            "<b>ایمیل موقت</b>\n"
            "• <code>/newmail [prefix]</code> — ساخت ایمیل موقت\n"
            "• <code>/inbox</code> — بررسی صندوق و استخراج کد تایید\n"
            "• <code>/burn</code> — حذف ایمیل فعال\n\n"
            "<b>QR و حریم خصوصی</b>\n"
            "• <code>/qr &lt;متن&gt;</code> | <code>/wifi &lt;نام&gt; [رمز]</code>\n"
            "• <code>/clean &lt;لینک&gt;</code> — باز کردن لینک و حذف ردیاب‌ها\n"
            "• <code>/pass [طول]</code> — رمز عبور با حذف خودکار\n"
            "• <code>/secret &lt;متن&gt;</code> — یادداشت خودتخریب‌شونده\n"
            "• ارسال <b>فایل تصویر</b> یا <b>PDF</b> برای حذف متادیتا\n\n"
            "<b>بررسی، برنامه‌نویسی و ارز</b>\n"
            "• <code>/recon &lt;دامنه|IP&gt;</code> — DNS، موقعیت IP و هدرها\n"
            "• <code>/ssl &lt;دامنه&gt;</code> — گواهی SSL و ساب‌دامین‌ها\n"
            "• <code>/emailcheck &lt;ایمیل|دامنه&gt;</code> — بررسی MX/SPF/DMARC\n"
            "• <code>/hash &lt;متن&gt;</code> | <code>/jwt &lt;توکن&gt;</code> | <code>/b64</code>\n"
            "• <code>/rate 100 usd eur</code> — نرخ لحظه‌ای ارز و کریپتو\n"
            "• <b>فوروارد</b> هر پیام/استیکر/فایل برای مشاهده آیدی‌ها"
        ),
        "mail_err_create": "❌ خطا در ساخت ایمیل موقت: {err}",
        "mail_ready": "📧 <b>ایمیل موقت آماده شد!</b>\n\nآدرس: <code>{addr}</code>\n<i>برای کپی روی آدرس بزنید. پس از ارسال کد، گزینه بررسی صندوق را بزنید.</i>",
        "mail_none_active": "📭 هنوز ایمیل موقت فعالی ندارید.",
        "mail_err_fetch": "❌ خطا در دریافت پیام‌های <code>{addr}</code>: {err}",
        "mail_empty": "📭 <b>صندوق خالی است</b> (<code>{addr}</code>).\nچند ثانیه صبر کنید و دوباره <b>🔄 بررسی صندوق</b> را بزنید.",
        "mail_inbox_header": "📬 <b>صندوق:</b> <code>{addr}</code> ({count} پیام)\n",
        "mail_read_btn": "📖 خواندن #{idx}: {subj}",
        "mail_none_burn": "ایمیل فعالی برای حذف وجود ندارد.",
        "mail_burned": "🔥 ایمیل <code>{addr}</code> حذف شد.",
        "mail_menu_active": "📧 <b>ایمیل موقت</b>\n\nایمیل فعال:\n<code>{addr}</code>",
        "mail_menu_empty": "📧 <b>ایمیل موقت</b>\n\nیک ایمیل یک‌بارمصرف بسازید و کدهای تایید را همین‌جا دریافت کنید:",
        "mail_ask_prefix": "✏️ پیشوند دلخواه خود را بفرستید (مثلاً <code>alex99</code>):",
        "mail_no_saved": "📭 هنوز ایمیلی ذخیره نشده است.",
        "mail_select": "📂 <b>یک ایمیل را انتخاب کنید:</b>",
        "mail_not_found": "❌ ایمیل پیدا نشد.",
        "mail_switched": "📧 ایمیل فعال تغییر یافت به:\n<code>{addr}</code>",
        "mail_err_load": "❌ خطا در بارگذاری ایمیل: {err}",
        "qr_ask_text": "📱 متن یا لینک خود را بفرستید تا به کد QR تبدیل شود.",
        "qr_caption": "📱 کد QR برای:\n<code>{payload}</code>",
        "wifi_ask": "📶 مشخصات وای‌فای را به این شکل بفرستید:\n<code>NetworkName Password</code>\n(برای شبکه بدون رمز، رمز را ننویسید.)",
        "wifi_caption": "📶 کد QR وای‌فای برای <b>{ssid}</b>\n<i>با دوربین گوشی اسکن کنید تا متصل شوید.</i>",
        "qr_menu": "📱 <b>استودیو هوشمند QR</b>\n\nیک گزینه را انتخاب کنید یا عکس QR بفرستید تا اسکن شود:",
        "clean_ask": "🧹 لینک خود را بفرستید تا ردیاب‌ها حذف و لینک کوتاه باز شود:",
        "clean_err": "❌ خطا در پاکسازی لینک: {err}",
        "clean_result": "🧹 <b>لینک پاکسازی‌شده</b>\n\n<code>{cleaned}</code>\n\n• تغییر مسیرهای بررسی‌شده: <b>{hops}</b>\n• پارامترهای حذف‌شده: <code>{removed}</code>",
        "clean_none": "هیچکدام",
        "pass_result": "🔐 <b>رمز عبور ساخته‌شده</b>\n\nرمز قوی ({length} کاراکتر):\n<code>{pw}</code>\n\nعبارت عبور:\n<code>{phrase}</code>\n\n<i>⏳ این پیام برای امنیت بیشتر پس از ۶۰ ثانیه خودکار حذف می‌شود.</i>",
        "recon_ask": "🌐 یک دامنه یا IP عمومی بفرستید (مثلاً <code>example.com</code>).",
        "recon_none": "رکورد عمومی DNS یا IP برای این هدف پیدا نشد.",
        "exif_info": "🖼️ <b>حذف اطلاعات EXIF</b>\n\nهر تصویری را به صورت <b>فایل (File / Document)</b> بفرستید (نه عکس فشرده)، تا موقعیت GPS، مدل دوربین و زمان ثبت آن حذف شود!",
        "fallback_text": "از /start برای انتخاب ابزار استفاده کنید یا یک لینک بفرستید تا خودکار پاکسازی شود!",
        "photo_no_qr": "🔍 کد QR در این عکس پیدا نشد.\n<i>(نکته: برای حذف اطلاعات EXIF، تصویر را به صورت <b>فایل (File/Document)</b> بفرستید.)</i>",
        "photo_qr_title": "📱 <b>کد QR رمزگشایی شد</b>\n",
        "doc_not_image": "📄 لطفاً یک فایل تصویر (PNG/JPG/WEBP) بفرستید تا EXIF آن حذف شود.",
        "doc_too_large": "❌ حجم تصویر زیاد است (حداکثر ۱۵ مگابایت).",
        "doc_exif_done": "🖼️ <b>اطلاعات EXIF حذف شد!</b>\nتگ‌های حذف‌شده: <code>{tags}</code>",
        "doc_exif_none": "موردی یافت نشد (بازرمزنگاری تمیز انجام شد)",
        "doc_also_qr": "\n\n📱 <b>کد QR هم پیدا شد:</b> <code>{qr}</code>",
        "owner_only": "⛔ فقط مخصوص مالک ربات.",
        "secret_ask": "🤫 متن محرمانه را بفرستید. یک لینک یک‌بارمصرف می‌سازم که پس از خواندن خودکار حذف می‌شود:",
        "secret_created": "🤫 <b>لینک خودتخریب‌شونده آماده شد</b>\n\nاین لینک را بفرستید:\n<code>{link}</code>\n\n<i>⚠️ به محض باز شدن توسط گیرنده، برای همیشه حذف می‌شود.</i>",
        "secret_opened": "🤫 <b>یادداشت محرمانه (اکنون حذف شد)</b>\n\n<code>{content}</code>\n\n<i>🔥 این یادداشت برای همیشه پاک شد.</i>",
        "secret_missing": "💨 این یادداشت محرمانه وجود ندارد یا قبلاً خوانده و حذف شده است.",
        "rate_ask": "💱 دستور تبدیل را بفرستید (مثلاً <code>100 usd eur</code> یا <code>0.5 btc usd</code>):",
        "rate_result": "💱 <b>تبدیل ارز</b>\n\n<code>{amount} {src}</code> = <b><code>{result} {dst}</code></b>",
        "ssl_ask": "🔒 نام دامنه را برای بررسی گواهی SSL و ساب‌دامین‌ها بفرستید (مثلاً <code>github.com</code>):",
        "emailcheck_ask": "📨 آدرس ایمیل یا دامنه را برای بررسی MX، SPF و DMARC بفرستید (مثلاً <code>user@gmail.com</code>):",
        "devtools_menu": "🧰 <b>ابزار فایل و برنامه‌نویسی</b>\n\nیک ابزار را انتخاب کنید، <b>فایل PDF یا تصویر</b> بفرستید، یا پیامی را <b>فوروارد</b> کنید:",
        "hash_ask": "#️⃣ متنی بفرستید تا هش‌های MD5، SHA-1، SHA-256 و SHA-512 محاسبه شود:",
        "hash_result": "#️⃣ <b>هش‌ها</b> ({size} بایت)\n\n• <b>MD5:</b> <code>{md5}</code>\n• <b>SHA-1:</b> <code>{sha1}</code>\n• <b>SHA-256:</b> <code>{sha256}</code>",
        "jwt_ask": "🪪 توکن JWT را بفرستید تا هدر و محتوای آن رمزگشایی شود:",
        "b64_ask_enc": "🔐 متن را برای کدگذاری Base64 بفرستید:",
        "b64_ask_dec": "🔓 متن Base64 را برای رمزگشایی بفرستید:",
        "pdf_info": "📄 <b>حذف متادیتا و استخراج متن PDF</b>\n\nهر <b>فایل PDF</b> را بفرستید تا اطلاعات نویسنده و نرم‌افزار حذف شده و متن آن نمایش داده شود!",
        "pdf_done": "📄 <b>فایل PDF پاکسازی شد!</b> ({pages} صفحه)\nمتادیتای حذف‌شده: <code>{tags}</code>\nSHA-256: <code>{sha256}</code>",
        "pdf_err": "❌ خطا در پردازش PDF: {err}",
        "forward_info_prompt": "🔎 <b>بررسی پیام فورواردشده</b>\n\nهر پیام، پست کانال، استیکر یا فایلی را برای من فوروارد کنید تا Chat ID، File ID و جزئیات آن را نمایش دهم.",
    },
    "ru": {
        "choose_lang": "🌐 <b>Добро пожаловать в TheTtoolsBot!</b>\nПожалуйста, выберите язык:",
        "lang_saved": "✅ Язык изменён на <b>🇷🇺 Русский</b>.",
        "settings_title": "⚙️ <b>Настройки</b>\n\nТекущий язык: <b>{lang_label}</b>\nВыберите действие:",
        "btn_change_lang": "🌐 Сменить язык",
        "main_menu": "🛠️ <b>TheTtoolsBot</b> — Инструменты приватности и утилиты\n\nВыберите инструмент или отправьте <b>фото QR</b> / <b>файл изображения</b>:",
        "btn_mail": "📧 Врем. почта",
        "btn_qr": "📱 QR Студия",
        "btn_clean": "🧹 Очистить ссылку",
        "btn_pass": "🔐 Пароль",
        "btn_recon": "🌐 Домен/IP",
        "btn_exif": "🖼️ Удалить EXIF",
        "btn_settings": "⚙️ Настройки",
        "btn_help": "❓ Помощь",
        "btn_home": "🏠 Меню",
        "btn_check_inbox": "🔄 Проверить",
        "btn_burn_inbox": "🔥 Удалить почту",
        "btn_new_random": "➕ Случайная",
        "btn_custom_prefix": "✏️ Свой префикс",
        "btn_switch_inbox": "📂 Сменить ящик",
        "btn_refresh": "🔄 Обновить",
        "btn_burn": "🔥 Удалить",
        "btn_qr_text": "📝 QR Текст / URL",
        "btn_qr_wifi": "📶 QR Wi-Fi",
        "btn_make_qr": "📱 Создать QR",
        "btn_secret": "🤫 Секрет. заметка",
        "btn_rate": "💱 Курсы валют",
        "btn_ssl": "🔒 SSL и субдомены",
        "btn_emailcheck": "📨 Проверка Email",
        "btn_devtools": "🧰 Dev и Файлы",
        "btn_hash": "#️⃣ Хэш текста",
        "btn_jwt": "🪪 Декод JWT",
        "btn_b64_enc": "🔐 Base64 Кодировать",
        "btn_b64_dec": "🔓 Base64 Декод",
        "btn_pdf": "📄 PDF Инструменты",
        "btn_forward_info": "🔎 Инспектор пересылки",
        "help_text": (
            "📖 <b>Команды</b>\n\n"
            "<b>Временная почта</b>\n"
            "• <code>/newmail [префикс]</code> — Создать временную почту\n"
            "• <code>/inbox</code> — Проверить входящие и OTP-коды\n"
            "• <code>/burn</code> — Удалить активный ящик\n\n"
            "<b>QR и Приватность</b>\n"
            "• <code>/qr &lt;текст&gt;</code> | <code>/wifi &lt;имя&gt; [пароль]</code>\n"
            "• <code>/clean &lt;url&gt;</code> — Раскрыть и очистить ссылку\n"
            "• <code>/pass [длина]</code> — Пароль с автоудалением\n"
            "• <code>/secret &lt;текст&gt;</code> — Одноразовая заметка\n"
            "• Отправьте <b>Изображение</b> или <b>PDF-файл</b> для удаления метаданных\n\n"
            "<b>Разведка, Dev и Валюты</b>\n"
            "• <code>/recon &lt;домен|ip&gt;</code> — DNS, Geo/ASN и заголовки\n"
            "• <code>/ssl &lt;домен&gt;</code> — SSL-сертификат и crt.sh\n"
            "• <code>/emailcheck &lt;email|домен&gt;</code> — Проверка MX/SPF/DMARC\n"
            "• <code>/hash &lt;текст&gt;</code> | <code>/jwt &lt;токен&gt;</code> | <code>/b64</code>\n"
            "• <code>/rate 100 usd eur</code> — Курсы валют и крипто\n"
            "• <b>Перешлите</b> любое сообщение/стикер/файл для просмотра ID"
        ),
        "mail_err_create": "❌ Не удалось создать почту: {err}",
        "mail_ready": "📧 <b>Временная почта готова!</b>\n\nАдрес: <code>{addr}</code>\n<i>Нажмите на адрес, чтобы скопировать. Затем нажмите Проверить.</i>",
        "mail_none_active": "📭 У вас нет активной временной почты.",
        "mail_err_fetch": "❌ Ошибка загрузки писем для <code>{addr}</code>: {err}",
        "mail_empty": "📭 <b>Ящик пуст</b> (<code>{addr}</code>).\nПодождите пару секунд и нажмите <b>🔄 Проверить</b> снова.",
        "mail_inbox_header": "📬 <b>Входящие:</b> <code>{addr}</code> ({count} писем)\n",
        "mail_read_btn": "📖 Открыть #{idx}: {subj}",
        "mail_none_burn": "Нет активного ящика для удаления.",
        "mail_burned": "🔥 Ящик <code>{addr}</code> удалён.",
        "mail_menu_active": "📧 <b>Временная почта</b>\n\nАктивный ящик:\n<code>{addr}</code>",
        "mail_menu_empty": "📧 <b>Временная почта</b>\n\nСоздайте одноразовый ящик и получайте коды прямо сюда:",
        "mail_ask_prefix": "✏️ Отправьте желаемый префикс (например, <code>alex99</code>):",
        "mail_no_saved": "📭 Сохранённых ящиков пока нет.",
        "mail_select": "📂 <b>Выберите ящик:</b>",
        "mail_not_found": "❌ Ящик не найден.",
        "mail_switched": "📧 Активный ящик переключён на:\n<code>{addr}</code>",
        "mail_err_load": "❌ Не удалось открыть письмо: {err}",
        "qr_ask_text": "📱 Отправьте текст или ссылку для создания QR-кода.",
        "qr_caption": "📱 QR-код для:\n<code>{payload}</code>",
        "wifi_ask": "📶 Отправьте данные Wi-Fi в формате:\n<code>ИмяСети Пароль</code>\n(Для открытой сети пароль не нужен.)",
        "wifi_caption": "📶 Wi-Fi QR для <b>{ssid}</b>\n<i>Отсканируйте камерой телефона для подключения.</i>",
        "qr_menu": "📱 <b>Умная QR Студия</b>\n\nВыберите режим или отправьте фото QR-кода:",
        "clean_ask": "🧹 Отправьте ссылку, чтобы раскрыть редиректы и удалить трекеры:",
        "clean_err": "❌ Не удалось очистить ссылку: {err}",
        "clean_result": "🧹 <b>Очищенная ссылка</b>\n\n<code>{cleaned}</code>\n\n• Пройдено редиректов: <b>{hops}</b>\n• Удалено трекеров: <code>{removed}</code>",
        "clean_none": "Нет",
        "pass_result": "🔐 <b>Сгенерированные пароли</b>\n\nСложный пароль ({length} симв.):\n<code>{pw}</code>\n\nПарольная фраза:\n<code>{phrase}</code>\n\n<i>⏳ Сообщение удалится через 60 секунд для безопасности.</i>",
        "recon_ask": "🌐 Отправьте домен или публичный IP (например, <code>example.com</code>).",
        "recon_none": "Публичные DNS или IP-записи не найдены.",
        "exif_info": "🖼️ <b>Очистка EXIF-метаданных</b>\n\nОтправьте изображение как <b>Файл / Документ</b> (не сжатым фото), и я удалю GPS-координаты, модель камеры и время съёмки!",
        "fallback_text": "Используйте /start для выбора инструмента или вставьте ссылку для очистки!",
        "photo_no_qr": "🔍 QR-код на фото не найден.\n<i>(Чтобы удалить EXIF, отправьте картинку как <b>Файл/Документ</b>.)</i>",
        "photo_qr_title": "📱 <b>QR-код распознан</b>\n",
        "doc_not_image": "📄 Отправьте файл изображения (PNG/JPG/WEBP) для удаления EXIF.",
        "doc_too_large": "❌ Файл слишком большой (макс. 15 МБ).",
        "doc_exif_done": "🖼️ <b>Метаданные удалены!</b>\nУдалённые теги: <code>{tags}</code>",
        "doc_exif_none": "Не найдено (пересохранено чисто)",
        "doc_also_qr": "\n\n📱 <b>Также найден QR:</b> <code>{qr}</code>",
        "owner_only": "⛔ Только для владельца.",
        "secret_ask": "🤫 Отправьте секретный текст. Я создам одноразовую ссылку, которая удалится после прочтения:",
        "secret_created": "🤫 <b>Одноразовая ссылка готова</b>\n\nОтправьте эту ссылку:\n<code>{link}</code>\n\n<i>⚠️ Заметка будет безвозвратно удалена сразу после открытия.</i>",
        "secret_opened": "🤫 <b>Секретная заметка (удалена)</b>\n\n<code>{content}</code>\n\n<i>🔥 Эта заметка удалена навсегда.</i>",
        "secret_missing": "💨 Эта секретная заметка не существует или уже была прочитана.",
        "rate_ask": "💱 Отправьте запрос (напр. <code>100 usd eur</code> или <code>0.5 btc usd</code>):",
        "rate_result": "💱 <b>Конвертация</b>\n\n<code>{amount} {src}</code> = <b><code>{result} {dst}</code></b>",
        "ssl_ask": "🔒 Отправьте домен для проверки SSL и субдоменов (напр. <code>github.com</code>):",
        "emailcheck_ask": "📨 Отправьте email или домен для проверки MX, SPF и DMARC (напр. <code>user@gmail.com</code>):",
        "devtools_menu": "🧰 <b>Dev и Файловые инструменты</b>\n\nВыберите инструмент, отправьте <b>PDF/Картинку</b> для очистки метаданных, или <b>перешлите</b> любое сообщение:",
        "hash_ask": "#️⃣ Отправьте текст для расчёта MD5, SHA-1, SHA-256 и SHA-512:",
        "hash_result": "#️⃣ <b>Хэши</b> ({size} байт)\n\n• <b>MD5:</b> <code>{md5}</code>\n• <b>SHA-1:</b> <code>{sha1}</code>\n• <b>SHA-256:</b> <code>{sha256}</code>",
        "jwt_ask": "🪪 Вставьте JWT-токен для декодирования:",
        "b64_ask_enc": "🔐 Отправьте текст для кодирования в Base64:",
        "b64_ask_dec": "🔓 Отправьте Base64-текст для декодирования:",
        "pdf_info": "📄 <b>Очистка и текст PDF</b>\n\nОтправьте любой <b>PDF-файл</b>, чтобы удалить скрытые метаданные и извлечь текст!",
        "pdf_done": "📄 <b>PDF очищен!</b> ({pages} стр.)\nУдалено метаданных: <code>{tags}</code>\nSHA-256: <code>{sha256}</code>",
        "pdf_err": "❌ Ошибка обработки PDF: {err}",
        "forward_info_prompt": "🔎 <b>Инспектор пересылки</b>\n\nПерешлите мне любое сообщение, пост канала, стикер или файл, чтобы узнать его Chat ID, File ID и детали.",
    },
    "es": {
        "choose_lang": "🌐 <b>¡Bienvenido a TheTtoolsBot!</b>\nPor favor, elige tu idioma:",
        "lang_saved": "✅ Idioma configurado en <b>🇪🇸 Español</b>.",
        "settings_title": "⚙️ <b>Ajustes</b>\n\nIdioma actual: <b>{lang_label}</b>\nElige una opción:",
        "btn_change_lang": "🌐 Cambiar idioma",
        "main_menu": "🛠️ <b>TheTtoolsBot</b> — Suite de Privacidad y Utilidades\n\nElige una herramienta o envía una <b>foto QR</b> / <b>archivo de imagen</b>:",
        "btn_mail": "📧 Correo Temp",
        "btn_qr": "📱 Estudio QR",
        "btn_clean": "🧹 Limpiar Link",
        "btn_pass": "🔐 Contraseña",
        "btn_recon": "🌐 Recon Dominio/IP",
        "btn_exif": "🖼️ Quitar EXIF",
        "btn_settings": "⚙️ Ajustes",
        "btn_help": "❓ Ayuda",
        "btn_home": "🏠 Menú",
        "btn_check_inbox": "🔄 Ver Bandeja",
        "btn_burn_inbox": "🔥 Borrar Correo",
        "btn_new_random": "➕ Nuevo Aleatorio",
        "btn_custom_prefix": "✏️ Prefijo Propio",
        "btn_switch_inbox": "📂 Cambiar Bandeja",
        "btn_refresh": "🔄 Actualizar",
        "btn_burn": "🔥 Borrar",
        "btn_qr_text": "📝 QR Texto / URL",
        "btn_qr_wifi": "📶 QR Wi-Fi",
        "btn_make_qr": "📱 Crear QR",
        "btn_secret": "🤫 Nota Secreta",
        "btn_rate": "💱 Divisas/Cripto",
        "btn_ssl": "🔒 SSL y Subdominios",
        "btn_emailcheck": "📨 Higiene Email",
        "btn_devtools": "🧰 Dev y Archivos",
        "btn_hash": "#️⃣ Hash Texto",
        "btn_jwt": "🪪 Decodificar JWT",
        "btn_b64_enc": "🔐 Codificar Base64",
        "btn_b64_dec": "🔓 Decodificar Base64",
        "btn_pdf": "📄 Herramientas PDF",
        "btn_forward_info": "🔎 Inspeccionar Reenvío",
        "help_text": (
            "📖 <b>Comandos</b>\n\n"
            "<b>Correo Temporal</b>\n"
            "• <code>/newmail [prefijo]</code> — Crear correo temporal\n"
            "• <code>/inbox</code> — Ver bandeja y extraer códigos OTP\n"
            "• <code>/burn</code> — Eliminar correo activo\n\n"
            "<b>QR y Privacidad</b>\n"
            "• <code>/qr &lt;texto&gt;</code> | <code>/wifi &lt;red&gt; [clave]</code>\n"
            "• <code>/clean &lt;url&gt;</code> — Expandir y quitar rastreadores\n"
            "• <code>/pass [longitud]</code> — Contraseña autodestructiva\n"
            "• <code>/secret &lt;texto&gt;</code> — Nota de un solo uso\n"
            "• Envía una <b>Imagen</b> o <b>PDF</b> para quitar metadatos\n\n"
            "<b>Recon, Dev y Finanzas</b>\n"
            "• <code>/recon &lt;dominio|ip&gt;</code> — DNS, Geo/ASN y cabeceras\n"
            "• <code>/ssl &lt;dominio&gt;</code> — Certificado SSL y crt.sh\n"
            "• <code>/emailcheck &lt;email|dominio&gt;</code> — MX/SPF/DMARC\n"
            "• <code>/hash &lt;texto&gt;</code> | <code>/jwt &lt;token&gt;</code> | <code>/b64</code>\n"
            "• <code>/rate 100 usd eur</code> — Tasas fiat y cripto\n"
            "• <b>Reenvía</b> cualquier mensaje/sticker/archivo para ver sus IDs"
        ),
        "mail_err_create": "❌ No se pudo crear el correo: {err}",
        "mail_ready": "📧 <b>¡Correo temporal listo!</b>\n\nDirección: <code>{addr}</code>\n<i>Toca la dirección para copiarla. Pulsa Ver Bandeja cuando llegue tu código.</i>",
        "mail_none_active": "📭 Aún no tienes un correo temporal activo.",
        "mail_err_fetch": "❌ Error al revisar <code>{addr}</code>: {err}",
        "mail_empty": "📭 <b>Bandeja vacía</b> para <code>{addr}</code>.\nEspera unos segundos y pulsa <b>🔄 Ver Bandeja</b> otra vez.",
        "mail_inbox_header": "📬 <b>Bandeja:</b> <code>{addr}</code> ({count} mensajes)\n",
        "mail_read_btn": "📖 Leer #{idx}: {subj}",
        "mail_none_burn": "No hay correo activo para borrar.",
        "mail_burned": "🔥 Eliminado <code>{addr}</code>.",
        "mail_menu_active": "📧 <b>Correo Temporal</b>\n\nCorreo activo:\n<code>{addr}</code>",
        "mail_menu_empty": "📧 <b>Correo Temporal</b>\n\nCrea un correo desechable para recibir códigos aquí:",
        "mail_ask_prefix": "✏️ Envía el prefijo que deseas (ej. <code>alex99</code>):",
        "mail_no_saved": "📭 Aún no hay correos guardados.",
        "mail_select": "📂 <b>Selecciona un correo:</b>",
        "mail_not_found": "❌ Correo no encontrado.",
        "mail_switched": "📧 Correo activo cambiado a:\n<code>{addr}</code>",
        "mail_err_load": "❌ No se pudo cargar el correo: {err}",
        "qr_ask_text": "📱 Envíame cualquier texto o URL para convertirlo en código QR.",
        "qr_caption": "📱 QR para:\n<code>{payload}</code>",
        "wifi_ask": "📶 Envía los datos del Wi-Fi así:\n<code>NombreRed Contraseña</code>\n(Omite la contraseña para redes abiertas.)",
        "wifi_caption": "📶 QR Wi-Fi para <b>{ssid}</b>\n<i>Escanea con la cámara para conectarte.</i>",
        "qr_menu": "📱 <b>Estudio QR Inteligente</b>\n\nElige una opción o envía una foto QR para escanearla:",
        "clean_ask": "🧹 Envíame cualquier enlace para expandirlo y quitar rastreadores:",
        "clean_err": "❌ No se pudo limpiar el enlace: {err}",
        "clean_result": "🧹 <b>Enlace limpio</b>\n\n<code>{cleaned}</code>\n\n• Redirecciones seguidas: <b>{hops}</b>\n• Rastreadores quitados: <code>{removed}</code>",
        "clean_none": "Ninguno",
        "pass_result": "🔐 <b>Credenciales generadas</b>\n\nContraseña segura ({length} car.):\n<code>{pw}</code>\n\nFrase de paso:\n<code>{phrase}</code>\n\n<i>⏳ Este mensaje se borrará en 60 segundos por seguridad.</i>",
        "recon_ask": "🌐 Envía un dominio o IP pública (ej. <code>example.com</code>).",
        "recon_none": "No se encontraron registros públicos DNS o IP.",
        "exif_info": "🖼️ <b>Limpiador de Metadatos EXIF</b>\n\nEnvía cualquier imagen como <b>Archivo / Documento</b> (no como foto comprimida) y eliminaré coordenadas GPS, cámara y fecha.",
        "fallback_text": "¡Usa /start para elegir una herramienta o pega un enlace para limpiarlo!",
        "photo_no_qr": "🔍 No se detectó ningún código QR en la foto.\n<i>(Nota: Para quitar EXIF, envía la imagen como <b>Archivo/Documento</b>.)</i>",
        "photo_qr_title": "📱 <b>Código QR decodificado</b>\n",
        "doc_not_image": "📄 Envía un archivo de imagen (PNG/JPG/WEBP) para quitar EXIF.",
        "doc_too_large": "❌ La imagen es demasiado grande (máx. 15 MB).",
        "doc_exif_done": "🖼️ <b>¡Metadatos eliminados!</b>\nEtiquetas borradas: <code>{tags}</code>",
        "doc_exif_none": "Ninguna encontrada (re-codificado limpio)",
        "doc_also_qr": "\n\n📱 <b>También se encontró QR:</b> <code>{qr}</code>",
        "owner_only": "⛔ Solo para el propietario.",
        "secret_ask": "🤫 Envía el texto secreto. Generaré un enlace de un solo uso que se autodestruye al leerlo:",
        "secret_created": "🤫 <b>Enlace autodestructivo listo</b>\n\nComparte este enlace:\n<code>{link}</code>\n\n<i>⚠️ Se eliminará permanentemente en cuanto alguien lo abra.</i>",
        "secret_opened": "🤫 <b>Nota secreta (eliminada)</b>\n\n<code>{content}</code>\n\n<i>🔥 Esta nota ha sido borrada para siempre.</i>",
        "secret_missing": "💨 Esta nota secreta no existe o ya fue leída y destruida.",
        "rate_ask": "💱 Envía la consulta (ej. <code>100 usd eur</code> o <code>0.5 btc usd</code>):",
        "rate_result": "💱 <b>Conversión</b>\n\n<code>{amount} {src}</code> = <b><code>{result} {dst}</code></b>",
        "ssl_ask": "🔒 Envía un dominio para revisar su certificado SSL y subdominios (ej. <code>github.com</code>):",
        "emailcheck_ask": "📨 Envía un correo o dominio para revisar MX, SPF y DMARC (ej. <code>user@gmail.com</code>):",
        "devtools_menu": "🧰 <b>Herramientas Dev y Archivos</b>\n\nElige una opción, envía un <b>PDF/Imagen</b> para limpiar metadatos y obtener su hash, o <b>reenvía</b> cualquier mensaje:",
        "hash_ask": "#️⃣ Envía cualquier texto para calcular MD5, SHA-1, SHA-256 y SHA-512:",
        "hash_result": "#️⃣ <b>Hashes</b> ({size} bytes)\n\n• <b>MD5:</b> <code>{md5}</code>\n• <b>SHA-1:</b> <code>{sha1}</code>\n• <b>SHA-256:</b> <code>{sha256}</code>",
        "jwt_ask": "🪪 Pega un token JWT para decodificar su cabecera y payload:",
        "b64_ask_enc": "🔐 Envía texto para codificar en Base64:",
        "b64_ask_dec": "🔓 Envía texto Base64 para decodificar:",
        "pdf_info": "📄 <b>Limpiador y Extractor PDF</b>\n\n¡Envía cualquier <b>archivo PDF</b> para eliminar metadatos ocultos y extraer su texto!",
        "pdf_done": "📄 <b>¡PDF limpiado!</b> ({pages} págs.)\nMetadatos borrados: <code>{tags}</code>\nSHA-256: <code>{sha256}</code>",
        "pdf_err": "❌ No se pudo procesar el PDF: {err}",
        "forward_info_prompt": "🔎 <b>Inspeccionar Reenvío</b>\n\nReenvíame cualquier mensaje, publicación de canal, sticker o archivo y te mostraré su Chat ID, File ID y metadatos.",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    """Return translated string for lang, falling back to English."""
    lang_dict = STRINGS.get(lang, STRINGS["en"])
    template = lang_dict.get(key, STRINGS["en"].get(key, key))
    return template.format(**kwargs) if kwargs else template
