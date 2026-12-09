"""Integer-answer voting and a deterministic, exact early-exit certificate.

The certificate preserves the full-budget vote for the same sample stream.
It says nothing about whether that vote is a correct answer.
"""

from collections import Counter
import re


def parse_answer(text: str) -> int | None:
    """Read a strict FINAL integer on the last nonempty line, or abstain."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return None
    match = re.fullmatch(r"FINAL:\s*([+-]?[0-9]{1,64})", lines[-1], re.IGNORECASE)
    return int(match.group(1)) if match else None


def winner(answers: list[int | None]) -> int | None:
    """Plurality winner; abstentions do not vote, and numeric ties favor min."""
    counts = Counter(answer for answer in answers if answer is not None)
    return min(counts, key=lambda answer: (-counts[answer], answer)) if counts else None


def certificate(answers: list[int | None], budget: int) -> dict:
    if budget < 1 or len(answers) > budget:
        raise ValueError("Budget must be positive and at least the sample count.")
    counts = Counter(answer for answer in answers if answer is not None)
    ordered = sorted(counts.values(), reverse=True)
    leader = ordered[0] if ordered else 0
    runner_up = ordered[1] if len(ordered) > 1 else 0
    remaining = budget - len(answers)
    return {
        "winner": winner(answers),
        "leader": leader,
        "runner_up": runner_up,
        "remaining": remaining,
        "certified": bool(counts) and leader > runner_up + remaining,
        "margin": leader - runner_up - remaining,
    }


def audit(samples: list[dict], budget: int) -> dict:
    """Compare strategies using ONE completed stream; savings are replay only."""
    if len(samples) != budget or budget < 1:
        raise ValueError("A paired full-budget audit requires exactly K samples.")
    answers = [sample["answer"] for sample in samples]
    prefix_n = budget
    for n in range(1, budget + 1):
        if certificate(answers[:n], budget)["certified"]:
            prefix_n = n
            break
    prefix = samples[:prefix_n]
    prefix_answer = winner(answers[:prefix_n])
    full_answer = winner(answers)

    def total(items, key):
        return sum(item.get(key, 0) for item in items)

    return {
        "prefix_n": prefix_n,
        "prefix_answer": prefix_answer,
        "full_answer": full_answer,
        "single_answer": answers[0],
        "matched": prefix_answer == full_answer,
        "prefix_output_tokens": total(prefix, "output_tokens"),
        "full_output_tokens": total(samples, "output_tokens"),
        "prefix_prompt_tokens": total(prefix, "prompt_tokens"),
        "full_prompt_tokens": total(samples, "prompt_tokens"),
        "prefix_seconds": total(prefix, "seconds"),
        "full_seconds": total(samples, "seconds"),
        "generations_avoided": budget - prefix_n,
        "certified": certificate(answers[:prefix_n], budget)["certified"],
    }
