"""
Scam Shield — Tier 1 (Presentation): Streamlit UI only.
Business logic lives in core/, demo data in data/.
Run:  streamlit run app.py
"""
import streamlit as st

from core.pipeline import analyse, analyse_image
from core.tts import speak
from data.samples import SAMPLES

st.set_page_config(page_title="Scam Shield", page_icon="🛡️", layout="centered")


@st.cache_data(show_spinner=False)
def cached_speak(text, lang):
    return speak(text, lang)


st.markdown("""
<style>
  html, body, [class*="css"] { font-size: 19px; }
  .card { padding: 1.2rem 1.4rem; border-radius: 16px; margin: .8rem 0; color: #fff; }
  .SCAM { background: #c62828; } .SUSPICIOUS { background: #ef6c00; } .SAFE { background: #2e7d32; }
  .card h2 { margin: 0; font-size: 2rem; } .card p { margin: .3rem 0 0; font-size: 1.15rem; }
  div.stButton > button { width: 100%; height: 3.2rem; font-size: 1.2rem; font-weight: 700; }
</style>""", unsafe_allow_html=True)

st.title("🛡️ Scam Shield")
st.caption("Paste any SMS, WhatsApp or email. We'll tell you — in plain words and out loud — if it's a scam.")

col1, col2 = st.columns([2, 1])
with col1:
    sample = st.selectbox("Try an example", list(SAMPLES.keys()))
with col2:
    lang = st.radio("Language", ["English", "العربية"], horizontal=True)

msg = st.text_area("Message", value=SAMPLES[sample], height=150,
                   placeholder="Paste the message here…")
uploaded = st.file_uploader("📷 Or upload a screenshot of the message", type=["png", "jpg", "jpeg"])

if st.button("🔍 Check this message", type="primary"):
    if not msg.strip() and not uploaded:
        st.warning("Please paste a message or upload a screenshot.")
        st.stop()

    with st.spinner("Checking…"):
        if uploaded:
            res = analyse_image(uploaded.getvalue(), uploaded.type)
        else:
            res = analyse(msg)
    if uploaded:
        st.image(uploaded, caption="Your screenshot", width=260)
        if res.get("extracted_text"):
            with st.expander("📄 Text we read from the screenshot"):
                st.write(res["extracted_text"])
    verdict, final, ai = res["verdict"], res["score"], res["ai"]
    r_flags, r_score, engine = res["rule_flags"], res["rule_score"], res["engine"]

    icon = {"SCAM": "🔴", "SUSPICIOUS": "🟡", "SAFE": "🟢"}[verdict]
    label = {"SCAM": "Likely SCAM", "SUSPICIOUS": "Suspicious", "SAFE": "Looks safe"}[verdict]
    explanation = res["explanation_ar"] if lang == "العربية" else res["explanation_en"]

    st.markdown(f"<div class='card {verdict}'><h2>{icon} {label}</h2>"
                f"<p><b>Risk score: {final}/100</b></p><p>{explanation}</p></div>",
                unsafe_allow_html=True)
    st.progress(final / 100)

    # Voice
    try:
        st.audio(cached_speak(f"{label}. {explanation}" if lang == "English" else explanation,
                       "ar" if lang == "العربية" else "en"),
                 format="audio/mp3", autoplay=True)
    except Exception as e:
        st.info(f"Voice unavailable right now ({e}).")

    # Red flags
    st.subheader("🚩 Why we think so")
    shown = set()
    for f in r_flags:
        st.markdown(f"- **{f['flag']}** — {f['why']}")
        shown.add(f["flag"].lower())
    if ai:
        for f in ai.get("red_flags", []):
            if f.lower() not in shown:
                st.markdown(f"- **{f}** _(AI)_")
    if not r_flags and not (ai and ai.get("red_flags")):
        st.markdown("- No warning signs found.")

    st.subheader("✅ What to do")
    st.markdown("- Don't click links or reply.\n- Never share OTP, PIN or card details.\n"
                "- Call the official number from the company's website or your card.\n"
                "- Report scams to Dubai Police eCrime or the **Aman** service (901).")

    with st.expander("🔧 How this was decided (for judges)"):
        st.write(f"**Rule-engine score:** {r_score}/100  ·  **AI engine:** {engine}"
                 + (f"  ·  **AI score:** {ai.get('risk_score')}/100" if ai else ""))
        st.write("**Final = 60% AI + 40% rules**, and a strong rule hit (≥60) can never be averaged down.")
        if res["errors"]:
            st.caption("Fallbacks used: " + " | ".join(res["errors"]))

st.divider()
st.caption("Hybrid detection: offline rule engine + LLM analysis. Works even if the AI is unavailable.")
