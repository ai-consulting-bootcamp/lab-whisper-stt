# Lab Proof – M1.07 Whisper STT Implementation

**Author:** Isata Dionne Koroma
**Programme:** Ironhack AI Consulting & Integration
**Date:** 31 December 2026

## 1. Lab Goal and Artifact Changed

The goal was to implement an AI-powered speech-to-text
workflow using the OpenAI Whisper API.

I implemented guided and unguided transcription,
audio chunking, timestamp alignment and multiple
export formats.

Implementation files:

- [Basic transcription](basic_transcription.py)
- [Guided transcription](guided_transcription.py)
- [Audio chunking](audio_chunking.py)
- [Timestamped transcription](timestamped_transcription.py)
- [Export workflow](export_transcription.py)
- [Healthcare transcription test](tests/healthcare_transcription_test.py)
- [Dependencies](requirements.txt)
- [Environment template](.env.example)
- [Technical documentation](README.md)

## 2. Input, Run and Evidence

### Original transcription experiment

Input: audio/TX048clip.mp3

Audio duration: approximately 104.34 seconds.

Commands:

```bash
python basic_transcription.py
python guided_transcription.py
python audio_chunking.py
python timestamped_transcription.py
python export_transcription.py
```

Observed results:

- Four audio chunks generated.
- Guided and unguided transcriptions compared.
- Nineteen timestamped segments generated.
- TXT, SRT and JSON exports created.

### Synthetic healthcare test

Input: audio/healthcare_test.wav

The recording was generated locally using
Text-to-Speech (TTS).

Reference:

"The patient is scheduled for a total hip replacement.
The surgical team has completed the preoperative
safety checklist."

Command:

```bash
python tests/healthcare_transcription_test.py
```

Observed result:

```text
Exact match: True
```

Evidence:

[Healthcare test result](outputs/healthcare_test_result.json)

No real patient information was used.

## 3. Final Output

The original experiment generated the following
local output files:

- outputs/final_transcription.txt
- outputs/final_transcription.srt
- outputs/final_transcription.json

All three files contained 19 segments.

JSON syntax validation passed.

The synthetic healthcare test achieved a normalized
exact match and a Word Error Rate of 0% for this
individual recording.

The original third-party recording and its derived
transcripts are retained locally because redistribution
permission has not been confirmed.

Reproduction instructions are documented in the
[README](README.md).

## 4. Failure, Limitation and Error Handling

### Technical failure

FFmpeg and FFprobe were initially unavailable
on the Intel-based MacBook.

I resolved this by installing FFmpeg in a separate
Conda environment called whisper-tools and configuring
the terminal PATH.

### Negative testing

Missing audio file:

```text
Error: Test audio file not found.
```

Invalid audio content:

```text
Invalid WAV file: file does not start with RIFF id
```

Both invalid inputs were rejected before API submission.

### Limitation

Context prompting did not eliminate all transcription
errors in the original experiment.

The successful synthetic healthcare test does not
establish general clinical transcription accuracy.

Human verification remains necessary.

## 5. Reusable Rule for the Next Lab

Always verify the working environment, Python version,
dependencies and input data before implementation.

Validate inputs before API requests and validate
outputs before further processing.

Test both successful and unsuccessful scenarios.

Protect API credentials and confidential data.

Document commands, results, limitations and
troubleshooting steps to support reproducibility.

## 6. Post-Submission Improvement Evidence

Following the initial submission through Pull Request #51,
I addressed all six technical improvement areas identified
in the automated Ironhack feedback.

### 6.1 Implementation Improvements

| Lab step | Improvement                                                      |
| -------- | ---------------------------------------------------------------- |
| Step 3   | Configurable basic transcription and offline response validation |
| Step 4   | Configurable prompts and mock API testing                        |
| Step 5   | Reproducible transcription comparison and Word Error Rate        |
| Step 6   | Configurable chunk duration and full audio coverage validation   |
| Step 7   | Cross-record metadata validation and global timestamp alignment  |
| Step 8   | Synthetic export evidence and automated cross-format testing     |

### 6.2 Automated Test Evidence

Command:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Observed result:

```text
Ran 80 tests in 0.135s

OK
```

| Test module               | Tests passed |
| ------------------------- | -----------: |
| Basic transcription       |            7 |
| Guided transcription      |            6 |
| Transcription comparison  |           10 |
| Audio chunking            |           12 |
| Timestamped transcription |           18 |
| Export transcription      |           27 |
| Total                     |           80 |

All 80 automated tests passed.

Supporting test files:

- [Basic transcription tests](tests/test_basic_transcription.py)
- [Guided transcription tests](tests/test_guided_transcription.py)
- [Comparison tests](tests/test_compare_transcriptions.py)
- [Audio chunking tests](tests/test_audio_chunking.py)
- [Timestamped transcription tests](tests/test_timestamped_transcription.py)
- [Export transcription tests](tests/test_export_transcription.py)

### 6.3 Reproducible Synthetic Evidence

Synthetic transcription comparison:

- [Reference text](tests/fixtures/reference.txt)
- [Unguided text](tests/fixtures/unguided.txt)
- [Guided text](tests/fixtures/guided.txt)
- [Comparison report](tests/fixtures/comparison_report.json)

Observed synthetic Word Error Rate:

- Unguided: 14.29%.
- Guided: 0.00%.

These results demonstrate the comparison algorithm
using manually constructed test data.

They do not represent measured Whisper accuracy.

Synthetic export evidence:

- [Input segments](tests/fixtures/synthetic_segments.json)
- [TXT output](tests/fixtures/exports/final_transcription.txt)
- [SRT output](tests/fixtures/exports/final_transcription.srt)
- [JSON output](tests/fixtures/exports/final_transcription.json)

All three export formats were generated successfully.

Manual inspection and automated tests confirmed
consistent transcription content and timestamp formatting.

### 6.4 Environment and Regression Verification

Environment:

- Conda: ai-consulting
- Python: 3.11.13
- FFmpeg: 9.1
- FFprobe: 9.1

Verification commands:

```bash
python -m py_compile *.py tests/*.py
python -m pip check
```

Results:

- Python syntax verification passed.
- No broken requirements found.
- All 80 automated tests passed.
- No additional dependencies were required
  during this improvement iteration.
- No live API calls were required
  for the automated test suite.

### 6.5 Security and Data Protection

API credentials remain in the local environment file.

Original audio recordings, generated audio chunks
and restricted audio-derived transcripts are excluded
from the repository.

Only synthetic test evidence is intended for publication.

No real patient information is included
in the synthetic healthcare examples.

Final staged-file security verification
will be performed before committing the improvements.

### 6.6 Remaining Limitations

The automated tests verify software functionality
under controlled testing conditions.

They do not establish clinical validity
or general speech recognition accuracy.

Live API verification of the refactored
end-to-end transcription workflow remains pending.

Clinical deployment would require further validation,
appropriate data governance and human verification.

### 6.7 Reusable Rules for Future Labs

- Verify the working environment before implementation.
- Make input paths and parameters configurable.
- Separate reusable functions from script execution.
- Validate inputs before making API requests.
- Validate AI-generated outputs before further processing.
- Use mock API responses for offline testing.
- Include positive and negative test cases.
- Use synthetic fixtures for reproducible evidence.
- Protect existing files against accidental overwriting.
- Run regression tests after refactoring.
- Verify staged files before committing.
- Document actual results and remaining limitations.

These practices support reliable, maintainable
and responsible AI integration.

Further implementation details are documented
in [README.md](README.md), Section 17.
