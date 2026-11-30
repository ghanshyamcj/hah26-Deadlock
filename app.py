"""
AmanGuard (حارس أمان) — Tier 1 (Presentation): Streamlit UI only.
Business logic lives in core/, demo data in data/.
Run:  streamlit run app.py
"""
import urllib.parse

import streamlit as st

from core.pipeline import analyse, analyse_image
from core.tts import speak
from data.samples import SAMPLES

ARABIC_SAMPLES = {
    "رسالة سالك مزيفة":
    "تم تسجيل مخالفة سالك على حسابك. يرجى الدفع فوراً عبر الرابط التالي لتجنب الغرامة.",

    "رسالة بنك مزيفة":
    "تم تعليق حسابك البنكي مؤقتاً. يرجى تحديث بياناتك من خلال الرابط التالي.",

    "عرض جائزة وهمي":
    "تهانينا! لقد ربحت هاتفاً جديداً. اضغط على الرابط لاستلام جائزتك فوراً.",

    "رسالة آمنة":
    "موعدك لدى العيادة غداً الساعة 10 صباحاً. لأي استفسار يرجى الاتصال بالرقم الرسمي للعيادة."
}

# ---------- UI text in both languages ----------
T = {
    "en": {
        "title": "AmanGuard",
        "caption": "Paste any SMS, WhatsApp or email. We'll tell you — in plain words and out loud — if it's a scam.",
        "lang": "Language",
        "example": "Try an example",
        "message": "Message",
        "placeholder": "Paste the message here…",
        "button": "🔍 CHECK THIS MESSAGE",
        "empty": "Please paste a message or upload a screenshot.",
        "upload": "📷 Or upload a screenshot of the message",
        "shot": "Your screenshot",
        "read_text": "📄 Text we read from the screenshot",
        "both": "Please use only ONE: paste the text OR upload a screenshot. "
                "Clear the text box (choose “— choose a sample —”) or remove the screenshot, then check again.",
        "unreadable": "⚠️ We couldn't read this screenshot right now, so we could NOT check it. "
                      "Please paste the message text in the box above and try again. Until then, don't click any links.",
        "checking": "Checking…",
        "labels": {"SCAM": "Likely SCAM", "SUSPICIOUS": "Suspicious", "SAFE": "Looks safe"},
        "risk": "Risk score",
        "why": "🚩 Why we think so",
        "none": "- No warning signs found.",
        "todo": "✅ What to do",
        "advice": {
            "SCAM": ["Do NOT click any link or reply.",
                     "Never share OTP, PIN or card details.",
                     "Call the official number from the company's website or your card.",
                     "Report scams to Dubai Police eCrime or the **Aman** service (901).",
                     "Tell a family member."],
            "SUSPICIOUS": ["Don't click the link yet.",
                           "Check using the company's official app or website.",
                           "Ask a family member to look at it.",
                           "Never share OTP, PIN or card details."],
            "SAFE": ["No warning signs found.",
                     "Still, never share your OTP or PIN with anyone."],
        },
        "warn_btn": "📲 Warn my family on WhatsApp",
        "warn_msg": "⚠️ Scam warning! I received this message and AmanGuard says it is: {v} ({s}/100). "
                    "Please don't click any links or reply to it:\n\n\"{m}\"",
        "history": "🕘 Recent checks",
        "size": "Text size",
        "judges": "🔧 How this was decided (for judges)",
        "voice_err": "Voice unavailable right now",
        "footer": "Hybrid detection: offline rule engine + LLM analysis. Works even if the AI is unavailable.",
    },
    "ar": {
        "title": "حارس أمان",
        "caption": "الصق أي رسالة نصية أو واتساب أو بريد إلكتروني. سنخبرك بوضوح وبالصوت إن كانت احتيالاً.",
        "lang": "اللغة",
        "example": "جرّب مثالاً",
        "message": "الرسالة",
        "placeholder": "الصق الرسالة هنا...",
        "button": "🔍 تحقق من الرسالة",
        "empty": "يرجى لصق رسالة أو رفع لقطة شاشة.",
        "upload": "📷 أو ارفع لقطة شاشة للرسالة",
        "shot": "لقطة الشاشة",
        "read_text": "📄 النص الذي قرأناه من الصورة",
        "both": "يرجى استخدام طريقة واحدة فقط: الصق النص أو ارفع لقطة شاشة. "
                "امسح مربع النص أو احذف الصورة، ثم تحقق مرة أخرى.",
        "unreadable": "⚠️ لم نتمكن من قراءة الصورة الآن، لذلك لم نفحصها. "
                      "يرجى لصق نص الرسالة في المربع أعلاه والمحاولة مرة أخرى. وحتى ذلك الحين، لا تضغط على أي رابط.",
        "checking": "جارٍ الفحص…",
        "labels": {"SCAM": "احتيال على الأرجح", "SUSPICIOUS": "مشبوهة", "SAFE": "تبدو آمنة"},
        "risk": "درجة الخطر",
        "why": "🚩 لماذا نعتقد ذلك",
        "none": "- لم نجد علامات خطر.",
        "todo": "✅ ماذا تفعل",
        "advice": {
            "SCAM": ["لا تضغط على أي رابط ولا تردّ.",
                     "لا تشارك رمز التحقق أو الرقم السري أو بيانات البطاقة أبداً.",
                     "اتصل بالرقم الرسمي من موقع الشركة أو من بطاقتك.",
                     "بلّغ شرطة دبي (الجرائم الإلكترونية) أو خدمة **أمان** (901).",
                     "أخبر أحد أفراد عائلتك."],
            "SUSPICIOUS": ["لا تضغط على الرابط الآن.",
                           "تحقق عبر التطبيق أو الموقع الرسمي للجهة.",
                           "اطلب من أحد أفراد العائلة مراجعتها.",
                           "لا تشارك رمز التحقق أو الرقم السري أو بيانات البطاقة."],
            "SAFE": ["لم نجد علامات خطر.",
                     "ومع ذلك، لا تشارك رقمك السري أو رمز التحقق مع أحد."],
        },
        "warn_btn": "📲 حذّر عائلتي عبر واتساب",
        "warn_msg": "⚠️ تحذير من احتيال! وصلتني هذه الرسالة وتقول أداة حارس أمان إنها: {v} ({s}/100). "
                    "الرجاء عدم الضغط على أي رابط أو الرد عليها:\n\n\"{m}\"",
        "history": "🕘 آخر الفحوصات",
        "size": "حجم الخط",
        "judges": "🔧 كيف تم القرار (للحكّام)",
        "voice_err": "الصوت غير متاح حالياً",
        "footer": "كشف هجين: محرك قواعد يعمل بدون إنترنت + تحليل ذكاء اصطناعي. يعمل حتى لو تعطّل الذكاء الاصطناعي.",
    },
}
ICONS = {"SCAM": "🔴", "SUSPICIOUS": "🟡", "SAFE": "🟢"}
SIZES = {"A": 19, "A+": 23, "A++": 27}

