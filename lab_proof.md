# Lab Proof: Whisper STT Implementation

**Notebook:** [`whisper_lab.ipynb`](whisper_lab.ipynb)
**Environment:** conda env `ironhack312` (Python 3.12.16), `openai`, `python-dotenv`, `pydub`, ffmpeg 4.3.1 (conda-forge)
**Model:** `whisper-1` (OpenAI API), `temperature=0`

---

## 1. Lab goal and the artifact I changed

**Goal:** transcribe a recording with OpenAI Whisper, compare guided (prompt) and unguided (no prompt) transcription, split the audio into chunks, keep correct timestamps across chunks, and export the result as TXT, SRT and JSON.

**Artifact:** I started a new notebook, `whisper_lab.ipynb`, and used the class notebook `stt.ipynb` as a reference. The class notebook records from the microphone (`sounddevice`). My notebook loads an **audio file** with `pydub` instead.

| Step | What the notebook does |
|---|---|
| 1 | Loads the API key from `.env`, creates the client, creates `audio/`, `chunks/`, `output/` |
| 2 | Loads `audio/new_mexico.mp3` and checks duration, size, sample rate, channels |
| 3 | Transcribes the first 30 s without a prompt and shows the API response format |
| 4 | Transcribes the same 30 s with a context prompt |
| 5 | Transcribes the full file with and without the prompt and compares both with the original transcript (`difflib`) |
| 6 | Splits the file into 30 s WAV chunks and stores each chunk's start time |
| 7 | Transcribes each chunk (`verbose_json`, segment timestamps) and adds the chunk offset |
| 8 | Exports the timestamped transcript to TXT, SRT and JSON |

---

## 2. One input and the evidence it produced

**Input:** `audio/new_mexico.mp3`, an interview with a cowboy about the chuck wagon.
2.5 min (149.8 s), 2.29 MB, 44.1 kHz stereo. Converted to 16 kHz mono before sending to Whisper.
(The audio is not committed. `audio/` and `chunks/` are in `.gitignore`.)

**Context prompt (Step 4 and 5):**
> "Uh, this is an interview with a cowboy about the chuck wagon. He talks about the cook, the chuck box and its lid, the cooking utensils, the wash tubs, the pot rack, and, uh, the unwritten laws of the wagon."

I used only domain terms, not sentences copied from the original transcript. In a real meeting you know the topic and the names, not the exact sentences.

**Evidence: word similarity with the original human transcript (Step 5 and 7)**

| Run | Similarity | Differences |
|---|---|---|
| Full file, no prompt | 87% | 27 |
| Full file, with prompt | 89% | 27 |
| 30 s chunks, no prompt | 88% | n/a |

**What I observed:**
- The prompt helped a little on the full file (+2 points) and kept the filler word "uh". On the first 30 s alone it made things slightly worse (96% → 92%). A short test clip is not enough to judge a prompt.
- Chunking did not reduce word accuracy (88% vs. 87%).
- "are" → "were" appears with and without a prompt, so the past tense comes from the accent in the audio, not from the prompt.
- Many differences are dialect normalisation ("eatin'" → "eating", "'em" → "them"), not real errors. Real errors change the meaning: "lid" → "laid"/"lit", "fly" → "fry", "unwritten" → "non-written", and invented words ("eat on or under", "you tell me", "dolly them").

Intermediate results: [`output/step3_basic.txt`](output/step3_basic.txt), [`output/step4_prompted.txt`](output/step4_prompted.txt), [`output/step5_full_unprompted.txt`](output/step5_full_unprompted.txt), [`output/step5_full_prompted.txt`](output/step5_full_prompted.txt), [`output/step7_raw_responses.json`](output/step7_raw_responses.json)

---

## 3. Final output

18 segments with real timestamps in the full recording (chunk offset added). Timestamps are in order and the last segment ends at 02:28 for a 02:29.8 file.

- [`output/new_mexico_transcript.txt`](output/new_mexico_transcript.txt): human-readable, one line per segment
- [`output/new_mexico_transcript.srt`](output/new_mexico_transcript.srt): subtitles (`HH:MM:SS,mmm`)
- [`output/new_mexico_transcript.json`](output/new_mexico_transcript.json): segments, full text and metadata

Example (TXT):
```
[01:07.00 - 01:11.00] That's what we call racking them, rack the dishes.
[01:11.00 - 01:18.00] Sometimes they'll stand 20 feet in front of you so you can rack them with them.
```

---

## 4. Failure, limitation and open question

**Main failure: corrupted mp3 chunks (Step 6).**
- *Symptom:* the chunks saved without an error, but VS Code could not play them and `AudioSegment.from_file()` failed with `CouldntDecodeError` ("Format mp3 detected only with low score", "Invalid argument").
- *Cause:* the ffmpeg build in my environment did not encode mp3 correctly.
- *Fix:* I save the chunks as WAV. pydub writes WAV without ffmpeg. A 30 s chunk at 16 kHz mono is ~1 MB; a 10-minute chunk (~19 MB) is still under Whisper's 25 MB limit.

**Other problems on the way:**
- `C:\ffmpeg\bin\ffmpeg.exe` was blocked by Windows Device Guard. Fix: `conda install -c conda-forge ffmpeg` in the environment.
- The Jupyter kernel still could not find ffmpeg. Fix: add `sys.prefix/Library/bin` to `PATH` in the notebook before importing pydub.
- Windows hid the file extension, so renaming created `new_mexico.mp3.mp3`. Found it with `os.listdir("audio")`.

**Limitation:** fixed 30 s chunks cut 2 of 4 boundaries in the middle of a sentence (00:30 and 01:30). No words were lost, but punctuation broke ("...ride up to the wagon." / "from the side..."). Segment times in chunks 1–4 are whole seconds only. Possible improvement: cut at silences (`pydub.silence`) or overlap the chunks by a few seconds.

**Open question:** I measured accuracy against the original human transcript. In a real client project there is no reference. Then I would compare two runs with each other, check segments with a low `avg_logprob`, and listen only to the parts where they differ.

---

## 5. Reusable rule for my next lab

**Read back what you write.** A file saved without an error is not proof that it is correct. After every save (chunks, exports), load the file again and check it (duration, first lines, `json.load`). When a file is "not found", list the folder (`os.listdir`) before guessing the name.

---

## How to run

1. `conda activate ironhack312`, then `conda install -c conda-forge ffmpeg` and `pip install openai python-dotenv pydub`
2. Create `.env` with `OPENAI_API_KEY=...` (not committed)
3. Put the audio file in `audio/new_mexico.mp3`
4. Open `whisper_lab.ipynb`, select the `ironhack312` kernel, **Run All**. Cost: about 8.5 min of audio, roughly $0.05.
