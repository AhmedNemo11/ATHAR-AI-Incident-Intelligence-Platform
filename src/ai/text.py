import re

CRITICAL_TERMS = [
    "fire", "smoke", "explosion", "gas leak", "collapse", "weapon",
    "حريق", "دخان", "انفجار", "تسرب غاز", "انهيار", "سلاح"
]
HIGH_TERMS = [
    "water leak", "flood", "electrical", "injury", "事故",
    "تسرب مياه", "غرق", "كهرباء", "إصابة", "حادث"
]

def normalize_text(text):
    text = str(text or "").lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text

def classify_priority(text):
    t = normalize_text(text)
    if any(term in t for term in CRITICAL_TERMS):
        return "Critical"
    if any(term in t for term in HIGH_TERMS):
        return "High"
    return "Normal"

def make_text(record):
    return " ".join(str(record.get(k) or "") for k in ["description", "category", "location"])
