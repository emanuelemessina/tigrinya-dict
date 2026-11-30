"""Merge raw sources into public/data/dict.json and meta.json.

Usage: python tools/fetch.py && python tools/build.py

Output entry (short keys keep the file small):
  i: id, t: Tigrinya headword, p: part of speech,
  r: romanization (only when Wiktionary gives one; the app computes it otherwise),
  a: IPA (idem), s: senses [{e: [English glosses], n: note}],
  x: examples [[tigrinya, english, source]], src: source ids
"""
import json
import pathlib
import re
import sys
import unicodedata
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fidel import geez_ratio, is_geez, norm_geez, scholarly  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "public" / "data"

POS = {"noun": "n.", "verb": "v.", "adj": "adj.", "adv": "adv.", "pron": "pron.", "num": "num.",
       "name": "prop.", "prep": "prep.", "postp": "postp.", "conj": "conj.", "intj": "interj.",
       "particle": "part.", "phrase": "phr.", "suffix": "suff.", "prefix": "pref.", "det": "det."}
MAX_EXAMPLES = 3
SOURCES = {
    "wikt": "Wiktionary (CC BY-SA 4.0)",
    "gatitos": "GATITOS, Google SMOL (CC BY 4.0)",
    "panlex": "PanLex 2024 snapshot (CC0)",
    "tatoeba": "Tatoeba (CC BY 2.0 FR)",
    "tico": "TICO-19 (CC0)",
    "nllb": "NLLB via OPUS (ODC-BY)",
    "custom": "Project contributors",
}


class Entry:
    def __init__(self, t: str, pos: str | None):
        self.t, self.pos = t, pos
        self.rom = self.ipa = None
        self.senses: list[dict] = []
        self.examples: list[list[str]] = []
        self.src: set[str] = set()

    def has_gloss(self, gloss: str) -> bool:
        g = gloss.lower()
        return any(g == e.lower() for s in self.senses for e in s["e"])

    def add_sense(self, glosses: list[str], note: str | None = None) -> None:
        glosses = [g for g in glosses if g and not self.has_gloss(g)]
        if glosses:
            self.senses.append({"e": glosses, **({"n": note} if note else {})})


class Dictionary:
    def __init__(self):
        self.entries: dict[tuple, Entry] = {}

    def get(self, t: str, pos: str | None) -> Entry:
        t = unicodedata.normalize("NFC", t.strip())
        key = (norm_geez(t), pos)
        if key not in self.entries:
            # merge into an existing entry with the same headword and unknown POS
            for k in ((key[0], None),) if pos else [k for k in self.entries if k[0] == key[0]][:1]:
                if k in self.entries:
                    return self.entries[k]
            self.entries[key] = Entry(t, pos)
        return self.entries[key]


def split_gloss(gloss: str) -> list[str]:
    """Split 'beautiful, handsome' into parts, but not inside parentheses."""
    parts, depth, cur = [], 0, ""
    for ch in gloss:
        depth += ch == "("
        depth -= ch == ")"
        if ch in ",;" and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def valid_headword(t: str) -> bool:
    return bool(t) and geez_ratio(t) == 1.0 and len(t) <= 40


# --- loaders -----------------------------------------------------------------

def load_kaikki_tir(d: Dictionary) -> None:
    path = RAW / "kaikki-tir.jsonl"
    if not path.exists():
        return
    for line in path.open(encoding="utf-8"):
        e = json.loads(line)
        if not valid_headword(e["word"]):
            continue
        entry = d.get(e["word"], POS.get(e.get("pos")))
        entry.src.add("wikt")
        rom = next((f["form"] for f in e.get("forms", []) if "romanization" in f.get("tags", [])), None)
        if rom and not entry.rom:
            entry.rom, entry.ipa = scholarly(rom)
        for s in e.get("senses", []):
            for g in s.get("glosses", [])[:1]:
                entry.add_sense(split_gloss(g))
            for ex in s.get("examples", []):
                if ex.get("text") and ex.get("english"):
                    entry.examples.append([ex["text"], ex["english"], "wikt"])


