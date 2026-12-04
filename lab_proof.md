# Lab Proof: Whisper STT Implementation

## Entry point and linked artifacts
Workflow: audio file → (chunks) → Whisper API → transcript with timestamps → export.

- Notebook with all code and observations: [whisper_stt.ipynb](./whisper_stt.ipynb)
- Screenshots of each run: [proof_images/](./proof_images/)
- Audio source: (add the link or file name; the audio itself is not in git)
- Exports: (add links to the `.txt`, `.srt` and `.json` files in `outputs/` when they exist)

## 1. Lab goal and file changed
Goal: transcribe meeting audio with the OpenAI Whisper API: with and without a prompt, with chunking for long recordings, with timestamps, and exported to text, SRT and JSON.
Files: `whisper_stt.ipynb`.

## 2. One run and its evidence
Run: Step 1 code cells in `whisper_stt.ipynb`. I imported `AudioSegment` from `pydub`, `OpenAI` from `openai` and the other helpers, created the OpenAI client, checked that `ffmpeg` can be found with `shutil.which("ffmpeg")`, and created the folders `audio/`, `chunks/` and `outputs/` with `Path(...).mkdir(exist_ok=True)`. This step makes no API call, so it cost nothing.

Result: `shutil.which("ffmpeg")` printed the path to `ffmpeg.exe`, and the folders `audio`, `chunks` and `outputs` exist. `pydub` needs `audioop`, but Python removed `audioop` in version 3.13. My environment uses Python 3.14, so I installed the replacement package `audioop-lts` together with `pydub`. `pydub` also needs `ffmpeg` to read audio files. I installed it with winget and restarted VS Code, so that the new PATH was available.

![Step 1 output: ffmpeg found and folders created](proof_images/step1_setup.png)

Run: Step 2 code cell in `whisper_stt.ipynb`. I loaded `audio/NY045.mp3`, a sample recording from the DARE audio page (https://dare.wisc.edu/audio/), with `AudioSegment.from_file`, and printed its properties. The audio file itself is not in git (`audio/` is in `.gitignore`). This step makes no API call, so it cost nothing.

Result: the file exists and loads without an error. It is 203.624 seconds long (about 3 min 24 s), has 2 channels and a frame rate of 44,100 Hz, and its size is 3.107 MB. Whisper accepts files up to 25 MB, so this file does not need chunking for a basic transcription. It is also too short for the lab's 10-minute chunks, so in Step 6 I will use a smaller chunk length.

![Step 2 output: audio properties](proof_images/step2_audio.png)


## 3. Final output


## 4. One failure or limitation


## 5. One reusable rule for my next lab

