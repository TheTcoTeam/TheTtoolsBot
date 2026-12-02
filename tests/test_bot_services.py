"""Comprehensive unit and round-trip tests for TheTtoolsBot."""

from io import BytesIO
import os
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from pypdf import PdfReader, PdfWriter

import db
import i18n
from services import ai_tools, dev_tools, media_tools, osint_web, pdf_tools, privacy, qr, rates, reminders, tempmail


class TestI18n(unittest.TestCase):
    def test_all_languages_have_identical_keys(self):
        en_keys = set(i18n.STRINGS["en"].keys())
        for lang in i18n.SUPPORTED_LANGS:
            self.assertEqual(en_keys, set(i18n.STRINGS[lang].keys()), f"Key mismatch for {lang}")

    def test_fallback_to_english(self):
        self.assertEqual(i18n.t("xx", "btn_home"), i18n.STRINGS["en"]["btn_home"])


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.tmp.close()
        self.patcher = patch.object(db, "DB_PATH", self.tmp.name)
        self.patcher.start()
        db.init_db()

    def tearDown(self):
        self.patcher.stop()
        if os.path.exists(self.tmp.name):
            os.unlink(self.tmp.name)

    def test_lang_and_mode_persistence(self):
        self.assertIsNone(db.get_user_lang(123))
        db.set_user_lang(123, "fa")
        self.assertEqual(db.get_user_lang(123), "fa")

        db.set_user_mode(123, "await_qr")
        self.assertEqual(db.get_user_mode(123), "await_qr")
        db.set_user_mode(123, "")
        self.assertEqual(db.get_user_mode(123), "")

    def test_secret_note_burn_after_reading(self):
        token = db.create_secret_note(123, "top-secret-payload")
        self.assertTrue(len(token) >= 10)
        first_read = db.consume_secret_note(token)
        self.assertEqual(first_read, "top-secret-payload")
        second_read = db.consume_secret_note(token)
        self.assertIsNone(second_read)

    def test_mail_lifecycle(self):
        db.save_mail_account(1, "a@mail.tm", "pw1", "tok1", "id1")
        db.save_mail_account(1, "b@mail.tm", "pw2", "tok2", "id2")
        active = db.get_active_mail(1)
        self.assertEqual(active["address"], "b@mail.tm")

        mails = db.list_user_mails(1)
        self.assertEqual(len(mails), 2)
        first_id = [m["id"] for m in mails if m["address"] == "a@mail.tm"][0]
        switched = db.switch_active_mail(1, first_id)
        self.assertEqual(switched["address"], "a@mail.tm")

        burned = db.burn_active_mail(1)
        self.assertEqual(burned["address"], "a@mail.tm")
        self.assertIsNone(db.get_active_mail(1))


class TestQRAndPrivacy(unittest.TestCase):
    def test_qr_round_trip(self):
        payload = "https://github.com/TheTcoTeam/TheTtoolsBot"
        png = qr.generate_qr_png(payload)
        decoded = qr.decode_qr_from_bytes(png)
        self.assertEqual(decoded, [payload])

    def test_wifi_qr_round_trip(self):
        payload = qr.build_wifi_payload("MyHome;Net", "pass:1234", "WPA")
        png = qr.generate_qr_png(payload)
        decoded = qr.decode_qr_from_bytes(png)
        self.assertEqual(decoded, [r"WIFI:T:WPA;S:MyHome\;Net;P:pass\:1234;;"])

    def test_strip_tracking_params(self):
        cleaned, removed = privacy.strip_tracking_params(
            "https://example.com/post?id=42&utm_source=ig&fbclid=abc123&si=xyz"
        )
        self.assertEqual(cleaned, "https://example.com/post?id=42")
        self.assertEqual(set(removed), {"utm_source", "fbclid", "si"})

    def test_ssrf_blocks_private_urls(self):
        self.assertFalse(privacy.is_safe_public_url("http://127.0.0.1/admin"))
        self.assertFalse(privacy.is_safe_public_url("http://localhost:8000"))
        self.assertFalse(privacy.is_safe_public_url("http://192.168.1.1"))
        self.assertFalse(privacy.is_safe_public_url("ftp://example.com"))

    def test_strip_exif_from_bytes(self):
        img = Image.new("RGB", (32, 32), color=(10, 20, 30))
        exif = img.getexif()
        exif[0x010F] = "TestCameraMaker"
        buf = BytesIO()
        img.save(buf, format="JPEG", exif=exif.tobytes())

        clean_bytes, stripped_tags, ext = privacy.strip_exif_from_bytes(buf.getvalue())
        self.assertEqual(ext, "jpg")
        self.assertIn("Make", stripped_tags)
        with Image.open(BytesIO(clean_bytes)) as clean_img:
            self.assertEqual(len(clean_img.getexif()), 0)

    def test_password_and_passphrase(self):
        pw = privacy.generate_password(20)
        self.assertEqual(len(pw), 20)
        phrase = privacy.generate_passphrase(5)
        self.assertEqual(len(phrase.split("-")), 5)


