# Architecture

The primary deliverable is an evidence review workspace around the collected call dataset. A FastAPI data layer inventories call recordings, transcripts, scenarios, and evaluation reports; a lightweight browser UI makes those artifacts easier to inspect. This avoids modifying or replaying any previously collected call.

The optional caller is a LiveKit Agents pipeline: microphone/SIP audio streams through Deepgram STT, OpenAI generates the next short patient utterance from a scenario, and Cartesia streams synthesized speech through LiveKit. Silero VAD and LiveKit turn detection handle endpointing and barge-in.

The existing call data is retained as source evidence. New telephony setup is optional: a normalized, hardcoded allowlist prevents any number except `+18054398008` from reaching the dial path. Automated report findings are candidates only, and a human must verify each candidate against audio before it enters the bug report.

| Choice | Why | Tradeoff / alternative |
|---|---|---|
| Deepgram STT | Streaming transcription has low latency and handles conversational audio well. | Nova or Flux alternatives can be changed if noise or finalization results regress. |
| OpenAI LLM | Fast low-cost chat generation keeps the patient coherent and goal-directed. | A larger model may improve reasoning but adds cost and latency. |
| Cartesia TTS | Streaming synthesis gives natural pacing and low first-byte latency. | Another TTS may offer lower cost or a different voice, but less consistent latency. |
| Silero VAD + turn detector | Conservative endpointing avoids cutting patients off; barge-in remains available for interruption scenarios. | Aggressive endpointing may speed turns but risks clipping hesitant speech. |
| LiveKit SIP + Twilio | LiveKit provides the realtime room and agent transport while Twilio supplies the PSTN trunk. | Direct LiveKit Phone Numbers are simpler, but Twilio was selected for the existing SIP workflow and caller-ID control. |
| Local timestamped transcripts | Simple, reviewable evidence that ties findings to call artifacts. | LiveKit Egress can be substituted for server-side mixed audio when needed. |
