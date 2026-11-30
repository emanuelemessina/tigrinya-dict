"""Download raw source data into data/raw/ (gitignored).

Usage: python tools/fetch.py [source ...]
Sources: kaikki-tir, kaikki-en, gatitos, panlex, tatoeba, opus  (default: all)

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


GATITOS = "https://huggingface.co/datasets/google/smol/resolve/main/gatitos/{pair}.jsonl"
PANLEX_TIR = "https://huggingface.co/datasets/cointegrated/panlex-meanings/resolve/main/data/tir.tsv"
HF_FILTER = "https://datasets-server.huggingface.co/filter?"


def fetch_gatitos() -> None:
    # note: en_tig is Tigre, a different language
    for pair in ("en_ti", "ti_en"):
        (RAW / f"gatitos-{pair}.jsonl").write_bytes(get(GATITOS.format(pair=pair)))


def fetch_panlex() -> None:
    """PanLex CC0 snapshot (2024-03) via Hugging Face. The English side is ~800 MB,
    so English expressions are looked up by meaning id through the datasets-server
    filter API instead (about 10 minutes)."""
    import csv
    import time
    import urllib.parse

    tir = list(csv.DictReader(io.StringIO(get(PANLEX_TIR).decode("utf-8")), delimiter="\t",
                              quoting=csv.QUOTE_NONE))
    tir = [r for r in tir if r["langvar_uid"] == "tir-000"]  # Ge'ez script only
    meanings = sorted({r["meaning"] for r in tir})
    eng: dict[str, list[str]] = {}

    def query(params: dict) -> dict:
        url = HF_FILTER + urllib.parse.urlencode(params)
        for attempt in range(6):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                    d = json.load(r)
                if "error" in d:
                    raise RuntimeError(d["error"])
                return d
            except Exception as err:  # rate limits and transient 5xx
                print("retry", attempt, str(err)[:100], flush=True)
                time.sleep(5 * (attempt + 1))
        raise SystemExit("PanLex: datasets-server keeps failing")

    batch = 150
    for i in range(0, len(meanings), batch):
        where = " OR ".join(f'"meaning"={m}' for m in meanings[i:i + batch])
        offset = 0
        while True:
            d = query({"dataset": "cointegrated/panlex-meanings", "config": "eng", "split": "train",
                       "where": where, "offset": offset, "length": 100})
            for row in (r["row"] for r in d["rows"]):
                if row["langvar_uid"] == "eng-000":
                    eng.setdefault(str(row["meaning"]), []).append(row["txt"])
            offset += len(d["rows"])
            if offset >= d["num_rows_total"] or not d["rows"]:
                break
            time.sleep(0.5)
        print(f"panlex: {min(i + batch, len(meanings))}/{len(meanings)} meanings", flush=True)
        time.sleep(0.5)

    pairs = sorted({(r["txt"], e) for r in tir for e in eng.get(r["meaning"], [])})
    with open(RAW / "panlex-tir-eng.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["tir", "eng", "tir_var", "eng_var"])
        w.writerows((t, e, "tir-000", "eng-000") for t, e in pairs)
    print("panlex:", len(pairs), "pairs")


SOURCES = {"kaikki-tir": fetch_kaikki_tir, "kaikki-en": fetch_kaikki_en, "gatitos": fetch_gatitos,
           "panlex": fetch_panlex, "tatoeba": fetch_tatoeba, "opus": fetch_opus}

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or SOURCES:
        SOURCES[name]()
