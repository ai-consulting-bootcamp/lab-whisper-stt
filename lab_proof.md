# Lab Proof — Whisper STT Implementation

## 1. Objective

Implement speech-to-text transcription using OpenAI Whisper, compare prompted and unprompted results, process audio in chunks, generate timestamps and export transcription files.

## 2. Code and Workflow

**Main supporting script:** `whisper_stt.py`

The script implements:
- Basic transcription.
- Prompted transcription using contextual information.
- Unprompted transcription and comparison.
- Audio chunking using Pydub.
- Chunk transcription using Whisper's `verbose_json` response format.
- Timestamp adjustment and export to TXT, SRT and JSON.

## 3. Test Input and Execution

**Input:** `Arthur.mp3` — a recording of *The Story of Arthur the Rat*.

The script was executed using Python from the VS Code terminal. The API key was loaded from the Week 3 API lab `.env` file.

Execution results:
- Audio duration: 228.36 seconds.
- Chunks generated: 1.
- Timestamped segments: 59.
- Basic, prompted and unprompted transcriptions completed successfully.

## 4. Results and Final Outputs

The prompted and unprompted transcriptions were compared. They were nearly identical, with minor recognition and punctuation differences.

Generated files:
- `basic_transcription.txt`
- `guided_transcription.txt`
- `unguided_transcription.txt`
- `chunked_transcription.txt`
- `transcription_readable.txt`
- `transcription_subtitles.srt`
- `transcription_timestamps.json`

Additional supporting files:
- `whisper_stt.py` — complete Python implementation.
- `Arthur.mp3` — original audio input.
- `chunk_1.mp3` — generated audio chunk.

## 5. Failure and Limitation

Initially, Pydub could not locate FFmpeg and FFprobe, causing a `FileNotFoundError`. This was resolved by installing FFmpeg through Conda.

The audio was shorter than the configured 10-minute chunk length, so only one chunk was generated. Timestamp adjustment across multiple chunks was therefore not tested.

Timestamps are preserved to three decimal places in the combined data, and the SRT export converts them to milliseconds.

## 6. Conclusion

The lab successfully demonstrated Whisper transcription, prompted and unprompted comparison, audio chunking, timestamp generation and export into TXT, SRT and JSON formats.

The complete implementation is provided in `whisper_stt.py`.