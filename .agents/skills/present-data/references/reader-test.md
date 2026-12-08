# Five-second reader test

The cheapest test that a figure works. Do it with a person who did not make the figure, ideally someone like the
intended reader.

1. Show the image at its real size (on a phone for X) for five seconds, then hide it.
2. Ask: "What was that saying?" Don't prompt, don't explain.
3. Ask: "What number do you remember?" and "Compared with what?"
4. Show it again with no time limit. Ask: "Is anything confusing, or anything you'd doubt?"

**Pass:** their answer to 2 matches the brief's `point` in substance, and 3 names the right number and comparison.
**Fail:** they describe the topic, not the point; name a different number; or miss the comparison. Fix the title or
the accent first; those are the usual causes.

Record it in the brief:

```json
"five_second_test": {"by": "a classmate (PM interest)", "date": "2026-10-19",
                     "said": "a $10 deposit takes 10 days, not 3", "result": "pass"}
```

An agent can run a self-test (shrink the image to about 400 px and read only what is legible), recorded as
`"by": "agent"`. It catches unreadable text but not a misleading title, so the check keeps it as a warning. The maker cannot run the title test on their own figure, because people who know the story assume others see it even when told to ignore what they know (Xiong, van Weelden and Franconeri, IEEE TVCG 26(10), 2020; full text; four lab experiments, N = 17 to 29 each).

## Title check

Before release, rewrite the title in neutral words and confirm the figure alone supports that paraphrase, including its direction: in two online studies (n=104 and n=200, viewing time of 30 seconds or more) recalled main messages followed the title more often than the chart, most viewers still rated a mismatched titled chart impartial, and a title that contradicted the chart lowered rated credibility of the data and the chart as well as the title (Kong, Liu and Karahalios, CHI 2018 doi:10.1145/3173574.3174012 and CHI 2019 doi:10.1145/3290605.3300576; full text).
