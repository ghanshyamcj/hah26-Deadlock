# 🛡️ Scam Shield

**Accessible scam-message detector for the UAE — verdict in plain words, spoken aloud in English or Arabic.**

Paste any SMS, WhatsApp or email → get 🔴 SCAM / 🟡 SUSPICIOUS / 🟢 SAFE, a 0–100 risk score, the red flags, and what to do.

## How it works — hybrid detection
```
message ─► Rule engine (offline regex)  ─┐
        └► LLM (Gemini → Groq fallback) ─┴► Hybrid score ─► Verdict + explanation + voice
```
- **Rule engine:** OTP/PIN requests, urgency, payment demands, shortened links, look-alike domains of UAE brands (RTA, Salik, banks, Emirates Post), suspicious TLDs.
- **AI layer:** structured JSON classification + plain-language EN/AR explanation.
- **Scoring:** 60% AI + 40% rules; a strong rule hit can never be averaged down.
- **Resilient:** if the AI is unavailable, the rule engine still returns a verdict.

## Project structure (3-tier)
```
app.py              # Tier 1 – Streamlit UI (presentation only)
core/
  pipeline.py       # Tier 2 – orchestrates the detection flow
  rules.py          #          offline rule engine
  ai.py             #          LLM layer with fallback
  scoring.py        #          hybrid scoring + fallback explanations
  tts.py            #          text-to-speech (EN/AR)
  config.py         # Tier 3 – keys & model IDs from secrets/env
data/samples.py     #          demo messages
```

## Run locally
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # add your keys
streamlit run app.py
```

## Tech
Python · Streamlit · Google Gemini · Groq · gTTS · deployed on Streamlit Community Cloud

## Roadmap
Screenshot upload (OCR via Gemini) · WhatsApp forward-to-check bot · browser extension · telecom/bank partnership
