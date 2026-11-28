"""
Saudi ASR Pilot Study: scoring step.

Reads data/sentences.csv, data/take_map.csv and results/<system>.csv and
reports per category:
  WER      word error rate
  CER      character error rate
  EN kept  share of English words written in Latin letters instead of
           being transliterated into Arabic script (code-switching only)
  95% CI   sentence-level bootstrap (10,000 resamples, seed 42); paired
           resampling for the difference between two systems

data/take_map.csv links each recorded clip to the sentence(s) it holds.
Most rows are one clip to one sentence. The few exceptions come from reading
each section in one long recording: two sentences read without a pause
(one clip, two sentence ids), one sentence split by a pause (two clips, one
id), and abandoned or repeated starts (clips that appear in no row).

Usage: python score.py humain whisper

Designed & Developed by Nora Aldossari
https://www.linkedin.com/in/nora-al-dossari-918246132
"""

import csv
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATS = ["msa", "dialect", "codeswitch"]
LABEL = {"msa": "MSA", "dialect": "Najdi dialect", "codeswitch": "Arabic-English"}

DIACRITICS = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭ]")
LATIN = re.compile(r"[a-z]")
# Spoken numbers in the script and the digits a system may write for them count as the same word.
NUMBERS = {"ثلاث": "3", "اربع": "4", "خمس": "5", "سبع": "7", "ثمان": "8", "تسع": "9", "عشر": "10"}


def normalize(text):
    t = text.lower()
    t = DIACRITICS.sub("", t)
    t = t.replace("ـ", "")                      # tatweel: الـ file -> ال file
    t = re.sub("[إأآٱ]", "ا", t)
    t = t.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    t = re.sub(r"(?<![^\s])ال\s+(?=[a-z])", "", t)   # article written apart before English
    t = t.replace("wi-fi", "wifi")
    t = re.sub(r"[^\w\s]|_", " ", t)                # punctuation
    words = []
    for w in t.split():
        w = re.sub(r"(?<=ا)ء$", "", w)              # العشاء / العشا, جاء / جا
        words.append(NUMBERS.get(w, w))             # عشر / 10
    return " ".join(words)


def edits(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def read_csv(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main(systems):
    refs = {r["id"]: r for r in read_csv(ROOT / "data" / "sentences.csv")}
    units = [(row["clips"].split(), row["sentence_ids"].split())
             for row in read_csv(ROOT / "data" / "take_map.csv")]
    hyps = {s: {r["clip"]: r["hypothesis"] for r in read_csv(ROOT / "results" / f"{s}.csv")}
            for s in systems}

    used = {c for clips, _ in units for c in clips}
    excluded = sorted(set().union(*[set(h) for h in hyps.values()]) - used)

    totals = {(s, c): [0] * 6 for s in systems for c in CATS}  # we, wn, ce, cn, ek, en
    per_unit = {(s, c): [] for s in systems for c in CATS}       # (errors, words) per sentence, for bootstrap
    details = []
    for clips, ids in units:
        cat = refs[ids[0]]["category"]
        ref = " ".join(refs[i].get("spoken_text") or refs[i]["reference_text"] for i in ids)
        r_words = normalize(ref).split()
        r_chars = "".join(r_words)
        r_en = [w for w in r_words if LATIN.search(w)]
        for s in systems:
            hyp = " ".join(hyps[s].get(c, "") for c in clips)
            h_words = normalize(hyp).split()
            we, ce = edits(r_words, h_words), edits(r_chars, "".join(h_words))
            ek = sum(w in set(h_words) for w in r_en)
            t = totals[(s, cat)]
            for k, v in enumerate([we, len(r_words), ce, len(r_chars), ek, len(r_en)]):
                t[k] += v
            per_unit[(s, cat)].append((we, len(r_words)))
            details.append([s, " ".join(ids), " ".join(clips), cat, ref, hyp,
                            round(100 * we / len(r_words), 1)])

    rng = random.Random(42)

    def boot_wer(items, n=10000):
        out = []
        for _ in range(n):
            smp = [rng.choice(items) for _ in items]
            out.append(100 * sum(e for e, _ in smp) / sum(w for _, w in smp))
        out.sort()
        return out[int(0.025 * n)], out[int(0.975 * n)]

    summary = []
    for s in systems:
        for c in CATS:
            we, wn, ce, cn, ek, en = totals[(s, c)]
            lo, hi = boot_wer(per_unit[(s, c)])
            summary.append([s, LABEL[c], round(100 * we / wn, 1), f"{lo:.1f} to {hi:.1f}",
                            round(100 * ce / cn, 1), round(100 * ek / en, 1) if en else "", wn])

    paired = []
    if len(systems) == 2:
        a, b = systems
        for c in CATS:
            ua, ub = per_unit[(a, c)], per_unit[(b, c)]
            diffs = []
            for _ in range(10000):
                idx = [rng.randrange(len(ua)) for _ in ua]
                wa = 100 * sum(ua[i][0] for i in idx) / sum(ua[i][1] for i in idx)
                wb = 100 * sum(ub[i][0] for i in idx) / sum(ub[i][1] for i in idx)
                diffs.append(wb - wa)
            diffs.sort()
            paired.append((LABEL[c], sum(diffs) / len(diffs), diffs[250], diffs[9750]))

    out = ROOT / "results"
    with (out / "summary.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["system", "category", "WER %", "WER 95% CI", "CER %", "EN kept %", "reference words"])
        w.writerows(summary)
        for lab, mean, lo, hi in paired:
            w.writerow([f"{systems[1]} minus {systems[0]}", lab, round(mean, 1), f"{lo:.1f} to {hi:.1f}", "", "", ""])
    with (out / "details.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["system", "sentence", "clips", "category", "reference", "hypothesis", "WER %"])
        w.writerows(details)

    print(f"{'system':<9}{'category':<16}{'WER %':>7}  {'95% CI':<14}{'CER %':>7}{'EN kept %':>11}{'words':>7}")
    for s, c, wer, ci, cer, ek, n in summary:
        print(f"{s:<9}{c:<16}{wer:>7}  {ci:<14}{cer:>7}{str(ek):>11}{n:>7}")
    for lab, mean, lo, hi in paired:
        print(f"paired WER difference, {systems[1]} minus {systems[0]}, {lab}: {mean:.1f} ({lo:.1f} to {hi:.1f})")
    if excluded:
        print("Clips not scored (abandoned or repeated starts):", ", ".join(excluded))


if __name__ == "__main__":
    main(sys.argv[1:] or ["humain", "whisper"])
