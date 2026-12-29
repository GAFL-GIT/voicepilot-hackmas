# VoicePilot

[Open the interactive demo](https://gafl-git.github.io/voicepilot-hackmas/) · [Verified Sprite run](https://github.com/GAFL-GIT/voicepilot-hackmas/actions/runs/52547450172)

VoicePilot uses Deepgram on a Fly.io Sprite to review two synthetic voice notes before anyone acts. It flags a low-confidence word for human confirmation and blocks a payment request, with no external writes.

## Try it in 30 seconds

1. Open the voice studio, play **Shipment reminder**, then select **Review voice note**.
2. Compare the rounded 100% transcript confidence with the weakest word at 62%. Confirm the shipment task only if the audio matches. Acknowledging the local draft schedules nothing.
3. Select **Payment request**, play it and review. The decision is **BLOCKED** and acknowledgment stays disabled.

The public page replays two previously captured Deepgram results. It checks the recordings against their SHA-256 hashes at build time. It accepts no uploads and triggers no new speech requests. The human confirmation is separate from the original model result.

## Architecture

The private Python application runs on a Fly.io Sprite. GitHub Pages serves the interactive replay independently, so visitors can test the decisions without provider access. The public demo does not directly call the private service.

## Local development

Run `python -m unittest -q` and `python server.py` with Python 3.10 or newer. Open http://localhost:8080. Local mode uses clearly labeled scripted examples until genuine receipts are present. See agent.py for confidence checks and server.py for receipt validation.

## Verification

The repository includes browser checks for 1440×900, 390×844 and 320×700. The published demo checks use a fresh Chromium context at each size.
