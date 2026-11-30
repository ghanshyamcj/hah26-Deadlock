# PRD — Scam Shield

**Track:** Accessibility · **Team:** 2 · **Build time:** 4 hours

## 1. Problem
Scam SMS / WhatsApp messages in the UAE are rising fast (fake Salik/RTA fines, "bank account blocked — send OTP", parcel-fee lures). Elderly, low-vision and non-native-English users are the least able to spot fake links and the most likely to lose money. Existing tools assume users can read small text and judge URLs themselves.

## 2. Target users
| Persona | Need |
|---|---|
| Elderly resident (65+) | A clear yes/no answer, large text, spoken aloud |
| Low-vision user | Voice output, high contrast, one big button |
| Arabic-first user | Explanation and voice in Arabic |
| Family member | A link they can send to parents: "check before you pay" |

## 3. User journey
1. Open link / scan QR on phone (no install).
2. Paste the message (or pick a sample).
3. Choose English / العربية.
4. Press **Check this message**.
5. See 🔴/🟡/🟢 card + risk score, **hear** the verdict.
6. Read the red flags and "What to do" steps.

## 4. Features
| Priority | Feature |
|---|---|
| P0 | Paste message → verdict, risk score 0–100 |
| P0 | Hybrid detection: offline rule engine + LLM |
| P0 | Plain-language explanation (EN + AR) |
| P0 | Voice output (gTTS, EN + AR) |
| P0 | Accessible UI: 19px+ text, full-width buttons, colour + icon + text (not colour alone) |
| P0 | Works when AI is down (rules-only fallback) |
| P1 | Screenshot upload → Gemini reads text from the image |
| P2 | Scan history, "warn my family" share text |

## 5. Architecture (3-tier)
```
Tier 1 Presentation   app.py (Streamlit UI only)
Tier 2 Logic          core/pipeline.py → rules.py → ai.py → scoring.py → tts.py
Tier 3 Data/Config    data/samples.py · core/config.py · .streamlit/secrets.toml
```
Pipeline: `rule_scan → ai_scan (Gemini → Groq → none) → combine (60% AI + 40% rules, strong rule hits can't be averaged down) → explanation + voice`.

## 6. AI / Data component (rubric: 25 pts)
- **Model:** LLM classifies message → SCAM / SUSPICIOUS / SAFE (structured JSON output).
- **Predictive feature:** hybrid risk score 0–100.
- **Insight layer:** red flags translated into simple actions ("Don't click, call the official number").

## 7. Moat / why us
| Existing option | Gap Scam Shield fills |
|---|---|
| Asking ChatGPT | Needs typing a good prompt, small text, no voice, no UAE-specific rules |
| Telecom spam filters | Silent, miss WhatsApp, no explanation |
| Bank awareness campaigns | Generic, not about *this* message right now |
**Differentiator:** cybersecurity × accessibility — deterministic look-alike-domain detection + AI explanation + Arabic voice, usable by someone who can't read a URL.

## 8. Success metrics (demo)
- 4/4 demo samples classified correctly, including the genuine message as SAFE.
- Verdict + voice in < 5 seconds.
- Works with AI keys removed.

## 9. Out of scope (today)
Native apps, login, database, WhatsApp bot, payments. Listed as **future roadmap**.
