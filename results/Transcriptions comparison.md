### Comparison of both transcripts, with and without prompt.

The two transcripts are almost identical: the same 31-second... actually the whole story, with 5 differences. The prompt fixed one clear error, but it caused one small new error and removed some commas.

## Where they differ

#	Without prompt	With prompt	Better
1	"shot it right about the face. Marked."	"shouted right about the face. March."	✅ With prompt
2	"the scouts came back"	"the scouts come back"	✅ Without prompt
3	"Come on, get in line."	"Come on. Get in line."	Tie (punctuation)
4	"said the old rat, you can't wait…"	"said the old rat. You can't wait…"	Without, slightly (it's one sentence)
5	More commas ("Once upon a time, there…", "One fine day, his…", "as usual, but…", "gave way, and…", 4 more)	Those commas are missing	Without prompt (more natural punctuation)

## Errors both versions share

The prompt didn't fix these, because they come from hard-to-hear speech rather than unknown vocabulary:

"He'd always shake making a choice" and "the name of the shaker": almost certainly shirk and shirker, because both transcripts spell "shirker" correctly in the last sentence.
"city leader": probably "said their leader".
"Come new fallen in": probably "Come now, fall in".
"you can't wait for you": probably "we can't wait for you".
"an old-fashioned art farm" and "move aboard" (probably "a board"): mishearings from the multi-speaker audio.


## Conclusion

The prompt helped with meaning: it corrected the worst error ("shot it… Marked" → "shouted… March").
The prompt changed the style: your prompt is written in long sentences with few commas, and Whisper copies the style of the prompt, so the output has fewer commas.
The prompt can't fix unclear audio: most remaining errors are in both versions. To fix words like shirker, put them in the prompt directly, e.g. add "Arthur, the shirker, wouldn't say yes or no." Whisper responds better to the actual words it should expect than to background information.

The conclusion and the learning from the comparison is that adding context prompt gave a small improvement on this recording. Prompts help most when they contain the specific names and rare words in the audio. For more details, please read the transcriptions comparison.md 