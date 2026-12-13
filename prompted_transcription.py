
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

audio_path = Path("audio/meeting_sample.mp3")
output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

# Context prompt
prompt = """
This recording discusses international trade, Mexican customs,
customs documentation, import and export procedures.

Technical vocabulary includes:
Pedimentos, customs entry, appraisal sheet, invoice,
freight, tariff duty, tariff number, ad valorem rate,
customs appraisers, Vistas, bottling equipment,
and St. Louis, Missouri.

The conversation concerns commercial invoices and
customs clearance procedures.
"""

print("Starting prompted transcription...", flush=True)

with open(audio_path, "rb") as audio_file:

    transcription = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file,
        prompt=prompt,
        language="en",
        response_format="text"
    )

# Display result
print("\nPROMPTED TRANSCRIPTION:\n")
print(transcription)

# Save result
output_path = output_dir / "prompted_transcription.txt"

output_path.write_text(
    str(transcription),
    encoding="utf-8"
)

print("\nSaved:", output_path)
