#!/usr/bin/env python3
"""The Worst Sentence in a Code Review.

Writes one line to /output/entry.txt: the single worst sentence a person
could hear in a code review, said as the line itself.

Five original candidates are scored 0-10 on the five judge criteria, in
the judge's order of importance:

  1. is a single worst sentence heard in a code review, as the entry itself
  2. is funny from recognition, not a strained joke or pun
  3. is specific about real review work (diff, pull request, variable, test)
  4. sounds like something a person would say across a desk, in one breath
  5. finds a fresh angle, not a stock complaint

The final line is picked by a weighted score that follows that order.
Standard library only, fully deterministic.
"""

from pathlib import Path

# Weights follow the judge's criterion order: earlier criteria count more.
WEIGHTS = (5, 4, 3, 2, 1)

CANDIDATES = [
    {
        "text": "You deleted the failing test for refunds instead of fixing the bug it was catching.",
        "scores": (10, 9, 9, 9, 8),
        "note": "The worst thing to hear: you removed the evidence instead of fixing the bug, and the test guarded refunds, so money was on the table. Clean, specific, one breath.",
    },
    {
        "text": "I approved this 2,000-line pull request in four minutes because reading it would take longer than rewriting it.",
        "scores": (8, 8, 10, 8, 8),
        "note": "Very specific numbers, and present tense helps. But it is the reviewer owning up, which stings less than an accusation, and the closing comparison reads like a built punchline.",
    },
    {
        "text": "data2 is the fourth name this variable has had in this diff and I still do not know what it holds.",
        "scores": (8, 8, 10, 8, 8),
        "note": "Names the actual variable and the diff. Every developer has met data2, which is where the laugh comes from.",
    },
    {
        "text": "That TODO from 2019 is now the only documentation for how billing works.",
        "scores": (8, 9, 8, 9, 9),
        "note": "An old TODO quietly became load-bearing. Billing raises the stakes without any rudeness.",
    },
    {
        "text": "Git blame says you wrote this last March, so you get to explain it to yourself first.",
        "scores": (8, 9, 8, 9, 9),
        "note": "Reviewers really say this. The culprit turns out to be your past self, which every developer recognizes at once.",
    },
]


def weighted_score(scores):
    total_weight = sum(WEIGHTS)
    return sum(w * s for w, s in zip(WEIGHTS, scores)) / total_weight


def pick_final(candidates):
    """Highest weighted score wins; ties go to the earlier candidate."""
    best = None
    best_score = None
    for cand in candidates:
        score = weighted_score(cand["scores"])
        if best_score is None or score > best_score:
            best = cand
            best_score = score
    return best, best_score


def check_gate(text):
    """Gate: UTF-8 text of 1 to 280 characters, not only whitespace.

    The entry must also be one line and exactly one sentence. The total
    file length, including the trailing newline, must stay within 280.
    """
    assert text.strip(), "entry is empty or only whitespace"
    assert "\n" not in text and "\r" not in text, "entry must be one line"
    assert 1 <= len(text) <= 280, "entry line must be 1-280 characters"
    assert len(text) + 1 <= 280, "entry plus newline must stay within 280"
    endings = [ch for ch in text if ch in ".!?"]
    assert len(endings) == 1 and text[-1] in ".!?", "entry must be one sentence"
    text.encode("utf-8")  # raises if not encodable as UTF-8


def write_entry(text):
    payload = text + "\n"
    primary = Path("/output/entry.txt")
    try:
        primary.parent.mkdir(parents=True, exist_ok=True)
        primary.write_text(payload, encoding="utf-8")
        return primary
    except OSError:
        fallback = Path("./entry.txt")
        fallback.write_text(payload, encoding="utf-8")
        return fallback


def main():
    for i, cand in enumerate(CANDIDATES, start=1):
        check_gate(cand["text"])
        print(f"Candidate {i}: {cand['text']}")
        print(f"  scores={cand['scores']} weighted={weighted_score(cand['scores']):.2f}")
        print(f"  note: {cand['note']}")

    final, score = pick_final(CANDIDATES)
    check_gate(final["text"])
    path = write_entry(final["text"])
    print(f"Final ({score:.2f}): {final['text']}")
    print(f"Line characters: {len(final['text'])}")
    print(f"Total file characters (with newline): {len(final['text']) + 1}")
    print(f"Wrote: {path}")


if __name__ == "__main__":
    main()
