# 🛡️ AmanGuard | حارس أمان

**An accessible scam-message detector for the UAE.** Paste a message or upload a screenshot, and AmanGuard gives a clear verdict, spoken aloud in **English or Arabic**.

**Track:** 02 Accessibility · **Team:** Deadlock · **Hackathon:** HAH26 (ACM-W BPDC)
**🔗 Live demo:** https://amanguard.streamlit.app/ · **📑 Pitch deck:** [`/pitch`](pitch/)

---

## 1. The problem
Scam SMS and WhatsApp messages in the UAE keep rising: fake Salik and RTA fines, "your bank account is blocked, send your OTP", parcel-fee lures, fake job offers.
- 40,000+ UAE residents fell victim to scams in one year, and only 9% fully recovered their losses (GASA / BioCatch, 2024)
- Scam messages in the UAE rose about 35% in a year (UAE Cyber Security Council)
- 92% of UAE consumers worry that family or friends will fall for a scam (Visa)

**Who is most at risk:** elderly, low-vision and Arabic-first users. They often can't read small text or judge whether a link is real, and existing tools assume they can. That's why we chose the **Accessibility** track.

---

## 2. Our solution
AmanGuard checks one message and answers in plain words:

| | Feature |
|---|---|
| 🔴🟡🟢 | Verdict: **SCAM / SUSPICIOUS / SAFE**, with a 0–100 risk score |
| 📷 | **Screenshot upload**: the text is read from the image, no copy-paste needed |
| 🔊 | **Voice output** in English and Arabic |
| 🌐 | **Bilingual UI**: Arabic mode switches to a right-to-left layout with Arabic samples and advice |
| 🔠 | Adjustable text size (A / A+ / A++), high-contrast design, large buttons |
| 🚩 | Plain-language red flags and "what to do" steps |
| 📲 | **Warn my family**: one tap shares a WhatsApp warning |
| ⚡ | **Works offline**: the rule engine still gives a verdict if the AI is unavailable |
| 🔒 | No login and no database. AmanGuard does not store messages |

### Architecture (3-tier)
```
           text  ─┐                    ┌─► Rule engine (offline, EN + AR) ─┐
                  ├─► core/pipeline.py ┤                                   ├─► Hybrid score ─► verdict + explanation + voice
     screenshot  ─┘                    └─► LLM: Gemini → Groq fallback ────┘
```
```
app.py              # Tier 1, presentation: bilingual Streamlit UI
core/
  pipeline.py       # Tier 2, logic: orchestrates text and screenshot analysis
  rules.py          #   offline rule engine (English + Arabic)
  ai.py             #   Gemini / Groq / Gemini Vision with fallbacks and timeouts
  scoring.py        #   hybrid scoring + offline explanations
  tts.py            #   text-to-speech (EN / AR)
  config.py         # Tier 3, config: keys and model IDs from secrets / env
data/samples.py     #   demo messages
```

---

## 3. The AI / data component

### What it does
1. **Rule engine (deterministic, offline).** Weighted regex rules in English and Arabic detect: requests for an OTP, PIN or CVV; urgency and threats; payment or fine demands; prizes; job and easy-money offers; parcel lures; requests for personal data; pressure to click a link; shortened links; **look-alike domains** of UAE brands (e.g. `dubaipolice2.com` vs `dubaipolice.gov.ae`); and suspicious domain endings. Official `.gov.ae` domains are trusted. Genuine OTP messages that say "never share this code" are not flagged.
2. **LLM classifier.** Gemini (primary) or Groq (fallback) returns structured JSON: `verdict`, `risk_score`, `red_flags`, and a simple explanation in English and Arabic.
3. **Vision.** For screenshots, Gemini Vision reads the text from the image. The rule engine then also checks that text. Images are resized before sending to keep responses fast.
4. **Hybrid score.** `final = 60% AI + 40% rules`. A strong rule hit (≥ 60) can never be averaged down. ≥ 60 = SCAM, 30–59 = SUSPICIOUS, < 30 = SAFE.

### Why this design
- **Rules alone** are fast and explainable but miss new wording. **An LLM alone** understands context but can fail, hit rate limits, or be talked out of a verdict. Combining them gives each one's strengths and covers the other's weaknesses.
- **Reliability for a safety tool:** timeouts (20s for text, 45s for images), automatic fallback from Gemini to Groq, and a lighter vision model as a backup.
- **Fail-safe UX:** if a screenshot can't be read, AmanGuard says it **could not check** the message. It never shows "Looks safe" for a message it didn't analyse. If text and a screenshot are both given, it asks for only one, so it's always clear what was checked.

