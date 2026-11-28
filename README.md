<div align="center">

# Najdi Arabic Speech Recognition
### HUMAIN Voice vs OpenAI Whisper on MSA, Najdi dialect and Arabic-English code-switching

![Status](https://img.shields.io/badge/status-Phase%201%20pilot%20%C2%B7%20ongoing-1A9E99)
![Sentences](https://img.shields.io/badge/sentences-150-158B87)
![Registers](https://img.shields.io/badge/registers-MSA%20%C2%B7%20Najdi%20%C2%B7%20Arabic--English-158B87)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Reproducible](https://img.shields.io/badge/scores-fully%20reproducible-2ea44f)

<img src="figures/wer_by_category.png" alt="Word error rate by category, HUMAIN Voice vs Whisper" width="900">

**Nora Aldossari** · November 2026 · [LinkedIn](https://www.linkedin.com/in/nora-al-dossari-918246132)

</div>

> [!NOTE]
> **Pilot study (Phase 1), under active development.** A controlled, single-speaker design built to validate
> the method, the metrics and the scoring pipeline before scaling up. Holding the speaker constant means every
> difference measured here comes from the systems, not from variation between voices. The study shows the
> direction and size of the gap between two systems; it is **not** a general ranking of speech recognition for
> Saudi Arabic. Phase 2 extends the same pipeline to multiple speakers across five Saudi regions and spontaneous speech.
> Feedback and suggestions are welcome through Issues.

## Contents

[Key findings](#key-findings) · [Why this study](#why-this-study) · [Method](#method) · [Error analysis](#error-analysis) · [Limitations](#limitations-why-this-is-a-pilot) · [Reproduce](#reproduce) · [References](#references) · [Cite](#cite)

## Key findings

In a controlled single-speaker pilot of 150 read sentences in the Najdi dialect, HUMAIN Voice transcribed Modern Standard Arabic (MSA),
Najdi dialect and Arabic-English code-switching with a lower word error rate (WER) than OpenAI Whisper
in every category, and the gap widened as the speech moved away from MSA.

| Category | HUMAIN Voice WER % (95% CI) | Whisper WER % (95% CI) | Paired difference (95% CI) |
|---|:---:|:---:|:---:|
| MSA | **1.3** (0.0 to 3.0) | 6.1 (3.3 to 9.3) | 4.8 (2.0 to 8.0) |
| Najdi dialect | **4.3** (1.7 to 7.4) | 22.7 (16.3 to 29.5) | 18.3 (11.4 to 25.7) |
| Arabic-English code-switching | **7.4** (3.6 to 11.8) | 53.1 (44.5 to 62.3) | 45.8 (37.3 to 54.9) |

<table>
<tr>
<td width="33%" valign="top">

**90.7% vs 14.7%**

of English words written in Latin letters. Whisper transliterated the rest into Arabic script (file → الفايل).

</td>
<td width="33%" valign="top">

**Same result, any setting**

The gap did not close when Whisper's language detection was left automatic (53.1% WER, 17.3% English kept).

</td>
<td width="33%" valign="top">

**Different failure modes**

Whisper rewrites dialect as formal Arabic and invents text on short clips; HUMAIN keeps the sentence but occasionally changes a person or tense prefix (أختي → أختك).

</td>
</tr>
</table>

The author has no affiliation with HUMAIN, OpenAI or SDAIA. HUMAIN Voice was accessed through its public free tier.

## Why this study

Saudi speech rarely sounds like the news. People speak in their regional dialect, and at work they mix
English terms into Arabic sentences ("أرسل لي الـ file", "عندي meeting"). Most published Arabic ASR scores
are measured on MSA or broadcast speech.

Dialectal Arabic is a known weak point of general-purpose models: on the Casablanca benchmark, Whisper
large-v3 scored 52.9% WER on Emirati and produced no code-switched words at all, writing transliterations
instead (Talafha et al., 2024). For Saudi speech, SDAIA's SADA corpus (667 hours of broadcast speech) is the
reference set; a 2025 study reports 40.9% WER on its clean test split even after fine-tuning (Gerazov et al., 2025).

At the time of writing (November 2026) we found no published independent, sentence-level comparison of HUMAIN
Voice against a general model on Saudi speech. This pilot provides one on controlled read speech, separating three registers that broadcast data
mixes together, with every reference, output and score released.

## Method

| Part | Phase 1 setup |
|---|---|
| Sentences | 50 MSA, 50 Najdi dialect, 50 Arabic-English code-switched; everyday topics, written for this study |
| Size | 821 reference words: MSA 309, dialect 256, code-switching 256 |
| Design | Controlled single-speaker pilot: read speech by the author, a native Najdi speaker, so that differences between systems are not confounded by speaker variation; phone recording, one continuous take per category |
| Clips | Split at pauses into 16 kHz mono clips; 2 abandoned starts left out, 1 run-on pair and 1 split sentence mapped by hand (`data/take_map.csv`) |
| HUMAIN Voice | Fast Transcription API, model Bayan ArEn, language ArEn, official `humain-voice` Python SDK, 28 Nov 2026 |
| Whisper | large-v3-turbo, run locally, language Arabic, temperature 0; rerun on code-switched clips with automatic language detection |

**Metrics.** WER and CER after normalization; *EN kept* = share of reference English words written in Latin
letters; 95% confidence intervals by sentence-level bootstrap (10,000 resamples), paired for differences.

**Scoring convention.** English words are written in Latin letters in the reference, so transliteration counts
as an error, following the code-switching ASR literature (Hamed et al., 2022; Kadaoui et al., 2024). Readers who
accept transliteration should read CER and EN kept together.

<details>
<summary><b>Normalization and verbatim check</b></summary>

<br>

**Normalization.** Diacritics and punctuation removed; أ/إ/آ → ا, ى → ي, ة → ه; detached article before an
English word ignored; final hamza after alif and spoken numbers vs digits treated as matches. The last two rules
were added after inspecting the first outputs; without them scores are at most 1.2 points higher for either system.

**Verbatim check.** In 16 sentences both systems agreed on a word that differed from the script. The speaker
listened to each clip: in 5 she had said it differently and the reference was corrected (`spoken_text` column);
in 11 the script was right and both systems were scored as wrong.

</details>

## Error analysis

Every sentence with at least one error was classified by hand into one dominant type.

| Error type | HUMAIN<br>(25 sentences) | Whisper<br>(94 sentences) | Example, said → written |
|---|:---:|:---:|---|
| English word written in Arabic script | 6 | 31 | file → الفايل · budget → البجت |
| Dialect rewritten as formal Arabic | 0 | 11 | خلنا → دعنا · شفت → رأيت |
| Meaning lost or text invented | 0 | 17 | سو share للشاشة → اشتركوا في القناة |
| Sound confusion producing another word | 0 | 16 | ذهبت → هبت · يعطيك → يحطيك |
| Person or tense prefix changed | 5 | 7 | أختي → أختك · ناخذ → تاخذ |
| Nearby dialect form, same meaning | 5 | 7 | خلنا → خلينا · ما أدري → مدري |
| Word repeated or inserted | 5 | 1 | جيتكم → جيتكم جيتكم |
| Spelling only | 2 | 4 | شي → شيء · screenshot → screenshots |
| English kept where the script used Arabic letters | 2 | 0 | أونلاين → online |

> [!IMPORTANT]
> **Why the numbers alone are not enough.** 59 of Whisper's 94 error sentences change what the speaker said.
> HUMAIN's one consequential error type is the prefix change: أختي and أختك differ by one sound, yet the
> sentence names a different person. WER counts it as one word in seven; a reader acting on the transcript
> receives a different fact.

## Limitations (why this is a pilot)

- **Single speaker by design.** Holding the speaker constant isolates the systems, but the results cannot yet separate the Najdi dialect from one voice; other Saudi dialects are untested until Phase 2.
- **Unequal comparison by design.** A speech model built for Arabic-English vs a general multilingual model in its lighter turbo form on a laptop CPU.
- **Different sentences per category.** Part of the gap between categories may come from sentence content; the gap between systems within a category is unaffected.
- **Read, not spontaneous, speech.** Error rates here are likely lower bounds.
- **Short clips (2 to 4 seconds).** Whisper is documented to invent text on short audio (Koenecke et al., 2024).
- **Small sample.** 250 to 310 words per category; the confidence intervals show what this size supports.

### Roadmap

- [x] **Phase 1:** controlled pilot, 150 sentences, method and scoring pipeline validated
- [ ] **Phase 2:** two speakers per region across five Saudi regions, parallel sentences per dialect
- [ ] Spontaneous speech, not only read sentences
- [ ] A third system, including HUMAIN's open-weight model once released

## Reproduce

```bash
pip install humain-voice openai-whisper numpy
python run_asr.py humain                  # needs API_URL, API_PATH, API_KEY
python run_asr.py whisper --model turbo
python score.py humain whisper
```

The audio is not published in Phase 1. The transcripts in `results/` let anyone rerun the scoring:
`python score.py humain whisper` reproduces every number above.

| File | Contents |
|---|---|
| `data/sentences.csv` | 150 scripted sentences and the verbatim spoken text |
| `data/take_map.csv` | Which clip holds which sentence |
| `results/*.csv` | Raw transcripts, summary scores, and every sentence side by side |
| `run_asr.py`, `score.py` | Transcription and scoring code |

## References

<details>
<summary>9 references</summary>

<br>

- Talafha, B. et al. (2024). Casablanca: Data and Models for Multidialectal Arabic Speech Recognition. EMNLP 2024. https://arxiv.org/abs/2410.04527
- Talafha, B. et al. (2023). N-Shot Benchmarking of Whisper on Diverse Arabic Speech Recognition. https://arxiv.org/abs/2306.02902
- SDAIA and Saudi Broadcasting Authority. SADA: Saudi Audio Dataset for Arabic. https://ieee-dataport.org/open-access/sada-saudi-audio-dataset-arabic
- Gerazov, B., Politi, M., Bratières, S. (2025). Arabic ASR on the SADA Large-Scale Arabic Speech Corpus with Transformer-Based Models. https://arxiv.org/abs/2508.12968
- Hamed, I. et al. (2022). Benchmarking Evaluation Metrics for Code-Switching Automatic Speech Recognition. https://arxiv.org/abs/2211.16319
- Kadaoui, K., Al Ali, M., Toyin, H. O., Mohammed, I. A., Aldarmaki, H. (2024). PolyWER: A Holistic Evaluation Framework for Code-Switched Speech Recognition. Findings of EMNLP 2024. https://aclanthology.org/2024.findings-emnlp.356.pdf
- Koenecke, A. et al. (2024). Careless Whisper: Speech-to-Text Hallucination Harms. https://arxiv.org/abs/2402.08021
- HUMAIN Voice developer documentation. https://docs.voice.humain.com/
- OpenAI Whisper. https://github.com/openai/whisper

</details>

## Cite

```bibtex
@misc{aldossari2026najdiasr,
  author = {Aldossari, Nora},
  title  = {Najdi Arabic Speech Recognition: HUMAIN Voice vs Whisper (Phase 1 pilot)},
  year   = {2026},
  url    = {https://github.com/noa785/najdi-asr-pilot}
}
```

---

<div align="center">

Designed & Developed by **Nora Aldossari** · [LinkedIn](https://www.linkedin.com/in/nora-al-dossari-918246132)

</div>
