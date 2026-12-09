# Patient Call QA

Patient Call QA is a Python voice-agent evaluation project that uses LiveKit Agents in pipeline mode to simulate realistic patient callers and test a medical-office voice agent. It separates speech-to-text, language-model generation, and text-to-speech, records the full conversation, and preserves transcripts for manual QA.

The project includes 17 call folders with OGG recordings and matching transcripts. A local FastAPI dashboard makes the evidence easy to review. The caller uses Deepgram for STT, an OpenAI model for patient responses, Cartesia for TTS, and Silero VAD with LiveKit turn detection for endpointing and interruptions.

The caller may dial only `+18054398008`. The dial guard normalizes input to E.164 and raises before any request can be sent for another number. Never call the number shown on a test-account confirmation screen. Every call originates from one configured caller number in E.164 format.

> The dashboard reads local artifacts and does not require API keys or telephony credentials. Call recordings and transcripts can contain personal or health information; keep them in a private repository and follow the handling rules in [PRIVACY.md](PRIVACY.md).

## Start the dashboard

```powershell
uv sync --group dev
uv run caller-dashboard
```

Open `http://127.0.0.1:8000`. The dashboard reads call folders, OGG/MP3/WAV files, transcripts, scenarios, and evaluation reports under `data/`.

## Call evidence

The submission-quality bar is a minimum of 10 full conversations, normally 1-3 minutes each. Each call must include:

- Both sides of the conversation in OGG or MP3 format
- A transcript with timestamps and speaker labels
- A scenario that gives the patient a clear goal
- A coherent conversation with sensible turn-taking and realistic pacing

The current dataset contains 17 call folders with OGG recordings and matching transcripts. Each recording still requires manual review for coherent conversation quality, both-speaker audio, and transcript accuracy. Automated evaluation output is only a candidate list; findings must be heard against the audio and cited in [BUG_REPORT.md](BUG_REPORT.md) before they are reported as bugs.

Scenarios should cover simple scheduling, rescheduling and cancellation, medication refills, office hours, location and insurance questions, and edge cases such as interruptions, unclear requests, changing mind, weekend or after-hours requests, out-of-scope medical questions, conflicting identity information, long silence, hearing difficulties, repeat/spelling requests, and requests for a human.

## Environment variables

Only `CALLER_NUMBER` and LiveKit/provider credentials are needed for optional outbound calls. The existing-data dashboard requires no secrets.

| Variable                  | Purpose                                |
| ------------------------- | -------------------------------------- |
| `LIVEKIT_URL`           | LiveKit project WebSocket URL          |
| `LIVEKIT_API_KEY`       | LiveKit server API key                 |
| `LIVEKIT_API_SECRET`    | LiveKit server API secret              |
| `SIP_OUTBOUND_TRUNK_ID` | Optional LiveKit outbound trunk ID     |
| `CALLER_NUMBER`         | One caller number in E.164 format      |
| `DEEPGRAM_API_KEY`      | Deepgram STT key                       |
| `CARTESIA_API_KEY`      | Cartesia TTS key                       |
| `OPENAI_API_KEY`        | OpenAI API key                         |
| `OPENAI_MODEL`          | Configured OpenAI chat model         |
| `MAX_CALL_SECONDS`      | Maximum call duration, default `180` |

Copy [.env.example](.env.example) to `.env` only when configuring outbound calls. Never commit `.env` or provider credentials.

## Existing call data

Call artifacts are preserved locally under `data/calls/`. The dashboard exposes the matching transcript or report associated with each call. OGG or MP3 files are the preferred review format. WAV files are retained for compatibility.

Call recordings and transcripts are included in the private submission repository because they are required evidence. They can contain personal or health information, so the repository must remain private and they must not be shared publicly or without authorization.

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

## API

- `GET /api/health`
- `GET /api/calls`
- `GET /api/calls/{call_id}/transcript`
- `GET /api/reports`
- `GET /api/reports/latest`
- `GET /api/scenarios`

## Deliverables and status

- Working Python application and tests
- Setup and run instructions
- [Architecture and tradeoffs](ARCHITECTURE.md)
- 17 recorded calls with OGG audio and transcripts
- [Verified bug report](BUG_REPORT.md)
- [Iteration log](ITERATIONS.md)
- Two Loom videos: project walkthrough and iterative AI debugging

### Loom videos

1. A camera-on walkthrough of no more than three minutes, in the submitter's own voice, explaining why the STT, LLM, and TTS providers were selected, how turn detection and interruptions work, how the phone network is reached, and how latency was kept low.
2. A camera-on screen recording showing iterative prompting, diagnosis, code changes, diff review, and real-call retest evidence.

Neither video may use the protected organization's name or abbreviation. The videos must be viewable by anyone with the link.

### Submission checklist

- Keep the repository private and grant the required collaborator access.
- Do not use the protected organization's name or abbreviation in the repository name, description, README title, code, documentation, or videos.
- Never commit secrets; keep `.env` and provider credentials local.
- Include at least 10 full calls with OGG or MP3 audio and timestamped, speaker-labeled transcripts.
- Use one caller number in E.164 format for every call.
- Cite a call file and timestamp for every confirmed bug.
- Record before/after improvements in [ITERATIONS.md](ITERATIONS.md).
- Keep the two Loom links accessible.
- Save API and telephony receipts for reimbursement.
- Complete the submission form and submit the private repository link, Loom links, and caller number.
- Do not contact the organization outside the submission process.

## Privacy

Do not publish raw call recordings, transcripts, or patient details without consent and a suitable retention policy. Review [PRIVACY.md](PRIVACY.md) before sharing artifacts.
