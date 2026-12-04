# Lab Proof: Whisper STT Implementation

## 1. Lab goal and artifact

**Goal:** Transcribe an audio recording with OpenAI Whisper, compare guided (prompt) and unguided (no prompt) transcription, split the audio into chunks, add correct timestamps, and export the result.

**Artifact I changed:** `whisper_stt.ipynb` (starting from the lab template). It produces the files in `outputs/`.

**Supporting files (next to this file):**
- `whisper_stt.ipynb` (full code)
- `outputs/short_unprompted.txt`, `outputs/short_prompted.txt` (Step 4/5 comparison)
- `outputs/raw_chunk_000.json`, `outputs/raw_chunk_001.json` (raw Whisper responses)
- `outputs/full_transcript.txt` (plain transcript)
- `outputs/transcript_timestamps.txt` (readable, with timestamps)
- `outputs/transcript.srt` (subtitles)
- `outputs/transcript.json` (segments plus metadata)

## 2. Input and evidence

**Input:** `audio/Arthur.mp3`, from the lab's sample audio. It is a spoken short story ("The story of Arthur the Rat").

**Audio properties (Step 2):**
```
Exists: True
Size (MB): 3.2
Duration (min): 3.81
Channels: 2 | Sample rate: 44100
```

**Setup check (Step 1):**
```
Key loaded: True
Folders: ['chunks', 'audio', 'outputs']
```

**Basic transcription, first 60 s (Step 3).** Model `whisper-1`, `language="en"`, `temperature=0`. Start of output:
> The story of Arthur the Rat. Once upon a time, there was a young rat who couldn't make up his mind. Whenever the other rats asked him if he would like to come out hunting with them, he would answer in a hoarse voice, I don't know. ...

**Prompted vs. unprompted (Steps 4 and 5).** Same 60 s file, same model, language and temperature. The only change was the `prompt` parameter.

Prompt used: `Story of a young rat named Arthur. 
    cold-blooded, coughed, stamping her foot.`

Differences found (word-level diff):
```
replace  no-prompt: no                | prompt: no,
replace  no-prompt: Aunt              | prompt: aunt
replace  no-prompt: answered, and     | prompt: answered. And
Identical? False
```

**Observation:** The words were the same. The prompt only changed punctuation and capitalization. Whisper already spelled the names correctly ("Arthur", "Josephine") without a prompt, so the prompt had little to fix. In one case the prompted version was slightly worse: it wrote "aunt Josephine", while the unprompted version wrote "Aunt Josephine".

**Chunking (Step 6).** 10-minute chunks were not needed for a 3.8-minute file, so I used 2-minute chunks to test the logic:
```
Total audio: 228.4s -> 2 chunks
chunks/chunk_000.mp3  offset=0s    length=120.0s  size=1.92MB
chunks/chunk_001.mp3  offset=120s  length=108.4s  size=1.73MB
```

**Chunked transcription with timestamps (Step 7).** Whisper restarts its clock at 0 for each chunk, so I added each chunk's `offset_sec` to every segment's start and end time.
```
Segments: 66
First: {'start': 1.0, 'end': 3.0, 'text': 'The story of Arthur the Rat.', 'chunk': 0}
Last:  {'start': 222.0, 'end': 227.0, 'text': 'Thus the shirker got his due and there was no mourning for him.', 'chunk': 1}
Audio length: 228.4 s
```
**Timestamp check:** the last segment ends at 227 s and the audio is 228.4 s long, so the offsets are correct. Without the offset, chunk 1 segments would restart near 0 s.

## 3. Final output

Three export formats were created from the same 66 segments (Step 8):
```
transcript_timestamps.txt -> 4396 bytes
transcript.srt            -> 5179 bytes
transcript.json           -> 8990 bytes
```

Readable text (`transcript_timestamps.txt`):
```
[00:00:01 - 00:00:03] The story of Arthur the Rat.
[00:00:03 - 00:00:08] Once upon a time, there was a young rat who couldn't make up his mind.
[00:00:08 - 00:00:13] Whenever the other rats asked him if he would like to come out hunting with them,
[00:00:13 - 00:00:15] he would answer in a hoarse voice,
[00:00:15 - 00:00:17] I don't know.
```

Subtitles (`transcript.srt`):
```
1
00:00:01,000 --> 00:00:03,000
The story of Arthur the Rat.

2
00:00:03,000 --> 00:00:08,000
Once upon a time, there was a young rat who couldn't make up his mind.
```

Search demo (keyword "aunt", finds the time of the line):
```
00:00:44 Don't you think so, said his aunt, stamping her foot,
```

## 4. Failure or limitation

- **Failure:** `brew install ffmpeg` failed with `zsh: command not found: brew` because Homebrew is not installed on my Mac. **Fix:** I installed ffmpeg inside my conda environment with `conda install -c conda-forge ffmpeg`. I also ran `pip install audioop-lts`, because `pydub` needs the `audioop` module that Python 3.13+ removed.
- **Limitation 1:** Whisper's segment timestamps came back as whole seconds (1.0, 3.0, 8.0 ...). So the SRT milliseconds are always `,000`, and subtitle timing is only accurate to about one second.
- **Limitation 2:** Chunks are cut at fixed times (every 2 minutes), not at pauses. A word at the boundary could be split. I did not check the boundary at 120 s for this.
- **Limitation 3:** The sample is a short story with one speaker, so I could not test technical vocabulary, multiple speakers, or a 2-hour recording.
- **Unanswered question:** Would a prompt with rare names or jargon change real words (not just punctuation)? I did not test this.

## 5. Reusable rule for my next lab

When I split data into chunks and process each one separately, I must add the chunk's start offset to its results, then check that the last end time matches the total length.

Also: compare only one variable at a time (here, only the prompt) so the difference is clear.