# Lab Proof: Whisper STT Implementation

## Entry point and linked artifacts
Workflow: audio file → (chunks) → Whisper API → transcript with timestamps → export.

- Notebook with all code and observations: [whisper_stt.ipynb](./whisper_stt.ipynb)
- Screenshots of each run: [proof_images/](./proof_images/)
- Audio source: `NY045.mp3`, "New York: smuggling liquor" from the DARE audio samples: https://dare.wisc.edu/audio/new-york-smuggling-liquor/ (the audio itself is not in git; the page also has the story text that I use as a reference transcript, kept only locally in `reference/`, which is in `.gitignore`)
- Exports: (add links to the `.txt`, `.srt` and `.json` files in `outputs/` when they exist)

## 1. Lab goal and file changed
Goal: transcribe meeting audio with the OpenAI Whisper API: with and without a prompt, with chunking for long recordings, with timestamps, and exported to text, SRT and JSON.
Files: `whisper_stt.ipynb`.

## 2. One run and its evidence
Run: Step 1 code cells in `whisper_stt.ipynb`. I imported `AudioSegment` from `pydub`, `OpenAI` from `openai` and the other helpers, created the OpenAI client, checked that `ffmpeg` can be found with `shutil.which("ffmpeg")`, and created the folders `audio/`, `chunks/` and `outputs/` with `Path(...).mkdir(exist_ok=True)`. This step makes no API call, so it cost nothing.

Result: `shutil.which("ffmpeg")` printed the path to `ffmpeg.exe`, and the folders `audio`, `chunks` and `outputs` exist. `pydub` needs `audioop`, but Python removed `audioop` in version 3.13. My environment uses Python 3.14, so I installed the replacement package `audioop-lts` together with `pydub`. `pydub` also needs `ffmpeg` to read audio files. I installed it with winget and restarted VS Code, so that the new PATH was available.

![Step 1 output: ffmpeg found and folders created](proof_images/step1_setup.png)

