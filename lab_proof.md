# Whisper STT Implementation Lab — Proof of Work

## 1. Lab Goal and Artifact

The goal was to build a speech-to-text transcription workflow using the OpenAI Whisper API.

The main artifact is `stt_whisper.ipynb`. It demonstrates audio loading, transcription with and without prompts, audio chunking, timestamp extraction, and exporting results.

Input audio: `audio/NY045.mp3`

## 2. Input, Run and Evidence

**Input file:**
- File: `NY045.mp3`
- Size: 3.11 MB
- Duration: 203.624 seconds (approximately 3 minutes 24 seconds)
- Format: MP3, stereo, 44.1 kHz

**Transcription runs:**
- Transcribed the original audio without a prompt using `whisper-1`.
- Transcribed the same audio with a contextual prompt describing the historical story.
- Compared both transcripts using Python's `SequenceMatcher`.

**Comparison results:**
- Unprompted transcript: 452 words.
- Prompted transcript: 450 words.
- Text similarity: 97.34%.

The two transcripts were highly similar. The prompt caused some wording and punctuation differences, but the similarity score alone does not establish which transcript is more accurate.

**Chunking and timestamps:**
- Split the audio into four chunks of 60, 60, 60 and 23.624 seconds.
- Transcribed each chunk separately.
- Used verbose JSON responses with segment timestamps.
- Added each chunk's offset to its segment timestamps.
- Combined the results into 30 timestamped segments.

## 3. Final Output

The project contains:

- `transcripts/NY045_unprompted.txt`
- `transcripts/NY045_prompted.txt`
- `exports/NY045_timestamped.txt`
- `exports/NY045_timestamped.srt`
- `exports/NY045_timestamped.json`
- `exports/NY045_timestamped_adjusted.txt`
- `exports/NY045_timestamped_adjusted.srt`
- `exports/NY045_timestamped_adjusted.json`

The adjusted exports were verified:
- 30 segments.
- Zero overlapping boundaries.
- Zero segments beyond the audio duration.
- Final timestamp matches the audio duration: 203.624 seconds.

## 4. Failure or Limitation

During setup, FFmpeg was not detected after restarting the Jupyter kernel. This was resolved by adding its installation directory to the Python process PATH and explicitly setting the FFmpeg and FFprobe executable paths.

The original timestamped output contained overlapping segment boundaries and a final timestamp extending 0.396 seconds beyond the audio. The adjusted exports corrected these boundaries mathematically. They were not independently re-aligned at word level, so the adjusted timestamps should be treated as approximate.

The prompted and unprompted comparison also showed that a high text similarity score does not prove transcription accuracy. Listening to the original audio remains important when validating uncertain wording.

## 5. Reusable Rule for the Next Lab

Keep the original input, intermediate results and final exports separate. When processing audio in chunks, always add the correct chunk offset to each timestamp and verify the combined timeline against the original audio duration.

Never commit API keys, credentials or environment files to a repository.