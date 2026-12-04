# Lab Proof — Whisper STT Implementation (Lab M1.07)

**Author:** Sajesh Sankaranarayanan
**Date:** 2026-12-04
**Model:** `whisper-1` (OpenAI Audio Transcriptions API)

## 1. Goal and artifacts

**Goal:** Transcribe a long meeting-style recording with the Whisper API. Compare a transcription made with a prompt to one made without. Split the full recording into chunks, keep the timestamps correct across chunks, and export the transcript as TXT, SRT and JSON.

**Files in this PR:**

| File | What it is |
|---|---|
| [`whisper_stt.ipynb`](./whisper_stt.ipynb) | Notebook: setup, audio, basic, prompted and unprompted transcription, chunking, timestamps, export |
| [`audio/hawaii_hukilau.mp3`](./audio/hawaii_hukilau.mp3) | Source recording: 1.92 MB, 3:01, mono, 44.1 kHz |
| [`audio/hawaii_hukilau_first_60s.mp3`](./audio/hawaii_hukilau_first_60s.mp3) | The 60 s clip used in Steps 3–5 |
| [`outputs/transcript.txt`](./outputs/transcript.txt) | **Final output:** readable transcript, one `[mm:ss - mm:ss]` line per segment |
| [`outputs/transcript.srt`](./outputs/transcript.srt) | **Final output:** SRT subtitles (51 entries) |
| [`outputs/transcript.json`](./outputs/transcript.json) | **Final output:** source, settings, chunk boundaries, 51 segments, full text |
| [`outputs/hawaii_hukilau.mov`](./outputs/hawaii_hukilau.mov) | **Proof video:** the recording played with `transcript.srt` as subtitles (3:02, 1080p, 11 MB) |
| `outputs/step3_*` … `outputs/step7_*` | Intermediate results from each step (Tip 1): raw API responses, clean text, prompt, comparison, chunk list, segments |
| `.gitignore` | Excludes `.env` (API key) and `audio/chunks/` (the notebook regenerates the chunks) |

**Setup:** conda env `ironhack` (Python 3.11), `openai` 3.63.0, `pydub` 0.25.1, ffmpeg 9.0.2. The API key is loaded from `.env` and is never printed.

### Pipeline

```
audio file (DARE interview)
  → pydub AudioSegment                (load, check duration / channels / sample rate)
  → short clip → whisper-1            (Steps 3–5: no prompt vs. prompt, same clip and settings)
  → split into N-minute chunks        (Step 6)
  → whisper-1 verbose_json per chunk  (Step 7: segment timestamps)
  → + chunk offset                    (timestamps relative to the full recording)
  → TXT / SRT / JSON                  (Step 8)
```

## 2. One run: input and evidence

