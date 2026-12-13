Prompted vs. Unprompted Transcription

I compared two Whisper transcriptions using the same audio file and model.

Unprompted transcription: basic_transcription.txt
Prompted transcription: prompted_transcription.txt
Comparison output: comparison.json

The textual similarity was 70.69%.

The results showed differences in technical terms, names and monetary expressions. The prompt provided domain-specific context, but it did not guarantee better recognition in every sentence.

The similarity score measures textual differences, not actual transcription accuracy. A human reference transcript would be needed to calculate accuracy reliably.


Whisper STT Lab – Proof of Work
1. Lab Goal

The goal was to implement a Speech-to-Text system using OpenAI Whisper API.

The project includes basic transcription, prompted transcription, audio chunking, timestamp extraction and multiple export formats.

2. Project Structure
audio/meeting_sample.mp3: Original audio.
test_whisper.py: Basic transcription.
prompted_transcription.py: Transcription with contextual prompts.
compare_transcriptions.py: Comparison between transcriptions.
chunk_audio.py: Audio chunking.
transcribe_chunks.py: Chunk transcription with timestamps.
export_srt.py: SRT subtitle generation.
output/: Generated results.
3. Execution Evidence

Original audio: meeting_sample.mp3

Duration: 104.34 seconds.

Chunking command:

python -u chunk_audio.py

Result: One audio chunk successfully generated.

Transcription command:

python -u transcribe_chunks.py

Result:

1 chunk processed.
21 timestamped segments generated.
JSON and TXT files successfully exported.
4. Prompt Comparison

The prompted and unprompted transcriptions were compared using Python's SequenceMatcher.

Similarity result: 70.69%.

The comparison showed differences in technical terms, names and monetary expressions.

5. Final Outputs

The following files were generated:

basic_transcription.txt
prompted_transcription.txt
comparison.json
timestamped_transcription.json
timestamped_transcription.txt
transcription.srt
6. Failure and Limitations

During development, several issues occurred:

FFmpeg was initially unavailable through the terminal PATH.
Pydub initially encountered an audioop compatibility issue with Python 3.14.
Some Python files were created empty and needed their code to be saved.
Prompted transcription did not improve every technical term.
The sample audio was only 104.34 seconds long, so chunking produced one segment rather than testing a recording lasting several hours.
7. Reusable Learning

Always verify that Python files contain saved code, test each processing stage independently and preserve intermediate outputs.

For long recordings, calculate each chunk's original time offset before combining timestamps.

8. Conclusion

The Whisper STT implementation successfully transcribed audio, compared prompted and unprompted results, generated timestamped segments and exported TXT, JSON and SRT files.