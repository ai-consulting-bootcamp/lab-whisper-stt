# Transcription quality: local Whisper vs. OpenAI API

**Question:** can a free, local model on a MacBook Pro M2 (16 GB) replace the OpenAI Whisper API for short recordings, without losing accuracy?

**Short answer:** yes, for short clips. Measured against human transcripts, the two are **equally accurate**: the differences are smaller than the noise in this small test. The local model is about **1.5–2× faster** and costs nothing. Its one real risk, repetition loops on long files, has to be handled with the right settings.

| | OpenAI API | Local |
|---|---|---|
| Model | `whisper-1` (hosted) | `whisper-large-v3-turbo` via `mlx-whisper` |
| Settings | `temperature=0`, `language="en"`, no prompt | `language="en"`, temperature fallback, `condition_on_previous_text=False`, no prompt |

Code: [`wer_evaluation.ipynb`](./wer_evaluation.ipynb). Raw numbers: [`outputs/wer_summary.csv`](./outputs/wer_summary.csv), [`outputs/wer_per_clip.csv`](./outputs/wer_per_clip.csv). All transcripts: [`outputs/wer_hypotheses.json`](./outputs/wer_hypotheses.json).

## How quality was measured

**Ground truth.** Comparing the two models with each other only shows whether they *agree*. To know which one is *right*, both were scored against human reference transcripts:

| Test set | Clips | Reference words | What it represents |
|---|---|---|---|
| [LibriSpeech dev-clean](https://huggingface.co/datasets/hf-internal-testing/librispeech_asr_dummy) | 73 (4–30 s) | 1,159 | Clean, read speech (audiobook). The standard benchmark for speech recognition. Only 1 speaker. |
| [DARE interviews](https://dare.wisc.edu/audio/) | 3 (1–3.5 min) | 926 | Hard case: 1960s field recordings, regional accents, spontaneous speech, an interviewer talking over the speaker |

**Metrics.**
- **WER (word error rate)** = (substitutions + deletions + insertions) / words in the reference. This is the standard measure. Lower is better.
- The **error types** say more than the total:
  - **Substitutions** are wrong words.
  - **Deletions** are words that were said but are missing from the transcript.
  - **Insertions** are words that were never said, which is how **hallucinations** show up.
- **CER (character error rate):** the same calculation on letters instead of words. It gives partial credit for near-misses like "fella"/"fellow".
- **Normalization first.** Both texts are passed through Whisper's `EnglishTextNormalizer`: lowercase, no punctuation, "ten" → "10", "Mr." → "mister", "uh/um" removed. Without this step, WER mostly counts formatting differences.
- For DARE, I also removed speaker labels, `[xx]` (marked inaudible) and `[Laughter]` from the reference. I mapped dialect spellings such as "goin'" to "going".

## Results

| Test set | Model | WER | CER | Subst. | Deletions | Insertions | Total time |
|---|---|---|---|---|---|---|---|
| LibriSpeech (clean) | API | **3.1 %** | 1.2 % | 30 | 5 | 1 | 95 s |
| | Local | 3.5 % | 1.4 % | 33 | 4 | 4 | **45 s** |
| DARE (hard) | API | 11.7 % | 8.1 % | 36 | 50 | 22 | 19 s |
| | Local | **11.2 %** | 8.0 % | 40 | 52 | 12 | **13 s** |

**Clip-by-clip, same clip for both models:**
- **LibriSpeech:** 56 of 73 clips are identical after normalization. The API is better on 9, the local model on 8.
- **DARE:** each model wins on some clips.

| Clip | API WER | Local WER | Main reason |
|---|---|---|---|
| NY045 (Brooklyn, smuggling) | **6.4 %** | 7.7 % | small wording differences |
| TX048 (Laredo, customs) | **17.2 %** | 19.3 % | both mishear the opening "Say this has entered customs" as "CEDIS/CEDAS has entered customs" |
| WI007 (Wisconsin, well witching) | 17.0 % | **10.1 %** | the API drops the interviewer's remark and writes "fella" where the speaker said "fellow" |

## What the errors look like

- **Rare names and spellings (both models):** "Kaliko" → "calico", "Brion" → "Brienne/Breon", "Birket" → "Burkett". This is where a vocabulary **prompt** helps (see the main lab).
- **Mishearing old recordings (both models):** "willow" → "well", "Say this" → "CEDIS". Neither model is better here.
- **Deletions are the main error type on the interviews (both models):** about half of all DARE errors. Whisper "cleans up" spontaneous speech. It drops stutters ("he, he, s-strikes"), repeats, and interviewer interjections. For meeting minutes this is often *desired*; for verbatim records it's a problem.
- **The API dropped more interviewer speech:** "It'd kinda be, uh, the, kind of a—" is missing from the API transcript but present in the local one.
- **Hallucinations:** no real hallucinations in the short clips. The local model's 4 LibriSpeech "insertions" are word splits ("loin cloth" vs. "loincloth"). But on **longer files** with `temperature=0`, the local model looped badly ("I said," repeated 200+ times, see [`local_vs_api.ipynb`](./local_vs_api.ipynb)). The temperature fallback setting is mandatory for local use.

## Caveats

- **Too small to call a winner.** The differences (0.4–0.5 percentage points) come from a handful of words. The DARE set has only 3 clips, and LibriSpeech is a single speaker.
- **The reference transcripts are imperfect.** "OK"/"okay" counts as an error, and the transcriber's own guesses such as "[balding] equipment" are kept in the reference.
- **The normalizer creates small artifacts.** "Oh" becomes "0" and "one, one" becomes "11". This affects both models equally.
- **Timing depends on conditions.** API times include upload and network delay, which dominates on many short clips. Local times are on an M2 after the model has loaded.

## Recommendation

For short recordings and confidential meetings, **the local `large-v3-turbo` is a viable replacement** for the API:
- the same accuracy;
- faster;
- no per-minute cost;
- no audio leaves the device.

Conditions:
1. Always enable the temperature fallback; never force `temperature=0` locally.
2. Use a vocabulary prompt for names and jargon.
3. For long recordings, check the transcript for repetition loops before trusting it.

To settle the question properly, the next step would be a larger test set: 30+ clips of the client's own meeting audio, transcribed by a human.
