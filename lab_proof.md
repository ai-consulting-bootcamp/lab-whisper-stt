### Background Story

The client has recorded important business meetings and needs them transcribed. The requirements are:
Accurate transcription - Must capture all spoken content
Timestamps - Need to know when each part was said
Long recordings - Some meetings are 2+ hours long
Context awareness - Technical terms and names should be correct
Searchable format - Easy to search through transcripts

### Solution to implement

Load audio files & Transcribe them using Whisper
Use prompts to guide transcription & to improve accuracy for technical content
Implement audio chunking for long recordings
Extract timestamps from transcriptions
Add Add timestamps to the chunk results.

### Steps & learnings

Set up the environment: install packages, Set up OpenAI Whisper API access, # Set up OpenAI client and directories for storing recordings were created (recordings & results).

Downloading Sample Meeting Audio: verified and saved inside the recordings folder.

Set the audio file path & Extract a 30-second clip to test basic transcription works:
Opening the file with 'rb' (read binary) is the format the API expects.
response_format="verbose_json": it returns more than plain text. You also get the detected language, the duration, and segments with timestamps, which will be used in the timestamps step later.
The 30 second clip test returns a transcription text that matches what you hear in the clip from Step 2. The language is detected correctly. The duration is correct.

Transcription without and with Prompts to improve accuracy: both transcrptions worked correctly, and and were saved inside folder results, together with a comparisson file. The conclusion and learning was that adding context prompt gave a small improvement on this recording. Prompts help most when they contain the specific names and rare words in the audio. For more details on this please read 

Audio Chunking:
audio[i:i+chunk_size] cuts out each piece. The last chunk is usually shorter, which is fine. Each chunk is saved as its own .wav file in the Chunks folder. Printed the chunks with duration and listen to a couple to ensure they work

Transcribing Chunks with Timestamps:
learning: adding the offset. Whisper's timestamps for each chunk start at 0:00. Without a correction, chunk 2's first sentence would show 0:00 instead of 0:30. Adding offset = i * chunk_duration moves every timestamp to its real position in the full recording. Saved the output onto transcription_chunked.md
Learning: fmt() turns seconds into mm:ss, so 95.3 becomes 01:35. The loop prints every segment with its real time, and the Markdown file uses the same format so you can find any part of the audio quickly.

Exporting with Timestamps: aall worked fine, and added a checkpoint that checks:
TXT: the header and timestamped lines display correctly.
SRT: the number of --> arrows equals the number of segments, which means every subtitle was written.
JSON: json.load() only succeeds if the file is valid JSON. If it loads, it's readable.

