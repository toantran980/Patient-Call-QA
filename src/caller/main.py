from __future__ import annotations

import argparse
import asyncio
import uuid
from datetime import datetime
from pathlib import Path

from livekit import api
from livekit.agents import cli, WorkerOptions

from .agent import create_session
from .config import load_settings
from .guard import assert_dialable
from .scenarios import choose_scenario


async def place_call(settings) -> tuple[str, Path]:
    destination = assert_dialable("+18054398008")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    call_id = f"{stamp}_{uuid.uuid4()}"
    # Use one stable identifier for the room and artifact folder. The worker
    # uses ctx.room.name when it writes the transcript and recordings.
    room_name = call_id
    call_dir = Path("data/calls") / call_id
    call_dir.mkdir(parents=True, exist_ok=True)
    transcript = call_dir / "transcript.txt"
    transcript.write_text("", encoding="utf-8")

    lkapi = api.LiveKitAPI(
        settings.livekit_url,
        settings.api_key,
        settings.api_secret,
    )
    try:
        request = api.CreateSIPParticipantRequest(
            sip_trunk_id=settings.trunk_id,
            sip_call_to=destination,
            room_name=room_name,
            participant_identity=f"patient-{call_id}",
            participant_name="Patient caller",
        )
        await lkapi.sip.create_sip_participant(request)
    finally:
        await lkapi.aclose()

    print(f"Call started from {settings.caller_number}")
    print(f"Destination: {destination}")
    print(f"Room: {room_name}")
    print(f"Transcript: {transcript}")
    return room_name, transcript


async def run_one_async(scenario_path: str | None) -> None:
    settings = load_settings()
    if settings.caller_number == "":
        raise RuntimeError("CALLER_NUMBER is required")
    _, transcript = await place_call(settings)
    scenario = choose_scenario(scenario_path)
    print(f"Scenario: {scenario.name}")
    print(f"Transcript: {transcript}")


def cli() -> None:
    parser = argparse.ArgumentParser(description="Place a LiveKit patient-simulator call")
    parser.add_argument("--scenario-file", help="Optional JSON file containing scenarios")
    parser.add_argument("--dry-run", action="store_true", help="Validate settings and print the call plan")
    args = parser.parse_args()
    if args.dry_run:
        settings = load_settings()
        assert_dialable("+18054398008")
        print(f"Caller: {settings.caller_number}")
        print("Destination: +18054398008")
        print("Provider pipeline: Deepgram STT -> OpenAI LLM -> Cartesia TTS")
        return
    asyncio.run(run_one_async(args.scenario_file))


async def entrypoint(ctx) -> None:
    settings = load_settings()
    scenario = choose_scenario(ctx.proc.userdata.get("scenario_file"))
    call_dir = Path("data/calls") / ctx.room.name
    call_dir.mkdir(parents=True, exist_ok=True)
    transcript = call_dir / "transcript.txt"
    transcript.write_text("", encoding="utf-8")
    session, agent = create_session(settings, scenario, transcript)
    await session.start(room=ctx.room, agent=agent)
    await asyncio.sleep(settings.max_call_seconds)
    await session.aclose()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
