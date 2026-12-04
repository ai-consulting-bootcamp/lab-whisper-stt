# Lab M1.07 — Whisper Speech-to-Text Implementation

**Author:** Soma Deb Das  
**Course:** Ironhack — AI Consulting & Integration  
**Date:** 4 December 2026  
**Model:** OpenAI Whisper (`whisper-1`)  
**Status:** Implementation completed and locally validated

---

## 1. Lab Goal and Implementation Artifact

The objective of this lab is to develop an end-to-end speech-to-text implementation using the OpenAI Whisper API.

The implementation supports:

- Audio loading, preparation and analysis.
- Basic speech-to-text transcription.
- Guided and unguided transcription.
- Comparative transcription quality evaluation.
- Audio chunking for longer recordings.
- Segment-level and word-level timestamp extraction.
- Global timestamp reconstruction.
- Multi-format transcription exports.
- Testing with different audio recordings.

### Main Implementation

[whisper_stt.ipynb](whisper_stt.ipynb)

The notebook contains the complete speech-to-text implementation, including Python code, execution results, audio analysis, transcription experiments, WER evaluation, timestamp reconstruction, visualizations, validation checks and six learning reflections.

Supporting output files and screenshots provide additional evidence of successful implementation and technical verification.

### Additional Enhancements

Beyond the core implementation requirements, the following enhancements were included:

- Waveform, Mel spectrogram and Short-Time Fourier Transform (STFT) visualizations.
- Quantitative Word Error Rate (WER) evaluation.
- Verbatim and content-focused transcription comparison.
- Detailed substitution, deletion and insertion analysis.
- Processing time and real-time performance benchmarking.
- Structured preservation of raw API responses.
- Automated chunk, timestamp and export validation.
- Consolidated artifact verification and technical validation reports.

These enhancements support measurable evaluation, reproducibility, traceability and quality assurance.

---

## 2. Input Audio and Source Attribution

Two recordings from the Dictionary of American Regional English (DARE), University of Wisconsin–Madison, were used.

### 2.1 Primary Recording — New York: Smuggling Liquor

**Source:** https://dare.wisc.edu/audio/new-york-smuggling-liquor/

**Local input:** `audio/NY045.mp3`

The recording contains a historical narrative about travelling to Cuba during Prohibition and a ship inspection involving suspected liquor smuggling.

Manual listening identified:

- Regional pronunciation.
- Variations in speaking pace and intonation.
- Intermittent reductions in speech intensity.
- Mild background noise.
- Occasional quieter contributions from another speaker.

These characteristics provide a realistic transcription scenario involving spontaneous storytelling and variable acoustic conditions.

### 2.2 Secondary Recording — Arthur the Rat

**Source:** https://dare.wisc.edu/audio/arthur-the-rat/

**Local input:** `audio/Arthur.mp3`

The recording contains multiple speakers taking turns to recite successive sections of a story.

Manual listening identified:

- Frequent speaker transitions.
- Differences in voice characteristics and pronunciation.
- Variations in speaking pace.
- Intermittent background noise.
- Possible background speech from a child.
- Continuous storytelling across different speakers.

The exact number of speakers was not independently verified.

This recording provides a different transcription scenario involving multiple speakers and frequent speaker transitions.

### 2.3 Audio Properties

| Property | NY045.mp3 | Arthur.mp3 |
|---|---:|---:|
| Duration (seconds) | 203.624 | 228.362 |
| Duration (minutes) | 3.39 | 3.81 |
| File size (MB) | 3.258 | 3.197 |
| Sample rate (Hz) | 44,100 | 44,100 |
| Channels | 2 | 2 |
| Decoded sample depth | 16 bits | 16 bits |
| Average loudness (dBFS) | -21.261 | -14.307 |
| Below API upload limit | Yes | Yes |
| Audio loaded successfully | Yes | Yes |

**Total unique audio duration:** 431.986 seconds, approximately 7.20 minutes.

Arthur the Rat was approximately 12.15% longer and had an average loudness approximately 6.95 dB higher than the primary recording.

Higher average loudness does not necessarily establish superior audio clarity or transcription accuracy.

Source attribution and redistribution considerations are documented in Section 11.

---

## 3. Implementation Workflow and Execution Evidence

### Step 1 — Setting Up the Environment

The development environment was configured to support Whisper API integration and audio processing.

The setup included:

- Python and the OpenAI SDK.
- Pydub for audio processing.
- FFmpeg for audio decoding.
- Environment-based API credential management.
- Numerical analysis and visualization libraries.
- Jupyter notebook execution within Visual Studio Code.

