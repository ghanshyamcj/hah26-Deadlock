# Scam Shield — Hackathon Build Prompt & Step-by-Step Plan

Track: **02 Accessibility** (backup: EdTech, as "PhishSchool")
Team: 2 people · Time: 4 hours · Stack: Python + Streamlit + Gemini (Groq fallback) + gTTS

---

## PART A — Copy-paste prompt (for Claude / ChatGPT / any AI coding assistant)

```
You are helping a 2-person team finish a hackathon project in 4 hours. Be concrete,
give complete runnable code, and never suggest anything that needs more time than that.

PROJECT: "Scam Shield" — an accessible scam-message detector for elderly and low-vision
people in the UAE.

USER FLOW: User pastes an SMS / WhatsApp / email → presses ONE big button → sees a
colour-coded verdict (🔴 SCAM / 🟡 SUSPICIOUS / 🟢 SAFE), a 0–100 risk score, a list of
red flags, a 2–3 sentence plain-language explanation, and HEARS the verdict read aloud
in English or Arabic.

ARCHITECTURE (hybrid detection — this is the key technical point):
1. Rule engine (offline, regex): flags OTP/PIN/CVV requests, urgency/threats, payment or
   fine demands, prizes, parcel lures, personal-data requests, shortened links, unknown
   links, look-alike domains of UAE brands (RTA, Salik, Emirates NBD, Emirates Post,
   Dubai Police, etc.), and cheap TLDs (.xyz .top .site …). Each rule has a weight;
   rule score = min(100, sum of weights).
2. LLM layer: Gemini Flash via the google-genai SDK with response_mime_type JSON.
   If it fails (rate limit 429, network), fall back to Groq (OpenAI-compatible,
   response_format json_object). If both fail, use rules only.
   The LLM returns: {verdict, risk_score, red_flags[], explanation_en, explanation_ar}.
3. Combined score = 0.6 × AI score + 0.4 × rule score, but a rule score ≥ 60 is never
   averaged down. ≥60 = SCAM, 30–59 = SUSPICIOUS, <30 = SAFE.
4. Output: big coloured card, progress bar, gTTS audio (lang 'en' or 'ar') with
   autoplay, red-flag list (rule flags + AI-only flags), "What to do" advice, and an
   expander "How this was decided (for judges)" showing both scores and engine used.

UI REQUIREMENTS: Streamlit, mobile-friendly, font ≥19px, full-width buttons, high
contrast, sample-message dropdown with 3 UAE scams (fake Salik/RTA fine with
look-alike link, bank "account blocked, send OTP", Emirates Post parcel fee with bit.ly)
plus 1 genuine message. API keys read from st.secrets or environment variables;
model IDs configurable via secrets (GEMINI_MODEL, GROQ_MODEL).

I already have app.py implementing this (pasted below). Help me with: [WRITE YOUR
CURRENT TASK HERE — e.g. "fix this error", "add feature X", "write my pitch"].

<paste app.py here>
```

---

## PART B — Step-by-step build plan

### Before kickoff (do now, ~10 min)
1. Get a **Gemini key**: aistudio.google.com → Get API key (free, no card).
2. Get a **Groq key**: console.groq.com → API Keys (free backup).
3. In AI Studio, copy the **exact current Flash model ID** (names change often).
4. Install:
   ```
   pip install -r requirements.txt
   ```
5. Create the secrets file `.streamlit/secrets.toml` (never commit this):
   ```toml
   GEMINI_API_KEY = "your-key"
   GROQ_API_KEY   = "your-key"
   GEMINI_MODEL   = "paste-exact-model-id"
   GROQ_MODEL     = "llama-3.3-70b-versatile"
   ```
6. Run it: `streamlit run app.py` → try all 4 samples.

### Hour-by-hour (once the track is confirmed)
| Time | Person A — Backend / AI | Person B — UI / Pitch |
|---|---|---|
| 0:00–0:15 | Both: run app.py, confirm all 4 samples work, agree on demo script | |
| 0:15–1:15 | Test 10+ real scam messages; tune rule weights & add UAE brands/domains | Build slides (outline below); find 2 real scam SMS screenshots |
| 1:15–2:15 | **One** upgrade (pick from list below) | Push to GitHub, deploy to Streamlit Cloud, make QR code |
| 2:15–3:00 | Bug fixes; test with AI key removed (offline fallback must work) | Test on 2 phones; polish wording & colours |
| 3:00–3:15 | **FEATURE FREEZE** | |
| 3:15–3:45 | Rehearse demo ×2, time it (aim 3 min) | Record backup screen video |
| 3:45–4:00 | Buffer | |

### Pick ONE upgrade (only if ahead of schedule)
- **Screenshot upload**: `st.file_uploader` → send image to Gemini (it reads text from images). Most realistic for elderly users — they screenshot, not copy-paste. ★ best pick
- **Scan history**: keep last 5 results in `st.session_state` with scores.
- **"Share warning" button**: generates a WhatsApp-ready text to warn family.
- **Voice input** (riskier): `st.audio_input` + transcription.

### Deploy (15 min)
1. Push app.py + requirements.txt to a **public GitHub repo** (NOT secrets.toml — add `.streamlit/secrets.toml` to `.gitignore`).
2. share.streamlit.io → New app → pick repo → `app.py`.
3. Advanced settings → **Secrets** → paste the secrets.toml contents.
4. Deploy → copy URL → make a QR code for the final slide.

---

## PART C — Pitch (5 slides, 3 minutes)

1. **Problem** — "40,000+ UAE residents fell for scams in one year; only 9% recovered their money. Scam messages rose ~35% last year. 92% of UAE consumers worry family or friends will fall for one." (GASA/BioCatch, UAE Cyber Security Council, Visa)
2. **Who** — elderly, low-vision, non-native English readers. They can't spot a fake link.
3. **Solution** — paste or forward → verdict in plain words, **spoken aloud**, English + Arabic.
4. **LIVE DEMO** — fake Salik fine → 🔴 + voice. Then genuine message → 🟢 (proves it's not paranoid). Open the "for judges" expander.
5. **How it works + future** — hybrid rules + AI, offline fallback. Next: WhatsApp bot, browser extension, telecom/bank partnership. QR code to try it.

**Rubric mapping to say out loud:**
- AI/Data (25): LLM classification + risk scoring + insight layer
- Innovation (25): cybersecurity × accessibility, Arabic voice output
- Execution (20): deployed, works offline, hybrid scoring
- Impact (15): UAE stats above
- Pitch (15): live demo in first 60 seconds

### Likely judge questions — prepared answers
- *"Isn't this just a ChatGPT wrapper?"* → No: the rule engine runs offline and catches look-alike domains deterministically; the AI adds context and plain-language explanation; a strong rule hit can't be overridden.
- *"False positives?"* → Show the genuine message → SAFE. Verdict has 3 levels, not binary.
- *"Privacy?"* → No storage; messages aren't saved. Future: on-device model.
- *"How would people actually use it?"* → Today: link/QR, works on any phone. Next: forward-to-WhatsApp bot.

---

## Demo checklist
- [ ] Keys work on the deployed app
- [ ] Phone volume up, audio tested in the venue
- [ ] Sample dropdown used for demo (no live typing)
- [ ] Backup video on laptop
- [ ] App tested with AI keys removed (fallback works)
