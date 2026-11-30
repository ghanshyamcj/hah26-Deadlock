# 🛡️ AmanGuard | حارس أمان

**Your trusted scam-protection partner — an accessible scam-message detector for the UAE.**
Paste a message or upload a screenshot → get a clear verdict, spoken aloud in **English or Arabic**.

> Built for the Accessibility track: designed for elderly, low-vision and Arabic-first users who can't easily spot a fake link.

---

## ✨ Features
| | Feature |
|---|---|
| 🔴🟡🟢 | Clear verdict — **SCAM / SUSPICIOUS / SAFE** with a 0–100 risk score |
| 📷 | **Screenshot upload** — Gemini Vision reads the text from the image (no copy-paste needed) |
| 🔊 | **Voice output** in English and Arabic |
| 🌐 | **Fully bilingual UI** — Arabic mode switches to right-to-left layout, Arabic samples and advice |
| 🔠 | **Adjustable text size** (A / A+ / A++) and high-contrast design |
| 🚩 | Plain-language red flags and "what to do" steps |
| 📲 | **Warn my family** — one tap shares a WhatsApp warning |
| 🕘 | Recent checks history (session only) |
| ⚡ | **Works offline** — rule engine still gives a verdict if the AI is unavailable |
| 🔒 | **Nothing is stored** — no login, no database |

---

## 🧠 How it works — hybrid detection
```
text or screenshot
      │
      ├─► Rule engine (offline regex, EN + AR) ─┐
      │                                          ├─► Hybrid score ─► Verdict + explanation + voice
      └─► LLM: Gemini → Groq fallback ──────────┘
```
- **Rule engine:** OTP/PIN requests, urgency & threats, payment/fine demands, prizes, job scams, parcel lures, personal-data requests, shortened links, **look-alike domains** of UAE brands (RTA, Salik, Dubai Police, banks, Emirates Post, UAE Pass), suspicious TLDs. Official `.gov.ae` domains are trusted.
- **AI layer:** structured JSON classification with a plain-language explanation in English and Arabic. Gemini is the primary model, Groq takes over automatically on errors or rate limits, with 20s timeouts so the app never hangs.
- **Scoring:** `final = 60% AI + 40% rules` — and a strong rule hit (≥60) can never be averaged down.

---

## 📁 Project structure (3-tier)
```
app.py              # Tier 1 – Presentation: bilingual Streamlit UI
core/
  pipeline.py       # Tier 2 – orchestrates text & screenshot analysis
  rules.py          #          offline rule engine (EN + AR)
  ai.py             #          Gemini / Groq / Gemini Vision with fallback & timeouts
  scoring.py        #          hybrid scoring + offline explanations
  tts.py            #          text-to-speech (gTTS, EN/AR)
  config.py         # Tier 3 – keys & model IDs from secrets / env
data/samples.py     #          demo messages
```

---

## 🚀 Run locally
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # add your keys
streamlit run app.py
```
`secrets.toml`:
```toml
GEMINI_API_KEY = "..."
GROQ_API_KEY   = "..."
GEMINI_MODEL   = "gemini-3.8-flash"
GROQ_MODEL     = "openai/gpt-oss-120b"
```

## 🛠️ Tech
Python · Streamlit · Google Gemini (text + vision) · Groq · gTTS · Streamlit Community Cloud

## 📊 Why it matters
- 40,000+ UAE residents fell victim to scams in a year; only 9% fully recovered their losses (GASA / BioCatch)
- Scam messages in the UAE rose ~35% last year (UAE Cyber Security Council)
- 92% of UAE consumers worry family or friends will fall for a scam (Visa)

## 🗺️ Roadmap
WhatsApp "forward-to-check" bot · optional family alerts · browser extension · telecom & bank partnerships

---
*Team Deadlock · Hackathon 2026*