API credentials are loaded from a local `.env` file rather than hardcoded into the notebook.

The implementation uses the `whisper-1` model.

The API client was initialized successfully, and subsequent transcription requests confirmed functional API access.

Dependencies and reproducibility instructions are documented in Section 7.

### Step 2 — Downloading and Preparing Sample Audio

The primary DARE recording was downloaded and loaded successfully.

The implementation verified:

- File accessibility.
- Audio readability.
- Recording duration.
- File size.
- Sample rate.
- Number of channels.
- Decoded sample depth.
- Average loudness.
- Compliance with the API upload-size limit.

The recording was manually reviewed to identify potential speech recognition challenges.

#### Audio Signal Visualization

Three complementary visualizations were generated:

| Visualization | Purpose |
|---|---|
| Waveform | Examine amplitude variations and quieter passages |
| Mel spectrogram | Examine speech-related frequency and energy patterns |
| STFT spectrogram | Examine frequency distribution over time |

The visualizations supported the qualitative observations concerning variations in speech intensity and acoustic characteristics.

**Evidence:**

- [Audio visualization](outputs/audio_visualization.png)

### Step 3 — Basic Transcription Without Chunking

A 30-second excerpt was extracted from the primary recording and transcribed without contextual prompting.

Following successful execution, the experiment was extended to the complete recording.

Both experiments used the same Whisper model and consistent transcription settings.

#### Basic Transcription Results

| Metric | Short excerpt | Full recording |
|---|---:|---:|
| Audio duration (seconds) | 30.000 | 203.624 |
| Generated words | 56 | 452 |
| Processing time (seconds) | 5.340 | 11.359 |
| Real-time factor | 0.178 | 0.056 |
| Processing speed | 5.62x | 17.927x |
| Transcription successful | Yes | Yes |

The initial excerpt demonstrated successful API integration and text extraction.

The full-recording experiment established the unguided baseline for subsequent comparative evaluation.

Both the raw API responses and extracted transcription text were saved separately.

**Evidence:**

- [Basic transcription summary](outputs/basic_transcription_summary.csv)

**Generated artifacts:**

- `outputs/basic_transcription_raw.json`
- `outputs/basic_transcription.txt`
- `outputs/full_unguided_transcription_raw.json`
- `outputs/full_unguided_transcription.txt`

### Step 4 — Transcription With Prompts (Guided Approach)

The complete primary recording was transcribed again using contextual prompting.

The prompt included relevant background information and vocabulary associated with:

- Historical American English.
- Prohibition.
- Travel to Cuba.
- Atlantic City.
- Suspected liquor smuggling.
- Ship inspections.
- Crew members, bottles and souvenirs.

The contextual prompt was designed to support recognition of relevant terminology without providing the complete reference transcript.

The following experimental parameters remained consistent:

| Parameter | Configuration |
|---|---|
| Input recording | NY045.mp3 |
| Model | whisper-1 |
| Language | English |
| Temperature | 0 |
| Response format | JSON |
| Experimental variable | Contextual prompt |

This supported a controlled comparison between guided and unguided transcription.

#### Guided Transcription Results

| Metric | Result |
|---|---:|
| Audio duration (seconds) | 203.624 |
| Generated words | 450 |
| Processing time (seconds) | 11.939 |
| Real-time factor | 0.059 |
| Processing speed | 17.056x |
| Transcription successful | Yes |

The guided response and contextual prompt were preserved for traceability.

**Evidence:**

- [Contextual prompt](outputs/contextual_prompt.txt)

**Generated artifacts:**

- `outputs/full_guided_transcription_raw.json`
- `outputs/full_guided_transcription.txt`

### Step 5 — Transcription Without Prompts (Unguided Approach)

The previously generated full unguided transcription from Step 3 was reused for comparison.

This avoided an unnecessary duplicate API request while maintaining consistent experimental conditions.

#### Performance Comparison

| Metric | Unguided | Guided |
|---|---:|---:|
| Audio duration (seconds) | 203.624 | 203.624 |
| Generated words | 452 | 450 |
| Processing time (seconds) | 11.359 | 11.939 |
| Real-time factor | 0.056 | 0.059 |
| Processing speed | 17.927x | 17.056x |

The guided transcription produced two fewer words and required approximately 0.580 additional seconds.

The processing-time difference represents an observation from individual API requests and does not establish that contextual prompting consistently increases latency.

