# Lab proof – M1.07 Whisper STT Implementation

## 1. Goal and artifacts

**Goal:** Turn meeting-style audio into a searchable transcript with timestamps. Use the OpenAI Whisper API (`whisper-1`) for basic transcription, prompted vs. unprompted transcription, chunking, offset-corrected timestamps, and TXT/SRT/JSON export.

| File | What it is |
|---|---|
| [`whisper_stt_lab.ipynb`](./whisper_stt_lab.ipynb) | All code for Steps 1–8, executed, with outputs saved |
| [`audio/`](./audio) | 4 public clips from [DARE](https://dare.wisc.edu/audio/) (`Arthur.mp3`, `NY045.mp3`, `TX048clip.mp3`, `WI007clip.mp3`) |
| [`outputs/step3_raw_response.json`](./outputs/step3_raw_response.json) | Raw `verbose_json` response (Step 3) |
| [`outputs/unguided.txt`](./outputs/unguided.txt) / [`outputs/guided.txt`](./outputs/guided.txt) / [`outputs/prompt_comparison.json`](./outputs/prompt_comparison.json) | Steps 4–5 comparison |
| [`outputs/meeting_transcript.txt`](./outputs/meeting_transcript.txt) | Final transcript, human-readable with timestamps |
| [`outputs/meeting_transcript.srt`](./outputs/meeting_transcript.srt) | Final transcript as subtitles |
| [`outputs/meeting_transcript.json`](./outputs/meeting_transcript.json) | Final transcript, machine-readable (full text + segments) |
| [`outputs/meeting_transcript_unguided.txt`](./outputs/meeting_transcript_unguided.txt) | Same chunked run without a prompt, for comparison |

**Setup:** `pip install openai pydub python-dotenv audioop-lts` and `brew install ffmpeg`. The API key is loaded from a `.env` file that is not committed. On Python 3.13+, pydub also needs `audioop-lts`, because the standard `audioop` module was removed.

## 2. Pipeline (one step per notebook section)

1. **Load:** read the 4 mp3 files with pydub and print duration, channels, sample rate and size.
2. **Basic transcription:** `client.audio.transcriptions.create(model="whisper-1", response_format="verbose_json", timestamp_granularities=["segment"], temperature=0, language="en")` on `WI007clip.mp3` (66.7 s). The result has 19 segments, each with `start`, `end` and `text`.
3. **Unguided vs. guided:** I transcribed the same file twice with the same settings. Only the `prompt` changed, so there is one variable at a time.
4. **Chunking:** I concatenated the 4 clips into a 10.1-minute "meeting" (`meeting_combined.mp3`, mono, 64 kbps, 4.9 MB). `split_audio()` cuts it into 2-minute chunks, which gives 6 chunks. For real 2-hour meetings I would use about 10-minute chunks to stay under the 25 MB API limit.
5. **Timestamps:** each chunk's segment times start at 0, so I add the chunk offset: `start + offset`, `end + offset`. Each chunk also gets the last 300 characters of the previous chunk's text plus a vocabulary prompt. There are up to 3 retries with backoff.
6. **Export:** `export_txt` writes `[HH:MM:SS - HH:MM:SS] text`. `export_srt` writes `HH:MM:SS,mmm --> ...` with numbered blocks. `export_json` writes the full text and a segment list. A `search()` helper shows the use case: find *when* something was said.

## 3. Input → evidence

**Run A: prompt comparison on the single file `WI007clip.mp3`**

Prompt: *"Interview from DARE, Wisconsin. Topic: well witching, also called water witching or dowsing … forked willow stick or divining rod … Um, well, you know, casual, rural style."*

Word-level similarity between the two transcripts is 94.7%, with 7 differing spans. The differences are mostly punctuation and style. The prompt with filler words also kept the spoken filler "Yeah, **either one**", which the unguided version dropped. The unguided version wrote "north, west, south, east", and the guided version wrote "northwest, southeast". Both versions spelled **"witched"** correctly, because the 66-second clip has enough context on its own.

**Run B: the same comparison inside the chunked 10-minute meeting**

Here the Wisconsin clip starts in chunk 4, right after a Mexican customs discussion, so Whisper has no context for "witch".

| | "witch…" in transcript | "which" (wrong) |
|---|---|---|
| Unguided chunks | 0 | 2 |
| Guided chunks (meeting vocabulary prompt) | 2 | 0 |

Unguided output at 540 s: *"why I didn't get it **which**… an old fella out here that **which his** wells"*
Guided output: *"why I didn't get it **witched**… an old fella out here that **witches** wells"*

**Conclusion:** prompts matter most when the audio is cut into chunks that lose their context. That is exactly the long-meeting case the client has.

**Timestamp check:** the last segment ends at 606.0 s, and the audio is 607.0 s long. Segment start times never decrease from one segment to the next (the check found none).

## 4. Final output (excerpt of `meeting_transcript.srt`)

```
1
00:00:01,000 --> 00:00:03,000
The story of Arthur the Rat.

2
00:00:03,000 --> 00:00:08,000
Once upon a time there was a young rat who couldn't make up his mind.
```

`search(segments, "witch")` gives `[00:08:59] So, we decided we had to put in a new well, and somebody asked me why I didn't get it witched…`

## 5. Failures and limitations I hit

- **My own bug:** on the second run, `glob("*.mp3")` also picked up `meeting_combined.mp3` from the first run. The "meeting" doubled to 20 minutes with duplicated content. I fixed it by filtering the file list to the original clips only.
- **Prompt order matters:** my first guided chunk run put the vocabulary *before* the previous chunk's text, and "witch" still came out as "which" (worse than unguided). Whisper treats the prompt as preceding transcript and weighs its **end** most. It also copies errors from the previous chunk forward. After I moved the vocabulary to the end of the prompt, the error was fixed.
- **Chunk boundaries:** fixed 2-minute cuts split sentences. At 08:00, the Texas speaker is cut mid-sentence ("Here, for example, is some bottles. / There's some holding equipment…"). A better approach is to cut on silence (`pydub.silence.split_on_silence`) or to use overlapping chunks.
- **Prompt side effect:** the guided run produced fewer, longer segments (70 vs. 105; 19 lines over 150 characters). That is better for reading, but too long for subtitles. For SRT I would split long segments or use `timestamp_granularities=["word"]`.
- **Remaining errors that a prompt doesn't fix:** "CEDAS has entered customs" (unclear proper noun), "an old-fashioned art farm" (probably "barn"). Old field recordings with regional accents remain hard.

## Extra (voluntary): local Whisper vs. API

I ran `whisper-large-v3-turbo` locally on a MacBook Pro M2 using `mlx-whisper`. I scored it and the API against human reference transcripts with word error rate (WER):

- 73 LibriSpeech clips (clean read speech): API 3.1 %, local 3.5 %.
- 3 DARE interviews (old, accented, spontaneous speech): API 11.7 %, local 11.2 %.

**Result:** the two are equally accurate at this sample size, and the local model is about 1.5–2× faster and free. With `temperature=0` only, the local model fell into repetition loops on long files; the temperature fallback fixes this.

Details: [`quality_comparison.md`](./quality_comparison.md) (code in [`wer_evaluation.ipynb`](./wer_evaluation.ipynb) and [`local_vs_api.ipynb`](./local_vs_api.ipynb)).

## 6. Reusable rule for the next lab

**Change one variable at a time, and save every intermediate output to a file.** Saving the transcripts is how I spotted the "which/witch" problem and the duplicated audio. Neither would have been visible from a single printed result.
