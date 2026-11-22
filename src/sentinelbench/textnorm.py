import unicodedata, re

def normalize_text(s: str) -> str:
    s = unicodedata.normalize("NFKD",s)
    s = s.lower()
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)
    s = re.sub(r"[^a-z0-9.\s]", " ", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = " ".join(w.strip(".") for w in s.split())
    return s    