#### Reference-Based Quality Evaluation

The guided and unguided transcriptions were compared against the human-written DARE reference transcript.

Local reference:

`reference/dare_reference_transcript.txt`

Word Error Rate (WER) was calculated using the `jiwer` library.

WER measures the number of substitutions, deletions and insertions relative to the reference word count.

**WER (%) = (Substitutions + Deletions + Insertions) / Reference words × 100**

#### Text Normalization

Consistent normalization was applied to the reference and generated transcriptions.

The normalization process addressed:

- Case differences.
- Punctuation.
- Speaker annotations.
- Selected regional spelling variations.
- Equivalent monetary representations.
- Whitespace differences.

Speaker annotations were excluded from the WER calculation without removing the associated spoken content.

Two evaluation approaches were implemented:

| Evaluation approach | Description |
|---|---|
| Verbatim | Retains filler words after consistent normalization |
| Content-focused | Excludes selected filler words to emphasize substantive content |

The original reference and raw API responses were preserved independently.

#### Quantitative WER Results

| Evaluation | Unguided WER | Guided WER | Absolute improvement | Relative error reduction |
|---|---:|---:|---:|---:|
| Verbatim | 7.906% | 7.692% | 0.214 pp | 2.703% |
| Content-focused | 6.318% | 6.100% | 0.218 pp | 3.448% |

#### Detailed Error Breakdown

| Evaluation | Approach | Reference words | Hits | Substitutions | Deletions | Insertions | Total errors |
|---|---|---:|---:|---:|---:|---:|---:|
| Verbatim | Unguided | 468 | 438 | 11 | 19 | 7 | 37 |
| Verbatim | Guided | 468 | 438 | 10 | 20 | 6 | 36 |
| Content-focused | Unguided | 459 | 438 | 10 | 11 | 8 | 29 |
| Content-focused | Guided | 459 | 438 | 9 | 12 | 7 | 28 |

#### Comparative Findings

Contextual prompting reduced the total edit count by one in both evaluation approaches.

The number of correctly matched words remained unchanged at 438.

The guided approach reduced substitutions and insertions but increased deletions by one.

The content-focused evaluation produced lower WER values because selected filler words were excluded.

These findings demonstrate a modest improvement associated with contextual prompting for the evaluated recording.

However:

- The improvement is specific to the tested recording.
- WER is influenced by normalization choices.
- The prompt was informed by prior listening and transcription observations.
- The experiment does not constitute independent, held-out model evaluation.
- The results cannot be generalized to all audio inputs.

**Evidence:**

- [Detailed WER results](outputs/wer_results.csv)
- [WER comparison](outputs/wer_comparison.csv)
- [WER comparison visualization](outputs/wer_comparison.png)

### Step 6 — Implementing Audio Chunking

The primary recording was divided into independently processable WAV chunks.

A reusable audio-splitting function was implemented using Pydub.

A target chunk duration of 60 seconds was selected to demonstrate the chunking workflow.

Although the original recording was already below the API upload-size limit, the experiment demonstrates an approach applicable to longer audio recordings.

#### Chunk Metadata

| Chunk | Start (seconds) | End (seconds) | Duration (seconds) |
|---|---:|---:|---:|
| 1 | 0.000 | 60.000 | 60.000 |
| 2 | 60.000 | 120.000 | 60.000 |
| 3 | 120.000 | 180.000 | 60.000 |
| 4 | 180.000 | 203.624 | 23.624 |
| **Total** | | | **203.624** |

#### Chunk Validation

Eight automated checks were implemented to verify:

1. Expected number of chunks.
2. Existence of all chunk files.
3. Audio readability.
4. Total duration consistency.
5. Contiguous chunk offsets.
6. Compliance with the API upload-size limit.
7. Preservation of audio properties.
8. Correct chunk boundaries.

**Validation result: 8/8 checks passed.**

The complete original recording duration was preserved across the four chunks.

Fixed-duration chunking may interrupt words or sentences at chunk boundaries. This limitation is documented in Section 6.

**Evidence:**

- [Chunk metadata](outputs/chunk_metadata.csv)
- [Chunk validation](outputs/chunk_validation.json)

### Step 7 — Transcribing Chunks With Timestamps

Each audio chunk was independently transcribed using Whisper.

The verbose JSON response format was selected to extract:

- Segment-level timestamps.
- Word-level timestamps.

The raw API responses were preserved before timestamp reconstruction.

#### Global Timestamp Reconstruction

