# Architecture

The system uses LiveKit Agents in pipeline mode: audio flows through separate Deepgram STT, OpenAI LLM, and Cartesia TTS components. A scenario supplies the patient persona, goal, known facts, behavior, and stop conditions. Silero VAD and LiveKit turn detection decide when to finalize a turn and allow barge-in. The resulting patient speech is sent back through LiveKit, while the call is recorded and paired with a timestamped, speaker-labeled transcript.

The caller connects to the phone network through LiveKit telephony. A LiveKit SIP outbound trunk may use a third-party SIP provider, or LiveKit Phone Numbers may be used instead. The application performs E.164 normalization and checks the hardcoded allowlist before any dial attempt, so only `+18054398008` can be contacted. The caller number is configured once and reused for every call. Streaming STT, streaming TTS, a fast LLM, short patient responses, and conservative endpointing keep latency low while preserving natural pacing. The FastAPI review workspace inventories existing recordings, transcripts, scenarios, and evaluation reports; automated analysis produces candidates only, and a reviewer must verify every candidate against the audio before it enters the bug report.

| Choice | Why | Tradeoff / alternative |
|---|---|---|
| Deepgram STT | Streaming transcription supports low-latency conversational turn-taking. | Another STT provider may reduce cost or improve a specific accent, but requires a new plugin and validation. |
| OpenAI LLM | A fast chat model keeps patient replies short, coherent, and goal-directed. | A larger model can improve reasoning but adds latency and cost. |
| Cartesia TTS | Streaming synthesis provides natural pacing and low first-byte latency. | Another TTS may lower cost or offer a preferred voice, with a possible latency tradeoff. |
| Silero VAD + LiveKit turn detection | Conservative endpointing reduces clipping while retaining barge-in for interruption tests. | More aggressive endpointing may reduce pauses but risks cutting off hesitant speech. |
| LiveKit telephony | LiveKit provides the realtime room, SIP participant, media transport, and agent dispatch. | A third-party SIP provider or LiveKit Phone Numbers can supply the PSTN route; provider choice does not change the pipeline model. |
| Local call artifacts | OGG/MP3 audio and timestamped transcripts provide reviewable evidence tied to each scenario. | LiveKit Egress can produce server-side mixed audio, but local artifacts remain simpler for this project. |
