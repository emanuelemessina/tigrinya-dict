# Tigrinya–English Dictionary

An offline-capable Tigrinya–English dictionary that installs as a PWA, published on GitHub Pages:
<https://emanuelemessina.github.io/tigrinya-dict/>

- Search in Ge’ez script, romanized Tigrinya, or English. The button next to the search bar switches between **EN** and **TI** (romanized Tigrinya). Ge’ez input is detected automatically.
- Each Ge’ez letter in a headword is colored by its **number of legs** (the hue) and its **vowel order** (the shade). The legend and an off switch are on the About page.
- An entry page shows the headword, its romanization, IPA, English senses, and example sentences with their translations.

## Development

```sh
npm install
npm run dev        # http://localhost:5173/tigrinya-dict/
npm test           # unit tests (Vitest)
npm run check      # type check (svelte-check)
npx playwright test  # end-to-end smoke tests (builds and previews the app)
```

## Data

`public/data/dict.json` is generated and committed. To rebuild it:

```sh
python tools/fetch.py   # downloads raw sources into data/raw/ (gitignored); the PanLex step takes ~10 min
python tools/build.py   # merges them into public/data/dict.json and meta.json
```

| Source | License | Used for |
|---|---|---|
| [Wiktionary](https://en.wiktionary.org/) via [kaikki.org](https://kaikki.org/) | CC BY-SA 4.0 | Headwords, senses, romanizations (Tigrinya entries, plus Tigrinya translations listed in English entries) |
| [GATITOS](https://huggingface.co/datasets/google/smol) (Google SMOL) | CC BY 4.0 | Curated Tigrinya↔English word lists |
| [PanLex](https://panlex.org/) 2024-03 snapshot via [Hugging Face](https://huggingface.co/datasets/cointegrated/panlex-meanings) | CC0 | Translation pairs (lowest priority, listed last) |
| [Tatoeba](https://tatoeba.org/) | CC BY 2.0 FR | Example sentences |
| [TICO-19](https://tico-19.github.io/) | CC0 | Example sentences |
| [NLLB](https://opus.nlpl.eu/NLLB/corpus/version/NLLB) via OPUS | ODC-BY | Example sentences, filtered to those whose translation contains one of the entry's glosses |

Manual entries and corrections can go in `data/custom.json`, as a list of `{t, p, rom, ipa, s: [{e: [...], n}], x: [[ti, en]]}`.

### Script tables

- `src/lib/fidel/syllables.json` maps every Ethiopic syllable to its consonant, vowel order, and labialization. It is generated from Unicode character names by `tools/gen_fidel_table.py`.
- `src/lib/fidel/consonants.json` gives each consonant its romanization, IPA, leg count, and search folding (for example ሠ→ሰ). Edit leg counts here.

When the source gives no romanization or IPA, the app generates them from the script, with a heuristic for the epenthetic vowel ɨ. Gemination is not written in Ge’ez, so it appears only when the source marks it.

### Word audio

Every headword has a pre-rendered MP3 clip in `public/audio/` (about 3 KB each, 21 MB in all), synthesized with Meta’s [MMS-TTS Tigrinya](https://huggingface.co/facebook/mms-tts-tir) voice. Clips are named by the first 16 hex digits of the SHA-256 of the headword. The app fetches a clip when its speaker button is pressed, and the service worker keeps it for offline use. After rebuilding the dictionary, render clips for new headwords (needs Python with `torch transformers onnx onnxruntime soundfile uroman huggingface_hub`):

```sh
python -X utf8 tools/export_tts.py export --out <model dir>            # once: exports the voice to ONNX
python -X utf8 tools/export_tts.py render --out <model dir> --wavs <wav dir>  # only words without a WAV
python -X utf8 tools/export_tts.py clips --wavs <wav dir>              # encodes MP3s, removes stale ones
```

## License

The code is MIT-licensed. The dictionary data is CC BY-SA 4.0.

The word audio in `public/audio/` is generated with Meta’s MMS-TTS model and is CC BY-NC 4.0 (non-commercial use only). Cite: Pratap et al. (2023), *Scaling Speech Technology to 1,000+ Languages*.

PanLex data is used under the CC0 dedication of its 2024 snapshot. Later PanLex releases are CC BY-NC-SA. Cite: Kamholz, Pool & Colowick (2014), *PanLex: Building a Resource for Panlingual Lexical Translation*, LREC.
