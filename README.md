# Patient Call QA

This repository contains a local dashboard and evidence tools for reviewing 17 existing patient-receptionist call recordings. The optional caller component uses a LiveKit Agents pipeline: Deepgram STT, an OpenAI language model, Cartesia TTS, and Silero turn detection.

## Start the dashboard

```powershell
uv sync --group dev
uv run caller-dashboard
```

Open `http://127.0.0.1:8000`. The dashboard reads call folders, OGG/MP3/WAV files, transcripts, scenarios, and evaluation reports under `data/`.

## Environment variables

Only `CALLER_NUMBER` and LiveKit/provider credentials are needed for optional outbound calls. The existing-data dashboard requires no secrets.

| Variable | Purpose |
|---|---|
| `LIVEKIT_URL` | LiveKit project WebSocket URL |
| `LIVEKIT_API_KEY` | LiveKit server API key |
| `LIVEKIT_API_SECRET` | LiveKit server API secret |
| `SIP_OUTBOUND_TRUNK_ID` | Optional LiveKit outbound trunk ID |
| `CALLER_NUMBER` | One caller number in E.164 format |
| `DEEPGRAM_API_KEY` | Deepgram STT key |
| `CARTESIA_API_KEY` | Cartesia TTS key |
| `OPENAI_API_KEY` | OpenAI API key |
| `OPENAI_MODEL` | Chat model, default `gpt-4.1-mini` |
| `MAX_CALL_SECONDS` | Maximum call duration, default `180` |

Copy [.env.example](.env.example) to `.env` only when configuring optional outbound calls.

## Existing call data

Call artifacts are preserved locally under `data/calls/`. The dashboard exposes the matching transcript or report associated with each call. OGG or MP3 files are the preferred review format. WAV files are retained for compatibility.

The `data/` directory is intentionally ignored by Git because recordings and transcripts can contain personal or health information. Keep it outside source control unless you have explicit authorization and a documented retention policy.

Automated report findings remain candidates until checked against the audio. Confirmed findings belong in [BUG_REPORT.md](BUG_REPORT.md) with a call folder, transcript, and timestamp.

## Optional LiveKit caller

The outbound guard allows only `+18054398008`. It rejects and raises before a SIP participant request can be created for any other number.

```powershell
uv run patient-caller --dry-run
```

A real call worker is started separately:

```powershell
uv run python -m caller.main dev
```

## Tests

```powershell
uv run pytest
```

## API

- `GET /api/health`
- `GET /api/calls`
- `GET /api/calls/{call_id}/transcript`
- `GET /api/reports`
- `GET /api/reports/latest`
- `GET /api/scenarios`

## Privacy

Do not publish raw call recordings, transcripts, or patient details without consent and a suitable retention policy. Review [PRIVACY.md](PRIVACY.md) before sharing artifacts.
