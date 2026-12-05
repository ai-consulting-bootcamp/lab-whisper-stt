# Lab 5 STT — Review Entry Point

## Goal and artifacts

Build a speech-to-text workflow that compares prompted and unprompted recognition, chunks longer audio, adjusts segment times, and exports searchable transcript files.

- Workflow: [`stt.ipynb`](./stt.ipynb)
- Helper implementation: [`stt_pipeline.py`](./stt_pipeline.py)
- Input audio: [`audio/HI009clip.mp3`](./audio/HI009clip.mp3)
- Environment and run instructions: [`README.md`](./README.md)

## Input and run evidence

Input: `audio/HI009clip.mp3` (3:01 DARE Hawai'i Hukilau fieldwork clip from the [DARE audio page](https://dare.wisc.edu/audio/hawaii-hukilau/)).

Run completed with the same `bootcamp_env` Python 3.11 interpreter selected for Jupyter and the repository-root `.env` key. The input was transcribed once without a prompt, once with the Honolulu/Hukilau context prompt, and once with segment timestamps. The chunked call encoded this short sample as one 181.5-second chunk.

Observed comparison: the unprompted transcript had 503 whitespace-delimited words and the prompted transcript had 491; the texts were not identical. Word count alone does not establish which transcript is more accurate because there is no reference transcript. The timestamped response produced 50 segments.

The chunking helper was also exercised offline with a fake API client and 90-second chunk windows. It produced three chunks and verified offsets of 0.5, 90.5, and 180.5 seconds. No API key or full transcript is included in this note.

## Final output

The workflow generated these outputs:

- [`outputs/HI009clip_unprompted.txt`](./outputs/HI009clip_unprompted.txt)
- [`outputs/HI009clip_prompted.txt`](./outputs/HI009clip_prompted.txt)
- [`outputs/HI009clip_transcript.txt`](./outputs/HI009clip_transcript.txt)
- [`outputs/HI009clip_transcript.srt`](./outputs/HI009clip_transcript.srt)
- [`outputs/HI009clip_transcript.json`](./outputs/HI009clip_transcript.json)

The SRT and JSON outputs were parsed and checked for 50 timestamped segments.

## Failure or limitation

The provided recording is a short fieldwork clip rather than a meeting, so it does not demonstrate a real multi-chunk API run. The 90-second fake-client check verifies chunk offsets, while fixed-duration boundaries can still split a sentence. Review segments near chunk boundaries and run a longer meeting recording before treating this as production-ready.

## Reusable rule

Keep API keys in an ignored `.env` file, check each encoded chunk's size before upload, and add each chunk's start offset to its returned segment times.
