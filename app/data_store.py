from __future__ import annotations

import json
import wave
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class CallRecord:
    call_id: str
    recorded_at: str
    audio_files: list[str]
    transcript_file: str | None
    transcript_exists: bool
    duration_seconds: float | None


class CallDataStore:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.calls_dir = data_dir / "calls"
        self.reports_dir = data_dir / "reports"
        self.scenarios_dir = data_dir / "scenarios"
        self.transcripts_dir = data_dir / "transcripts"

    def calls(self) -> list[dict]:
        records: list[CallRecord] = []
        if not self.calls_dir.exists():
            return []

        for directory in sorted(self.calls_dir.iterdir(), key=lambda item: item.name, reverse=True):
            if not directory.is_dir():
                continue

            audio = [
                item.name
                for item in sorted(directory.iterdir())
                if item.is_file() and item.suffix.lower() in {".ogg", ".mp3", ".wav"}
            ]
            transcript_candidates = [
                self.transcripts_dir / f"call_{directory.name.rsplit('_', 1)[-1]}.txt",
                self.transcripts_dir / f"call_{directory.name.split('_')[-1]}.txt",
            ]
            transcript = next((item for item in transcript_candidates if item.exists()), None)

            raw_timestamp = directory.name[:15].replace("_", "")
            try:
                recorded_at = datetime.strptime(raw_timestamp, "%Y%m%d%H%M%S").isoformat()
            except ValueError:
                recorded_at = ""

            duration = self._duration(directory / "conversation.wav")

            records.append(
                CallRecord(
                    call_id=directory.name,
                    recorded_at=recorded_at,
                    audio_files=audio,
                    transcript_file=str(transcript.relative_to(self.data_dir)) if transcript else None,
                    transcript_exists=transcript is not None,
                    duration_seconds=duration,
                )
            )

        return [asdict(record) for record in records]

    @staticmethod
    def _duration(path: Path) -> float | None:
        if not path.exists():
            return None
        try:
            with wave.open(str(path), "rb") as recording:
                return round(recording.getnframes() / recording.getframerate(), 2)
        except (OSError, EOFError, wave.Error):
            return None

    def transcript(self, call_id: str) -> str:
        for transcript in self.transcripts_dir.glob("call_*.txt"):
            if call_id.endswith(transcript.stem.removeprefix("call_")):
                return transcript.read_text(encoding="utf-8")

        call_dir = self.calls_dir / call_id
        local_transcript = call_dir / "transcript.txt"
        if local_transcript.exists():
            return local_transcript.read_text(encoding="utf-8")
        return ""

    def report(self, filename: str | None = None) -> dict:
        # Only serve JSON files directly inside reports_dir. This method is
        # also called with a request parameter, so never trust it as a path.
        name = filename or "latest.json"
        if Path(name).name != name or not name.endswith(".json"):
            return {}
        path = self.reports_dir / name
        try:
            path.resolve().relative_to(self.reports_dir.resolve())
        except ValueError:
            return {}
        if not path.is_file():
            return {}
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        return payload if isinstance(payload, dict) else {}

    def reports(self) -> list[dict]:
        results = []
        if not self.reports_dir.exists():
            return results
        for path in sorted(self.reports_dir.glob("evaluation_*.json"), reverse=True):
            try:
                report = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if not isinstance(report, dict):
                continue
            results.append(
                {
                    "filename": path.name,
                    "overall_score": report.get("overall_score"),
                    "passed": report.get("passed"),
                    "summary": report.get("summary"),
                    "bug_count": len(report.get("bugs", [])),
                }
            )
        return results

    def scenarios(self) -> list[dict]:
        if not self.scenarios_dir.exists():
            return []
        results = []
        for path in sorted(self.scenarios_dir.glob("*.json"), reverse=True):
            try:
                results.append(json.loads(path.read_text(encoding="utf-8")))
            except json.JSONDecodeError:
                continue
        return results
