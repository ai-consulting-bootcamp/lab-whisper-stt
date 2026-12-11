# Lab proof: M1.07 Whisper STT Implementation

## 1. Goal and what I built

**Goal:** turn a meeting recording into text with timestamps, so a client can search it and jump to the right moment.

**What I built:** one notebook, [whisper_lab.ipynb](whisper_lab.ipynb). It covers all 8 steps:

| Step | What it does | Where |
|---|---|---|
| 1. Setup | Loads the API key from `.env`, creates the OpenAI client and folders, checks ffmpeg | Notebook, Step 1 |
| 2. Audio | Downloads the DARE recording and prints its length, channels and size | Notebook, Step 2 |
| 3. Basic transcription | Transcribes the first 60 seconds and shows the response fields | [outputs/step3_basic_raw.json](outputs/step3_basic_raw.json) |
| 4. With a prompt | Full recording, with a glossary prompt | [outputs/step4_prompted.txt](outputs/step4_prompted.txt) |
| 5. Without a prompt + comparison | Same file without a prompt; compares both to a human transcript | [outputs/step5_unprompted.txt](outputs/step5_unprompted.txt) |
| 6. Chunking | Cuts the audio into 60-second chunks and saves each start time | Notebook, Step 6 |
| 7. Chunks + timestamps | Transcribes each chunk and adds the chunk start time to every timestamp | Notebook, Step 7 |
| 8. Export | Saves the transcript as TXT, SRT and JSON | [transcript.txt](outputs/transcript.txt), [transcript.srt](outputs/transcript.srt), [transcript.json](outputs/transcript.json) |

**Tools:** Python, `openai` (model `whisper-1`), `pydub` + ffmpeg, `python-dotenv`, `jiwer`.

The audio files are not in the repo (`.gitignore`). The notebook downloads the recording itself.

## 2. Input and evidence

**Input:** "Hawai'i, Hukilau" from [DARE](https://dare.wisc.edu/audio/hawaii-hukilau/) (1967). It's an interview between a researcher (Cassidy) and a fisherman from Honolulu.

- Length: 181.5 seconds, mono, 44,100 Hz, 1.92 MB
- I chose it because it has two speakers, like a meeting, and Hawaiian words (*hukilau*, *lau*, *akule*)
- DARE also publishes a human transcript, which I used as the "correct answer" for comparison

**The prompt I used (Step 4):**
> Uh, this is a 1967 DARE dialect interview in Honolulu, Hawaii. Fieldworker Frederic Cassidy, um, talks with a local fisherman about the hukilau, the lau leaves on the rope, coconut floats, and fish like akule. Polynesian and Japanese names for fish come up, uh, too.

**Evidence: prompted vs. unprompted (Step 5)**

WER (Word Error Rate) = the percentage of words that are wrong, missing or extra compared to the human transcript. Lower is better.

| | Unprompted | Prompted | Human transcript |
|---|---|---|---|
| WER | 37.2% | **35.7%** | 0% |
| Total words | 505 | 538 | 616 |
| "akule" | 5 | 5 | 5 |
| "hukilau" | 5 | 5 | 8 |
| "uh" (filler) | 2 | **19** | 22 |

**What I learned from this:**
- The prompt did **not** change the Hawaiian words. Whisper spelled them correctly even without it.
- The prompt changed the **style**. Because the prompt contains "uh" and "um", Whisper kept the filler words, so the result is closer to the human transcript.
- Both versions are still about 36% different from the human transcript. Whisper doesn't write who is speaking, the speaker uses Hawaiian Creole English, and the 1967 recording is not very clear.

**Evidence: chunking and timestamps (Steps 6–7)**
- 3 chunks start at 0 s, 60 s and 120 s. Together they are 181.534 s, exactly the length of the original.
- Whisper restarts every chunk at 0:00. After adding the chunk start time, the first segment of `chunk_1` moves from 0.0 s to **60.0 s**.
- All 52 segments are in time order. The last one ends at 181.0 s.

## 3. Final output

Excerpt from [outputs/transcript.txt](outputs/transcript.txt):

```
[00:00:01] Uh, I hear that there's a Hawaiian custom of something called a hukilau.
[00:00:08] Hukilau, hukilau is, uh, they have a rope, end of the rope they have a net there.
...
[00:02:41] Once I saw up Waimea, they caught about, about a ton, I guess, of those akule.
[00:02:51] What's akule?
```

Same segment in [outputs/transcript.srt](outputs/transcript.srt):

```
1
00:00:01,000 --> 00:00:07,000
Uh, I hear that there's a Hawaiian custom of something called a hukilau.
```

## 4. Failures and limitations

**Main failure: a word was cut in half at a chunk boundary.**
At 0:56 the researcher asks *"where does the leaf come in in this **hukilau**?"*. The 60-second cut lands on the word "hukilau":

```
56.0 s: All right, lau, the, the, where does the leaf come in in this word?
60.0 s: Hukilau. Hukilau, the leaves, you know, ...
```

`chunk_0` heard the word as "**word**", and `chunk_1` starts with an extra "**Hukilau.**" The full-file run (Step 4) got it right. Cutting at fixed times can break words. A better way is to cut during silence, or to let chunks overlap a few seconds.

**Other limitations:**
- **Whisper invents text when audio is unclear.** In Step 3, a side comment "[That's a good one, circle that.]" became "that's a roaster coconut". At 2:41, where the human transcript says `[xx]` (unclear), each run guessed something different: "a white mare", "up why me", "Waimea".
- **No speaker labels.** Questions and answers run together in one text.
- **Timestamps are whole seconds** (1.0, 7.0, 8.0...). Fine for finding a moment, rough for subtitles.
- **Setup problems:**
  - `pydub` needed the extra package `audioop-lts` on Python 3.14.
  - My notebook first ran in a different Python installation that didn't have `python-dotenv`. I had to pick the right kernel.

## 5. Reusable rule for my next lab

**Change only one thing at a time, and measure against a correct answer.** I kept the same file and settings and only changed the prompt, then compared both runs to the human transcript. That way I could see the real effect of the prompt (style, not spelling), instead of guessing.

## Reflection

**How does Whisper turn audio into text?**
It listens to the audio in small pieces and predicts the most likely words, a bit like autocomplete for speech. That's why it still writes something when the audio is unclear, even if the guess is wrong.

**Why is chunking needed, and what goes wrong at the cuts?**
Whisper only accepts files up to 25 MB, so long meetings must be cut into pieces. At the cuts, words can be broken in half, and every chunk's timestamps restart at 0:00, so I have to add the chunk's start time.

**What would I do differently for a real 2-hour client meeting?**
Use 10-minute chunks cut in silent moments, give Whisper a prompt with the attendees' names and company terms, and have a person check the unclear parts.
