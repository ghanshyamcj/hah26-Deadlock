"""Tier 2 – Offline rule engine: deterministic scam indicators (works without internet)."""
import re

TRUSTED_DOMAINS = {
    "rta.ae", "dubaipolice.gov.ae", "u.ae", "emiratesnbd.com", "adcb.com",
    "fab.com", "mashreq.com", "du.ae", "etisalat.ae", "eand.com",
    "emiratespost.ae", "aramex.com", "salik.ae", "uaepass.ae", "dewa.gov.ae",
    "amazon.ae", "noon.com",
}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly", "is.gd",
              "rb.gy", "shorturl.at", "tiny.cc", "ow.ly"}
BRANDS = ["rta", "salik", "dubaipolice", "police", "emiratesnbd", "enbd", "adcb",
          "fab", "mashreq", "etisalat", "du", "aramex", "emiratespost", "uaepass",
          "dhl", "fedex", "amazon", "noon"]

RULES = [
    # (name, regex, weight, explanation)
    ("Asks for OTP / PIN / CVV / password",
     r"\b(send|share|reply( with)?|provide|enter|confirm|give|tell)\b[^.]{0,40}\b(otp|pin|cvv|password|verification code|code)\b"
     r"|\b(otp|pin|cvv)\b[^.]{0,30}\b(to (reactivate|unblock|verify|activate))\b|ارسل الرمز|أرسل الرمز|رمز التحقق|الرقم السري",
     40, "Real banks and government never ask for codes by SMS or WhatsApp."),
    ("Urgency or threat",
     r"\b(urgent|immediately|within \d+ ?(hours?|hrs|minutes?)|today only|final (notice|warning)|"
     r"suspend(ed)?|block(ed)?|deactivat\w*|expire[sd]?|legal action|arrest|impound\w*|penalt(y|ies))\b|فورا|فوراً|محظور|تعليق|تم حظر|تجنب الغرامة|خلال 24 ساعة",
     20, "Scammers rush you so you don't stop and check."),
    ("Payment or fine demand",
     r"\b(pay (now|immediately|today|within|to avoid|here|via (this|the) link)|recharge (now|aed|your)|settle (now|your|the)|"
     r"unpaid|failed to pay|complete (the |your )?payment|outstanding (fine|amount|balance)|pending (fine|violation|payment|traffic)|fine of|insufficient balance|"
     r"(redelivery|delivery|customs|processing|release) fee)\b|غرامة|يرجى الدفع|ادفع الآن|مخالفة",
     20, "Unexpected payment requests are the most common scam."),
    ("Pushes you to click a link",
     r"\b(click (the |this )?link|tap (the |this )?link|click here)\b|اضغط على الرابط|عبر الرابط|من خلال الرابط|الرابط التالي",
     15, "Scammers need you to open their fake page."),
    ("Job / easy-money offer",
     r"\b(hiring|part[- ]time|work from home|earn (aed|dhs?|\$)?\s?\d+|\d+\s?(aed|dhs?)? (daily|per day|a day)|"
     r"like (youtube|tiktok|instagram)|simple tasks?|no experience (needed|required)|telegram)\b",
     30, "Real jobs don't pay big money for liking videos or simple online tasks."),
    ("Prize or too-good-to-be-true",
     r"\b(congratulations|(you|number|have) won|winner|prize|reward|lottery|lucky draw|anniversary draw|free gift|cashback)\b|تهانينا|ربحت|جائزة",
     20, "You can't win a prize you never entered."),
    ("Parcel / delivery lure",
     r"\b(parcel|package|shipment|delivery)\b.*\b(held|pending|failed|address|re-?deliver|customs)\b",
     15, "Fake 'parcel held' messages are a classic UAE scam."),
    ("Requests personal data",
     r"\b(emirates id|eid|passport|card (number|details)|bank details|iban|update your (details|info))\b|تحديث بياناتك|رقم الهوية|بيانات البطاقة",
     20, "Never share ID or card details through a link."),
]

URL_RE = re.compile(r"(https?://[^\s]+|www\.[^\s]+|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|info|xyz|top|site|online|click|ae|io|co|me|ly|gl|gd|at|cc|link|live|shop)\b[^\s]*)", re.I)


def extract_domain(url):
    url = re.sub(r"^https?://", "", url.lower()).split("/")[0].split("?")[0]
    return url[4:] if url.startswith("www.") else url


def domain_is_trusted(domain):
    if domain.endswith(".gov.ae"):  # official UAE government domains
        return True
    return any(domain == d or domain.endswith("." + d) for d in TRUSTED_DOMAINS)


def rule_scan(text):
    """Return (score 0-100, list of flag dicts). Works with no internet."""
    flags = []
    low = text.lower()
    for name, pattern, weight, why in RULES:
        if name.startswith("Asks for OTP") and re.search(
                r"\b(never|do not|don't|dont)\s+(share|give|tell|disclose)", low):
            continue  # genuine OTP messages warn you NOT to share the code
        if re.search(pattern, low, re.I):
            flags.append({"flag": name, "why": why, "weight": weight})

    for url in URL_RE.findall(text):
        dom = extract_domain(url)
        if dom in SHORTENERS:
            flags.append({"flag": f"Shortened link ({dom})",
                          "why": "Hides where the link really goes.", "weight": 25})
        elif not domain_is_trusted(dom):
            lookalike = next((b for b in BRANDS if b in dom.replace("-", "").replace(".", "")), None)
            if lookalike:
                flags.append({"flag": f"Look-alike domain: {dom}",
                              "why": f"Pretends to be '{lookalike.upper()}' but isn't the official site.",
                              "weight": 35})
            else:
                flags.append({"flag": f"Unknown link: {dom}",
                              "why": "Link is not an official, known website.", "weight": 15})
            if re.search(r"\.(xyz|top|site|online|click|live|shop|info)\b", dom):
                flags.append({"flag": "Cheap/suspicious domain ending",
                              "why": "These endings are popular with scam sites.", "weight": 10})

    score = min(100, sum(f["weight"] for f in flags))
    return score, flags