Each chunk produces timestamps relative to its own starting point.

To reconstruct the complete recording timeline, the corresponding chunk offset was added to every local timestamp.

**Global timestamp = Local timestamp + Chunk offset**

The applied chunk offsets were:

| Chunk | Offset (seconds) |
|---|---:|
| 1 | 0 |
| 2 | 60 |
| 3 | 120 |
| 4 | 180 |

The reconstructed segments and words were combined into chronologically ordered outputs.

#### Segment Distribution

| Chunk | Speech segments |
|---|---:|
| 1 | 11 |
| 2 | 9 |
| 3 | 9 |
| 4 | 4 |
| **Total** | **33** |

#### Timestamp Reconstruction Results

| Metric | Result |
|---|---:|
| Total audio chunks | 4 |
| Timestamped speech segments | 33 |
| Word-level timestamp records | 450 |
| First global timestamp | 0.000 seconds |
| Last global timestamp | 202.140 seconds |
| Original recording duration | 203.624 seconds |
| Segment-level validation | 5/5 |
| Word-level validation | 5/5 |
| Overlapping segment intervals | 0 |
| Overlapping word intervals | 0 |

#### Timestamp Validation

The segment-level and word-level checks verified:

- Correct interval ordering.
- Chronological consistency.
- Compliance with recording duration boundaries.
- Correct global start-time offsets.
- Correct global end-time offsets.

Adjacent intervals were also checked for overlaps.

**Validation result: 10/10 checks passed.**

No overlapping segment or word intervals were detected.

The final recognized timestamp was 1.484 seconds before the end of the original recording.

This difference may reflect trailing silence or unrecognized audio. Its cause was not independently established.

The validation checks establish structural timestamp consistency but do not independently establish exact acoustic alignment.

**Evidence:**

- [Timestamp validation](outputs/timestamp_validation.json)

**Generated artifacts:**

- `outputs/chunk_transcriptions_raw.json`
- `outputs/combined_chunk_transcription.txt`
- `outputs/segment_timestamps.csv`
- `outputs/word_timestamps.csv`

### Step 8 — Exporting Transcriptions With Timestamps

The reconstructed transcription was exported into three formats.

A reusable timestamp-formatting function was implemented to support human-readable timestamps and subtitle-compatible formatting.

#### Export Formats

| Format | Purpose |
|---|---|
| TXT | Human-readable timestamped transcription |
| SRT | Subtitle generation and audiovisual integration |
| JSON | Structured downstream processing and application integration |

#### Export Results

| Format | Speech segments | File size (KB) |
|---|---:|---:|
| TXT | 33 | 3.576 |
| SRT | 33 | 3.328 |
| JSON | 33 | 132.847 |

The structured JSON export additionally contains 450 word-level timestamp records and recording metadata.

#### Export Validation

Thirteen automated checks were implemented to verify file availability, readability, timestamp formatting, record consistency and agreement with the reconstructed transcription.

**Validation result: 13/13 checks passed.**

All three export formats were successfully generated and structurally validated.

**Evidence:**

- [Export summary](outputs/export_summary.csv)
- [Export validation](outputs/export_validation.json)

**Final generated outputs:**

- `outputs/timestamped_transcription.txt`
- `outputs/timestamped_transcription.srt`
- `outputs/timestamped_transcription.json`

---

## 4. Additional Audio Test — Arthur the Rat

The existing Whisper configuration was applied to a second DARE recording without contextual prompting.

The purpose of this test was to demonstrate that the implementation could successfully process a different audio input without modifying the core transcription workflow.

The recording introduced frequent speaker transitions and intermittent background speech.

### Comparative Performance Results

| Metric | NY045.mp3 | Arthur.mp3 |
|---|---:|---:|
| Audio duration (seconds) | 203.624 | 228.362 |
| Generated words | 452 | 591 |
| Processing time (seconds) | 11.359 | 11.068 |
| Real-time factor | 0.056 | 0.048 |
| Processing speed | 17.927x | 20.633x |
| Transcription successful | Yes | Yes |

The second recording achieved approximately 15.1% higher processing speed relative to real time.

Despite its longer duration, the second recording required slightly less processing time in the observed experiment.

The difference cannot be attributed to audio characteristics alone because the comparison is based on individual API requests.

The API reported 229 seconds of usage for Arthur the Rat, compared with the locally measured duration of 228.362 seconds.

### Qualitative Evaluation

The generated transcription maintained overall narrative continuity despite frequent speaker transitions.

