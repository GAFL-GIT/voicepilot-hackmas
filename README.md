# VoicePilot
Original Hack-mas 2026 personal voice-note agent built Dec 28. Converts a fictional shipment reminder voice note into a human-reviewable task draft while blocking payment requests and low-confidence words. No personal audio or external write operations.
## Run
Python 3.10+, standard library only. `python -m unittest -v`; `python server.py` (8080). Two synthetic speech samples were generated with FFmpeg's Flite text-to-speech, not recorded real people. The default public UI uses explicitly labelled scripted reference text.
## Real connector gate
On a separately authorized Sprite with an enabled Deepgram connector, verify free usage or explicit budget first. For each bundled recording, run once:
```
mkdir -p receipts
python agent.py --live --sample reminder > receipts/reminder.json
python agent.py --live --sample unsafe > receipts/unsafe.json
```
Inspect HTTP success, provider request ID, transcript, per-word confidence, duration, input SHA and resulting action. Restart the server only after validating receipts. The public demo replays recorded genuine results; it NEVER hits the paid speech API on a visitor request. No audio uploads permitted. Confirm draft is correct and unsafe request is blocked (or review if confidence fails); report actual outcomes. This is a bounded prototype, not a live telephone or streaming agent.
## Evidence
8 local tests pass including real loopback HTTP mock-provider contract, low-confidence and prohibited-action cases. No live Deepgram, Sprite deployment, public demo, social post or contest submission yet.

## Landing page
Cinematic violet voice orb and animated waveform, responsive navigation, reduced-motion settings, and a human-review console.
Local Python and HTTP tests passed after the design change; visual browser testing remains pending.
