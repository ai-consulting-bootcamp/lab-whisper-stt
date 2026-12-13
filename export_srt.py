
import json
from pathlib import Path

# Load timestamped transcription
input_file = Path("output/timestamped_transcription.json")

with open(input_file, "r", encoding="utf-8") as file:
    segments = json.load(file)


def format_timestamp(seconds):
    milliseconds = round(seconds * 1000)

    hours = milliseconds // 3600000
    milliseconds %= 3600000

    minutes = milliseconds // 60000
    milliseconds %= 60000

    secs = milliseconds // 1000
    milliseconds %= 1000

    return (
        f"{hours:02}:{minutes:02}:"
        f"{secs:02},{milliseconds:03}"
    )


# Generate SRT
srt_path = Path("output/transcription.srt")

with open(srt_path, "w", encoding="utf-8") as file:

    for index, segment in enumerate(segments, start=1):

        start = format_timestamp(segment["start"])
        end = format_timestamp(segment["end"])

        file.write(f"{index}\n")
        file.write(f"{start} --> {end}\n")
        file.write(f"{segment['text']}\n\n")

print("SRT generated successfully!")
print(f"Saved to: {srt_path}")
print(f"Total subtitles: {len(segments)}")