### How we tested it
| Test | Result |
|---|---|
| 5 UAE-style scam messages (Salik recharge, prize draw, job offer, UAE Pass, Dubai Police fine) | All flagged by the rule engine alone; all 🔴 with AI |
| 5 genuine messages (bank card alert, OTP with "never share", DEWA bill, Amazon shipping, personal message) | All score **0** on the rule engine (no false alarms) |
| 4 built-in samples (3 scams + 1 genuine) | Correct verdicts with and without AI |
| Arabic samples (3 scams + 1 genuine) | Scams 🟡 offline / 🔴 with AI; genuine 🟢 |
| Real screenshot of a Dubai Police thread (one real message, one fake) | 🔴 SCAM (81) via Gemini Vision; the rules flag `dubaipolice2.com` as a look-alike and trust `dubaipolice.gov.ae` |
| **Offline mode** (API keys removed) | Every sample still gets a verdict from the rule engine |
| **AI failures seen during the event** (Gemini 503 and 504) | App switched to Groq automatically, with no freeze |
| Edge cases: empty input, a link on its own, a long email, text and screenshot together | Handled with clear messages |

These tests were run manually during the hackathon. Over time, the rule weights would need checking against a larger labelled dataset.

---

## 4. Models, libraries, APIs and credits
| Component | Use | License / terms |
|---|---|---|
| [Google Gemini API](https://ai.google.dev/) (`gemini-3.5-flash`, `gemini-3.5-flash-lite`) | Text classification + screenshot reading | Google Gemini API Terms of Service |
| [Groq API](https://console.groq.com/) (`openai/gpt-oss-120b`) | Fallback classifier | Groq Terms of Service; gpt-oss model weights: Apache 2.0 |
| [Streamlit](https://streamlit.io/) | Web UI + hosting (Community Cloud) | Apache 2.0 |
| [google-genai](https://github.com/googleapis/python-genai) | Gemini Python SDK | Apache 2.0 |
| [groq-python](https://github.com/groq/groq-python) | Groq Python SDK | Apache 2.0 |
| [gTTS](https://github.com/pndurette/gTTS) | Text-to-speech (EN / AR) | MIT |
| [Pillow](https://python-pillow.org/) | Resizing screenshots | MIT-CMU (HPND) |
| [Cairo font](https://fonts.google.com/specimen/Cairo) | Bilingual typography | SIL Open Font License 1.1 |

**Data:** no external dataset was used. The demo messages were written by the team, based on common publicly reported UAE scam patterns. The test screenshot is a team member's own SMS.
**Statistics:** GASA & BioCatch *State of Scams in the UAE* (2024); UAE Cyber Security Council via Gulf News; Visa study via Khaleej Times.
**Privacy note:** AmanGuard stores nothing. Messages are sent to the Gemini or Groq API for analysis, and their free tiers may use inputs to improve their services. A production version would use paid tiers or an on-device model.

---

## 5. Team members and roles — Team Deadlock
| Member | Role |
|---|---|
| **Ghanshyam CJ** | Backend & AI: rule engine, LLM / vision integration, hybrid scoring, fallbacks, testing |
| **Shreya Das** | UI/UX & pitch: AmanGuard bilingual design, deployment, pitch deck, demo |

---

## 🚀 Setup
**Requirements:** Python 3.10+ (tested on 3.12 and 3.14), a free [Gemini API key](https://aistudio.google.com/), and optionally a free [Groq API key](https://console.groq.com/).

```bash
git clone https://github.com/ghanshyamcj/hah26-Deadlock.git
cd hah26-Deadlock
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # Windows: copy
```
Edit `.streamlit/secrets.toml`:
```toml
GEMINI_API_KEY = "your-gemini-key"
GROQ_API_KEY   = "your-groq-key"
GEMINI_MODEL   = "gemini-3.5-flash"
GROQ_MODEL     = "openai/gpt-oss-120b"
```
Run:
```bash
streamlit run app.py
```
Without any keys, the app still runs in **rules-only (offline) mode**.

## 🗺️ Roadmap
WhatsApp "forward-to-check" bot · optional family alerts · browser extension · a larger labelled test set · telecom & bank partnerships
