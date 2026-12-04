# Whisper STT Lab Proof

## Workflow

Ran:

```bash
source .venv/bin/activate
python whisper_stt_lab.py
```

The workflow is in [whisper_stt_lab.py](whisper_stt_lab.py). It loads [arthur_the_rat.mp3](audio/arthur_the_rat.mp3), transcribes it with and without a vocabulary prompt, chunks it, adds timestamps, and exports the results.

## Evidence

- [Basic transcript](outputs/basic_transcript.txt)
- [Guided transcript](outputs/guided_transcript.txt)
- [Prompt comparison](outputs/transcription_comparison.txt)
- [Chunked timestamp data](outputs/chunked_transcript.json)

## Final output

- [Readable transcript](outputs/final_transcript.txt)
- [SRT subtitles](outputs/final_transcript.srt)
- [JSON transcript](outputs/final_transcript.json)

## Limitation

Whisper still misrecognized a few words, even with the vocabulary prompt. The sample is also a speech recording rather than a real business meeting.