**Input:** [Hawaiʻi, Hukilau](https://dare.wisc.edu/audio/hawaii-hukilau/) (file `HI009clip.mp3`) from the DARE audio archive, 3:01 long. It's a 1967 interview: DARE's founder, Frederic G. Cassidy, asks a 60-year-old fisherman from Honolulu about the *hukilau*, a Hawaiian way of fishing with a net. Two speakers talk over each other, and there are Hawaiian words and pidgin English. The DARE page has a human transcript, which I used as ground truth in Step 5.

### Step 1: Setting up the environment
**Checkpoint:** the OpenAI client initializes and the folders are created.

```
openai version: 3.63.0
pydub version:  0.25.1
API key loaded: True
Folder audio         exists: True
Folder audio/chunks  exists: True
Folder outputs       exists: True
Model available: whisper-1
```

### Step 2: Downloading sample meeting audio
**Checkpoint:** the audio file exists and can be loaded.

```
Downloaded: audio/hawaii_hukilau.mp3
File:        audio/hawaii_hukilau.mp3 exists: True
Size:        1.92 MB (Whisper limit: 25 MB)
Duration:    181.5 s (3:01)
Channels:    1
Sample rate: 44100 Hz
Sample size: 16-bit
Loudness:    -20.2 dBFS
```

### Step 3: Basic transcription (without chunking)
**Checkpoint:** the transcription works and the output is visible.

```
Clip: audio/hawaii_hukilau_first_60s.mp3 (469 KB, 60 s)
API time:      3.8 s
Response type: Transcription
Fields:        ['text', 'usage']
Characters:    759

Transcript:
------------------------------------------------------------
I hear that there's a Hawaiian custom of something called a hukilau. Hukilau, hukilau is they have a rope, end of the rope they have a net there. They surround that certain place and they drag the net. They surround it, you mean they carry the net out? Carry the net, uh-huh. How do they, is there something to keep the net floating? Yeah, some have those floaters floating. Some they lay down on the bottom and they drag the net in. What do the floats, what are the floats made of? The float made of those, some coconut, dry coconut I guess. Oh, dry coconut, that's a rooster coconut. And that floats the top of the net? Top of the net. Now, the word lau means leaf, doesn't it? Hukilau, lau is a leaf. Alright, lau, where does the leaf come in in this word?

Saved: outputs/step3_basic_raw.json, outputs/step3_basic.txt
```

### Step 4: Transcription with a prompt (guided)
**Prompt used,** and why each part is there:

| Part of the prompt | Why |
|---|---|
| 1967, Honolulu, Frederic G. Cassidy, Dictionary of American Regional English | Context, and the correct spelling of the names |
| hukilau, lau, net, rope, floats, dried coconut, lead sinkers | Terms from the interview |
| "Uh, um, mm-hmm, uh-huh, yeah." | Whisper copies the prompt's style. Step 3 dropped all filler words, but the human transcript keeps them |

**Output:**

```
Prompt (43 words):
Interview recorded in 1967 in Honolulu, Hawaii, by Frederic G. Cassidy for the Dictionary of American Regional English. Cassidy asks a local fisherman about the hukilau: the lau, the net, the rope, the floats, dried coconut, lead sinkers. Uh, um, mm-hmm, uh-huh, yeah.

API time: 4.7 s | Characters: 815

Guided transcript:
------------------------------------------------------------
I hear that there's a Hawaiian custom of something called a hukilau. Hukilau, hukilau is they have a rope, end of the rope they have a net there. They surround that certain place and they drag the net. They surround it, you mean they carry the net out? Carry the net, uh-huh. Uh, how do they, is there something to keep the net floating? Yeah, some have those floaters floating. Some they have laid down on the bottom and they drag that net in. What do the floats, what are the floats made of? The float made of those, uh, some coconut, dried coconut, I guess. Oh, dried coconut. Yeah. That's a rooster coconut. Uh, and that floats the top of the net? Top of the net. Now, the word lau means leaf, doesn't it? Hukilau, lau is a leaf. Yeah, lau is a leaf. Alright, lau, the, where does the leaf come in in this word?

Saved: outputs/step4_guided.txt, outputs/step4_guided_prompt.txt
```

### Step 5: Transcription without a prompt (unguided)
**Output:**

```
API time: 3.6 s | Characters: 759

Unguided transcript:
------------------------------------------------------------
I hear that there's a Hawaiian custom of something called a hukilau. Hukilau, hukilau is they have a rope, end of the rope they have a net there. They surround that certain place and they drag the net. They surround it, you mean they carry the net out? Carry the net, uh-huh. How do they, is there something to keep the net floating? Yeah, some have those floaters floating. Some they lay down on the bottom and they drag the net in. What do the floats, what are the floats made of? The float made of those, some coconut, dry coconut I guess. Oh, dry coconut, that's a rooster coconut. And that floats the top of the net? Top of the net. Now, the word lau means leaf, doesn't it? Hukilau, lau is a leaf. Alright, lau, where does the leaf come in in this word?

Same as Step 3 output: True

Version                 Words  Fillers   WER vs human
Unguided (no prompt)      146        1         26.9%
Guided (prompt)           157        4         26.9%
Human transcript          167       12          0.0%

What the prompt changed (unguided -> guided):
  insert   '' -> 'uh'
  replace  'lay' -> 'have laid'
  replace  'the' -> 'that'
  insert   '' -> 'uh'
  replace  'dry' -> 'dried'
  replace  'dry' -> 'dried'
  insert   '' -> 'yeah'
  insert   '' -> 'uh'
  insert   '' -> 'yeah lau is a leaf'
  insert   '' -> 'the'

Saved: outputs/step5_unguided.txt, outputs/step5_reference_human.txt, outputs/step5_comparison.json
```

### Prompted vs. unprompted comparison

Same 60 s clip, `whisper-1`, `language="en"`, `temperature=0`; only the prompt changes. `Same as Step 3 output: True` shows that the no-prompt result repeats exactly, so the differences below come from the prompt, not from randomness. The human transcript is from the [DARE page](https://dare.wisc.edu/audio/hawaii-hukilau/) ([`outputs/step5_reference_human.txt`](./outputs/step5_reference_human.txt)).

| What | Without prompt | With prompt | Human transcript |
|---|---|---|---|
| Filler words kept | 1 ("uh-huh") | 4 | 12 |
| "…is there something to keep the net floating?" | "How do they…" | "**Uh,** how do they…" | "Uh, how do they…" |
| Coconut | "dry coconut" (2×) | "dried coconut" (2×) | "dried coconut" |
| Bottom of the net | "they lay down on the bottom" | "they have laid down on the bottom" | "Some leave a [leader] in the bottom" |
| Overlapping speech | "that's a rooster coconut" | "That's a rooster coconut." | "That's a good one, circle that." |
| *hukilau*, *lau* | correct | correct | — |
| **Word error rate vs. human** | **26.9 %** | **26.9 %** | 0 % |

**What changed:**
- **The prompt worked for what it named:** Whisper kept 3 more filler words and wrote "dried", matching the human transcript.
- **Overall accuracy didn't change:** the WER is 26.9 % both times. The extra words fixed some errors and added others ("lay" became "have laid"), so they cancel out.
- **The prompt couldn't fix the overlapping speech,** and the Hawaiian terms were already correct without it.
- **Caution:** "dried coconut" was in the prompt itself, so Whisper may have copied it rather than heard it better. A prompt can push Whisper toward a word the speaker never said.

### Step 6: Implementing audio chunking
**Checkpoint:** the chunks are created correctly.

```
Source: audio/hawaii_hukilau.mp3 (181.5 s), target chunk length 60 s

Chunk              Start     End   Length     Size
chunk_000.mp3       0.0s   57.8s    57.8s   0.44MB
chunk_001.mp3      57.8s  117.6s    59.8s   0.46MB
chunk_002.mp3     117.6s  181.5s    63.9s   0.49MB

Chunks: 3 | Total length: 181.5 s (source 181.5 s)
Starts at 0: True | Ends at file end: True | No gaps or overlaps: True
All under 25 MB: True

Saved: outputs/step6_chunks.json
```

### Step 7: Transcribing chunks with timestamps
**Checkpoint:** the chunked transcription works and the timestamps are correct.

```
Chunk 1/3: chunk_000.mp3 (offset 0.0 s)... 20 segments
Chunk 2/3: chunk_001.mp3 (offset 57.8 s)... 20 segments
Chunk 3/3: chunk_002.mp3 (offset 117.6 s)... 11 segments

Total: 51 segments

[00:01.0 - 00:07.0] (chunk 1) I hear that there's a Hawaiian custom of something called a hukilau.
[00:08.0 - 00:13.0] (chunk 1) Hukilau, hukilau is they have a rope, end of the rope they have a net there.
[00:14.0 - 00:18.0] (chunk 1) They surround that certain place and they drag the net.
[00:19.0 - 00:21.0] (chunk 1) They surround it, you mean they carry the net out?
[00:21.0 - 00:22.0] (chunk 1) Carry the net, uh-huh.
[00:23.0 - 00:26.0] (chunk 1) Uh, how do they, is there something to keep the net floating?
[00:26.0 - 00:29.0] (chunk 1) Yeah, some have those floaters floating.
[00:30.0 - 00:33.0] (chunk 1) Some they have laid down on the bottom and they drag that net in.
[00:34.0 - 00:37.0] (chunk 1) What do the floats, what are the floats made of?
[00:37.0 - 00:43.0] (chunk 1) The float made of those, uh, some coconut, dried coconut, I guess.
[00:43.0 - 00:44.0] (chunk 1) Oh, dried coconut.
[00:44.0 - 00:45.0] (chunk 1) Yeah.
[00:45.0 - 00:46.0] (chunk 1) That's a rooster coconut.
[00:47.0 - 00:49.0] (chunk 1) Uh, and that floats the top of the net?
[00:49.0 - 00:50.0] (chunk 1) Top of the net.
[00:50.0 - 00:53.0] (chunk 1) Now, the word lau means leaf, doesn't it?
[00:53.0 - 00:55.0] (chunk 1) Hukilau, lau is a leaf.
[00:55.0 - 00:56.0] (chunk 1) Yeah, lau is a leaf.
[00:56.0 - 00:57.0] (chunk 1) All right.
[00:57.0 - 00:57.8] (chunk 1) Hukilau, the...
[00:58.8 - 01:00.8] (chunk 2) Where does the leaf come in in this hukilau?
[01:00.8 - 01:04.8] (chunk 2) Hukilau, the leaves, you know, they sit on the top, top of the rope.
[01:04.8 - 01:09.8] (chunk 2) So that when they pull, the fish is going to not jump over that rope.
[01:09.8 - 01:13.8] (chunk 2) The ropes, the leaves keep the fish from jumping over?
[01:13.8 - 01:14.8] (chunk 2) They scare them away.
[01:14.8 - 01:15.8] (chunk 2) They scare them away.
[01:15.8 - 01:17.8] (chunk 2) They want to go under in the water.
[01:17.8 - 01:21.8] (chunk 2) The moment you go under in the water, they will go to the net.
[01:21.8 - 01:23.8] (chunk 2) They have a pocket on the net.
[01:23.8 - 01:25.8] (chunk 2) They have a pocket on the net.
[01:25.8 - 01:28.8] (chunk 2) Bottom of the net, they have a pocket.
[01:28.8 - 01:31.8] (chunk 2) The water must have some kind of things to make it sink.
[01:31.8 - 01:33.8] (chunk 2) Sink is a lid, they have a lid.
[01:33.8 - 01:35.8] (chunk 2) Oh, they have lid on it, I see.
[01:35.8 - 01:40.8] (chunk 2) Then, uh, somebody goes out and puts the net out around.
[01:40.8 - 01:42.8] (chunk 2) Yeah, they throw it with a boat.
[01:42.8 - 01:43.8] (chunk 2) With a boat.
[01:43.8 - 01:47.8] (chunk 2) Two boats, it goes out, throw it all around.
[01:47.8 - 01:50.8] (chunk 2) And then, uh, who pulls it in?
[01:50.8 - 01:56.8] (chunk 2) They have a lot of, uh, on the show, about 40-50 guys, they pull that rope up.
[01:58.6 - 02:02.6] (chunk 3) And, uh, they must have a pretty big school of fish there.
[02:06.6 - 02:12.6] (chunk 3) And then, uh, they pull them all in and the fish don't, are scared to jump out, so they get caught.
[02:16.6 - 02:23.6] (chunk 3) I suppose the top of the net comes in sooner than the bottom, so they, if they do try to go out, they're not pocketed.
[02:27.6 - 02:30.6] (chunk 3) They're swimming around the net to watch how the fish are going.
[02:30.6 - 02:31.6] (chunk 3) Oh, I see.
[02:31.6 - 02:33.6] (chunk 3) They're chasing at the hole.
[02:36.6 - 02:40.6] (chunk 3) Well, about how much fish do they get out of a good haul of those?
[02:40.6 - 02:47.6] (chunk 3) Once I saw a white male, they caught about, about a ton, I guess, those Akule.
[02:48.6 - 02:50.6] (chunk 3) Oh, they have a nice crew up there.
[02:50.6 - 02:51.6] (chunk 3) What's Akule?
[02:51.6 - 03:00.6] (chunk 3) Hmm, that Akule, some kind of, you know, the Hawaiian fish called Akule, Akule, the Japanese call it Aji.

First segment of each chunk, before and after the offset:
  chunk 1: Whisper said   1.0 s + offset   0.0 s =   1.0 s (00:01.0)
  chunk 2: Whisper said   1.0 s + offset  57.8 s =  58.8 s (00:58.8)
  chunk 3: Whisper said   1.0 s + offset 117.6 s = 118.6 s (01:58.6)

Starts in time order: True | Within the recording: True | Inside their own chunk: True
Saved: outputs/step7_segments.json and one step7_raw_chunk_*.json per chunk
```

**Timestamp check:**
- **The offset adds up:** chunk 2 starts at 57.83 s in the recording. Its segment "Where does the leaf come in in this hukilau?" is at 1.0 s in the raw response ([`step7_raw_chunk_001.json`](./outputs/step7_raw_chunk_001.json)), and at 57.83 + 1.0 = 58.83 s (00:58.8) in [`step7_segments.json`](./outputs/step7_segments.json).
- **The end is capped where needed:** Whisper put the end of chunk 1's last segment at 58.0 s, but the chunk is only 57.82 s long. The code caps it at 00:57.8, so it doesn't overlap chunk 2.
- **The sentence survives the cut:** chunk 1 ends with "Hukilau, the…", and chunk 2 picks the question up again: "Where does the leaf come in in this hukilau?" The cut fell in a pause, and the end of chunk 1 was passed to chunk 2 as its prompt.
- **Listening check:** I played the recording with `transcript.srt` as subtitles and recorded the screen ([`outputs/hawaii_hukilau.mov`](./outputs/hawaii_hukilau.mov)). At 01:31.8, "Sink is a lid" is heard as the subtitle shows it, so the time after the chunk-2 offset matches the audio. (In the human transcript the speaker says "lead"; Whisper misheard it as "lid", see section 4.)

### Step 8: Exporting with timestamps
**Checkpoint:** the exports work and the files are readable.

```
outputs/transcript.txt  (3.6 KB)
outputs/transcript.srt  (4.0 KB)
outputs/transcript.json  (10.6 KB)

TXT : 51 timestamped lines (segments: 51)
SRT : 51 valid time lines | first 00:00:01,000 | last ends 00:03:00,590
JSON: loads OK | 51 segments | 469 words
All three agree: True

--- transcript.txt (first 8 lines) ---
Transcript: Hawaii, Hukilau (DARE audio archive, 1967 interview)
Source: https://dare.wisc.edu/wp-content/uploads/sites/946/2017/08/HI009clip.mp3
Duration: 03:01.5 | Model: whisper-1 | Chunks: 3 x ~60 s | Created: 2026-12-04
Note: machine transcript, no speaker labels; timestamps are accurate to about 1 s.

[00:01.0 - 00:07.0] I hear that there's a Hawaiian custom of something called a hukilau.
[00:08.0 - 00:13.0] Hukilau, hukilau is they have a rope, end of the rope they have a net there.
[00:14.0 - 00:18.0] They surround that certain place and they drag the net.

--- transcript.srt (first 2 entries) ---
1
00:00:01,000 --> 00:00:07,000
I hear that there's a Hawaiian custom of something called a hukilau.

2
00:00:08,000 --> 00:00:13,000
Hukilau, hukilau is they have a rope, end of the rope they have a net there.


--- transcript.json (first segment) ---
{
  "id": 0,
  "chunk": 0,
  "start": 1.0,
  "end": 7.0,
  "text": "I hear that there's a Hawaiian custom of something called a hukilau."
}

Search 'akule':
  02:40.6  Once I saw a white male, they caught about, about a ton, I guess, those Akule.
  02:50.6  What's Akule?
  02:51.6  Hmm, that Akule, some kind of, you know, the Hawaiian fish called Akule, Akule, the Japanese call it Aji.
```

## 3. Final output

The full 3:01 interview, transcribed in 3 chunks into 51 timestamped segments (469 words), in three formats:

- [`outputs/transcript.txt`](./outputs/transcript.txt): to read and search
- [`outputs/transcript.srt`](./outputs/transcript.srt): subtitles for a media player
- [`outputs/transcript.json`](./outputs/transcript.json): for other programs
- [`outputs/hawaii_hukilau.mov`](./outputs/hawaii_hukilau.mov): screen recording of the audio playing with `transcript.srt` as subtitles. It shows the SRT file works in a media player. I checked one point, "Sink is a lid" at 01:31.8 in chunk 2, and it's heard as the subtitle appears.

Excerpt from `transcript.txt`, around the boundary between chunks 2 and 3:

```
[01:31.8 - 01:33.8] Sink is a lid, they have a lid.
[01:33.8 - 01:35.8] Oh, they have lid on it, I see.
[01:35.8 - 01:40.8] Then, uh, somebody goes out and puts the net out around.
[01:40.8 - 01:42.8] Yeah, they throw it with a boat.
[01:42.8 - 01:43.8] With a boat.
[01:43.8 - 01:47.8] Two boats, it goes out, throw it all around.
[01:47.8 - 01:50.8] And then, uh, who pulls it in?
[01:50.8 - 01:56.8] They have a lot of, uh, on the show, about 40-50 guys, they pull that rope up.
[01:58.6 - 02:02.6] And, uh, they must have a pretty big school of fish there.
```

**Searchability (the client's requirement):** searching for "akule" finds 3 segments, at 02:40.6, 02:50.6 and 02:51.6.

## 4. Failure, limitation or open question

**Failure: the first silence threshold found no pauses.** Step 6 cuts each chunk at a pause, so no word is split in half. My first version treated "16 dB quieter than the average" as silence. On this recording it found nothing, so the cuts fell at exactly 60.0 s and 120.0 s, possibly mid-word.
- **Symptom:** the chunk boundaries were exactly 60.0 / 120.0 s.
- **Cause:** I measured the loudness in 250 ms steps around each boundary. The 1967 tape has background hiss, so its pauses only drop to about −32 to −34 dBFS against a −20.2 dBFS average, which is 12–14 dB quieter, never 16.
- **Fix:** a 12 dB threshold. The cuts moved to real pauses at 57.8 s and 117.6 s, and the sentence at the first boundary carries over cleanly (see Step 7).

**Limitations:**
- **Short recording:** every DARE sample is under 4 minutes, so I used 60 s chunks to show chunking (3 chunks). A real 2-hour meeting would use about 10-minute chunks. The offset logic is the same, but I haven't tested it at that length.
- **Whisper-1 errors the prompt can't fix:** "lead" became "lid", "shore" became "show", and overlapping speech came out as "that's a rooster coconut". There are no speaker labels, so you can't tell Cassidy from the fisherman.
- **Coarse timestamps:** segment times come back in whole seconds within each chunk, so they're accurate to about 1 s.
- **The glossary only helps chunk 1:** chunks 2 and 3 get the end of the previous transcript as their prompt, not the term list.

**Open question:** would putting the glossary and the previous chunk's ending together in one prompt (under 224 tokens) fix "lid" → "lead" in chunk 2?

## 5. Reusable rule for the next lab

Measure your own data before trusting a default setting or a claimed improvement. A silence threshold depends on the recording, and a prompt only "helps" if a comparison with a human transcript shows it.

## 6. Reflection

1. **Speech-to-text:** Whisper turns audio into a spectrogram, a picture of the sound's frequencies over time, and then writes out the most likely text one token at a time, like a language model. That is why it produces fluent sentences even where the audio is unclear ("rooster coconut").
2. **Prompts:** Whisper reads the prompt as the transcript just before the audio and copies its style and spelling. Here it brought back filler words and "dried", but the word error rate stayed at 26.9 %. A prompt helps with style and with specific words, not with overall accuracy.
3. **Chunking:** the API refuses files over 25 MB, and a long meeting is far bigger. Cutting at a pause, and passing the end of the previous chunk on as the next prompt, keeps sentences whole across the cuts.
4. **Timestamps:** they make a transcript searchable: "akule" leads straight to 02:40. Each chunk's start time has to be added to its segments, or chunk 2 would restart at 00:00.
5. **API usage:** keep the settings fixed when comparing (`temperature=0` gave the same text twice), save the raw responses, load the key from `.env`, and remember the costs: whisper-1 charges per minute of audio.
6. **Error handling:** retry only temporary errors (rate limit, connection, timeout), waiting 2, 4 and then 8 s. A bad key or a bad request fails immediately. Check the output automatically: chunks without gaps, timestamps in order, all three export files the same length.
