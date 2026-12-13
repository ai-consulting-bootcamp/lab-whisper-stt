from pathlib import Path
import difflib
import json

# Load both transcriptions
basic_path = Path("output/basic_transcription.txt")
prompted_path = Path("output/prompted_transcription.txt")

basic = basic_path.read_text(encoding="utf-8")
prompted = prompted_path.read_text(encoding="utf-8")

# Compare text
similarity = difflib.SequenceMatcher(
    None,
    basic.lower(),
    prompted.lower()
).ratio() * 100

# Print comparison
print("WITHOUT PROMPT:")
print(basic)

print("\nWITH PROMPT:")
print(prompted)

print("\nSIMILARITY:")
print(f"{similarity:.2f}%")

# Save comparison
comparison = {
    "without_prompt": basic,
    "with_prompt": prompted,
    "similarity_percentage": round(similarity, 2)
}

Path("output/comparison.json").write_text(
    json.dumps(comparison, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print("\nComparison saved successfully!")

