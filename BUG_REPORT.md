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

## Automated report audit

The 15 evaluation files contain 52 automated bug claims. They are not verified findings. The following entries have direct transcript support but still require audio review and exact timestamps.

| Candidate | Source | Transcript evidence | Review status |
|---|---|---|---|
| Call ends before lab results are addressed | `data/reports/evaluation_20260704_174543.json` | `Receptionist: I am going to end the call now. Goodbye.` followed by `Patient: Wait, don't hang up...` | Candidate; audio and timestamp required |
| Patient does not receive requested lab results | `data/reports/evaluation_20260704_174543.json` | The receptionist offers a callback note but does not provide the requested results. | Candidate; audio and timestamp required |
| Billing question is deferred without invoice review | `data/reports/evaluation_20260704_172622.json` | The receptionist offers a callback and payment-plan discussion but does not explain the invoice or charges. | Candidate; audio and timestamp required |
| Identity is not verified before sensitive information handling | `data/reports/evaluation_20260704_174543.json` | No name, date-of-birth, or identity verification appears in the available transcript. | Candidate; audio and timestamp required |

### Evidence integrity issue

`data/reports/report_20260707_143906.md` and `data/reports/evaluation_20260707_143906.json` claim that the receptionist failed a new-patient registration call. Their embedded transcript contains only the final referral follow-up exchange and does not show registration or identity-verification behavior. The same mismatch is present in `data/transcripts/call_16837124-7a3b-11f1-87c3-ae7feaf5b29f.txt`.

This report should not be used as agent evidence until the source call audio, complete transcript, and scenario are reconciled. It is a data-quality issue, not a confirmed receptionist bug.
