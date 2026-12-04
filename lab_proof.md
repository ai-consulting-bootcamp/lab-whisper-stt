
# Lab Proof | Whisper STT Implementation

**Author:** Ha Son Phuong

## 1. Lab Goal and Workflow

The goal of this lab was to understand how speech-to-text
technology can be integrated into a business workflow.

I implemented an audio transcription system using the
OpenAI Whisper API, Python, pydub and FFmpeg.

The workflow is:

Audio input → Audio processing → Transcription →
Chunking → Timestamp adjustment → Export

The complete implementation is available in
[whisper_stt.ipynb](./whisper_stt.ipynb).

## 2. Input, Execution and Evidence

### Audio Input

- [Original audio file](./audio/TX048clip.mp3)
- Duration: 104.338 seconds
- Sample rate: 44,100 Hz
- Channels: 1 (Mono)
- File size: 1.17 MB
- Model: whisper-1

![Audio properties](./screenshot_1.png)

### Guided vs. Unguided Transcription

I transcribed the same audio file twice using the same
model. The only intentional difference was the prompt.

The guided prompt provided context about Mexican customs,
import documentation and relevant technical terms.

Results:

- [Unguided transcription](./output/unguided_transcription.txt)
- [Guided transcription](./output/guided_transcription.txt)

![Transcription comparison](./screenshot_2.png)

I compared both results with the reference transcript
provided on the audio download website.

The guided transcription correctly identified the amount
as 996 pesos and 73 cents, while the unguided version
displayed $996.73.

However, both versions incorrectly recognized the opening
words and did not distinguish between the speakers.

This shows that providing context can improve specific
parts of a transcription but does not guarantee accuracy.

### Audio Chunking

I divided the recording into 30-second chunks.

| Chunk | Start | Duration |
|---|---:|---:|
| 1 | 0s | 30s |
| 2 | 30s | 30s |
| 3 | 60s | 30s |
| 4 | 90s | 14.338s |

The combined duration matches the original recording.

[Audio chunks](./chunks/)

![Audio chunking](./screenshot_3.png)

### Timestamp Adjustment

I transcribed each chunk separately using Whisper
with the verbose_json response format.

I added the starting position of each chunk to its
local timestamps.

Global timestamp = Local timestamp + Chunk offset

All four chunks were successfully transcribed, producing
17 timestamped segments.

![Timestamped transcription](./screenshot_4.png)

## 3. Final Output

The final transcription was exported in three formats:

| Format | Purpose | Output |
|---|---|---|
| TXT | Human-readable transcript | [Open TXT](./output/timestamped_transcription.txt) |
| JSON | Structured data for applications | [Open JSON](./output/timestamped_transcription.json) |
| SRT | Subtitles for media players | [Open SRT](./output/timestamped_transcription.srt) |

### Execution Results

- Original audio duration: 104.338 seconds
- Audio chunks created: 4
- Successfully transcribed chunks: 4
- Timestamped segments: 17
- First timestamp: 0.00 seconds
- Last timestamp: 103.60 seconds
- Export formats: 3
- Estimated total API cost: approximately $0.03

I reused existing transcription results for comparison
and export to avoid unnecessary API requests.

The API key is stored locally in a .env file, which
is excluded from Git using .gitignore.

## 4. Failures and Limitations

### FFmpeg Compatibility

The initial FFmpeg installation through Conda failed
because of a DLL-loading problem.

I installed a standalone Windows version of FFmpeg
and configured the notebook to use that installation.

Both FFmpeg and FFprobe then executed successfully.

### Python Compatibility

The pydub library could not import audioop because
this module was removed from newer Python versions.

I resolved this issue by installing audioop-lts:

`%pip install audioop-lts`

![Environment troubleshooting](./screenshot_5.png)

### Transcription Accuracy

The chunked transcription introduced several new errors.

For example, Pedimentos was recognized as Impedimentos,
and the currency amount was incorrectly transcribed.

Fixed-length chunks may interrupt sentences and reduce
the context available to the model.

The comparison was qualitative. I did not calculate
a formal word error rate or independently validate
subtitle synchronization.

For a real business application, important information
such as names, financial amounts and technical terms
should be reviewed before the transcript is used.

## 5. Reusable Rule and Reflection

For future AI integration projects, I will verify the
input, test the environment and complete a small live
API request before processing larger amounts of data.

When comparing AI results, I will change only one
variable at a time and use reference data when available.

I learned that successful API execution does not
automatically guarantee accurate results.

An AI consultant must consider technical reliability,
output quality, operational costs and business risks.