def load_kaikki_en(d: Dictionary) -> None:
    """Tigrinya translations listed under English Wiktionary entries."""
    path = RAW / "kaikki-en-ti.jsonl"
    if not path.exists():
        return
    for line in path.open(encoding="utf-8"):
        e = json.loads(line)
        for tr in e["tr"]:
            word = (tr.get("word") or "").strip()
            for w in re.split(r"\s*[,،/]\s*", word):
                if not valid_headword(w.replace(" ", "")):
                    continue
                entry = d.get(w, POS.get(e.get("pos")))
                entry.src.add("wikt")
                if tr.get("roman") and not entry.rom:
                    entry.rom, entry.ipa = scholarly(tr["roman"])
                note = tr.get("sense")
                if note and note.lower() == e["word"].lower():
                    note = None
                entry.add_sense([e["word"]], note)


def dedupe(words) -> list[str]:
    seen, out = set(), []
    for w in words:
        w = w.strip()
        if w and w.lower() not in seen:
            seen.add(w.lower())
            out.append(w)
    return out


def load_gatitos(d: Dictionary) -> None:
    """GATITOS (Google SMOL): curated Tigrinya→English and English→Tigrinya word lists."""
    path = RAW / "gatitos-ti_en.jsonl"
    if path.exists():
        for line in path.open(encoding="utf-8"):
            e = json.loads(line)
            if valid_headword(e["src"].replace(" ", "")):
                entry = d.get(e["src"], None)
                entry.src.add("gatitos")
                entry.add_sense(dedupe(e["trgs"]))
    path = RAW / "gatitos-en_ti.jsonl"
    if path.exists():
        for line in path.open(encoding="utf-8"):
            e = json.loads(line)
            for t in e["trgs"]:
                if valid_headword(t.replace(" ", "")):
                    entry = d.get(t, None)
                    entry.src.add("gatitos")
                    entry.add_sense([e["src"].strip()])


def load_panlex(d: Dictionary) -> None:
    """PanLex (CC0): bare translation pairs, lowest priority, so they are added last."""
    import csv

    path = RAW / "panlex-tir-eng.tsv"
    if not path.exists():
        return
    by_tir: dict[str, list[str]] = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["tir_var"] == "tir-000" and r["eng_var"] == "eng-000" and valid_headword(r["tir"].replace(" ", "")):
                by_tir[r["tir"]].append(r["eng"])
    for t, glosses in by_tir.items():
        entry = d.get(t, None)
        entry.src.add("panlex")
        entry.add_sense(dedupe(glosses)[:6])


def load_custom(d: Dictionary) -> None:
    path = ROOT / "data" / "custom.json"
    if not path.exists():
        return
    for c in json.loads(path.read_text(encoding="utf-8")):
        entry = d.get(c["t"], c.get("p"))
        entry.src.add("custom")
        for k in ("rom", "ipa"):
            if c.get(k):
                setattr(entry, k, c[k])
        for s in c.get("s", []):
            entry.add_sense(s["e"], s.get("n"))
        entry.examples[:0] = [[x[0], x[1], "custom"] for x in c.get("x", [])]


# --- example sentences --------------------------------------------------------

PROCLITICS = ("ን", "ብ", "ዝ", "ከ", "ም", "እ", "ኣ")
WORD_RE = re.compile(r"[ሀ-ፚ]+")


def tatoeba_pairs():
    tir = RAW / "tatoeba-tir.tsv"
    links = RAW / "tatoeba-tir-eng-links.tsv"
    eng = RAW / "tatoeba-eng.tsv"
    if not (tir.exists() and links.exists() and eng.exists()):
        return
    ti = {i: s for i, _, s in (l.rstrip("\n").split("\t", 2) for l in tir.open(encoding="utf-8"))}
    link = defaultdict(list)
    for l in links.open(encoding="utf-8"):
        a, b = l.split()
        link[b].append(a)
    for l in eng.open(encoding="utf-8"):
        i, _, s = l.rstrip("\n").split("\t", 2)
        for a in link.get(i, ()):
            if a in ti:
                yield ti[a], s, "tatoeba"


