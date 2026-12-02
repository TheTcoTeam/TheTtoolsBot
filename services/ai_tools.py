"""AI utilities: Voice transcription, translation, and summarization (Gemini / Groq / free fallback)."""

import base64
import re
import httpx

import config
from services import privacy, tempmail

LANG_NAMES = {
    "en": "English",
    "fa": "Persian (Farsi)",
    "ru": "Russian",
    "es": "Spanish",
    "ar": "Arabic",
    "fr": "French",
    "de": "German",
    "tr": "Turkish",
}


async def _gemini_generate(parts: list[dict]) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            url,
            params={"key": config.GEMINI_API_KEY},
            json={"contents": [{"parts": parts}]},
        )
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()


async def _groq_chat(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()


async def transcribe_audio(audio_bytes: bytes, mime_type: str = "audio/ogg") -> str:
    """Transcribe voice/audio bytes using Gemini or Groq Whisper."""
    if config.GROQ_API_KEY:
        ext = "ogg" if "ogg" in mime_type else "mp3"
        async with httpx.AsyncClient(timeout=40.0) as client:
            resp = await client.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
                data={"model": "whisper-large-v3-turbo"},
                files={"file": (f"voice.{ext}", audio_bytes, mime_type)},
            )
            resp.raise_for_status()
            return resp.json().get("text", "").strip()

    if config.GEMINI_API_KEY:
        b64 = base64.b64encode(audio_bytes).decode("ascii")
        return await _gemini_generate(
            [
                {"text": "Transcribe this audio accurately in its original language. Return only the transcript."},
                {"inline_data": {"mime_type": mime_type, "data": b64}},
            ]
        )

    raise RuntimeError("NO_AI_KEY")


async def translate_text(text: str, target_lang: str = "en") -> str:
    """Translate text using Gemini/Groq if configured, or free MyMemory API fallback."""
    target_code = target_lang.lower().strip()[:5]
    target_name = LANG_NAMES.get(target_code, target_code)

    prompt = f"Translate the following text into {target_name}. Return ONLY the translation:\n\n{text[:3500]}"
    if config.GEMINI_API_KEY:
        return await _gemini_generate([{"text": prompt}])
    if config.GROQ_API_KEY:
        return await _groq_chat(prompt)

    # Free no-key fallback via MyMemory (auto-detect source via 'autodetect' is not always supported,
    # so use 'en' if target != 'en' else 'fa' or detect Persian/Cyrillic characters)
    src_guess = "en"
    if re.search(r"[\u0600-\u06FF]", text):
        src_guess = "fa"
    elif re.search(r"[\u0400-\u04FF]", text):
        src_guess = "ru"
    if src_guess == target_code:
        src_guess = "en" if target_code != "en" else "es"

    async with httpx.AsyncClient(timeout=12.0) as client:
        resp = await client.get(
            "https://api.mymemory.translated.net/get",
            params={"q": text[:490], "langpair": f"{src_guess}|{target_code}"},
        )
        resp.raise_for_status()
        translated = resp.json().get("responseData", {}).get("translatedText", "")
        if not translated:
            raise ValueError("Translation service returned empty response.")
        return translated


async def fetch_url_text(url: str) -> str:
    """Safely fetch a public web page and extract clean readable text."""
    if not privacy.is_safe_public_url(url):
        raise ValueError("URL is invalid or points to a non-public address.")
    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0 (compatible; TheTtoolsBot/1.0)"})
        resp.raise_for_status()
        return tempmail.strip_html(resp.text)[:6000]


async def summarize_input(text_or_url: str, output_lang: str = "en") -> str:
    """Summarize text or a public article URL into concise bullet points."""
    content = text_or_url.strip()
    if content.startswith(("http://", "https://")):
        content = await fetch_url_text(content)
        if not content:
            raise ValueError("Could not extract readable text from that URL.")

    lang_name = LANG_NAMES.get(output_lang, "English")
    prompt = (
        f"Summarize the following content into 3 to 5 clear, concise bullet points in {lang_name}:\n\n"
        f"{content[:5000]}"
    )
    if config.GEMINI_API_KEY:
        return await _gemini_generate([{"text": prompt}])
    if config.GROQ_API_KEY:
        return await _groq_chat(prompt)

    # Lightweight extractive fallback if no AI key is configured
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", content) if len(s.strip()) > 25]
    if not sentences:
        return content[:500]
    return "\n".join(f"• {s}" for s in sentences[:4])
