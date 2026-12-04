# LAB – Whisper Speech-to-Text Implementation

Ironhack | Week 1 | Day 5

## 1. Objective

Build an automated speech-to-text workflow using Python, OpenAI Whisper, Pydub and FFmpeg.

## 2. Audio Source

- Recording: Alaska – Soapstone Carving
- Source: https://dare.wisc.edu/audio/alaska-soapstone-carving/
- Duration: 95.6 seconds
- Format: MP3
- Sample rate: 44,100 Hz
- Channels: Mono

To reproduce this workflow, download the original MP3
from the source above and save it as audio/AK012clip.mp3
before running the notebook.

## 3. Implementation

- Transcribed the original audio without a prompt.
- Added a prompt providing context about the recording.
- Compared both transcriptions.
- Improved output readability using textwrap.
- Split the audio into four chunks.
- Automatically transcribed each chunk.
- Corrected timestamps to match the original recording.
- Exported the results in three different formats.

## 4. Results and Evidence

- [Python notebook](lab_whisper_stt.ipynb)
- [TXT transcription](output/transcription.txt)
- [SRT subtitles](output/transcription.srt)
- [JSON structured data](output/transcription.json)

The audio was split into three 30-second chunks and one 5.6-second chunk.

## 5. Observations

### Prompting

In my initial test, the transcriptions with and without a contextual prompt were identical. Adding context did not produce a noticeable difference in this particular recording.

### Chunking

Splitting the audio into separate chunks produced noticeable differences compared to the full transcription.

For example, the full transcription contained "a polar bear or a wolf", while the chunked transcription contained "a polar bear or a bear".

Another sentence was missing from the chunked transcription.

## 6. Limitations and Further Exploration

While implementing audio chunking, I wondered what would happen if the audio was cut in the middle of a word.

Our current implementation cuts the audio at fixed 30-second intervals, regardless of whether someone is speaking or taking a pause. This creates a risk of cutting through words or sentences and losing important context.

When comparing the full transcription with the chunked transcription, I noticed missing words, missing sentences and differences in wording. However, I have not yet verified whether these differences were directly caused by cutting through words.

I would like to explore three possible improvements:

- **Overlapping chunks:** Repeating a few seconds of audio between consecutive chunks.
- **Silence-based chunking:** Cutting audio during natural pauses in speech.
- **Voice Activity Detection (VAD):** Automatically detecting when someone is speaking.

I would like to experiment with these approaches over the weekend and compare their results with the current implementation.

## 7. Reusable Learning

When splitting audio for transcription, consider natural speech boundaries rather than relying only on fixed time intervals.

Always compare the results before assuming that chunking or prompting improves transcription quality.