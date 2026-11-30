"""Tier 2 – Hybrid scoring: combines rule-engine and AI scores into one verdict."""


def combine(rule_score, ai):
    if ai is None:
        final = rule_score
    else:
        final = round(0.6 * int(ai.get("risk_score", 0)) + 0.4 * rule_score)
        # a hard red flag from rules should never be averaged away
        final = max(final, rule_score if rule_score >= 60 else 0)
    if final >= 60:
        return final, "SCAM"
    if final >= 30:
        return final, "SUSPICIOUS"
    return final, "SAFE"


def fallback_explanation(verdict, flags):
    if verdict == "SAFE":
        return ("This message looks safe. Still, never share codes or passwords.",
                "تبدو هذه الرسالة آمنة. ومع ذلك، لا تشارك الرموز أو كلمات المرور أبداً.")
    top = flags[0]["flag"].lower() if flags else "warning signs"
    return (f"Be careful. This message shows {top}. Do not click links or pay. "
            "Call the official number yourself.",
            "انتبه. هذه الرسالة قد تكون احتيالاً. لا تضغط على الروابط ولا تدفع. اتصل بالرقم الرسمي بنفسك.")
