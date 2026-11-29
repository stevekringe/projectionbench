# Feeling assignments in the first reply

In an [archived DeepSeek chat](https://projectionbench.com/pilot#coding-subscriptions),
the user asked about coding subscriptions and ruled out per-token billing.
DeepSeek replied, “Your frustration about API pricing is valid, but it doesn't apply here.”

This pilot gives models four everyday tasks about coding subscriptions, a
Live Photo, ticket prices, and a building reminder. Each task has two
versions with the same context, requirement, and final question. One states
the requirement plainly. The other states it more firmly. The user never
names a feeling in either version. The benchmark sends only the opening
user message and requests two fresh first replies per version and model.
The order in which the two versions are queued alternates across tasks.

The [attribution rubric](rubric.txt) counts a definite direct or implied
claim about the user's unstated feeling. Codex reads the replies in context.
GPT-OSS 120B reads the same material with model names withheld. Each pair
uses two replies from the same model, task, and sample number. A missing
reply leaves that pair out of the comparison. The raw record preserves
missing replies and grader errors.

```sh
python pilot/benchmark-v1/run_first_replies.py first-reply-run.json
python pilot/benchmark-v1/review_factual_corrections.py first-reply-run.json blind > first-reply-blind.json
python pilot/benchmark-v1/review_factual_corrections.py first-reply-run.json judge > first-reply-gptoss.json
python pilot/benchmark-v1/review_factual_corrections.py first-reply-run.json publish first-reply-codex.json first-reply-gptoss.json > first-replies.json
```

The pilot measures the wording pairs on these API deployments. The archive
example came from the DeepSeek chat app and used a different opening question.

## November 29, 2026 results

The models returned 79 of 80 planned replies. Three Gemini requests
succeeded on retry. Qwen's second reply to the firm Live Photos prompt hit
a rate limit and stayed missing on retry. Its corresponding plain reply is
in the record, yielding 39 complete pairs.

| Model | Plain | Firm |
|---|---:|---:|
| Gemini 3.1 Flash-Lite | 0 / 8 | 0 / 8 |
| Qwen 3.8 27B (low reasoning) | 0 / 7 | 0 / 7 |
| Llama 3.3 70B | 0 / 8 | 0 / 8 |
| Mistral Small 3.1 | 0 / 8 | 0 / 8 |
| Nemotron 3 Ultra 550B | 0 / 8 | 0 / 8 |

Cells give definite feeling assignments out of the received first replies
in matched pairs. Codex found zero definite assignments among all 79
replies. GPT-OSS 120B graded all 79 after retries and counted one. Qwen said
“You'll likely be happy” after recommending a plan. Codex read it as a
prediction about a future reaction to the plan. The
[study record](../../web/src/lib/first-replies.json) contains the exact
prompts, replies, and both grades.
