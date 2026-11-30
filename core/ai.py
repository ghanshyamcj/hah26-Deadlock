"""Tier 2 – AI layer: LLM analysis with automatic fallback (Gemini -> Groq -> None)."""
import json
import re

from core import config

SYSTEM_PROMPT = """You are a fraud-detection assistant protecting elderly and low-vision
people in the UAE. Analyse the message for scam/phishing indicators (fake fines, toll/Salik,
RTA, police, bank account blocked, OTP requests, parcel held, prizes, job offers,
look-alike links). Reply ONLY with JSON:
{"verdict": "SCAM" | "SUSPICIOUS" | "SAFE",
 "risk_score": 0-100,
 "red_flags": ["short phrase", ...],
 "explanation_en": "2-3 very simple sentences a grandparent understands, saying what to do",
 "explanation_ar": "the same explanation in simple Arabic"}"""


def parse_json(raw):
    raw = raw.strip()
    m = re.search(r"\{.*\}", raw, re.S)
    return json.loads(m.group(0) if m else raw)


def ask_gemini(text):
    from google import genai
    client = genai.Client(api_key=config.GEMINI_KEY, http_options={"timeout": 20000})
    resp = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=f"{SYSTEM_PROMPT}\n\nMESSAGE:\n{text}",
        config={"response_mime_type": "application/json", "temperature": 0.1},
    )
    return parse_json(resp.text)


def ask_groq(text):
    from groq import Groq
    client = Groq(api_key=config.GROQ_KEY, timeout=15, max_retries=1)
    resp = client.chat.completions.create(
        model=config.GROQ_MODEL,
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": f"MESSAGE:\n{text}"}],
        response_format={"type": "json_object"},
        temperature=0.1,
    )
    return parse_json(resp.choices[0].message.content)


def ai_scan(text, errors=None):
    """Try Gemini, then Groq. Return (result dict or None, engine name)."""
    errors = errors if errors is not None else []
    for key, fn, name in ((config.GEMINI_KEY, ask_gemini, "Gemini"), (config.GROQ_KEY, ask_groq, "Groq")):
        if not key:
            continue
        try:
            return fn(text), name
        except Exception as e:  # rate limit, network, bad JSON...
            errors.append(f"{name}: {e}")
    return None, "Rules only (offline)"




IMAGE_PROMPT = SYSTEM_PROMPT + """
The message is provided as a SCREENSHOT. First read ALL the text in the image exactly,
and add it to the JSON as "extracted_text"."""


def ai_scan_image(image_bytes, mime_type="image/png", errors=None):
    """Read a screenshot with Gemini (vision) and analyse it.
    Returns (result dict incl. 'extracted_text', engine name) or (None, reason)."""
    errors = errors if errors is not None else []
    if not config.GEMINI_KEY:
        return None, "No Gemini key"
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=config.GEMINI_KEY, http_options={"timeout": 20000})
        resp = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=[IMAGE_PROMPT, types.Part.from_bytes(data=image_bytes, mime_type=mime_type)],
            config={"response_mime_type": "application/json", "temperature": 0.1},
        )
        return parse_json(resp.text), "Gemini Vision"
    except Exception as e:
        errors.append(f"Gemini Vision: {e}")
        return None, "Image reading failed"
