# Lab Proof: Whisper STT Implementation

**Name:** Mohamed Elebiary

## Lab goal and artifact changed
The goal was to turn meeting audio into text with timestamps using OpenAI's Whisper API. I compared transcription with and without a prompt, split the audio into chunks, fixed the timestamps for each chunk, and exported the result in three formats.

Artifact: [whisper-stt-lab.ipynb](whisper-stt-lab.ipynb), which has all my code. The main functions I wrote:
- `split_audio`: cuts the audio into chunks and remembers where each one starts
- `format_time`: shows seconds as MM:SS
- `srt_time`: shows seconds in the subtitle format HH:MM:SS,mmm

Supporting files:
- [transcripts/short_no_prompt.txt](transcripts/short_no_prompt.txt) and [transcripts/short_with_prompt.txt](transcripts/short_with_prompt.txt)
- [transcripts/transcript.txt](transcripts/transcript.txt)
- [transcripts/transcript.srt](transcripts/transcript.srt)
- [transcripts/transcript.json](transcripts/transcript.json)
- [audio/chunks/](audio/chunks/)

The API key is stored in a `.env` file in a parent folder outside this repo. It is not in the code.

## One run and the evidence
Input: the sample meeting audio, 3.4 minutes and 3.1 MB. Model: `whisper-1`.

**Without a prompt and with a prompt (first 60 seconds).** I transcribed the same clip twice. The prompt was: "A woman tells a story about a trip to Cuba during Prohibition, a ship stopped at Atlantic City, and liquor bottles hidden in the walls." I compared the two texts word by word:

```
Words without prompt: 129, with prompt: 125
replace: no prompt = 'bought' | with prompt = 'brought'
delete: no prompt = 'a little,' | with prompt = ''
replace: no prompt = 'And' | with prompt = 'And,'
replace: no prompt = 'upon. So, and...' | with prompt = 'apart.'
Number of differences: 4
```

I checked both texts against the audio. The text without a prompt matched the audio. The prompted text was worse. It changed "bought" to "brought", which is wrong, and it left out some spoken words ("a little" and "So, and..."). The audio had no hard names or technical terms, so the prompt had nothing to fix. It only added risk. Because of this, I made the full transcript without a prompt.

**Chunking.** I cut the audio into 1-minute chunks. The audio is short, so 1 minute shows the method better than 10. That gave 4 chunks, with 8, 9, 9 and 4 segments, so 30 segments in total. Each chunk starts at 0:00 inside its own file, so I added the chunk's start time (the offset: 0, 60, 120 and 180 seconds) to every timestamp.

## Final output
The final transcript has continuous timestamps from the start to the end of the audio. The first and last lines of `transcript.txt`:

```
[00:00 - 00:14] Oh, going to Cuba. I went to Cuba on Prohibition time, too, and I bought a lot of fancy bottles,
[00:14 - 00:21] a little, like one drink in for souvenirs for all my friends. Well, Atlantic City, the
...
[03:19 - 03:24] wouldn't go through that again, for no souvenirs.
```

The first blocks of `transcript.srt`:

```
1
00:00:00,000 --> 00:00:14,000
Oh, going to Cuba. I went to Cuba on Prohibition time, too, and I bought a lot of fancy bottles,

2
00:00:14,000 --> 00:00:21,480
a little, like one drink in for souvenirs for all my friends. Well, Atlantic City, the
```

The last segment ends at 03:24, which matches the length of the audio. I exported three files: `transcript.txt` (readable), `transcript.srt` (subtitles) and `transcript.json` (data).

## Failure or limitation
Failure: when I printed the transcript, I got `KeyError: 'end'`. My list of segments only had the keys `start` and `chunk`. It had no `end` and no `text`, because it was built by a different version of the code. I printed the first item with `print(all_segments[0])`, saw the missing keys, ran the complete transcription cell again with an empty list, and then it worked. Before that, I also got `NameError: name 'format_time' is not defined`, because I had not run the cell that defines it.

Limitation: the full transcript is missing a question from a second person, around 2:22. I only found this by listening to the audio next to the text. Whisper does not say who is speaking, and it seems to skip some speech. A client who needs every word would have to check the transcript against the audio, or use a tool that separates speakers. I also noticed that Whisper splits the text into segments by its own rules, not by sentences. For example, segment 2 ends with "Atlantic City, the" and the sentence continues in segment 3.

## Reusable rule
Before I loop over a list, I print the first item and check its keys. I also listen to the audio next to the transcript, because the text can look right and still miss words.