"""Tier 2 – Voice output: text-to-speech in English or Arabic (gTTS)."""
import io


def speak(text, lang="en"):
    from gtts import gTTS
    buf = io.BytesIO()
    gTTS(text=text, lang=lang).write_to_fp(buf)
    return buf.getvalue()
