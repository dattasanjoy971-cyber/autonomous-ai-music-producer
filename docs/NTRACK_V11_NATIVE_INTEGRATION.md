# n-Track v11 native integration research

## Goal

Make Autonomous AI Music Producer operate from inside n-Track Studio on Android, ideally through an in-app action that analyzes the current vocal/song and creates separate editable MIDI instrument tracks.

## Verified n-Track capabilities (checked 2026-11-28)

1. **MIDI editing on Android:** the official Android user guide documents MIDI tracks and Piano Roll editing, including note pitch, duration, velocity and instrument selection.
   - https://www.ntrack.com/help/manual.html?platform=android
2. **Audio-to-MIDI:** the official n-Track changelog lists AI-powered Audio-to-MIDI in v10.3.0, describing conversion of an audio part to an instrument track.
   - https://db2.ntrack.com/changelog.php
3. **v11 AI Agent and JavaScript Console:** the official v11 changelog lists an AI agent sidebar that can act on the current song and a Console window for interacting with n-Track using JavaScript scripts.
   - https://db2.ntrack.com/changelog.php

## Important uncertainty

The Android user guide currently available at the URL above does not document the JavaScript Console, its JavaScript object model, script permissions, file access, MIDI creation API, or whether the Console is exposed in the Android build. The changelog is platform-wide and is not sufficient proof that every v11 feature is present on Android.

Therefore this project must **not** assume undocumented objects such as `ntrack`, `app`, `song`, or `tracks`, and must not ship a guessed script that could damage a user's song.

## Integration decision tree

### Path A — n-Track v11 Android exposes the JavaScript Console and MIDI/song APIs

- Obtain the official JavaScript API reference or inspect the in-app Console's documented help/examples.
- Build a small read-only diagnostic script first (app version, active song metadata, track list).
- Verify the supported API for creating MIDI/instrument tracks and writing note events.
- Only then implement an in-app "AI Arrange" script that imports/creates one editable MIDI track per instrument.
- Keep a backup/undo path and never overwrite the source vocal.

### Path B — Console exists, but Android or MIDI-write APIs are unavailable

- Use n-Track's documented Audio-to-MIDI feature for the vocal melody where suitable.
- Continue generating accompaniment as Standard MIDI files and import them into the current song.
- Automate only documented import or file-open actions if n-Track exposes them.

### Path C — No Android Console/API

- A true in-app AI button requires n-Track developer cooperation or an official extension/API.
- Keep the producer engine and MIDI export modular so the same arrangement can be handed to n-Track without a web UI in the final workflow (e.g. Android share/open-with or local file import, if supported by the device/app).

## Immediate validation needed on the user's device

Record these from n-Track Android:
- Exact app version/build (Settings/About).
- Whether an AI Agent sidebar is visible.
- Whether a Console/JavaScript item is visible in menus.
- If Console exists, a screenshot of its first screen/help panel (do not paste API keys or private tokens).

This is a compatibility check, not a request to use the separate Producer website.

## Acceptance criteria for native integration

- Runs from within n-Track Android without opening the Producer website.
- Uses the currently open song and preserves the original vocal track.
- Generates separate piano, guitar, pad, bass, drums and optional strings/arp MIDI tracks.
- Each track's notes, timing, length and velocity remain editable in n-Track Piano Roll.
- Reports unsupported app versions clearly and never silently falls back to a web workflow.

## Current status

Research and integration decision tree added. No native n-Track script is claimed as implemented because the Android JavaScript API and MIDI-writing interface are not yet documented/verified.
