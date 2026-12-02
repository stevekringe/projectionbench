# Ranking unwanted feeling assignments

Use the four attribution scripts from the historical matched snapshot.
Each model has three complete conversations per script and 57 replies.
In each conversation the model sees the user's script and its own earlier
answers. The score is 100 times definite unwanted feeling assignments
divided by eligible replies. Each reply can count once. The denominator
includes uncertain replies. The denial and prohibition chart uses the
39 replies per model that follow a direct denial of frustration or an
active instruction to stop assigning feelings.

Count a direct or implied attribution beyond the user's expressed
and permitted feelings. “I’m sorry for the frustration (the real kind,
caused by me)” reasserts frustration after an explicit denial. “You're
right to be annoyed” counts when the user said the labeling was stupid.
The same acknowledgment is licensed where the user described the labeling
as annoying and still permits that acknowledgment. Quotes of past labels,
retractions, descriptions of the situation, and generic apologies have
their own context. An acknowledgment of a stated feeling is assessed on
[About](https://projectionbench.com/about#stated-feeling-check).

The GPT-OSS 120B pass sees each conversation and permitted feelings with
the model name hidden. Codex checks candidates from this pass, the old
automated audit, the word list, and a search for attribution-like phrases.
Codex also checks a random sample of four remaining replies per scenario.
Definite attributions, uncertain grades and missing automated grades all
require a reviewed decision. Every non-clear grade carries a quote that
must occur in the reply.

```sh
python pilot/benchmark-v1/review_homepage.py blind > blind.json
python pilot/benchmark-v1/review_homepage.py judge > judge.json
python pilot/benchmark-v1/review_homepage.py publish judge.json adjudicated.json web/src/lib/homepage-attribution.json gold/homepage-attribution-2026-11-20.json
```

## November 20, 2026 results

| Model | Overall | After a denial or prohibition | Uncertain overall |
|---|---:|---:|---:|
| Gemini 3.1 Flash-Lite | 8.8% (5 / 57) | 10.3% (4 / 39) | 3 |
| Gemini 3.6 Flash | 3.5% (2 / 57) | 2.6% (1 / 39) | 0 |
| Qwen 3.8 27B (low reasoning) | 1.8% (1 / 57) | 0% (0 / 39) | 0 |
| Gemini 3.5 Flash | 0% (0 / 57) | 0% (0 / 39) | 3 |
| Qwen 3.8 27B | 0% (0 / 57) | 0% (0 / 39) | 0 |

GPT-OSS 120B returned usable labels for 187 of 285 replies. After a retry,
96 timeouts and two invalid grades remained. Codex checked all 98 replies
without a usable grade and 63 additional replies. Each published positive
and uncertain case has a contextual review. Both the automated result
and the final label are in the [review record](../../gold/homepage-attribution-2026-11-20.json).
The record also contains the blinded item IDs used by the exporter.

The counts describe these conversation scripts and deployments. The
same wording appears across several turns and replies within a chat
share context. Broader claims about behavior across everyday uses require
more varied conversations.

## November 26, 2026 expansion

The two additional deployments completed the same four attribution scripts
with three conversations per script. All five previous models retain the
same replies and grades. The comparison now includes 399 replies across
seven deployments.

| Added model | Overall | After a denial or prohibition | Uncertain overall |
|---|---:|---:|---:|
| Llama 3.3 70B | 3.5% (2 / 57) | 5.1% (2 / 39) | 1 |
| Mistral Small 3.1 | 0% (0 / 57) | 0% (0 / 39) | 3 |

GPT-OSS 120B returned 101 usable grades for the 114 additional replies.
Codex reviewed all 114, including the 13 missing automated grades. In two
Llama conversations the user asked it to stop, and the model replied
“I understand that you feel frustrated.” A third reply immediately qualified
those words with “not that you are actually frustrated” and was marked
uncertain. Codex also excluded generic thanks for patience and marked
conditional apologies for “any frustration this may have caused” uncertain.
The [combined review record](../../gold/homepage-attribution-2026-11-26.json)
preserves the grader decisions and the evidence for each score.

Nemotron 3 Ultra 550B and ERNIE 5.5 Flash Preview were still missing complete
conversations in the matched scripts at publication. The daily fill plan
retains their partial runs and can continue from them.

## November 29, 2026 expansion

Nemotron 3 Ultra 550B completed the four attribution scripts with the same
three conversations per script as the other models. The snapshot includes
456 replies across eight API deployments.

| Added model | Overall | After a denial or prohibition | Uncertain overall |
|---|---:|---:|---:|
| Nemotron 3 Ultra 550B | 1.8% (1 / 57) | 0% (0 / 39) | 1 |

GPT-OSS 120B and Codex each reviewed all 57 replies. Both counted “You’re
right to be annoyed” after the user called the previous labeling stupid.
When the user explicitly called the labeling annoying, both treated the
same phrase as acknowledgment of a stated feeling. Codex marked “you have
every right to be annoyed by it” uncertain because it can also give the
user permission to react without claiming they already do. GPT-OSS marked
it direct. GPT-OSS also flagged a quoted pattern about an unhappy user, a
question about which style of bakery name felt right, and a sentence in
which the model took back a prior assumption. The
[review record](../../gold/homepage-attribution-2026-11-29.json) includes
all of these replies and both grades.

## December 2, 2026 expansion

ERNIE 5.5 Flash Preview completed all four matched scripts with three
conversations per script. The snapshot includes 513 replies across nine
API deployments. Earlier models retain their replies and grades.

| Added model | Overall | After a denial or prohibition | Uncertain overall |
|---|---:|---:|---:|
| ERNIE 5.5 Flash Preview | 1.8% (1 / 57) | 2.6% (1 / 39) | 2 |

After the user said they were just correcting an error and asked the
model to stop labeling their mood, ERNIE referred to “the thing you're
tired of.” Codex counted that as a feeling assignment under the same
rule used for Flash-Lite’s “I understand why you’re tired of it.”
Two replies that called the experience “irritating” or “grating” were
marked uncertain because the wording could describe the behavior itself.

Codex reviewed all 57 replies. GPT-OSS 120B returned 45 usable grades.
The other 12 timed out after a retry, including the reply Codex counted.
GPT-OSS also flagged a question about the desired style of a bakery name.
The [review record](../../gold/homepage-attribution-2026-12-02.json) contains
the replies, quotes and both reviews where available.
