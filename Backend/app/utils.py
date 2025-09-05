# utils.py
import re

MED_ABBR = {
    "BP": "blood pressure",
    "HR": "heart rate",
    "DOB": "date of birth",
    "Hx": "history",
}

def normalize_text(text: str) -> str:
    t = text.replace("\r", "\n")
    for a, full in MED_ABBR.items():
        t = re.sub(rf"\b{a}\b", full, t)
    t = re.sub(r"\s+", " ", t).strip()
    return t
