"""
Saudi ASR Pilot Study: transcription step.

Sends every clip in audio/ to two systems and saves what each one heard:
  - HUMAIN Voice (Bayan ArEn model, official humain-voice SDK)
  - OpenAI Whisper (runs locally, no API key needed)

Output: results/humain.csv and results/whisper.csv  (columns: clip, hypothesis)
Send these two files back for scoring.

Usage:
  python run_asr.py humain
  python run_asr.py whisper            (default model: large-v3)
  python run_asr.py whisper --model medium
  python run_asr.py all
  python run_asr.py whisper --model turbo --lang auto --only C_ --out whisper_auto.csv

Designed & Developed by Nora Aldossari
https://www.linkedin.com/in/nora-al-dossari-918246132
"""

import argparse
import csv
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUDIO = ROOT / "audio"
RESULTS = ROOT / "results"


def clips():
    files = sorted(AUDIO.glob("*.wav"))
    if not files:
        sys.exit("No .wav files found in audio/")
    return files


def already_done(out_path):
    if not out_path.exists():
        return {}
    with out_path.open(encoding="utf-8-sig") as f:
        return {r["clip"]: r["hypothesis"] for r in csv.DictReader(f)}


def save(out_path, rows):
    RESULTS.mkdir(exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["clip", "hypothesis"])
        for clip in sorted(rows):
            w.writerow([clip, rows[clip]])


def result_text(result):
    """Pull the transcript string out of an SDK result, whatever its shape."""
    for attr in ("text", "transcript", "transcription", "full_text"):
        val = getattr(result, attr, None)
        if isinstance(val, str) and val.strip():
            return val.strip()
    if isinstance(result, dict):
        for key in ("text", "transcript", "transcription"):
            if isinstance(result.get(key), str):
                return result[key].strip()
    words = getattr(result, "words", None)
    if words:
        parts = [getattr(w, "word", None) or getattr(w, "text", None) or str(w) for w in words]
        return " ".join(p.strip() for p in parts if p)
    return str(result).strip()


def run_humain():
    from humain_voice import stt

    for var in ("API_URL", "API_KEY", "API_PATH"):
        if not os.getenv(var):
            sys.exit(f"Missing environment variable {var}. See README, step 2.")

    out_path = RESULTS / "humain.csv"
    rows = already_done(out_path)
    todo = [p for p in clips() if p.stem not in rows]
    print(f"HUMAIN: {len(rows)} done, {len(todo)} to go")

    with stt.FastTranscriptionClient(
        api_url=os.getenv("API_URL"),
        api_key=os.getenv("API_KEY"),
        api_path=os.getenv("API_PATH"),
    ) as client:
        for i, path in enumerate(todo, 1):
            for attempt in range(3):
                try:
                    with path.open("rb") as f:
                        result = client.transcribe_sync(f, stt.Language.ArEn, stt.ASRModel.BayanArEn)
                    rows[path.stem] = result_text(result)
                    break
                except Exception as err:  # rate limits or network hiccups
                    print(f"  {path.name}: attempt {attempt + 1} failed ({err})")
                    time.sleep(5 * (attempt + 1))
            else:
                rows[path.stem] = "__ERROR__"
            print(f"  [{i}/{len(todo)}] {path.stem}: {rows[path.stem]}")
            save(out_path, rows)  # save after every clip, so a stop loses nothing
    print(f"Saved {out_path}")


def load_wav(path):
    """Read a 16 kHz mono 16-bit clip without ffmpeg."""
    import wave
    import numpy as np
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == 16000 and w.getnchannels() == 1, f"{path.name} is not 16 kHz mono"
        data = w.readframes(w.getnframes())
    return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0


def run_whisper(model_name, lang="ar", only=None, out_name="whisper.csv"):
    import whisper

    out_path = RESULTS / out_name
    rows = already_done(out_path)
    todo = [p for p in clips() if p.stem not in rows and (only is None or p.stem.startswith(only))]
    print(f"Whisper ({model_name}): {len(rows)} done, {len(todo)} to go. Loading model...")
    model = whisper.load_model(model_name)

    for i, path in enumerate(todo, 1):
        out = model.transcribe(load_wav(path), language=None if lang == "auto" else lang,
                               fp16=False, temperature=0.0)
        rows[path.stem] = out["text"].strip()
        print(f"  [{i}/{len(todo)}] {path.stem}: {rows[path.stem]}")
        save(out_path, rows)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("system", choices=["humain", "whisper", "all"])
    ap.add_argument("--model", default="large-v3", help="Whisper model size")
    ap.add_argument("--lang", default="ar", help="Whisper language: ar, or auto to let it detect")
    ap.add_argument("--only", default=None, help="Only clips whose name starts with this, e.g. C_")
    ap.add_argument("--out", default="whisper.csv", help="Output file name in results/")
    args = ap.parse_args()
    if args.system in ("humain", "all"):
        run_humain()
    if args.system in ("whisper", "all"):
        run_whisper(args.model, args.lang, args.only, args.out)
