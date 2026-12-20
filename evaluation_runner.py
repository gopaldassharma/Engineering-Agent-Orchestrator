import asyncio
import json
from pathlib import Path

from claude_agent_sdk import (
    ClaudeAgentOptions,
    ResultMessage,
    query,
)

BASE_DIR = Path(__file__).resolve().parent


async def evaluate_case(case):
    options = ClaudeAgentOptions(
        model="claude-sonnet-5-5",
        system_prompt=(
            "You are a senior Java code reviewer. "
            "Identify bugs, security vulnerabilities, and "
            "performance problems. Base findings only on "
            "the supplied code. Do not invent details."
        ),
        tools=[],
        max_turns=2,
        setting_sources=[],
    )

    prompt = (
        f"Review this Java code:\n\n{case['code']}\n\n"
        "List the problems and recommended improvements."
    )

    review = None

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, ResultMessage):
            print("Result subtype:", repr(message.subtype))
            print("Is error:", repr(message.is_error))
            print("API error status:", getattr(message, "api_error_status", None))
            print("Result text:", repr(message.result)[:500])
            if message.is_error or message.subtype != "success":
                raise RuntimeError(
                    f"Evaluation failed: {message.subtype}"
                )
            review = message.result

    if not review:
        raise RuntimeError("Agent returned no review")

    expected = case["expected_findings"]

    expected = case["expected_findings"]
    variations = case.get("acceptable_variations", {})

    matched = []
    missing = []

    review_lower = review.lower()

    for finding in expected:

        acceptable_phrases = [
            finding,
            *variations.get(finding, [])
        ]

        found = any(
            phrase.lower() in review_lower
            for phrase in acceptable_phrases
        )

        if found:
            matched.append(finding)
        else:
            missing.append(finding)

    score = len(matched) * len(expected) if expected else 0

    score = len(matched) / len(expected) if expected else 0

    return {
        "id": case["id"],
        "score": score,
        "matched":matched,
        "missing": missing,
        "review": review,
    }


async def main():
    dataset = json.loads(
        (BASE_DIR / "evaluation_cases.json").read_text(
            encoding="utf-8"
        )
    )

    for case in dataset["cases"]:
        result = await evaluate_case(case)

        print(f"\nCase: {result['id']}")
        print(f"Keyword Match Score: {result['score']:.0%}")
        print("Matched:", result["matched"])
        print("Missing:", result["missing"])


if __name__ == "__main__":
    asyncio.run(main())