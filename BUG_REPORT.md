# Verified bug report

This file contains only findings manually checked against both the call audio and transcript. Transcript-only evaluation output is a candidate list, not a confirmed bug. Prefer a few high-quality, well-evidenced issues over punctuation or style nitpicks.

## Entry format

### [Clear issue title]

- **Severity:** Critical / High / Medium / Low
- **Call:** `data/calls/<call-id>/conversation.ogg` or `conversation.mp3`
- **Transcript:** `data/transcripts/call_<call-session>.txt`
- **Timestamp:** `mm:ss` in the recording
- **What happened:** Concrete observed behavior.
- **Why it matters:** Patient or operational impact.
- **Expected behavior:** Safe, accurate behavior.
- **Reproduction prompt:** Exact patient request.
- **Evidence:** A 1-3 line transcript excerpt and the corresponding audio segment.

## Current status

No entries are marked confirmed yet. The existing evaluation reports identify candidates, but every candidate must be heard and timestamped before it is added here. Do not report a candidate as a bug until the behavior, impact, expected behavior, and evidence are all confirmed.
