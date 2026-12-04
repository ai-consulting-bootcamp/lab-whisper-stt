# Lab Proof: Whisper STT Implementation

## 1. Lab Goal and Changed Artifact
The goal was to build a speech-to-text pipeline using the OpenAI Whisper API that handles audio chunking, prompt guidance, and timestamp extraction. I modified `stt_Josh.ipynb` to load an audio file, compare unguided vs. guided transcription, split long audio into chunks, and export timestamped results.

## 2. Input or Run and Evidence Produced
I ran `stt_Josh.ipynb` using `audio/Arthur.mp3` (228.36 seconds, 16kHz mono) as the input file. Calling `client.audio.transcriptions.create(model="whisper-1", ...)` on a 45-second slice produced both unguided and guided transcripts, showing improved title capitalization (`"The Story of Arthur the Rat"`) when a context prompt was added. Splitting `full_audio` into four 60-second chunks with `response_format="verbose_json"` produced continuous segment timestamps from `0.00s` to `228.16s`.

## 3. Final Output
The pipeline generated three timestamped transcript files inside the `outputs/` directory:
* `outputs/transcript.txt` (human-readable `[HH:MM:SS - HH:MM:SS]` format)
* `outputs/transcript.srt` (standard subtitle format with `HH:MM:SS,mmm` timestamps)
* `outputs/transcript.json` (structured JSON array of segment IDs, start/end times, and text)

## 4. Failure, Limitation, or Unanswered Question
`AudioSegment.from_file("audio/Arthur.mp3")` initially failed with `FileNotFoundError` and `JSONDecodeError` because `pydub` could not locate `ffprobe` in the Windows environment. I bypassed this by loading the file directly with `librosa.load(audio_path, sr=16000, mono=True)`. A remaining limitation is that fixed 60-second chunking can cut mid-sentence, which occasionally splits words across chunk boundaries.

## 5. Reusable Rule for Next Lab
Always verify audio loading and environment dependencies (such as `ffmpeg` paths or `librosa` fallbacks) on a short slice before running full multi-chunk API pipelines.