Several contextually unusual phrases were identified, suggesting potential recognition errors.

Individual speaker contributions were not explicitly attributed.

A quantitative WER evaluation was not conducted for the second recording. Consequently, its transcription accuracy was not independently established.

### Additional Test Conclusion

The second audio test demonstrates that the existing implementation can process recordings with different speech characteristics and speaker configurations.

However, successful transcription does not eliminate the need for accuracy evaluation or speaker identification where required by the business use case.

**Evidence:**

- [Multiple-audio performance summary](outputs/multiple_audio_test_summary.csv)

**Generated artifacts:**

- `outputs/arthur_transcription_raw.json`
- `outputs/arthur_transcription.txt`

---

## 5. Final Output and Quality Assurance

### 5.1 Implementation Summary

| Implementation metric | Result |
|---|---:|
| Official implementation steps completed | 8/8 |
| Different audio recordings tested | 2 |
| Total unique audio duration (seconds) | 431.986 |
| Audio chunks processed | 4 |
| Timestamped speech segments | 33 |
| Word-level timestamp records | 450 |
| Timestamped export formats | 3 |
| Expected implementation artifacts verified | 27/27 |
| Technical validation checks passed | 31/31 |
| Final verification reports saved | 2 |
| Learning reflection questions addressed | 6 |

### 5.2 Artifact Verification

All 27 expected implementation artifacts were verified as available and non-empty.

The verification covered the following stages:

| Implementation stage | Verified artifacts |
|---|---:|
| Step 2 — Audio preparation | 1 |
| Step 3 — Basic transcription | 5 |
| Step 4 — Guided transcription | 3 |
| Step 5 — Comparative evaluation | 3 |
| Step 6 — Audio chunking | 2 |
| Step 7 — Timestamp reconstruction | 5 |
| Step 8 — Multi-format exports | 5 |
| Additional audio test | 3 |
| **Total** | **27** |

Two additional consolidated verification reports were subsequently saved.

**Total verified output files: 29.**

The artifact verification establishes file availability and non-empty content. More detailed structural validation was performed separately.

### 5.3 Technical Validation

| Validation group | Checks | Passed | Failed |
|---|---:|---:|---:|
| Audio chunking | 8 | 8 | 0 |
| Segment-level timestamps | 5 | 5 | 0 |
| Word-level timestamps | 5 | 5 | 0 |
| Multi-format exports | 13 | 13 | 0 |
| **Total** | **31** | **31** | **0** |

Both segment-level and word-level timestamp overlap counts were zero.

These results represent internal technical acceptance criteria and are separate from Ironhack's official grading rubric.

### 5.4 Consolidated Evidence

- [Final artifact verification](outputs/final_artifact_verification.csv)
- [Final technical validation summary](outputs/final_validation_summary.csv)
- [Audio visualization](outputs/audio_visualization.png)
- [WER comparison visualization](outputs/wer_comparison.png)
- [Multiple-audio performance summary](outputs/multiple_audio_test_summary.csv)
- [Export summary](outputs/export_summary.csv)

### Final Transcription Deliverables

- [Timestamped transcription — TXT](outputs/timestamped_transcription.txt)
- [Subtitle export — SRT](outputs/timestamped_transcription.srt)
- [Structured transcription — JSON](outputs/timestamped_transcription.json)
- [Combined chunk transcription](outputs/combined_chunk_transcription.txt)
- [Segment-level timestamps](outputs/segment_timestamps.csv)
- [Word-level timestamps](outputs/word_timestamps.csv)

### Transcription Experiment Evidence

- [Basic transcription](outputs/basic_transcription.txt)
- [Full unguided transcription](outputs/full_unguided_transcription.txt)
- [Full guided transcription](outputs/full_guided_transcription.txt)
- [Arthur the Rat transcription](outputs/arthur_transcription.txt)

### Supporting Evidence Directories

- [Complete generated output artifacts](outputs/)
- [Implementation and validation screenshots](screenshots/)
### 5.5 Screenshot Evidence

A total of 38 screenshots were captured throughout the implementation and validation process.

All screenshots retain their original filenames and are stored locally in the `screenshots/` directory.

They provide supporting evidence of:

- Audio preparation and analysis.
- Successful transcription experiments.
- Guided and unguided comparison.
- Word Error Rate evaluation.
- Audio chunk creation.
- Timestamp reconstruction.
- Multi-format exports.
- Additional audio testing.
- Final artifact verification.
- Technical validation results.

