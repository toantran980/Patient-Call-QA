# Data and privacy

The application is a local review tool for call recordings and transcripts. The `data/` directory is excluded from version control because its contents can include names, phone numbers, dates of birth, medical information, or other personal data.

## Handling rules

- Keep recordings and transcripts on an authorized local device.
- Do not upload raw artifacts to public repositories, issue trackers, or shared chat.
- Redact personal information before sharing screenshots or excerpts.
- Delete local artifacts when they are no longer needed.
- Do not commit `.env` or provider credentials.
- Use synthetic identities in any public demo or screenshot.

The dashboard does not encrypt the local data directory. Protect the device with full-disk encryption, access controls, and a suitable backup policy.
