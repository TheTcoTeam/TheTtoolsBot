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
        "help_text": (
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
        "help_text": (
            "📖 <b>دستورات ربات</b>\n\n"
            "<b>ایمیل موقت</b>\n"
            "• <code>/newmail [prefix]</code> — ساخت ایمیل موقت\n"
            "• <code>/inbox</code> — بررسی صندوق و استخراج کد تایید\n"
            "• <code>/burn</code> — حذف ایمیل فعال\n\n"
            "<b>استودیو QR</b>\n"
            "• <code>/qr &lt;متن یا لینک&gt;</code> — ساخت کد QR\n"
            "• <code>/wifi &lt;نام وای‌فای&gt; [رمز]</code> — ساخت QR وای‌فای\n"
            "• ارسال هر <b>عکس QR</b> برای رمزگشایی و بررسی امن\n\n"
            "<b>حریم خصوصی و بررسی</b>\n"
            "• <code>/clean &lt;لینک&gt;</code> — باز کردن لینک کوتاه و حذف ردیاب‌ها\n"
            "• <code>/pass [طول]</code> — ساخت رمز عبور با حذف خودکار\n"
            "• <code>/recon &lt;دامنه|IP&gt;</code> — DNS، موقعیت IP و هدرهای امنیتی\n"
            "• ارسال عکس به صورت <b>فایل (Document)</b> برای حذف اطلاعات EXIF"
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
        "help_text": (
            "📖 <b>Команды</b>\n\n"
            "<b>Временная почта</b>\n"
            "• <code>/newmail [префикс]</code> — Создать временную почту\n"
            "• <code>/inbox</code> — Проверить входящие и OTP-коды\n"
            "• <code>/burn</code> — Удалить активный ящик\n\n"
            "<b>QR Студия</b>\n"
            "• <code>/qr &lt;текст или ссылка&gt;</code> — Создать QR-код\n"
            "• <code>/wifi &lt;имя&gt; [пароль]</code> — QR для Wi-Fi\n"
            "• Отправьте <b>фото QR</b> для безопасного сканирования\n\n"
            "<b>Приватность и проверка</b>\n"
            "• <code>/clean &lt;url&gt;</code> — Раскрыть и очистить ссылку от трекеров\n"
            "• <code>/pass [длина]</code> — Пароль с автоудалением\n"
            "• <code>/recon &lt;домен|ip&gt;</code> — DNS, Geo/ASN и заголовки\n"
            "• Отправьте картинку как <b>Файл</b>, чтобы удалить EXIF"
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
        "help_text": (
            "📖 <b>Comandos</b>\n\n"
            "<b>Correo Temporal</b>\n"
            "• <code>/newmail [prefijo]</code> — Crear correo temporal\n"
            "• <code>/inbox</code> — Ver bandeja y extraer códigos OTP\n"
            "• <code>/burn</code> — Eliminar correo activo\n\n"
            "<b>Estudio QR</b>\n"
            "• <code>/qr &lt;texto o url&gt;</code> — Generar código QR\n"
            "• <code>/wifi &lt;red&gt; [clave]</code> — Código QR de Wi-Fi\n"
            "• Envía cualquier <b>foto QR</b> para decodificarla\n\n"
            "<b>Privacidad y Recon</b>\n"
            "• <code>/clean &lt;url&gt;</code> — Expandir y quitar rastreadores\n"
            "• <code>/pass [longitud]</code> — Contraseña con borrado automático\n"
            "• <code>/recon &lt;dominio|ip&gt;</code> — DNS, Geo/ASN y cabeceras\n"
            "• Envía una imagen como <b>Archivo</b> para quitar metadatos EXIF"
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
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    """Return translated string for lang, falling back to English."""
    lang_dict = STRINGS.get(lang, STRINGS["en"])
    template = lang_dict.get(key, STRINGS["en"].get(key, key))
    return template.format(**kwargs) if kwargs else template
