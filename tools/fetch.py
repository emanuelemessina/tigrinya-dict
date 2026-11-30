"""Download raw source data into data/raw/ (gitignored).

Usage: python tools/fetch.py [source ...]
Sources: kaikki-tir, kaikki-en, tatoeba, opus  (default: all)

kaikki-en streams the full English Wiktionary extract (~3.4 GB) and keeps only
entries that have Tigrinya translations, so nothing large is stored on disk.
"""
import bz2
import io
import json
import pathlib
import sys
import urllib.request
import zipfile

RAW = pathlib.Path(__file__).resolve().parent.parent / "data" / "raw"
UA = {"User-Agent": "tigrinya-dict-builder/0.1"}

KAIKKI_TIR = "https://kaikki.org/dictionary/Tigrinya/kaikki.org-dictionary-Tigrinya.jsonl"
KAIKKI_EN = "https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl"
TATOEBA = "https://downloads.tatoeba.org/exports/per_language/{lang}/{lang}_sentences.tsv.bz2"
TATOEBA_LINKS = "https://downloads.tatoeba.org/exports/per_language/tir/tir-eng_links.tsv.bz2"
# OPUS corpora with an open license; NLLB/CCAligned are mined and noisy, so they
# are only used for example sentences after filtering in build.py.
OPUS = {
    "tico-19": "https://object.pouta.csc.fi/OPUS-tico-19/v2020-10-28/moses/en-ti.txt.zip",
    "Tatoeba": "https://object.pouta.csc.fi/OPUS-Tatoeba/v2026-07-08/moses/en-ti.txt.zip",
    "NLLB": "https://object.pouta.csc.fi/OPUS-NLLB/v1/moses/en-ti.txt.zip",
}


def get(url: str) -> bytes:
    print("GET", url, flush=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r:
        return r.read()


def fetch_kaikki_tir() -> None:
    (RAW / "kaikki-tir.jsonl").write_bytes(get(KAIKKI_TIR))


def fetch_kaikki_en() -> None:
    print("STREAM", KAIKKI_EN, flush=True)
    kept = 0
    with urllib.request.urlopen(urllib.request.Request(KAIKKI_EN, headers=UA)) as r, \
            open(RAW / "kaikki-en-ti.jsonl", "w", encoding="utf-8") as out:
        for raw in io.TextIOWrapper(r, encoding="utf-8", errors="replace"):
            if '"ti"' not in raw:
                continue
            e = json.loads(raw)
            senses = e.get("senses", [])
            tr = []
            for s in [e] + senses:
                for t in s.get("translations", []):
                    if t.get("code") == "ti" or t.get("lang") == "Tigrinya":
                        tr.append(t)
            if tr:
                glosses = [g for s in senses for g in s.get("glosses", [])[:1]][:3]
                out.write(json.dumps({"word": e["word"], "pos": e.get("pos"),
                                      "glosses": glosses, "tr": tr}, ensure_ascii=False) + "\n")
                kept += 1
    print("kaikki-en: kept", kept, "entries with Tigrinya translations")


def fetch_tatoeba() -> None:
    for lang in ("tir", "eng"):
        data = bz2.decompress(get(TATOEBA.format(lang=lang)))
        (RAW / f"tatoeba-{lang}.tsv").write_bytes(data)
    (RAW / "tatoeba-tir-eng-links.tsv").write_bytes(bz2.decompress(get(TATOEBA_LINKS)))


def fetch_opus() -> None:
    for name, url in OPUS.items():
        z = zipfile.ZipFile(io.BytesIO(get(url)))
        for member in z.namelist():
            if member.endswith((".en", ".ti")):
                (RAW / f"opus-{name}{pathlib.Path(member).suffix}").write_bytes(z.read(member))


SOURCES = {"kaikki-tir": fetch_kaikki_tir, "kaikki-en": fetch_kaikki_en,
           "tatoeba": fetch_tatoeba, "opus": fetch_opus}

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or SOURCES:
        SOURCES[name]()
