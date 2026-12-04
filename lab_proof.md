# Lab Proof: Whisper STT Implementation

## 1. Goal and artifacts
**Goal:** transcribe a meeting-style recording with OpenAI's Whisper API, compare guided (prompted) and unguided transcription, chunk the audio, add correct timestamps, and export the result.

**Artifacts (in this folder):**
- [`whisper_lab.ipynb`](whisper_lab.ipynb): my notebook for all 8 steps, with a title and explanation above each cell.
- [`audio/ME025.mp3`](audio/ME025.mp3): input audio (Maine boatbuilder interview, Dictionary of American Regional English).
- [`chunks/`](chunks/): the 30-second test clip and the 4 audio chunks.
- [`outputs/unguided.txt`](outputs/unguided.txt) and [`outputs/guided.txt`](outputs/guided.txt): the prompt comparison.
- [`outputs/transcript.txt`](outputs/transcript.txt), [`outputs/transcript.srt`](outputs/transcript.srt), [`outputs/transcript.json`](outputs/transcript.json): final exports.
- `stt.ipynb`: the class demo notebook (microphone based), used as a reference only.

The API key is in `.env`, which is listed in `.gitignore` and not committed.

## 2. Workflow
1. **Setup:** `conda activate Day_1`, `python -m pip install openai python-dotenv pydub audioop-lts`, `brew install ffmpeg`. Load the key with `load_dotenv()` and create the `chunks/` and `outputs/` folders.
2. **Load audio:** `ME025.mp3` is 1.7 min, 44,100 Hz, stereo, 1.5 MB (under the 25 MB limit).
3. **Unguided:** first 30 s sent to `whisper-1` with no prompt.
4. **Guided:** the same 30 s and the same model, plus a context `prompt` (topic and boatbuilding terms).
5. **Compare:** the guided and unguided results side by side.
6. **Chunk:** split into 30 s pieces, each with an offset (0, 30, 60, 90 s).
7. **Timestamps:** `response_format="verbose_json"` with segment timestamps. Chunk offset added to every start and end; `time.sleep(1)` between calls.
8. **Export:** TXT, SRT and JSON in `outputs/`.

## 3. One run: input and evidence
**Input:** the first 30 s of `ME025.mp3`, with this context prompt:
> "Interview from the Dictionary of American Regional English. An older Maine boatbuilder explains how to build a small wooden rowboat: scale model, half model, keel, stem, ribs, planking, transom, cedar, oak, lofting."

**Unguided output:**
> Well, how do you go about making a small rowboat? We just make the small scale model and draft it from that. Make a keel out. You make a scale model first? Most everybody does, make a scale model. Or else they draft them out, draw them out on paper. Either one you want to, it doesn't matter. How big are these scale models? A general rule on small type.

**Guided output:** identical, except that the opening "Well," was dropped.

**Observation:** the speaker is clear and uses mostly common words, so the prompt had little to correct here. Prompts matter most for names, jargon and words that are easy to mishear.

## 4. Final output
The chunked transcript has 24 timed segments, and the timestamps run on correctly across the 30/60/90 s cuts. Excerpt from `outputs/transcript.txt`:

```
[0.00s] Well, how do you go about making a small rowboat?
[30.00s] Oh, just a three-quarter inch to a foot.
[35.00s] The large ones are up to a quarter inch to a foot.
[60.00s] And how do you go about deciding to build the boat itself?
[71.00s] Then you make the stem and the stern.
[95.00s] Plywood or cedar, either, doesn't matter.
```

SRT sample from `outputs/transcript.srt`:
```
1
00:00:00,000 --> 00:00:04,000
Well, how do you go about making a small rowboat?
```

## 5. Failures and limitations
- **Sentences split at chunk boundaries.** At 86–93 s, one sentence is cut by the 90 s boundary ("you take the..." / "the shape of it"). Fixed-time cuts ignore pauses. A better approach would be to split on silence (pydub `split_on_silence`) or let the chunks overlap.
- **Domain word misheard.** "At the sofa at the top" is almost certainly a mis-heard boatbuilding term. The prompted run only covered the first 30 s, so the context prompt was not applied to the chunked run. Next step: pass the same `prompt` to every chunk.
- **Python 3.14 and pydub.** pydub depends on `audioop`, which was removed from Python 3.13+, so `audioop-lts` had to be installed.
- **Unsaved notebook.** The notebook was 240 bytes on disk until I saved it with Cmd+S.
- **Kernel stuck loading in VS Code.** Fixed by reloading the window and choosing the Day_1 environment again.

## 6. Reusable rule
Always change one thing at a time when comparing (same audio, same model, only the prompt changes), and always add the chunk's start offset to every timestamp after chunking.

## Reflection
- **Speech-to-text:** Whisper turns the audio into a spectrogram, encodes it, and decodes text tokens. `verbose_json` also returns segment start and end times.
- **Prompts:** a prompt gives Whisper context and vocabulary. It doesn't change clear speech much, but it helps with jargon and names.
- **Chunking:** it keeps files under 25 MB and means one failed call doesn't lose the whole meeting.
- **Timestamps:** they make the transcript searchable and usable as subtitles.
- **Best practices:** keep the key in `.env`, pause between calls, and save each intermediate result (raw, cleaned, timestamped) separately.
