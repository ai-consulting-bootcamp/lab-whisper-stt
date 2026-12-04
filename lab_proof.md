# Lab Proof: Whisper Speech-to-Text with Chunking and Timestamps

## Entry Point & Linked Artifacts
- Notebook (code and outputs): [LAB_whisper_stt_SalvatoreGargiulo.ipynb](./LAB_whisper_stt_SalvatoreGargiulo.ipynb)
- Input audio: [CA138clip.mp3](./CA138clip.mp3)
- Plain-text export: [output/transcript.txt](./output/transcript.txt)
- Subtitle export: [output/transcript.srt](./output/transcript.srt)
- JSON export: [output/transcript.json](./output/transcript.json)

## Goal
Transcribe a recorded conversation with the OpenAI Whisper API (`whisper-1`), split it into 10-second chunks, correct the timestamps for each chunk's position in the recording, and export the result as `.txt`, `.srt` and `.json`.

Artifact changed: the lab notebook `LAB_whisper_stt_SalvatoreGargiulo.ipynb`.

## Run & Evidence

### Input
`CA138clip.mp3`, the moon-landing conversation, loaded with `pydub`.

| Property | Value |
|---|---|
| Size | 0.93 MB (under the 25 MB API limit) |
| Duration | 1 min 26 s |
| Channels | 1 (mono) |
| Sample rate | 44100 Hz |

### Steps run
1. Step 3: transcribed the first 60 seconds with no prompt.
2. Steps 4 and 5: transcribed the full file, with and without a prompt (see the limitation below).
3. Step 6: split the audio into 10-second chunks (`chunk_duration = 10`). 86 s / 10 s gives 9 chunks, the last one 6 s long.
4. Step 7: transcribed each chunk with `response_format="verbose_json"` and `timestamp_granularities=["segment"]`. Each segment's start and end were increased by `offset = i * chunk_duration`.
5. Step 8: wrote the segments to `.txt`, `.srt` and `.json`.

### Evidence produced
- Step 3 output (first 60 s) begins: "It was rather interesting just to watch them gathering their materials and bouncing around their, what do they call it, kangaroo walk or something like that."
- Chunk count: [PASTE the line "Split into N chunks"]
- Timestamp check: [PASTE 2-3 lines from the notebook output, for example the last segment of chunk 1 and the first segment of chunk 2. The times must keep increasing across the chunk boundary.]
- Last segment ends at [PASTE] s, compared with an audio length of 86 s.

## Final Output
First lines of `output/transcript.srt`:

```
[PASTE the first 2-3 blocks of transcript.srt]
```

All three files were created in `output/`: `transcript.txt`, `transcript.srt`, `transcript.json`.

## Failure or Limitation Hit
- **Failure:** In Step 4, the cell stored the prompted call in `transcript_prompted` but printed `transcript`, which came from a call with no prompt. The Step 4 and Step 5 outputs were therefore the same, and the conclusion "no differences" was not valid. Fix: give each call its own variable, print each one, and call `buffer.seek(0)` before each API call. Re-run result: [PASTE what the corrected comparison showed.]
- **Limitation:** 10-second chunks can cut words at the edges, so text near chunk boundaries may be wrong. Whisper has no speaker labels, so the output does not say who is speaking (INFORMANT, FIELDWORKER, FIELDWORKER'S SISTER).
- **Setup issue:** `ffmpeg: command not found` in Git Bash. Fix: [WRITE what fixed it, for example adding ffmpeg to PATH and restarting VS Code.]

## Reusable Rule
Name one result variable per API call, print exactly the variable you want to compare, and rewind the audio buffer with `buffer.seek(0)` before every call.