Run: Step 2 code cell in `whisper_stt.ipynb`. I loaded `audio/NY045.mp3`, the DARE sample "New York: smuggling liquor" (https://dare.wisc.edu/audio/new-york-smuggling-liquor/), with `AudioSegment.from_file`, and printed its properties. The audio file itself is not in git (`audio/` is in `.gitignore`). This step makes no API call, so it cost nothing.

Result: the file exists and loads without an error. It is 203.624 seconds long (about 3 min 24 s), has 2 channels and a frame rate of 44,100 Hz, and its size is 3.107 MB. Whisper accepts files up to 25 MB, so this file does not need chunking for a basic transcription. It is also too short for the lab's 10-minute chunks, so in Step 6 I will use a smaller chunk length.

![Step 2 output: audio properties](proof_images/step2_audio.png)

Run: Step 3 code cell in `whisper_stt.ipynb`. I cut the first 30 seconds of `NY045.mp3` with `audio[:30_000]`, exported them as `chunks/sample_30s.mp3`, and sent that file to `client.audio.transcriptions.create(model="whisper-1", file=f)` without a prompt. I ran the paid call once, on the 30-second slice only, to keep the cost low. Then I printed `result.text` and `result`.

Result: the call worked and returned a transcript of the speaker, who talks about a trip to Cuba during Prohibition, a ship that was stopped in Atlantic City, and a crew that had ripped the walls. The response is a `Transcription` object with `text`, `usage=UsageDuration(seconds=30.0)`, and `languages` and `logprobs` as `None`. Whisper bills by audio duration, so 30 seconds cost about 0.3 cents at about $0.006 per minute. The default response has no timestamps, only plain text. The text ends in the middle of a sentence ("The crew had ripped the walls and put all..."), because my slice stops at exactly 30 seconds.

![Step 3 output: transcript of the first 30 seconds](proof_images/step3_transcription.png)

Run: Step 4 code cell in `whisper_stt.ipynb`. I transcribed the same 30-second slice (`chunks/sample_30s.mp3`) with the same model (`whisper-1`) and changed only one thing: `prompt="Cuba, Prohibition, Atlantic City, goin’, Oh-oh, uh"`. I took the words from what I hear in the first 30 seconds, including the dialect spelling `goin’` and the filler `uh`, to push Whisper towards the style of the human reference transcript from the DARE page. I ran the paid call once (about 0.3 cents). The text is saved in [outputs/step4_prompted.txt](outputs/step4_prompted.txt).

Result: the prompt changed one thing for the better and one for the worse. Whisper wrote `goin’ to Cuba`, like the reference, and not `going to Cuba` as in Step 3. But the "Oh" at the start is gone, although `Oh-oh` was in my prompt. Everything else is the same as without the prompt: "on Prohibition time" (the reference has "in"), "a little" (the reference has "little"), "for all my friends" (the reference has "for all of my friends"), and both "uh" are still missing.

![Step 4 output: transcript with a prompt](proof_images/step4_prompted.png)

Run: Step 5 code cell in `whisper_stt.ipynb`. I transcribed the same slice again without `prompt=` and stored the result in a new variable (`result_unprompted`), so that it does not overwrite the Step 4 result. The text is saved in [outputs/step5_unprompted_rerun.txt](outputs/step5_unprompted_rerun.txt). The first unprompted text from Step 3 is in [outputs/step3_unprompted.txt](outputs/step3_unprompted.txt).

Result: the Step 5 text is identical to the Step 3 text, so in two unprompted runs Whisper gave the same result for this slice. This means that the differences in Step 4 come from the prompt and not from chance. Two runs is a small test.

Comparison with the DARE reference text for the same 30 seconds (I ignored capital letters and punctuation, and counted each missing, added or changed word as one edit):

| Position | Reference (human) | No prompt (Steps 3 and 5) | With prompt (Step 4) |
|---|---|---|---|
| start | Oh-oh, goin’ to | Oh, going to | goin’ to |
| in / on | in | on | on |
| "uh" (2 times) | uh | dropped | dropped |
| a little | little | a little | a little |
| all of my | all of my | all my | all my |
| edit distance | | 7 of 60 words (about 11.7%) | 7 of 60 words (about 11.7%) |

Both versions have the same edit distance, so in this test the prompt changed the style a little and did not improve the accuracy. Whisper writes clean, standard text and leaves out fillers, while the human reference keeps them, so some of the "errors" are a different transcription style and not mistakes. The text ends at "put all" because my slice ends at exactly 30 seconds; the reference continues with "liquor in the walls".

![Step 5 output: transcript without a prompt](proof_images/step5_unprompted.png)

Run: Step 4 and Step 5 "part 2" and "part 3" code cells in `whisper_stt.ipynb`. I transcribed the full file `audio/NY045.mp3` (204 seconds) twice with `whisper-1`: once with the Step 4 prompt `"Cuba, Prohibition, Atlantic City, goin’, Oh-oh, uh"` and once without a prompt. Each paid call ran once and cost about 2 cents. The texts are saved in [outputs/step4_prompted_full.txt](outputs/step4_prompted_full.txt) and [outputs/step5_unprompted_full.txt](outputs/step5_unprompted_full.txt). Then I compared both texts with the human reference from the DARE page (469 words) with a word edit distance, ignoring capital letters and punctuation. The reference text is only on my computer (`reference/` is in `.gitignore`). The comparison makes no API call.

Result:

| Version | Edits against the reference | Share of 469 words |
|---|---|---|
| With prompt (Step 4, full file) | 41 | 8.7% |
| Without prompt (Step 5, full file) | 52 | 11.1% |

Correction: my first run gave 43 and 56 edits. My `words` helper removed all digits, so the amount `$50` in the unprompted text counted as a missing "fifty dollars". I now replace `$50` with "fifty dollars" before counting, and the numbers above are from the corrected run.

The two Whisper texts differ in 19 places: 12 dialect spellings (`goin’`, `comin’`, `stickin’` and similar), 2 speaker labels ("Q." and "A."), 4 word changes and 1 added "a little". The 12 dialect spellings are probably most of the 11 edits of difference, which means the prompt helped mainly through spelling style and not through better listening (my reading of the 19 places; I did not run a separate count). The prompt did not fix everything: the prompted text has "in the wall" where the reference and the unprompted text have "walls", and both versions still drop the fillers "uh". On the 30-second slice both versions had the same result (7 of 60 words), so the benefit of the prompt only became visible on the longer text. This is one file and one prompt, so it is a small test.

![Step 5 part 3: edit distance of the full texts against the reference](proof_images/step5_full_comparison.png)

Run: Step 6 code cell in `whisper_stt.ipynb`. I cut `audio/NY045.mp3` (203.624 s) into chunks of 60 seconds with a loop over `range(0, len(audio), chunk_ms)`, exported each piece as `chunks/chunk_00.mp3` to `chunk_03.mp3`, and stored the path, the start time and the duration of each chunk in the list `chunks`. The `chunks/` folder is in `.gitignore`. This step makes no API call, so it cost nothing.

Result: the loop made 4 chunks with start times 0.0, 60.0, 120.0 and 180.0 seconds. The first three chunks are 60.0 s long, and the last one is 23.624 s, because 203.624 s is not a multiple of 60 s. The durations add up to the full length (3 x 60 + 23.624 = 203.624 s), so no audio was lost. I store the start time of each chunk because Whisper counts its timestamps from 0 inside each chunk, so in Step 7 I add the start time to get the time in the full recording (5 s inside `chunk_02` is 125 s in the full file). The cuts are made at fixed times and not at pauses, so a cut can fall in the middle of a sentence or a word, as in the 30-second slice of Step 3. Words at the borders may be wrong or missing, and I will check the borders in Step 7.

![Step 6 output: list of the 4 chunks with start times and durations](proof_images/step6_chunking.png)

Run: Step 7 code cells in `whisper_stt.ipynb`. First I tested one chunk (`chunks[1]`, start time 60 s) with `response_format="verbose_json"` and `timestamp_granularities=["segment"]`, and printed every segment with its time inside the chunk and its time in the full file (chunk time + start time of the chunk). This call cost about 0.6 cents. Then I ran the same code for all 4 chunks (about 2 cents), added the start time of each chunk to every segment, and saved the 30 segments in [outputs/segments.json](outputs/segments.json). I joined the segment texts into one transcript and compared it with the DARE reference (469 words) by word edit distance, with the same helper as in Step 5 (after the `$50` fix). I also printed the segments on both sides of the borders at 60, 120 and 180 s, and I used `difflib` to list where the chunked text differs from the reference. No prompt was used.

Result: the test on `chunks[1]` returned `duration: 60.0` and 9 segments, for example 0.0–10.0 s in the chunk became 60.0–70.0 s in the full file. The full run returned 8 + 9 + 9 + 4 = 30 segments and 438 words (the single-call texts have about 456 and the reference has 469). The last segment ends at 204.02 s, a little after the end of the audio (203.624 s), so the Whisper times are rough (whole seconds) and can run past the chunk end. The chunked text has 67 edits (14.3%), against 52 (11.1%) for the single call without a prompt and 41 (8.7%) with a prompt. So in this test chunking made the result worse by about 3 percentage points. The border output shows why: at 60 s the last segment of chunk 0 ends in the middle of a sentence ("...ripping the wall upon. So, and..."), and the `difflib` list has a cluster of changed words around that place. At 120 s the words before "nervous and upset..." (the reference has "see I was so") are missing. At 180 s my border print was not clear, because the segments came from chunk 2, so I do not use that border as evidence. Not every missing word comes from the borders: Whisper also dropped words inside the chunks (for example "what happened") and most fillers ("uh", "oh"). This is one file, one chunk length and one run.

![Step 7 test: one chunk with segments and timestamps](proof_images/step7_one_chunk.png)

![Step 7: all 4 chunks with offsets, 30 segments](proof_images/step7_all_chunks.png)

![Step 7: edit distance of the chunked text and the segments at the borders](proof_images/step7_borders.png)


## 3. Final output


## 4. One failure or limitation


## 5. One reusable rule for my next lab

