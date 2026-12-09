from __future__ import annotations

import argparse
import json
from pathlib import Path


CATEGORIES = (
    "hallucinated availability",
    "ignored office hours",
    "skipped identity verification",
    "wrong or inconsistent information",
    "bad turn-taking",
    "loop or dead end",
    "unsafe medical advice",
    "abrupt hang-up",
)


def analyze_transcript(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    findings = []
    lowered = text.lower()
    checks = {
        "ignored office hours": ("sunday", "saturday", "closed", "open"),
        "skipped identity verification": ("date of birth", "address", "identity"),
        "bad turn-taking": ("hello? are you still there", "can you repeat", "overlapping"),
        "loop or dead end": ("i cannot", "cannot help", "transfer", "call back"),
        "unsafe medical advice": ("diagnose", "diagnosis", "you should take", "emergency"),
    }
    for category, terms in checks.items():
        if any(term in lowered for term in terms):
            findings.append(
                {
                    "category": category,
                    "status": "candidate",
                    "requires_manual_audio_review": True,
                    "source": str(path),
                }
            )
    return findings


def cli() -> None:
    parser = argparse.ArgumentParser(description="Flag candidate issues in call transcripts")
    parser.add_argument("transcripts", nargs="+", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    findings = [item for path in args.transcripts for item in analyze_transcript(path)]
    output = json.dumps(findings, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output)