st.set_page_config(page_title="AmanGuard | حارس أمان", page_icon="🛡️", layout="centered")


@st.cache_data(show_spinner=False)
def cached_speak(text, lang):
    return speak(text, lang)


if "history" not in st.session_state:
    st.session_state.history = []

# ---------- hero goes first on the page, filled in after the controls are read ----------
hero = st.container()

# ---------- language + text size ----------
top1, top2 = st.columns([1, 1])
with top1:
    lang_name = st.radio("Language / اللغة", ["English", "العربية"], horizontal=True)
L = T["ar" if lang_name == "العربية" else "en"]
code = "ar" if lang_name == "العربية" else "en"
with top2:
    size_key = st.radio(L["size"], list(SIZES), horizontal=True)
fs = SIZES[size_key]

CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800&display=swap');
  html, body, [class*="css"], p, li, label, textarea, input, .stMarkdown {
      font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif !important; font-size: __FS__px !important; }
  .stApp { background:
        radial-gradient(900px 520px at 105% 105%, rgba(255,70,30,.60), transparent 62%),
        radial-gradient(700px 400px at -10% -10%, rgba(180,20,40,.35), transparent 60%),
        #05060A; }
  .block-container { max-width: 780px; padding-top: 1.2rem; }
  header[data-testid="stHeader"] { background: transparent; }

  .logo { font-weight: 800; font-size: 1.4rem; color: #fff; direction: ltr; text-align: left; margin-bottom: .4rem; }
  .logo b { color: #FF5A36; }
  .hero { border: 1px solid rgba(255,255,255,.14); border-radius: 22px; padding: 2.2rem 1.2rem 1.6rem;
          margin: .4rem 0 1.4rem; text-align: center;
          background: linear-gradient(160deg, rgba(255,255,255,.06), rgba(255,255,255,.01)); }
  .hero h1 { font-size: 2.7rem !important; font-weight: 600; line-height: 1.2; color: #fff; margin: 0; padding: 0; }
  .grad { font-weight: 800; background: linear-gradient(90deg, #E53935, #FF8A1F);
          -webkit-background-clip: text; background-clip: text; color: transparent; -webkit-text-fill-color: transparent; }
  .hero .tag { font-size: 1.1rem; color: #E6E6EA; margin: 1rem auto .2rem; max-width: 560px; }
  .badges { display: flex; flex-wrap: wrap; gap: .5rem; justify-content: center; margin-top: 1rem; }
  .badge { border: 1px solid rgba(255,255,255,.5); color: #fff; border-radius: 999px; padding: .25rem .85rem; font-size: .8em; }

  .card { padding: 1.5rem 1.4rem; border-radius: 20px; margin: .8rem 0; color: #fff; text-align: center;
          box-shadow: 0 8px 30px rgba(0,0,0,.6); }
  .SCAM { background: #C4001F; border: 2px solid #FF6B81; }
  .SUSPICIOUS { background: #F9A825; color: #000 !important; border: 2px solid #FFD966; }
  .SAFE { background: #1B8F45; border: 2px solid #6BE39A; }
  .card h2 { margin: 0; font-size: 2.2rem; font-weight: 800; color: inherit; }
  .card p { margin: .4rem 0 0; font-size: 1.15rem; color: inherit; }

  div.stButton > button { width: 100%; min-height: 3.7rem; font-size: 1.35rem !important; font-weight: 800;
      background: rgba(0,0,0,.45); color: #fff; border: 3px solid #fff; border-radius: 999px; }
  div.stButton > button:hover { background: linear-gradient(90deg, #E53935, #FF8A1F); color: #fff; border-color: transparent; }
  textarea { background: #0D0F16 !important; color: #fff !important; border: 3px solid #FF5A36 !important;
             border-radius: 14px !important; }
  div[data-baseweb="select"] > div { background: #0D0F16; border: 2px solid #FF5A36; border-radius: 12px; }
  [data-testid="stExpander"] { border: 1px solid rgba(255,255,255,.2); border-radius: 14px; background: rgba(255,255,255,.04); }
  hr { border-color: rgba(255,255,255,.15); }
  .foot { text-align: center; color: #BDBDC6; font-size: .8em; line-height: 1.6; }
</style>
"""
st.markdown(CSS.replace("__FS__", str(fs)), unsafe_allow_html=True)
if code == "ar":
    st.markdown("<style>.stMarkdown, .stAlert, .stCaption, h1, h2, h3, .card "
                "{ direction: rtl; text-align: right; } .card { text-align: center; }</style>",
                unsafe_allow_html=True)

BADGES = {
    "en": ["🔊 Voice in English & Arabic", "🛡️ Rules + AI", "🔒 Nothing is stored", "⚡ Works offline"],
    "ar": ["🔊 صوت بالعربية والإنجليزية", "🛡️ قواعد + ذكاء اصطناعي", "🔒 لا نحفظ أي رسالة", "⚡ يعمل بدون إنترنت"],
}
HEADLINE = {
    "en": "Your Trusted <span class='grad'>Scam Protection</span> Partner",
    "ar": "شريكك الموثوق في <span class='grad'>الحماية من الاحتيال</span>",
}
with hero:
    st.markdown(
        "<div class='logo'>Aman<b>Guard</b> &nbsp;|&nbsp; حارس أمان</div>"
        "<div class='hero'>"
        f"<h1>{HEADLINE[code]}</h1>"
        f"<div class='tag'>{L['caption']}</div>"
        "<div class='badges'>" + "".join(f"<span class='badge'>{x}</span>" for x in BADGES[code]) + "</div></div>",
        unsafe_allow_html=True)

sample_source = ARABIC_SAMPLES if code == "ar" else SAMPLES
sample = st.selectbox(L["example"], list(sample_source.keys()))

msg = st.text_area(
    L["message"],
    value=sample_source[sample],
    height=160,
    placeholder=L["placeholder"],
)
uploaded = st.file_uploader(L["upload"], type=["png", "jpg", "jpeg"])

if st.button(L["button"], type="primary"):

    if not msg.strip() and not uploaded:
        st.warning(L["empty"])
        st.stop()
    if msg.strip() and uploaded:
        st.warning("⚠️ " + L["both"])
        st.stop()

    with st.spinner(L["checking"]):
        if uploaded:  # screenshot takes priority over the text box
            res = analyse_image(uploaded.getvalue(), uploaded.type)
        else:
            res = analyse(msg)
    checked_text = (res.get("extracted_text") or msg).strip()
    if uploaded:
        st.image(uploaded, caption=L["shot"], width=260)
        if res.get("extracted_text"):
            with st.expander(L["read_text"]):
                st.write(res["extracted_text"])
    if res["verdict"] == "UNKNOWN":
        st.error(L["unreadable"])
        with st.expander(L["judges"]):
            st.caption("Image reading failed: " + " | ".join(res["errors"]))
        st.stop()
    verdict, final, ai = res["verdict"], res["score"], res["ai"]
    r_flags, r_score, engine = res["rule_flags"], res["rule_score"], res["engine"]

    icon = ICONS[verdict]
    label = L["labels"][verdict]
    explanation = res["explanation_ar"] if code == "ar" else res["explanation_en"]

    st.markdown(f"<div class='card {verdict}'><h2>{icon} {label}</h2>"
                f"<p><b>{L['risk']}: {final}/100</b></p><p>{explanation}</p></div>",
                unsafe_allow_html=True)
    st.progress(final / 100)

    # Voice (autoplay may be blocked on phones until the first tap)
    try:
        spoken = f"{label}. {explanation}"
        st.audio(cached_speak(spoken, code), format="audio/mp3", autoplay=True)
    except Exception as e:
        st.info(f"{L['voice_err']} ({e}).")

    # Red flags
    st.subheader(L["why"])
    shown = set()
    for f in r_flags:
        st.markdown(f"- **{f['flag']}** — {f['why']}")
        shown.add(f["flag"].lower())
    if ai:
        for f in ai.get("red_flags", []):
            if f.lower() not in shown:
                st.markdown(f"- **{f}** _(AI)_")
    if not r_flags and not (ai and ai.get("red_flags")):
        st.markdown(L["none"])

    st.subheader(L["todo"])
    st.markdown("\n".join(f"- {a}" for a in L["advice"][verdict]))

    # Warn family via WhatsApp (only when not safe)
    if verdict != "SAFE":
        snippet = checked_text[:200]
        text = L["warn_msg"].format(v=label, s=final, m=snippet)
        st.link_button(L["warn_btn"], "https://wa.me/?text=" + urllib.parse.quote(text),
                       use_container_width=True)

    # Save to history (last 5)
    st.session_state.history.insert(0, {"icon": icon, "label": label, "score": final,
                                        "snippet": checked_text[:60]})
    st.session_state.history = st.session_state.history[:5]

    with st.expander(L["judges"]):
        st.write(f"**Rule-engine score:** {r_score}/100  ·  **AI engine:** {engine}"
                 + (f"  ·  **AI score:** {ai.get('risk_score')}/100" if ai else ""))
        st.write("**Final = 60% AI + 40% rules**, and a strong rule hit (≥60) can never be averaged down.")
        if res["errors"]:
            st.caption("Fallbacks used: " + " | ".join(res["errors"]))

if st.session_state.history:
    with st.expander(L["history"]):
        for h in st.session_state.history:
            st.markdown(f"- {h['icon']} **{h['label']}** ({h['score']}/100) — {h['snippet']}…")

st.divider()
st.markdown("<div class='foot'>AmanGuard · حارس أمان<br>" + T["en"]["footer"] + "<br>" + T["ar"]["footer"] + "</div>", unsafe_allow_html=True)