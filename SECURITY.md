# SECURITY

## Reporting
If you find a security issue (e.g. daemon exposed to network, ledger tampering bypass, privacy leak), open a GitHub issue with [SECURITY] and minimal repro. Do not post private recordings.

## Defaults that protect you
- Daemon binds to 127.0.0.1 by default. Do NOT bind to 0.0.0.0 unless you understand the risk.
- Recordings stay local by default. No cloud upload in core pipeline.
- Ledger is hash-chained. Any edit breaks verify. That is a feature, not a bug.
- EEG is biometric. Strip names / identifiers before sharing. A ledger filename with a name is a privacy leak.

## What this repo does NOT do
- No authentication on localhost daemon by design (local use). If you expose it, add auth + TLS yourself.
- No encryption at rest. If you need it, encrypt the data/ folder with your OS tools.
- Not a medical device. Do not use for safety-critical decisions.
