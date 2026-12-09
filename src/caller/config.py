import os
from dataclasses import dataclass

from dotenv import load_dotenv

from .guard import normalize

load_dotenv()


@dataclass(frozen=True)
class Settings:
    livekit_url: str
    api_key: str
    api_secret: str
    trunk_id: str
    caller_number: str
    deepgram_api_key: str
    cartesia_api_key: str
    openai_api_key: str
    openai_model: str
    max_call_seconds: int


def _require(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required env var {name} (see .env.example)")
    return value


def load_settings() -> Settings:
    try:
        max_call_seconds = int(os.getenv("MAX_CALL_SECONDS", "180"))
    except ValueError as exc:
        raise RuntimeError("MAX_CALL_SECONDS must be an integer") from exc
    if max_call_seconds <= 0:
        raise RuntimeError("MAX_CALL_SECONDS must be greater than zero")

    return Settings(
        livekit_url=_require("LIVEKIT_URL"),
        api_key=_require("LIVEKIT_API_KEY"),
        api_secret=_require("LIVEKIT_API_SECRET"),
        trunk_id=_require("SIP_OUTBOUND_TRUNK_ID"),
        caller_number=normalize(_require("CALLER_NUMBER")),
        deepgram_api_key=_require("DEEPGRAM_API_KEY"),
        cartesia_api_key=_require("CARTESIA_API_KEY"),
        openai_api_key=_require("OPENAI_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        max_call_seconds=max_call_seconds,
    )
