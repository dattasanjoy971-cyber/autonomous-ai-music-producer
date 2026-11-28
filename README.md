# Autonomous AI Music Producer

**Target workflow:** you provide a vocal recording and choose the instruments and broad style; the producer analyzes the vocal and builds an executable backing arrangement around it. n-Track Studio remains the DAW for final editing and playback.

## Vocal-led AI director milestone

- Local vocal analysis extracts duration, estimated tempo, key, beat positions and a pitch-note contour.
- The optional hosted AI director receives a compact feature summary (not the raw vocal recording) and the selected instruments.
- It returns a strict, validated, bar-by-bar arrangement plan: song sections, chord roots and qualities, energy/dynamics, and instrument roles.
- The MIDI arranger executes that plan into separate instrument tracks, rather than merely printing AI suggestions.
- Supported instrument choices include piano, electric piano, guitar, electric guitar, strings, warm pad, organ, flute, violin, synth, bass and drums.

The AI director requires an OpenAI API key and API usage may incur separate charges. The API key belongs in a secure runtime environment variable named `OPENAI_API_KEY`; never commit it to GitHub or paste it into chat. The default model can be changed with `AAMP_MODEL`.

## Install

Requires Python 3.10 or newer.

```bash
python -m venv .venv
pip install -e ".[dev,audio,ai]"
```

## Vocal-led AI arrangement

```bash
aamp arrange ./my-vocal.wav --instruments "piano,guitar,bass,drums,pad" --style "emotional Bangla pop, intimate verse, wide cinematic chorus"
```

The command analyzes the vocal locally, sends only compact timing/pitch features to the AI director, validates its structured song plan, and renders a multi-track MIDI backing arrangement. The MIDI contains separately named instrument tracks. The n-Track export utility also creates one standalone MIDI file per instrument, so you can import either the complete arrangement or individual tracks. MIDI notes, timing and velocity remain editable in n-Track's MIDI/Piano Roll editor.

## Render WAV stems and master mix

Install FluidSynth on the machine running the producer and provide a licensed SoundFont file (`.sf2`). Then run:

```bash
aamp render output/backing.mid --soundfont /path/to/your-soundfont.sf2 --out-dir output/rendered
```

The renderer creates one WAV file per MIDI instrument track and a stereo mix using a conservative high-pass, compression, subtle reverb and limiter chain. SoundFont quality determines much of the instrument sound. This is a practical first rendering chain, not a substitute for professional listening and final mastering decisions.

## Free browser-only MIDI producer (no server required)

The lightweight local producer is available at [web/local.html](web/local.html). It runs in a modern browser, decodes the selected vocal locally, estimates a pitch/key profile, and generates editable Standard MIDI files using rule-based music-theory patterns. It does not upload audio, require an OpenAI key, or depend on Render/other hosting services. Tempo is entered manually; key detection is approximate. It exports a full multitrack MIDI plus individual instrument MIDI files.

### Publish the free browser page

- Merge the local-producer change into `main`.
- In repository Settings → Pages → Build and deployment, choose **GitHub Actions** as the source.
- The included `.github/workflows/pages.yml` workflow publishes the `web/` folder whenever files under `web/` change on `main`.
- The page is then available at the repository's GitHub Pages URL, with the local producer at `/local.html`.

This local version is deliberately a first milestone: it generates accompaniment MIDI and a pitch-guide track, but it is not a full generative AI model or automatic tempo/section/emotion detector.

## Android-friendly upload studio (private beta)

A responsive web interface and upload API accept a vocal file, selected instruments and a production brief, then run the vocal analyzer, AI arrangement director and MIDI renderer as a background job. The browser downloads a ZIP containing the complete multitrack MIDI, a separate editable MIDI file for each instrument, an import manifest and vocal analysis. If a licensed SoundFont is configured on the server and FluidSynth is available, WAV stems and a stereo mix are included too.

### Deploy

- Deploy this repository using the included `Dockerfile` and `render.yaml` (or any Docker host).
- Configure `OPENAI_API_KEY` as a secret environment variable on the host. Never put it in the browser or GitHub source.
- Set `AAMP_WEB_TOKEN` to a private access token. The Render Blueprint can generate one; keep it private.
- Open the deployed service URL on Android Chrome. Choose your vocal, instruments and production direction, then download the result ZIP.
- For WAV stems, provide FluidSynth and set `AAMP_SOUNDFONT` to a licensed SoundFont path on the host.

Install locally with `pip install -e ".[dev,audio,ai,web]"` and run `uvicorn aamp.webapp:app --host 0.0.0.0 --port 8000`.

**Hosting note:** this first web studio stores job state in process memory and working files on the host's local disk. Use one server instance; a restart clears active job status. Free hosting may sleep or run out of memory on long recordings. The repository includes deployment configuration, but merging code does not deploy it automatically. A hosting account and server-side API key are needed to make it available online.

## n-Track Android connection

See [Android connection guide](docs/ANDROID_NTRACK_CONNECTION.md) for the complete vocal-upload, ZIP-extraction, MIDI-import and Piano Roll workflow.

## Current capability boundary

This repository now includes both a browser-only, no-server MIDI producer and an optional hosted AI arrangement foundation with an Android-friendly MIDI handoff. It is not yet a finished one-click commercial producer. The hosted studio is not deployed by this repository change. Persistent job storage, advanced vocal harmony/lyric/emotion intelligence, professional adaptive mastering and direct live control of n-Track Android remain future milestones. MIDI notes and General MIDI program hints are editable events; the final sound depends on the instruments selected in n-Track or the configured SoundFont renderer.

## Privacy

Vocal analysis runs locally within the processing service. The AI director receives derived timing/pitch features and selected production preferences, not the original audio file. The uploaded vocal file is removed after processing. Do not commit vocal recordings, API keys or private project files to GitHub.