class TestPDFAndDevTools(unittest.TestCase):
    def test_pdf_strip_metadata(self):
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.add_metadata({"/Author": "Secret Author", "/Title": "Secret Title"})
        buf = BytesIO()
        writer.write(buf)

        clean_bytes, removed = pdf_tools.strip_pdf_metadata(buf.getvalue())
        self.assertEqual(removed.get("Author"), "Secret Author")
        self.assertEqual(removed.get("Title"), "Secret Title")

        reader = PdfReader(BytesIO(clean_bytes))
        self.assertEqual(len(reader.pages), 1)
        self.assertFalse(reader.metadata)

    def test_hashing_and_base64(self):
        h = dev_tools.hash_bytes(b"hello")
        self.assertEqual(h["size"], 5)
        self.assertEqual(
            h["sha256"],
            "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
        )
        enc = dev_tools.b64_encode("TheTtoolsBot")
        self.assertEqual(dev_tools.b64_decode(enc), "TheTtoolsBot")

    def test_decode_jwt(self):
        # {"alg":"HS256","typ":"JWT"}.{"sub":"123","exp":1700000000}.sig
        token = (
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
            "eyJzdWIiOiIxMjMiLCJleHAiOjE3MDAwMDAwMDB9."
            "signature"
        )
        res = dev_tools.decode_jwt(token)
        self.assertEqual(res["header"]["alg"], "HS256")
        self.assertEqual(res["payload"]["sub"], "123")
        self.assertTrue(res["expired"])

        with self.assertRaises(ValueError):
            dev_tools.decode_jwt("not-a-jwt")


class TestRatesAndTempMailAndOsint(unittest.IsolatedAsyncioTestCase):
    def test_parse_rate_query(self):
        self.assertEqual(rates.parse_rate_query("100 usd eur"), (100.0, "USD", "EUR"))
        self.assertEqual(rates.parse_rate_query("0.5 btc to usd"), (0.5, "BTC", "USD"))
        self.assertEqual(rates.parse_rate_query("btc usd"), (1.0, "BTC", "USD"))
        with self.assertRaises(ValueError):
            rates.parse_rate_query("-5 usd eur")

    def test_tempmail_otp_extraction(self):
        codes, links = tempmail.extract_otps_and_links(
            "Copyright 2026. Your verification code is 492810. Click https://example.com/verify?t=1"
        )
        self.assertEqual(codes, ["492810"])
        self.assertEqual(links, ["https://example.com/verify?t=1"])

    async def test_osint_validation(self):
        with self.assertRaises(ValueError):
            await osint_web.recon_target("127.0.0.1")
        with self.assertRaises(ValueError):
            await osint_web.inspect_ssl("not_a_domain")
        with self.assertRaises(ValueError):
            await osint_web.check_email_hygiene("invalid")


class TestEverydayFeatures(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.tmp.close()
        self.patcher = patch.object(db, "DB_PATH", self.tmp.name)
        self.patcher.start()
        db.init_db()

    def tearDown(self):
        self.patcher.stop()
        if os.path.exists(self.tmp.name):
            os.unlink(self.tmp.name)

    def test_sticker_512_resize(self):
        img = Image.new("RGB", (1024, 512), color=(255, 0, 0))
        buf = BytesIO()
        img.save(buf, format="JPEG")
        sticker_png = media_tools.prepare_sticker_png(buf.getvalue())
        with Image.open(BytesIO(sticker_png)) as out:
            self.assertEqual(out.format, "PNG")
            self.assertEqual(out.mode, "RGBA")
            self.assertEqual(max(out.size), 512)
            self.assertEqual(out.size, (512, 256))

    def test_image_convert_and_compress(self):
        img = Image.new("RGBA", (800, 600), color=(0, 128, 255, 180))
        buf = BytesIO()
        img.save(buf, format="PNG")
        out_bytes, orig_size, new_size, ext = media_tools.convert_and_compress_image(
            buf.getvalue(), target_fmt="JPEG", quality=70
        )
        self.assertEqual(ext, "jpg")
        self.assertGreater(new_size, 0)
        with Image.open(BytesIO(out_bytes)) as out:
            self.assertEqual(out.format, "JPEG")
            self.assertEqual(out.mode, "RGB")

    def test_photo_and_pdf_merge(self):
        img = Image.new("RGB", (100, 100), color=(20, 40, 60))
        img_buf = BytesIO()
        img.save(img_buf, format="PNG")

        w = PdfWriter()
        w.add_blank_page(width=200, height=200)
        pdf_buf = BytesIO()
        w.write(pdf_buf)

        chat_id = 999999
        pdf_tools.clear_merge_items(chat_id)
        self.assertEqual(pdf_tools.add_merge_item(chat_id, "image", img_buf.getvalue()), 1)
        self.assertEqual(pdf_tools.add_merge_item(chat_id, "pdf", pdf_buf.getvalue()), 2)
        items = pdf_tools.pop_merge_items(chat_id)
        self.assertEqual(len(items), 2)

        merged = pdf_tools.merge_items_to_pdf(items)
        reader = PdfReader(BytesIO(merged))
        self.assertEqual(len(reader.pages), 2)

    def test_reminder_parser_and_db_firing(self):
        self.assertEqual(reminders.parse_reminder("30m check oven"), (1800, "check oven"))
        self.assertEqual(reminders.parse_reminder("in 2 hours to call mom"), (7200, "call mom"))
        self.assertEqual(reminders.parse_reminder("1h30m meeting"), (5400, "meeting"))
        with self.assertRaises(ValueError):
            reminders.parse_reminder("hello world")

        db.add_reminder(42, "take medicine", 1000)
        due = db.get_due_reminders(1000)
        self.assertEqual(len(due), 1)
        self.assertEqual(due[0]["text"], "take medicine")
        # Second poll must return empty
        self.assertEqual(db.get_due_reminders(1005), [])

    async def test_ai_fallbacks_without_key(self):
        summary = await ai_tools.summarize_input(
            "First important sentence about technology. Second key point about privacy. Third detail about bots."
        )
        self.assertIn("First important sentence", summary)
        with self.assertRaises(RuntimeError):
            await ai_tools.transcribe_audio(b"fake-ogg")


if __name__ == "__main__":
    unittest.main()
