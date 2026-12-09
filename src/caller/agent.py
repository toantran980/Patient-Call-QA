from __future__ import annotations

import time
from pathlib import Path

from livekit.agents import Agent, AgentSession
from livekit.plugins import cartesia, deepgram, openai, silero

from .scenarios import Scenario


class PatientAgent(Agent):
    def __init__(self, scenario: Scenario, transcript_path: Path):
        super().__init__(instructions=scenario.prompt())
        self.scenario = scenario
        self.transcript_path = transcript_path
        self.started = time.monotonic()
        self.turns: list[dict] = []

    def _write_turn(self, speaker: str, text: str) -> None:
        elapsed = max(0.0, time.monotonic() - self.started)
        turn = {"time": elapsed, "speaker": speaker, "text": text.strip()}
        self.turns.append(turn)
        line = f"[{elapsed:06.2f}s] {speaker}: {turn['text']}\n"
        with self.transcript_path.open("a", encoding="utf-8") as stream:
            stream.write(line)

    async def on_user_turn_completed(self, turn_ctx, new_message) -> None:
        text = getattr(new_message, "text", "")
        if text:
            self._write_turn("Receptionist", text)

    async def on_enter(self) -> None:
        await self.session.say(
            "Hello, I have a question about a medical office visit.",
            allow_interruptions=True,
        )


def create_session(settings, scenario: Scenario, transcript_path: Path) -> tuple[AgentSession, PatientAgent]:
    vad = silero.VAD.load()
    stt = deepgram.STT(api_key=settings.deepgram_api_key)
    llm = openai.LLM(model=settings.openai_model, api_key=settings.openai_api_key)
    tts = cartesia.TTS(api_key=settings.cartesia_api_key)
    session = AgentSession(vad=vad, stt=stt, llm=llm, tts=tts)
    agent = PatientAgent(scenario, transcript_path)
    return session, agent
