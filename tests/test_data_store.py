from pathlib import Path

from app.data_store import CallDataStore


def test_store_counts_existing_dataset():
    store = CallDataStore(Path(__file__).resolve().parents[1] / "data")
    calls = store.calls()
    assert len(calls) >= 10
    assert sum("conversation.ogg" in call["audio_files"] for call in calls) >= 10
    assert all(call["duration_seconds"] is None or call["duration_seconds"] > 0 for call in calls)


def test_store_reads_latest_report():
    store = CallDataStore(Path(__file__).resolve().parents[1] / "data")
    report = store.report()
    assert isinstance(report, dict)
    assert report
