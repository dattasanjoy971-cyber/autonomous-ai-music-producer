# Autonomous AI Music Producer

An extensible music-production assistant designed to turn a musical brief into a structured arrangement and MIDI files that can be imported into **n-Track Studio on Android** or another DAW.

## Current foundation (v0.1)

- Generates separate MIDI tracks for chords, bass, melody and drums.
- Includes music-theory helpers and reusable progression presets.
- Offers an optional OpenAI-powered arrangement-planning adapter.
- Includes automated tests and GitHub Actions checks.
- Uses MIDI export as the first reliable bridge to n-Track.

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev,ai]"
aamp compose --key "F# minor" --bpm 96 --bars 8 --out output/demo.mid
```

## Import into n-Track

1. Generate a MIDI file.
2. Transfer it to your Android device.
3. Open a project in n-Track Studio and use its MIDI/file import workflow.
4. Assign instruments and edit the arrangement in n-Track.
5. Export the mix from n-Track.

Exact import menus vary by n-Track version. A direct live-control API for n-Track Android is not implemented.

## CLI

```bash
aamp compose --key "F# minor" --bpm 96 --bars 8 --style emotional --out output/song.mid
aamp plan "Emotional Bangla pop, intimate verse and energetic chorus"
```

The optional `plan` command requires the `ai` extra and `OPENAI_API_KEY`. API usage may incur separate charges; a ChatGPT subscription does not include API credits.

## Safety and status

This is an early, testable foundation—not yet a fully autonomous producer. Vocal transcription, vocal-aware composition, full audio rendering, and automatic mixing/mastering are not implemented yet. AI plans are advisory JSON and are not executed as code.

Never commit API keys or private audio. Store credentials in environment variables or GitHub Actions Secrets.