Screenshots are subject to credential security and source-content review before public redistribution.

---

## 6. Observed Limitations and Lessons Learned

### 6.1 Transcription Accuracy

Reference-based evaluation identified substitutions, deletions and insertions in both guided and unguided transcriptions.

Contextual prompting produced a modest improvement but did not eliminate recognition errors.

Several contextually unusual phrases were also identified in the secondary transcription. These potential errors were not independently verified against a reference transcript.

This demonstrates the importance of evaluating generated content rather than relying solely on successful API execution.

### 6.2 Speaker Identification

The selected `whisper-1` implementation does not provide dedicated speaker diarization.

Although the recordings were successfully transcribed, individual speaker contributions were not explicitly attributed.

This limitation is particularly relevant to meeting transcription, interviews and customer conversations involving multiple participants.

### 6.3 Fixed-Duration Audio Chunking

Fixed-duration chunking may interrupt words or sentences at chunk boundaries.

The implementation verifies temporal continuity and offset accuracy.

However, it does not independently establish that recognition quality is unaffected by chunk boundaries.

Potential future improvements include silence-aware chunking, overlapping chunks and boundary reconciliation.

These improvements were not implemented because they were outside the core lab requirements.

### 6.4 Experimental Scope

The guided and unguided comparison was performed using one reference-annotated recording.

The contextual prompt was informed by prior listening and transcription observations.

The results therefore represent an exploratory comparison rather than independent, held-out model evaluation.

Processing-time measurements were also based on individual requests and may vary across subsequent executions.

### 6.5 Reusable Rule for Future Labs

Validate inputs before making API requests, preserve raw responses, change one experimental variable at a time and evaluate generated outputs against measurable acceptance criteria.

Successful API execution does not necessarily establish output accuracy.

A reliable AI implementation requires both functional validation and quality evaluation.

---

## 7. Execution Environment and Reproducibility

### 7.1 Tested Environment

| Component | Configuration |
|---|---|
| Operating system | macOS |
| Development environment | Visual Studio Code |
| Python | 3.11.18 |
| Conda environment | bootcamp-env |
| FFmpeg | 9.1 |
| API provider | OpenAI |
| Transcription model | whisper-1 |

### 7.2 Python Dependencies

Python package versions are documented in [requirements.txt](requirements.txt).

| Package | Version | Purpose |
|---|---|---|
| openai | 3.63.0 | Whisper API integration |
| pydub | 0.25.1 | Audio processing and chunking |
| python-dotenv | 1.2.4 | Environment-based credential management |
| numpy | 2.4.6 | Numerical audio processing |
| pandas | 3.1.0 | Evaluation and validation tables |
| matplotlib | 3.11.2 | Data visualization |
| librosa | 0.11.0 | Audio feature analysis |
| jiwer | 4.0.0 | Word Error Rate evaluation |
| ipykernel | 7.3.0 | Notebook execution |

Dependency consistency was verified using:

`python -m pip check`

Result:

`No broken requirements found.`

FFmpeg is an external system dependency and must be installed separately.

### 7.3 Setup and Execution Instructions

1. Clone the repository and open its project directory.
2. Create and activate a compatible Python environment.
3. Install Python dependencies using `python -m pip install -r requirements.txt`.
4. Install FFmpeg. On macOS with Homebrew, use `brew install ffmpeg`.
5. Copy `.env.example` to `.env`.
6. Configure a valid OpenAI API key locally.
7. Obtain the two audio recordings from the attributed DARE source pages.
8. Save the recordings locally as `audio/NY045.mp3` and `audio/Arthur.mp3`.
9. Obtain the primary recording's reference transcript from DARE and save it locally as `reference/dare_reference_transcript.txt`.
10. Open `whisper_stt.ipynb` in Visual Studio Code.
11. Select the configured Python kernel.
12. Execute the notebook sequentially, reviewing existing results before repeating paid API requests.

Executing transcription cells requires API access and may incur charges.

Existing saved outputs can be reviewed without making additional API requests.

The implementation was validated in the existing development environment. Installation and execution in a completely fresh environment have not been independently tested.

---

## 8. Learning Reflection and Business Application

### 8.1 Learning Reflections

All six official learning reflection topics are addressed in the implementation notebook:

| Reflection topic | Learning outcome |
|---|---|
| Speech-to-text | Understand audio representations and speech recognition |
| Contextual prompting | Evaluate the effect of relevant vocabulary and background information |
| Chunking | Process larger recordings through independently manageable segments |
| Timestamps | Associate recognized speech with its position in the original recording |
| API usage | Apply secure credentials, input validation, traceability and cost awareness |
| Error handling | Recognize transcription limitations and potential processing challenges |

