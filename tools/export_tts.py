"""Pre-render headword audio with Meta's MMS-TTS Tigrinya voice (facebook/mms-tts-tir).

The voice is CC BY-NC 4.0, so the clips are too. Only the small MP3 clips are
committed (public/audio/); the model and the intermediate WAVs stay outside the repo.

Workflow (after tools/build.py changes the headwords, run render + clips again;
render only synthesizes words it has no WAV for yet):
  table   write tools/uroman-ethi.json: Ge'ez character -> uroman output, plus
          the model vocabulary (needs: uroman, huggingface_hub)
  export  export the model to ONNX in --out: model.onnx (fp32) and
          model_fp16w.onnx (fp16 weights, fp32 compute; half the size, same
          output) (needs: torch, transformers, onnx, onnxruntime)
  render  synthesize every headword in public/data/dict.json to WAVs in --wavs
          (needs: onnxruntime, soundfile)
  clips   encode the WAVs of current headwords to public/audio/<name>.mp3 and
          delete clips of words no longer in the dictionary (needs: soundfile)
  check   compare token ids from the table with whole-string uroman + transformers'
          VitsTokenizer over every Tigrinya string in the dictionary

Run with: python -X utf8 tools/export_tts.py <cmd> [--out DIR] [--wavs DIR]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL_ID = "facebook/mms-tts-tir"
TABLE = ROOT / "tools/uroman-ethi.json"
DICT = ROOT / "public/data/dict.json"
AUDIO = ROOT / "public/audio"
# Ethiopic punctuation: word space -> space, the rest -> ASCII (dropped later
# as out-of-vocabulary, but they still separate words).
BREAKS = set('.,;:?!"/()[]«»“”')
PUNCT = {"፡": " ", "።": ". ", "፣": ", ", "፤": "; ", "፥": ": ", "፦": ": ", "፧": "? ", "፨": " "}


def model_dir() -> pathlib.Path:
    from huggingface_hub import snapshot_download

    return pathlib.Path(snapshot_download(MODEL_ID, allow_patterns=["*.json", "*.safetensors"]))


def headwords() -> list[str]:
    return sorted({e["t"] for e in json.loads(DICT.read_text("utf-8"))})


def clip_name(text: str) -> str:
    """File name of a headword clip; src/lib/tts/speak.svelte.ts computes the same."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def ethiopic_chars() -> list[str]:
    chars = []
    for cp in list(range(0x1200, 0x13A0)) + list(range(0x2D80, 0x2DE0)) + list(range(0xAB00, 0xAB30)):
        ch = chr(cp)
        try:
            unicodedata.name(ch)
        except ValueError:
            continue
        chars.append(ch)
    return chars


def cmd_table(_args) -> None:
    import uroman

    u = uroman.Uroman()
    vocab = json.loads((model_dir() / "vocab.json").read_text("utf-8"))
    table = {}
    for ch in ethiopic_chars():
        r = u.romanize_string(ch, lcode="tir")
        if r != ch:
            table[ch] = r
    table.update(PUNCT)
    out = {"model": MODEL_ID, "vocab": vocab, "map": table}
    TABLE.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", "utf-8")
    print(f"wrote {TABLE.relative_to(ROOT)}: {len(table)} characters")


def table_ids(text: str, t: dict) -> list[int]:
    """Model input: uroman per character, keep vocab chars, blank (0) around each."""
    rom = "".join(t["map"].get(c, c) for c in text).lower()
    vocab = t["vocab"]
    kept = "".join(c if c in vocab else " " if c.isspace() or c in BREAKS else "" for c in rom)
    kept = re.sub(r" +", " ", kept).strip()
    ids = [0]
    for c in kept:
        ids += [vocab[c], 0]
    return ids


