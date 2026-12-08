# Day 5 Whisper STT lab

I built a timestamped transcript in [my notebook](day5_whisper_clean.ipynb).
My input was [NY045.mp3](https://dare.wisc.edu/wp-content/uploads/sites/946/2008/11/NY045.mp3).

## Run evidence
I ran whisper-1 on 203.6 seconds of audio in 7 chunks.
The output contains 36 timed segments. The first is:

[00:00:00,000 --> 00:00:14,000] Oh, going to Cuba. I went to Cuba on Prohibition time, too, and I bought a lot of fancy bottles,

## Prompt comparison
I tested the first 30.0 seconds twice. My context prompt was “This is an interview about liquor smuggling in New York.”

Without context: Oh, going to Cuba. I went to Cuba on Prohibition time, too, and I bought a lot of fancy bottles, a little, like one drink in for souvenirs for all my friends. Well, Atlantic City, the ship was stopped. It was all in the newspapers about it, too. The crew had ripped the walls and put all...

With context: Oh, going to Cuba. I went to Cuba on Prohibition time, too. And I bought a lot of fancy bottles, like one drink in for souvenirs for all my friends. Well, Atlantic City, the ship was stopped. It was all in the newspapers about it, too. And the crew had ripped the walls and put all the...

One difference: baseline «too, and»; guided «too. And».

## Outputs
[Text](transcript.txt) · [Subtitles](transcript.srt) · [JSON](transcript.json)

## Failure and reusable rule
My chunking cell initially failed because Python could not find ffprobe. I checked the decoder setup before trying the MP3 again.
For my next lab, I will verify the input path and decoder before calling the API.
