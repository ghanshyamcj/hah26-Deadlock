"""Tier 2 – Detection pipeline: rules -> AI -> hybrid score -> explanation.
This is the single entry point the UI calls."""
from core.ai import ai_scan
from core.rules import rule_scan
from core.scoring import combine, fallback_explanation


def analyse(text):
    errors = []
    r_score, r_flags = rule_scan(text)
    ai, engine = ai_scan(text, errors)
    final, verdict = combine(r_score, ai)
    if ai:
        exp_en, exp_ar = ai.get("explanation_en", ""), ai.get("explanation_ar", "")
    else:
        exp_en, exp_ar = fallback_explanation(verdict, r_flags)
    return {
        "verdict": verdict, "score": final,
        "rule_score": r_score, "rule_flags": r_flags,
        "ai": ai, "engine": engine, "errors": errors,
        "explanation_en": exp_en, "explanation_ar": exp_ar,
    }


def analyse_image(image_bytes, mime_type="image/png"):
    """Screenshot flow: Gemini reads the text -> the rule engine also checks that text -> hybrid score.
    If the image can't be read, verdict is UNKNOWN (never SAFE)."""
    from core.ai import ai_scan_image
    errors = []
    ai, engine = ai_scan_image(image_bytes, mime_type, errors)
    text = (ai or {}).get("extracted_text", "")
    r_score, r_flags = rule_scan(text) if text else (0, [])
    if not ai:
        return {
            "verdict": "UNKNOWN", "score": 0,
            "rule_score": r_score, "rule_flags": r_flags,
            "ai": None, "engine": engine, "errors": errors,
            "explanation_en": "", "explanation_ar": "", "extracted_text": "",
        }
    final, verdict = combine(r_score, ai)
    return {
        "verdict": verdict, "score": final,
        "rule_score": r_score, "rule_flags": r_flags,
        "ai": ai, "engine": engine, "errors": errors,
        "explanation_en": ai.get("explanation_en", ""), "explanation_ar": ai.get("explanation_ar", ""),
        "extracted_text": text,
    }