def cmd_export(args) -> None:
    import numpy as np
    import onnx
    import torch
    from onnx import TensorProto, helper, numpy_helper
    from transformers import VitsModel

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    model = VitsModel.from_pretrained(model_dir()).eval()

    class Wrapper(torch.nn.Module):
        def __init__(self, m):
            super().__init__()
            self.m = m

        def forward(self, input_ids, attention_mask):
            return self.m(input_ids=input_ids, attention_mask=attention_mask).waveform

    ids = torch.tensor([[0, 21, 0, 6, 0, 8, 0, 6, 0, 19, 0, 6, 0, 15, 0, 25, 0, 2, 0]])
    fp32 = out / "model.onnx"
    torch.onnx.export(
        Wrapper(model),
        (ids, torch.ones_like(ids)),
        str(fp32),
        input_names=["input_ids", "attention_mask"],
        output_names=["waveform"],
        dynamic_axes={
            "input_ids": {0: "batch", 1: "seq"},
            "attention_mask": {0: "batch", 1: "seq"},
            "waveform": {0: "batch", 1: "samples"},
        },
        opset_version=17,
        dynamo=False,
    )
    print("fp32:", fp32.stat().st_size // 2**20, "MiB")

    # fp16 weights cast back to fp32 at load time. (A full fp16 conversion breaks
    # on Cast nodes; dynamic int8 quantization was audibly noisier and 6x slower.)
    m = onnx.load(str(fp32))
    g = m.graph
    casts = []
    for init in list(g.initializer):
        if init.data_type != TensorProto.FLOAT or np.prod(init.dims) < 1024:
            continue
        arr = numpy_helper.to_array(init).astype(np.float16)
        g.initializer.remove(init)
        g.initializer.append(numpy_helper.from_array(arr, init.name + "_fp16"))
        casts.append(helper.make_node("Cast", [init.name + "_fp16"], [init.name], to=TensorProto.FLOAT))
    for node in reversed(casts):
        g.node.insert(0, node)
    onnx.save(m, str(out / "model_fp16w.onnx"))
    print("fp16 weights:", (out / "model_fp16w.onnx").stat().st_size // 2**20, "MiB")
    (out / "config.json").write_text(
        json.dumps({"model": MODEL_ID, "sampling_rate": model.config.sampling_rate}) + "\n", "utf-8"
    )


def cmd_render(args) -> None:
    import os

    import numpy as np
    import onnxruntime as ort
    import soundfile as sf

    t = json.loads(TABLE.read_text("utf-8"))
    wavs = pathlib.Path(args.wavs)
    wavs.mkdir(parents=True, exist_ok=True)
    so = ort.SessionOptions()
    so.intra_op_num_threads = os.cpu_count() or 4
    sess = ort.InferenceSession(str(pathlib.Path(args.out) / "model_fp16w.onnx"), so)
    sr = json.loads((pathlib.Path(args.out) / "config.json").read_text())["sampling_rate"]
    words = headwords()
    for n, w in enumerate(words):
        f = wavs / f"{clip_name(w)}.wav"
        ids = table_ids(w, t)
        if f.exists() or len(ids) < 2:
            continue
        ids = np.array([ids], dtype=np.int64)
        wav = sess.run(None, {"input_ids": ids, "attention_mask": np.ones_like(ids)})[0][0]
        sf.write(f, wav, sr, subtype="PCM_16")
        if n % 200 == 0:
            print(f"{n}/{len(words)}", flush=True)
    print(f"done: {len(words)} headwords")


def cmd_clips(args) -> None:
    import soundfile as sf

    wavs = pathlib.Path(args.wavs)
    AUDIO.mkdir(parents=True, exist_ok=True)
    want = {clip_name(w) for w in headwords()}
    removed = sum(1 for f in AUDIO.glob("*.mp3") if f.stem not in want and not f.unlink())
    added = missing = 0
    for name in sorted(want):
        mp3 = AUDIO / f"{name}.mp3"
        if mp3.exists():
            continue
        wav = wavs / f"{name}.wav"
        if not wav.exists():
            missing += 1
            continue
        data, sr = sf.read(wav)
        # ~3 KB per word; speech stays clear at this MP3 VBR level.
        sf.write(mp3, data, sr, format="MP3", subtype="MPEG_LAYER_III", compression_level=0.8)
        added += 1
    size = sum(f.stat().st_size for f in AUDIO.glob("*.mp3"))
    print(f"clips: +{added} -{removed}, {missing} without WAV; {size / 2**20:.1f} MiB in {AUDIO.relative_to(ROOT)}")


def cmd_check(_args) -> None:
    import uroman
    from transformers import VitsTokenizer

    t = json.loads(TABLE.read_text("utf-8"))
    u = uroman.Uroman()
    tok = VitsTokenizer.from_pretrained(model_dir())
    entries = json.loads(DICT.read_text("utf-8"))
    texts = [e["t"] for e in entries] + [x[0] for e in entries for x in e.get("x", [])]
    id_diff = 0
    for s in texts:
        whole = u.romanize_string(s, lcode="tir")
        # The table turns Ethiopic punctuation into a word break, and the slow
        # tokenizer treats its pad token " " as special and mangles runs of
        # spaces, so compare on text with punctuation as single spaces.
        clean = re.sub(r"[^a-z -]", "", "".join(" " if c in BREAKS else c for c in whole.lower()))
        ref = tok(re.sub(r" +", " ", clean).strip())["input_ids"]
        if ref != table_ids(s, t):
            id_diff += 1
            if id_diff <= 5:
                print("ids differ:", s, ref, table_ids(s, t))
    print(f"{len(texts)} strings: {id_diff} token-id diffs vs uroman + VitsTokenizer")


def main() -> None:
    cmds = {"table": cmd_table, "export": cmd_export, "render": cmd_render, "clips": cmd_clips, "check": cmd_check}
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=list(cmds))
    p.add_argument("--out", help="ONNX model directory")
    p.add_argument("--wavs", help="directory for rendered headword WAVs")
    args = p.parse_args()
    cmds[args.cmd](args)


if __name__ == "__main__":
    main()