def opus_pairs(name: str, src: str, max_ti_words: int):
    ti_path, en_path = RAW / f"opus-{name}.ti", RAW / f"opus-{name}.en"
    if not ti_path.exists():
        return
    with ti_path.open(encoding="utf-8") as fti, en_path.open(encoding="utf-8") as fen:
        for t, e in zip(fti, fen):
            t, e = t.strip(), e.strip()
            n = len(t.split())
            if not (2 <= n <= max_ti_words) or not (0.5 <= len(e.split()) / n <= 3.5):
                continue
            if geez_ratio(t) < 0.95 or re.search(r"https?:|www\.|[<>{}|\\\d]", t + e):
                continue
            if not e[:1].isupper() or e[-1:] not in ".!?":
                continue
            yield t, e, src


def attach_examples(d: Dictionary) -> None:
    by_word: dict[str, list[Entry]] = defaultdict(list)
    for (key, _), entry in d.entries.items():
        if len(key) >= 2:
            by_word[key].append(entry)
    gloss_words = {id(e): {w.lower() for s in e.senses for g in s["e"] for w in re.findall(r"[A-Za-z]+", g)
                           if len(w) > 2} for es in by_word.values() for e in es}
    seen: set[str] = set()
    pool: dict[int, list] = defaultdict(list)  # id(entry) -> [(score, example)]
    POOL = 40

    def candidates(tok: str):
        yield tok
        if len(tok) > 2 and tok[0] in PROCLITICS:
            yield tok[1:]

    streams = [tatoeba_pairs(), opus_pairs("Tatoeba", "tatoeba", 15), opus_pairs("tico-19", "tico", 14),
               opus_pairs("NLLB", "nllb", 12)]
    for stream in streams:
        for ti, en, src in stream:
            if ti in seen:
                continue
            seen.add(ti)
            en_words = {w.lower() for w in re.findall(r"[A-Za-z]+", en)}
            for tok in {norm_geez(w) for w in WORD_RE.findall(ti)}:
                for cand in candidates(tok):
                    for entry in by_word.get(cand, ()):
                        if len(pool[id(entry)]) >= POOL:
                            continue
                        glossed = bool(gloss_words[id(entry)] & en_words)
                        # mined corpora are noisy: require an English gloss word in the translation
                        if src != "tatoeba" and not glossed:
                            continue
                        score = (not glossed, cand != tok, src != "tatoeba", len(ti))
                        pool[id(entry)].append((score, [ti, en, src]))

    for entries in by_word.values():
        for entry in entries:
            for _, ex in sorted(pool[id(entry)], key=lambda p: p[0]):
                if len(entry.examples) >= MAX_EXAMPLES:
                    break
                entry.examples.append(ex)
                entry.src.add(ex[2])


# --- output -------------------------------------------------------------------

def main() -> None:
    d = Dictionary()
    load_kaikki_tir(d)
    load_kaikki_en(d)
    load_gatitos(d)
    load_panlex(d)
    load_custom(d)
    for entry in d.entries.values():
        # shortest examples first: they read best on a phone
        entry.examples = sorted(entry.examples, key=lambda x: (x[2] not in ("custom", "wikt"), len(x[0])))
    attach_examples(d)

    entries = [e for e in d.entries.values() if e.senses]
    entries.sort(key=lambda e: (norm_geez(e.t), e.pos or ""))
    out = []
    for i, e in enumerate(entries):
        o = {"i": i, "t": e.t}
        if e.pos:
            o["p"] = e.pos
        if e.rom:
            o["r"], o["a"] = e.rom, e.ipa
        o["s"] = e.senses
        if e.examples:
            o["x"] = e.examples[:MAX_EXAMPLES]
        o["src"] = sorted(e.src)
        out.append(o)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "dict.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    counts = defaultdict(int)
    for o in out:
        for s in o["src"]:
            counts[s] += 1
    meta = {"entries": len(out), "withExamples": sum(1 for o in out if "x" in o),
            "sources": {k: {"name": SOURCES[k], "entries": counts[k]} for k in SOURCES if counts[k]}}
    (OUT / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