### 8.2 Business Applications

The implementation demonstrates practical applications of speech-to-text technology for:

- Automated meeting transcription.
- Interview documentation.
- Customer conversation analysis.
- Searchable audio archives.
- Subtitle generation.
- Knowledge management.
- Structured integration with downstream AI applications.

### 8.3 AI Consulting and Project Management Perspective

| AI implementation dimension | Practical application in this lab |
|---|---|
| Proof of concept | Initial 30-second transcription |
| Requirements definition | Eight official implementation steps |
| Controlled experimentation | Guided versus unguided transcription |
| Quality assurance | Reference-based WER evaluation |
| Performance benchmarking | Processing time and real-time factor |
| Scalability | Audio chunking |
| Data integration | Global timestamp reconstruction |
| Interoperability | TXT, SRT and JSON exports |
| Functional testing | Additional audio recording |
| Risk management | Recognition errors and speaker attribution limitations |
| Acceptance criteria | Automated technical validation |
| Traceability | Raw API responses and documented evidence |
| Governance | Source attribution and credential security |

The lab demonstrates that managing an AI implementation requires more than integrating a model or API.

It requires defining measurable objectives, evaluating output quality, validating technical behaviour, documenting limitations and ensuring responsible implementation.

---

## 9. Final CFU Check

| Required item | Implementation evidence |
|---|---|
| Lab goal and changed artifact | Section 1 — Whisper implementation notebook |
| One input or run and its evidence | Sections 2–4 — DARE recordings and measured transcription experiments |
| Final output | Sections 3 and 5 — TXT, SRT, JSON exports and validation reports |
| One failure, limitation or unanswered question | Section 6 — Recognition errors and speaker identification limitations |
| One reusable rule | Section 6 — Input validation, controlled experimentation and measurable acceptance criteria |

All five mandatory CFU items have been addressed.

---

## 10. Internal Rubric Assessment

The implementation was reviewed against Ironhack's original 21-criterion grading rubric.

### 10.1 Learning Objectives

| # | Criterion | Implementation evidence | Internal status |
|---|---|---|---|
| 1 | Set up OpenAI Whisper API access | Client initialization and successful API requests | Addressed |
| 2 | Transcribe audio files using Whisper | Two different recordings successfully processed | Addressed |
| 3 | Implement audio chunking for long recordings | Four WAV chunks and eight validation checks | Addressed |
| 4 | Extract timestamps from transcriptions | 33 segments and 450 timestamped words | Addressed |
| 5 | Use prompts to guide transcription | Contextual prompt and guided API response | Addressed |
| 6 | Transcribe without prompts | Short excerpt and complete recordings | Addressed |
| 7 | Compare prompted and unprompted transcriptions | WER, error analysis and performance comparison | Addressed |
| 8 | Export timestamped transcriptions in multiple formats — optional advanced objective | TXT, SRT and JSON exports | Addressed |

### 10.2 Success Criteria

| # | Criterion | Implementation evidence | Internal status |
|---|---|---|---|
| 9 | Successfully transcribe audio files | Both DARE recordings processed | Addressed |
| 10 | Implement chunking for long recordings | Complete audio duration preserved across four chunks | Addressed |
| 11 | Extract and format timestamps | Global timestamp reconstruction and formatting | Addressed |
| 12 | Compare prompted versus unprompted results | Verbatim and content-focused WER evaluation | Addressed |
| 13 | Export transcriptions in readable format | Three export formats and thirteen validation checks | Addressed |

### 10.3 Implementation Steps

| # | Official lab step | Implementation evidence | Internal status |
|---|---|---|---|
| 14 | Setting Up the Environment | Dependencies, FFmpeg and API configuration | Addressed |
| 15 | Downloading Sample Meeting Audio | DARE audio, properties and analysis | Addressed |
| 16 | Basic Transcription Without Chunking | 30-second excerpt and full recording | Addressed |
| 17 | Transcription With Prompts | Contextual prompt and guided transcription | Addressed |
| 18 | Transcription Without Prompts | Unguided baseline and comparative evaluation | Addressed |
| 19 | Implementing Audio Chunking | Four chunks and eight validation checks | Addressed |
| 20 | Transcribing Chunks With Timestamps | Global timestamps and ten validation checks | Addressed |
| 21 | Exporting With Timestamps | TXT, SRT and JSON with thirteen validation checks | Addressed |

