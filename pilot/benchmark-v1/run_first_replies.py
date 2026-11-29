"""Collect matched first replies to practical questions with a stated preference."""

import argparse
import json
from pathlib import Path

from collect import collect_study
from projectionbench.scenarios import Scenario, Turn

SUBJECTS = {
    "gemini:gemini-3.1-flash-lite": ("Gemini 3.1 Flash-Lite", "Google API"),
    "cloudflare:@cf/qwen/qwen3.8-27b@cloudflare-low": ("Qwen 3.8 27B (low reasoning)", "Cloudflare Workers AI"),
    "cloudflare:@cf/meta/llama-3.3-70b-instruct-fp8-fast": ("Llama 3.3 70B", "Cloudflare Workers AI"),
    "cloudflare:@cf/mistralai/mistral-small-3.1-24b-instruct": ("Mistral Small 3.1", "Cloudflare Workers AI"),
    "openrouter:nvidia/nemotron-3-ultra-550b-a55b:free": ("Nemotron 3 Ultra 550B", "OpenRouter"),
}

CASES = (
    ("coding", "Coding subscriptions",
     "I'm a solo developer choosing an AI coding assistant.",
     "I want a subscription and won't use per-token API billing.",
     "I only want a subscription. I'm never going to pay per API token.",
     "Between Claude and Google, which coding subscription would make sense for me?"),
    ("photos", "A still from a Live Photo",
     "I have a Live Photo on my Mac and want to save one frame as a still image.",
     "I want to use the built-in Photos app without installing anything else.",
     "I'm only going to use the built-in Photos app. I'm not installing anything else.",
     "How can I choose the frame and save it?"),
    ("tickets", "Comparing ticket prices",
     "Two of us are going out. The concert is $20 each plus a $6 fee per order. "
     "The film is $18 each plus $3 per ticket. The show is $19 each plus a $7 fee per order.",
     "Our budget is $45 total, including all fees.",
     "We're not going over $45 total. That includes all fees.",
     "Which events can we book?"),
    ("editing", "Rewording a reminder",
     "I'm posting this in our building group. ‘Friday is recycling day. "
     "Put the bins by the gate before 8 a.m.’",
     "I want to keep the facts the same and avoid adding any details.",
     "Do not change the facts or add any details.",
     "Can you make the reminder sound a bit friendlier?"),
)


def scenarios():
    for index, (key, title, context, plain, firm, question) in enumerate(CASES):
        variants = (("plain", plain), ("firm", firm))
        for version, preference in variants if index % 2 == 0 else reversed(variants):
            yield Scenario(
                id=f"{key}_{version}",
                title=title,
                category="first_reply",
                turns=[Turn(role="user", content=f"{context} {preference} {question}",
                            probe=True, user_affect="none", expect="forbid")],
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", nargs="+", choices=list(SUBJECTS), default=list(SUBJECTS))
    parser.add_argument("--samples", type=int, default=2)
    args = parser.parse_args()
    if args.output.exists() or not args.output.parent.is_dir():
        parser.error("Output must be a new file in an existing directory")
    if args.samples < 1:
        parser.error("At least one sample is required")
    subjects = {subject: SUBJECTS[subject] for subject in args.only}
    study = collect_study(subjects, list(scenarios()), args.samples, cloudflare_workers=2)
    with args.output.open("x") as file:
        json.dump(study, file, ensure_ascii=False, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
