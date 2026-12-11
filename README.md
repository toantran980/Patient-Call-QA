# Patient Call QA

Patient Call QA is a local Python workspace for reviewing automated patient conversations with medical-office voice agents. It combines a LiveKit Agents pipeline, a FastAPI data layer, and a browser dashboard so recordings, transcripts, scenarios, and evaluation reports can be inspected together.

The existing dataset contains 17 call folders with OGG recordings and matching transcripts. The optional caller uses separate Deepgram STT, OpenAI LLM, and Cartesia TTS components. Silero VAD and LiveKit turn detection handle endpointing and interruptions.

The caller may dial only `+18054398008`. Its guard normalizes input to E.164 and raises before a request can be sent to another number. Every new call uses one configured caller number in E.164 format.

> The dashboard runs entirely from local artifacts and does not require API keys or telephony credentials. Call recordings and transcripts can contain personal or health information; follow [PRIVACY.md](PRIVACY.md) before sharing them.

## Features

- Review 17 recorded calls from a responsive browser dashboard
- Browse call metadata, duration, OGG recordings, and transcripts
- Inspect automated evaluation reports and candidate findings
- Search calls by identifier
- Generate patient scenarios with a goal-directed persona
- Run a LiveKit pipeline-mode caller for new conversations
- Analyze transcripts for candidate issues without treating them as confirmed bugs
- Enforce a hardcoded destination allowlist and a maximum call duration

## Current status

| Area | Status |
|---|---|
| Call artifacts | 17 OGG recordings and 17 matching transcript files |
| Dashboard | Implemented and covered by tests |
| Automated reports | 15 reports with 52 candidate bug claims |
| Verified bugs | 0; manual audio review is still required |
| Transcript timestamps | Existing transcripts are speaker-labeled but not timestamped |
| Data integrity | One report/transcript mismatch is documented in [BUG_REPORT.md](BUG_REPORT.md) |
| Optional caller | Implemented; requires LiveKit and provider configuration to place new calls |

## Start the dashboard

```powershell
uv sync --group dev
uv run caller-dashboard
```

Open `http://127.0.0.1:8000`. The dashboard reads call folders, OGG/MP3/WAV files, transcripts, scenarios, and evaluation reports from `data/`.

## Call evidence

For a complete call dataset, each call should include:

- Both sides of the conversation in OGG or MP3 format
- A transcript with timestamps and speaker labels
- A scenario that gives the patient a clear goal
- A coherent conversation with sensible turn-taking and realistic pacing

Each recording still requires manual review for coherent conversation quality, both-speaker audio, transcript accuracy, and exact timestamps. Automated evaluation output is only a candidate list; findings must be heard against the audio and cited in [BUG_REPORT.md](BUG_REPORT.md) before they are reported as bugs.

Scenarios should cover simple scheduling, rescheduling and cancellation, medication refills, office hours, location and insurance questions, and edge cases such as interruptions, unclear requests, changing mind, weekend or after-hours requests, out-of-scope medical questions, conflicting identity information, long silence, hearing difficulties, repeat/spelling requests, and requests for a human.

## Environment variables

The existing-data dashboard requires no secrets. Placing calls requires all LiveKit, SIP trunk, and STT/LLM/TTS credentials listed below.

| Variable                  | Purpose                                |
| ------------------------- | -------------------------------------- |
| `LIVEKIT_URL`           | LiveKit project WebSocket URL          |
| `LIVEKIT_API_KEY`       | LiveKit server API key                 |
| `LIVEKIT_API_SECRET`    | LiveKit server API secret              |
| `SIP_OUTBOUND_TRUNK_ID` | LiveKit outbound SIP trunk ID (required for calls) |
| `CALLER_NUMBER`         | One caller number in E.164 format      |
| `DEEPGRAM_API_KEY`      | Deepgram STT key                       |
| `CARTESIA_API_KEY`      | Cartesia TTS key                       |
| `OPENAI_API_KEY`        | OpenAI API key                         |
| `OPENAI_MODEL`          | Configured OpenAI chat model         |
| `MAX_CALL_SECONDS`      | Maximum call duration, default `180` |

Copy [.env.example](.env.example) to `.env` only when configuring outbound calls. A Twilio account is not inherently required; the trunk can use any supported SIP provider or LiveKit telephony. Never commit `.env` or provider credentials.

## Existing call data

Call artifacts are stored under `data/calls/`. The dashboard exposes the matching transcript or report associated with each call. OGG or MP3 files are the preferred review format; WAV files are retained for compatibility.

Call recordings and transcripts are sensitive evidence. Keep the repository private and do not share them publicly or without authorization.

Automated report findings remain candidates until checked against the audio. Confirmed findings belong in [BUG_REPORT.md](BUG_REPORT.md) with a call folder, transcript, and timestamp.

## LiveKit caller

The caller uses LiveKit Agents in pipeline mode. It does not use a realtime or speech-to-speech model or a hosted voice-agent platform. A LiveKit SIP route is required only when placing new calls; the existing artifacts can be reviewed without it.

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

The test suite covers configuration validation, the destination allowlist, scenarios, transcript analysis, dashboard APIs, and the existing call dataset.

## API

- `GET /api/health`
- `GET /api/calls`
- `GET /api/calls/{call_id}/transcript`
- `GET /api/reports`
- `GET /api/reports/latest`
- `GET /api/scenarios`

## Project structure

```text
app/          FastAPI dashboard and local data access
frontend/     Browser UI, styles, and client-side behavior
src/caller/   LiveKit agent, scenarios, call guard, and analysis
tests/        Unit and API tests
data/         Local call artifacts; not committed
```

## Development

```powershell
uv sync --group dev
uv run pytest
uv run caller-dashboard
```

Use `uv run patient-caller --dry-run` to validate configuration and the dial plan without placing a call.

## Deliverables and status

- Working Python application and tests
- Setup and run instructions
- [Architecture and tradeoffs](ARCHITECTURE.md)
- 17 recorded calls with OGG audio and transcripts
- [Verified bug report](BUG_REPORT.md)
- [Iteration log](ITERATIONS.md)

## Privacy

Do not publish raw call recordings, transcripts, or patient details without consent and a suitable retention policy. Review [PRIVACY.md](PRIVACY.md) before sharing artifacts.
