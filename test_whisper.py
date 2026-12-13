
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load API key
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# Audio path
audio_path = Path("audio/meeting_sample.mp3")

# Create output folder
Path("output").mkdir(exist_ok=True)

# Transcribe audio
print("Starting Whisper transcription...")

with open(audio_path, "rb") as audio_file:

    transcription = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file,
        response_format="text"
    )

# Display transcription
print("\nTRANSCRIPTION:")
print(transcription)

# Save transcription
with open(
    "output/basic_transcription.txt",
    "w",
    encoding="utf-8"
) as output_file:

    output_file.write(transcription)

print("\nTranscription saved successfully!")
