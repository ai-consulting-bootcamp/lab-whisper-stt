# Lab proof — Whisper STT Implementation

## Objective

Build a transcription workflow with the OpenAI audio API, compare results with and without context, split a recording into chunks, adjust timestamps to the original timeline, and export the transcript as TXT, SRT, and JSON.

## Environment and execution

- **Environment:** WSL with Ubuntu 22.04.
- **Kernel:** Conda environment `myproject`, Python 3.12.16.
- **Packages used:** `openai` 3.63.0 and `pydub`; `ffmpeg` decoded and split the MP3 files.
- **Notebook:** [App.ipynb](./App.ipynb), based on [stt.ipynb](../stt.ipynb).

## Input files

The three MP3 files were validated and decoded before the API requests.

| File | Size | Duration | Audio properties |
|---|---:|---:|---|
| [ID014clip.mp3](./audio/ID014clip.mp3) | 2,071,888 bytes | 190.067 s | 44,100 Hz, mono |
| [NY045.mp3](./audio/NY045.mp3) | 3,258,034 bytes | 203.624 s | 44,100 Hz, stereo |
| [WI007clip.mp3](./audio/WI007clip.mp3) | 757,865 bytes | 66.769 s | 44,100 Hz, mono |

## Implemented workflow and evidence

1. **Input validation:** The notebook restricts inputs to the `audio/` folder, checks the file extension and size, and attempts to decode each file before uploading it.
2. **Transcription and comparison:** Each file was transcribed once without a prompt and once with the same contextual prompt. Six results were generated and organized by file and mode:
   - [Readable comparison](./outputs/transcription_comparison.md)
   - [Results and request parameters in JSON](./outputs/transcription_comparison.json)
3. **Chunking and timestamps:** The longest file, `audio/NY045.mp3`, was split into four chunks of 60, 60, 60, and 23.624 seconds. Each chunk's local timestamps were adjusted by its start offset before the segments were combined.
   - [Chunk manifest and offsets](./outputs/chunk_manifest.json)
   - [Chunk-level transcription responses](./outputs/chunk_transcriptions.json)
4. **Export:** The consolidated transcript contains 38 chronologically ordered segments; the SRT file contains 38 cues.
   - [TXT transcript](./outputs/transcript.txt)
   - [SRT subtitles](./outputs/transcript.srt)
   - [Structured JSON transcript](./outputs/transcript.json)

The three prompted/unprompted pairs differ. The difference is especially large for `ID014clip.mp3`. This shows that context changed the output for this request, but it does not establish that the prompted transcript is more accurate: no annotated reference transcript is available to measure accuracy.

## Observed limitation

There were no runtime errors, but the available files are no longer than about 3 minutes and 24 seconds. The notebook used 60-second intervals to demonstrate chunk processing; the workflow has not been exercised with a meeting recording of 10 minutes or more. Fixed boundaries may also split a sentence, so transitions between chunks should be reviewed with a longer recording.

## Reflection

1. **Speech-to-Text:** The workflow sends an audio file and receives text. In this lab, the API also returned segments with local timestamps for the chunks.
2. **Prompts:** The prompt provides context about possible regional variation, place names, and vocabulary. The outputs differed between paired requests; without a reference transcript, it is not possible to say that the prompt improved accuracy.
3. **Chunking:** Splitting a recording allows smaller sections to be processed and recombined. The manifest preserves the offset needed to restore timestamps to the original timeline.
4. **Timestamps:** Timestamps help locate speech in the recording and support subtitle generation. After chunking, each local timestamp must be adjusted by the chunk's start offset.
5. **API best practices:** Keep the key out of source code and output files; validate file format and size; control comparison parameters; and save responses and offsets so the run can be reviewed.
6. **Challenges:** The main limitation was the short duration of the available audio. One prompted transcript also differed substantially from its unprompted counterpart, and no reference transcript was available to determine which was more accurate.

## Reusable rule

When comparing two configurations, keep the input and all other parameters the same, save each result, and claim a quality improvement only after checking the output against a reliable reference.

## Security note

The local `.env` file was not included in the artifacts. The ignore rule is in [.gitignore](./.gitignore); in this clone, that file is still untracked and must be added to the submission so the rule is included in the repository.

