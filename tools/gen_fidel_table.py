"""Generate src/lib/fidel/syllables.json from Unicode character names.

Each Ethiopic syllable maps to [consonant, order, labialized]:
  order 1..7 = ä u i a e ɨ o ; labialized syllables keep their vowel order.
Run once; output is committed.
"""
import json
import pathlib
import unicodedata

VOWELS = [("AA", 4), ("EE", 5), ("OA", 0), ("A", 1), ("U", 2), ("I", 3), ("E", 6), ("O", 7)]

out = {}
for cp in range(0x1200, 0x135B):
    ch = chr(cp)
    try:
        name = unicodedata.name(ch)
    except ValueError:
        continue
    if not name.startswith("ETHIOPIC SYLLABLE "):
        continue
    body = name[len("ETHIOPIC SYLLABLE "):]
    prefix = ""
    if " " in body:  # GLOTTAL A, PHARYNGEAL U, GLOTTAL WA ...
        prefix, body = body.rsplit(" ", 1)
    for v, _ in VOWELS:
        if body.endswith(v) and (len(body) > len(v) or prefix):
            cons, vow = prefix + body[: -len(v)], v
            break
    else:
        continue
    order = dict(VOWELS)[vow]
    if order == 0:  # HOA: archaic, skip
        continue
    lab = False
    if cons.endswith("W") and len(cons) > 1 and cons != "W":
        cons, lab = cons[:-1], True
        # 8th-column "xWA" forms (e.g. ሏ LWA) are pronounced -ʷa
        if (cp & 7) == 7 and order == 1:
            order = 4
    out[ch] = [cons, order, 1 if lab else 0]

dst = pathlib.Path(__file__).resolve().parent.parent / "src/lib/fidel/syllables.json"
dst.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
cons = sorted({v[0] for v in out.values()})
print(len(out), "syllables;", len(cons), "consonants:", " ".join(cons))
