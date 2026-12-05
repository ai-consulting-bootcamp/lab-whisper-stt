# Lab 5: Whisper Speech-to-Text

This folder contains a complete sample workflow for transcribing audio with the OpenAI Audio Transcriptions API. It compares a plain transcription with a prompted transcription, splits longer audio into upload-sized chunks, offsets timestamps, and writes TXT, SRT, and JSON output.

## Files

- `stt.ipynb` — guided notebook for the lab workflow.
- `stt_pipeline.py` — reusable audio inspection, chunking, transcription, timestamp, and export functions.
- `audio/HI009clip.mp3` — short DARE Hawai'i Hukilau sample audio.
- `lab_proof.md` — reviewer entry point and run evidence.
- `outputs/` — generated comparison transcripts and timestamped exports (created when the notebook runs).

## Setup

From the repository root, install the Python dependencies into the environment selected by your Jupyter kernel:

```powershell
python -m pip install -r Lab_5_STT/requirements.txt
```

FFmpeg and FFprobe must be available. The helper searches `PATH` and also checks the standard Gyan Winget install folder on Windows.

Add your key to the ignored repository-root `.env` file:

```text
OPENAI_API_KEY=your-key-here
```

The notebook loads that file without printing the key. Keep `.env` out of commits.

## Run

Open `stt.ipynb` in VS Code or Jupyter and run the cells in order. The sample audio is short enough for the plain and prompted comparisons. The chunking cell uses the same sample to demonstrate segment timestamp offsets; change `AUDIO_PATH` to a longer recording to exercise multiple chunks.

The notebook saves prompted and unprompted comparison transcripts with lines wrapped at 88 characters. The chunking helper encodes each part as mono 16 kHz MP3 and keeps it below the API upload limit. It processes chunks sequentially and writes readable timestamped TXT, SRT, and JSON files to `outputs/`.

## API note

This assignment needs segment timestamps and prompt-based comparison. The notebook therefore uses `whisper-1` with `verbose_json` and `timestamp_granularities=["segment"]`, as documented by OpenAI. OpenAI currently lists `whisper-1` as deprecated with a shutdown date of February 26, 2027; the timestamp parameter is currently supported only for that model. For a new project after this lab, check the current API guide before selecting a model.

## Limitations

- The starter clip is a short fieldwork interview, not a meeting recording. Use your own meeting audio for domain-specific results.
- Chunk boundaries are fixed-duration. A boundary can cut through a sentence; inspect adjacent segments for continuity.
- The API request cells require a valid key and may incur usage charges.
