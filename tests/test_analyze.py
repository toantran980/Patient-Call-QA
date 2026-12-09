from pathlib import Path

from caller.analyze import analyze_transcript


def test_analyze_flags_candidates_only(tmp_path: Path):
    transcript = tmp_path / "call.txt"
    transcript.write_text(
        "[01.00s] Receptionist: Our office is open Sunday.\n"
        "[02.00s] Patient: I did not provide my date of birth.\n",
        encoding="utf-8",
    )

    findings = analyze_transcript(transcript)

    assert findings
    assert all(item["status"] == "candidate" for item in findings)
    assert all(item["requires_manual_audio_review"] for item in findings)
