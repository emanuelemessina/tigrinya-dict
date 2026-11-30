"""Python side of the fidel tables (shared JSON with src/lib/fidel/)."""
import json
import pathlib
import re
import unicodedata

FIDEL = pathlib.Path(__file__).resolve().parent.parent / "src" / "lib" / "fidel"
SYL: dict[str, list] = json.loads((FIDEL / "syllables.json").read_text(encoding="utf-8"))
CONS: dict[str, dict] = json.loads((FIDEL / "consonants.json").read_text(encoding="utf-8"))
_REVERSE: dict[tuple, str] = {}
for _ch, (_c, _o, _w) in SYL.items():
    _REVERSE.setdefault((_c, _o, _w), _ch)


def is_geez(ch: str) -> bool:
    return ch in SYL


def norm_geez(text: str) -> str:
    """Fold variant letters (ሠ→ሰ, ፀ→ጸ, ኀ→ሐ) and drop non-syllables. Mirrors normalize.ts."""
    out = []
    for ch in text:
        s = SYL.get(ch)
        if not s:
            continue
        fold = CONS[s[0]].get("fold")
        out.append(_REVERSE.get((fold, s[1], s[2]), ch) if fold else ch)
    return "".join(out)


def geez_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    return sum(1 for c in letters if c in SYL) / len(letters) if letters else 0.0


# --- Wiktionary scholarly romanization → practical romanization and IPA -------
# (token, practical, ipa); longest tokens first. Gemination = doubled token.
_SCHOLARLY = [
    ("č̣", "ch'", "tʃʼ"), ("x̣", "q̱", "xʼ"), ("p̣", "p'", "pʼ"), ("q̣", "q", "kʼ"),
    ("ṭ", "t'", "tʼ"), ("ṣ", "ts'", "tsʼ"), ("ḳ", "q", "kʼ"), ("ḥ", "ḥ", "ħ"), ("ḫ", "ḥ", "ħ"),
    ("ś", "s", "s"), ("š", "sh", "ʃ"), ("č", "ch", "tʃ"), ("ǧ", "j", "dʒ"), ("ž", "zh", "ʒ"),
    ("ñ", "ñ", "ɲ"), ("ʾ", "'", "ʔ"), ("’", "'", "ʔ"), ("ʿ", "ʿ", "ʕ"), ("‘", "ʿ", "ʕ"),
    ("q", "q", "kʼ"), ("x", "kh", "x"), ("y", "y", "j"), ("g", "g", "ɡ"), ("ʷ", "w", "ʷ"),
    ("ä", "e", "ə"), ("ə", "i", "ɨ"), ("ǝ", "i", "ɨ"), ("e", "é", "e"),
]
_TOK = re.compile("|".join(re.escape(t) for t, _, _ in _SCHOLARLY) + r"|[a-z]|[^a-z]")
_MAP = {t: (p, i) for t, p, i in _SCHOLARLY}
_VOWELS = set("aeiouäəǝ")


def scholarly(rom: str) -> tuple[str, str]:
    """Convert e.g. 'ṣəbbux̣' → ("ts'ibbuq̱", 'tsʼɨbːuxʼ')."""
    rom = unicodedata.normalize("NFC", rom.lower()).replace("́", "")
    rom = unicodedata.normalize("NFC", rom)
    toks = _TOK.findall(rom)
    prac, ipa = [], []
    i = 0
    while i < len(toks):
        t = toks[i]
        p, a = _MAP.get(t, (t, t))
        word_start = i == 0 or not toks[i - 1].isalpha() and toks[i - 1] not in _MAP
        if t in ("ʾ", "’") and word_start:
            p = ""
        if i + 1 < len(toks) and toks[i + 1] == t and t not in _VOWELS and t.strip():
            prac.append((p[0] if p[0] != "'" else "") + p)
            ipa.append(a + "ː")
            i += 2
            continue
        prac.append(p)
        ipa.append(a)
        i += 1
    return "".join(prac), "".join(ipa)
