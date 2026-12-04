# Lab Proof: Whisper STT Implementation

> Entry point for the reviewer. Code, evidence and outputs are linked below and live next to this file.

## 1. Lab goal and the artifact I changed

**Goal:** turn long recordings into accurate, timestamped, searchable transcripts with the OpenAI Whisper API (`whisper-1`), and compare prompted vs unprompted transcription.

**Artifact:** [`whisper_stt_lab.ipynb`](whisper_stt_lab.ipynb), adapted from the bootcamp's [`stt.ipynb`](https://github.com/ai-consulting-bootcamp/ac-bootcamp-public/blob/main/notebooks/week-1/submodule-4-speech-recognition/stt.ipynb).

| Starter notebook (`stt.ipynb`) | My version |
|---|---|
| Records from the microphone | Loads an **audio file** and normalises it to 16 kHz mono (Whisper's native rate) |
| Prompt vs no prompt compared by eye | Compared with **WER / word accuracy** against the official transcript (`jiwer`), plus a word-level diff |
| Fixed-length chunks (can cut words in half) | **Smart cuts** at the nearest pause, with each chunk's real `start_ms` stored |
| Chunk texts joined, no timestamps | Segment timestamps **shifted by each chunk's offset** and merged |
| No error handling | Retry with back-off, raw responses cached in `outputs/raw/`, hallucination flags |
| — | Exports to **TXT, SRT and JSON**, plus keyword search |

**Setup issues solved (Step 1):** ffmpeg wasn't installed and Homebrew isn't on my Mac, so I installed it with conda into my kernel's environment (`conda install -n bootcamp-env -c conda-forge ffmpeg`) and added the environment's `bin` folder to `PATH` in the notebook.

## 2. One run: input and evidence

**Input:** DARE (Dictionary of American Regional English) recording [*"Michigan, Prejudice while Seeking Employment"*](https://dare.wisc.edu/audio/) (`MI072clip.mp3`): a 1967 interview, 1:41, 44.1 kHz mono, 1.1 MB. It has two speakers, a regional accent, overlapping speech and old-tape noise. The audio file is not committed (it isn't mine to republish).

### Run 1: prompted vs unprompted (Steps 4–5)
Same clip, same model, `temperature=0`. The only variable is the prompt. The reference is the official DARE transcript, with speaker labels removed and the text normalised (lowercase, no punctuation, curly → straight apostrophes).

```python
PROMPT = ("Um, a 1967 interview with a woman from Detroit, Michigan, about, uh, seeking employment: "
          "the telephone company, personnel, nationality, being colored, forty-seven or forty-eight.")
```

| Approach | WER | Word accuracy | S | D | I | Correct |
|---|---|---|---|---|---|---|
| Unprompted | 1.7% | 98.3% | 0 | 4 | 0 | 230 / 234 |
| Prompted | 1.3% | 98.7% | 0 | 3 | 0 | 231 / 234 |

- The prompt fixed exactly **one word: "um"**. The fillers in the prompt made Whisper keep a filler it dropped without one (a **style** effect).
- Every remaining error is a **deletion**, at a false start ("the—in personnel") and at overlapping speech, where the fieldworker talks over the informant.

### Run 2: chunked transcription with timestamps (Steps 6–7)
The clip was split into **4 chunks of ~30 s** (simulating a long meeting) with smart cuts at pauses. Manifest: [`chunks/manifest.json`](chunks/manifest.json).

| Run | Segments | Suspect | Last timestamp |
|---|---|---|---|
| A: with context carry-over | 18 | 12 | 1.79 min ❌ (longer than the audio) |
| B: without carry-over | 17 | 0 | 1.68 min ✅ (audio = 1.70 min) |

Raw API responses: [`outputs/raw/full_prompted/`](outputs/raw/full_prompted/) (Run A) and [`outputs/raw/full_prompted_noctx/`](outputs/raw/full_prompted_noctx/) (Run B).

## 3. Final output

From Run B, in [`outputs/exports/`](outputs/exports/):
- [`MI072clip.txt`](outputs/exports/MI072clip.txt): readable transcript with `[HH:MM:SS]` markers
- [`MI072clip.srt`](outputs/exports/MI072clip.srt): SubRip subtitles, with timestamps continuous across chunks
- [`MI072clip.json`](outputs/exports/MI072clip.json): structured segments, including confidence fields

```
[00:00:00] They didn't accept you if you weren't one of them.
[00:00:03] Several of them used to tell me that I shouldn't tell people that I was colored because I didn't look it.
[00:00:10] And, um, I still didn't feel this until I was older and started trying to get a job.
[00:00:21] How did it manifest itself then?
[00:00:23] The first time was when I went to the telephone company, and I was very young.
```

Searchability: `search(segments, "nationality")` → `[00:01:00]`; `search(segments, "telephone")` → `[00:00:23]`.

## 4. One failure, limitation or open question

**Failure: repetition loop spread by context carry-over.** In Run A, each chunk's prompt included the last 200 characters of the previous chunk's text, to keep sentences flowing across cuts. Chunk 1 got stuck repeating *"and she was filling out an application,"*. That looped text then became the prompt for chunks 2 and 3, which **continued the loop** instead of transcribing the audio, and the timestamps ran past the end of the recording.

- **Why my first check missed it:** I only flagged hallucinations on silence (`no_speech_prob > 0.6` and `avg_logprob < -1`). Repetition loops show up in **`compression_ratio`** instead (repetitive text compresses a lot). After adding `compression_ratio > 2.4`, Run A was flagged with 12 suspect segments.
- **Fix:** turning carry-over off (Run B) gave a clean transcript: 0 suspect segments, and no lost words at the cuts, even mid-sentence. The cost: Whisper sometimes treats a cut as a sentence break ("…filling it out." / "Until she came…").

**Other limitations**
- **No speaker labels:** Whisper doesn't separate speakers (diarization), which is a key gap for meeting transcripts.
- **Long subtitles:** some segments last 11–17 s, while subtitle guidelines aim for ≤ ~7 s. Word-level timestamps could be used to split them.
- **Small test:** one 1:41 clip. The prompt glossary was written after reading the transcript, which overestimates the prompt's benefit (a client glossary would be written before the meeting).

## 5. One reusable rule for my next lab

**Never feed a model's own output back as its input without a quality check.** An error in one step becomes the context for the next, and it spreads. Check `compression_ratio` and the timestamps against the audio length before trusting any chunked transcript.

*(Setup rule: before installing anything, check that the terminal's environment matches the notebook kernel, or use `%pip` inside the notebook.)*