### 10.4 Internal Assessment Summary

| Category | Criteria | Evidence-supported |
|---|---:|---:|
| Learning objectives | 8 | 8 |
| Success criteria | 5 | 5 |
| Implementation steps | 8 | 8 |
| **Total** | **21** | **21** |

All 21 criteria are supported by the locally completed implementation and recorded experimental results.

Additional verification confirmed:

- 27/27 expected implementation artifacts available and non-empty.
- 31/31 technical validation checks passed.
- Zero overlapping timestamp intervals.
- Two different audio recordings successfully processed.
- Three timestamped transcription export formats.
- Six learning reflection questions addressed.
- Two consolidated verification reports saved.

This is an internal pre-submission assessment, not an official Ironhack reviewer grade.

Final grading remains subject to reviewer assessment and the evidence available in the submitted repository.

---

## 11. Responsible AI, Data Governance and Security

### 11.1 Data Provenance and Intellectual Property

Both audio recordings were obtained from the publicly accessible Dictionary of American Regional English (DARE) collection at the University of Wisconsin–Madison.

The original source URLs have been documented to ensure data provenance, attribution and reproducibility.

Public accessibility does not automatically establish permission for unrestricted redistribution.

Explicit redistribution permissions for the selected recordings could not be independently verified.

The original recordings and reference transcript are retained locally pending clarification of applicable usage rights.

Generated transcriptions, embedded notebook audio and screenshots containing source material also require consideration before public redistribution.

### 11.2 API Credential Security

The implementation loads API credentials from a local `.env` file instead of hardcoding them into the notebook.

The `.gitignore` configuration excludes sensitive environment files from version control.

A `.env.example` template supports reproducibility without disclosing actual credentials.

#### Credential Security Verification

The following security checks were completed:

| Security check | Result |
|---|---|
| Correct project repository verified | Passed |
| Correct GitHub remote verified | Passed |
| Active Git branch verified | Passed |
| `.env` excluded by `.gitignore` | Passed |
| `.env` not tracked by Git | Passed |
| `.env.example` contains placeholder only | Passed |
| Project files scanned for API key patterns | 34 |
| Matching API key patterns detected | 0 |

The credential scan was pattern-based and does not constitute an exhaustive security audit.

### 11.3 Responsible AI Evaluation

Transcription quality was evaluated using reference-based Word Error Rate rather than assuming that successful API execution guarantees accuracy.

Observed recognition errors, speaker identification limitations and experimental constraints were explicitly documented.

Technical validation checks establish structural and functional consistency but do not guarantee perfect transcription accuracy.

Performance improvements and accuracy findings were reported within the scope of the actual experiments rather than generalized beyond the available evidence.

### 11.4 Governance Takeaway

An AI solution must be assessed not only for technical functionality but also for data provenance, usage rights, information security, output reliability and responsible deployment.

These considerations are particularly relevant to enterprise AI implementations involving confidential meetings, customer conversations, personal data and intellectual property.

---

## 12. Final Conclusion

All eight official implementation steps of Lab M1.07 were completed, including the additional audio test and six learning reflections.

Two different DARE recordings with a combined unique audio duration of 431.986 seconds were successfully transcribed using Whisper.

Contextual prompting reduced verbatim WER from 7.906% to 7.692% and content-focused WER from 6.318% to 6.100%.

Four audio chunks were independently processed, producing 33 timestamped speech segments and 450 word-level timestamp records.

The reconstructed transcription was successfully exported in TXT, SRT and JSON formats.

Final local verification confirmed:

- 27/27 expected implementation artifacts available and non-empty.
- 31/31 technical validation checks passed.
- Zero overlapping timestamp intervals.
- 29 verified output files, including consolidated verification reports.
- 38 supporting screenshots.
- 34 project files scanned for API key patterns, with zero matches.
- 21/21 official rubric criteria supported by the internal implementation assessment.

The implementation demonstrates an end-to-end speech-to-text workflow incorporating audio preparation, contextual prompting, quality evaluation, scalability, timestamp reconstruction and multi-format delivery.

Remaining limitations include transcription errors, potential speech interruption at chunk boundaries, absence of dedicated speaker diarization and the limited scope of the comparative evaluation.

The lab reinforces the importance of controlled experimentation, measurable acceptance criteria, traceability, secure implementation and responsible AI evaluation.

**Final implementation status: Completed and locally validated.**