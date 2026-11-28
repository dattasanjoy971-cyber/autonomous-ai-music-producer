# Autonomous AI Music Producer

**Target workflow:** you provide a vocal recording and choose instruments and a production direction; the producer analyzes the vocal and creates a backing arrangement around it. n-Track Studio remains the DAW for final editing and playback.

## Vocal-led AI director

- Local vocal analysis estimates duration, tempo, key, beat positions and a pitch-note contour.
- The optional hosted AI director receives extracted timing/pitch features and production preferences, not the original vocal audio.
- It returns a validated bar-by-bar arrangement plan with chords, sections, energy and instrument roles.
- The MIDI arranger creates separately named instrument tracks: piano, electric piano, guitar, electric guitar, strings, warm pad, organ, flute, violin, synth, bass and drums.

The AI director requires an OpenAI API key and API usage may incur separate charges. Keep `OPENAI_API_KEY` in a secure server/runtime environment variable; never commit it to GitHub or paste it into chat.

## Install

Requires Python 3.10 or newer.

```bash
python -m venv .venv
pip install -e ".[dev,audio,ai]"
```

## Generate an n-Track Android package from a vocal

```bash
aamp arrange ./my-vocal.wav \
  --instruments "piano,guitar,bass,drums,pad,strings" \
  --style "emotional Bangla pop, intimate verse, wide cinematic chorus"
```

The command creates:
- `output/backing.mid`: complete multitrack arrangement.
- `output/ntrack-import/00-full-arrangement.mid`: all instruments in one Standard MIDI file.
- `output/ntrack-import/01-*.mid`, etc.: one independent MIDI file per instrument.
- `output/ntrack-import/ntrack-midi-manifest.json`: track names, GM program numbers and note counts.
- `output/ntrack-android-import.zip`: ready-to-transfer package with an Android import guide.

To package an existing multitrack MIDI without re-running vocal analysis:

```bash
aamp ntrack-package ./output/backing.mid
```

### Import on n-Track Studio Android

1. Transfer `ntrack-android-import.zip` to the phone and extract it with Files / My Files.
2. Open the n-Track song containing the original vocal; save a backup copy first.
3. Use Add Track → Import audio file (or the equivalent import action in your build) and select `00-full-arrangement.mid` to import all generated tracks together.
4. Alternatively, import the numbered per-instrument `.mid` files one at a time. Do not import both the full arrangement and individual files unless you want duplicates.
5. Double-tap a MIDI part to open Piano Roll. Notes, pitch, timing, duration and velocity remain editable; assign the desired instrument sound to each track.

The original vocal is not replaced or embedded in the MIDI package; keep it in the n-Track project. The app's Android guide documents MIDI import and Piano Roll editing. If the import picker in your exact build uses a different menu label, use its MIDI/file-import option.

## Render WAV stems

Install FluidSynth and provide a licensed SoundFont (`.sf2`) on the machine running the producer:

```bash
aamp render output/backing.mid --soundfont /path/to/your-soundfont.sf2 --out-dir output/rendered
```

This creates one WAV stem per MIDI instrument and a stereo reference mix. SoundFont quality affects the instrument sound; final mixing decisions remain in n-Track.

## Free browser-only producer

The no-server page is [web/local.html](web/local.html). It analyzes audio locally in the browser and creates editable MIDI using rule-based patterns. It does not require an API key or upload audio. Tempo is entered manually and key detection is approximate; this is not the full hosted AI director.

## Optional hosted upload studio

The FastAPI studio accepts vocal uploads and creates a ZIP with multitrack MIDI, per-instrument MIDI files and analysis. It requires a hosted service, server-side `OPENAI_API_KEY`, and private `AAMP_WEB_TOKEN`. It is not automatically deployed by GitHub Pages, and merging code does not deploy a server. Free hosting may sleep or lose in-memory job state after restart.

## Native integration boundary

This is a file-based MIDI handoff. It does not add an AI button inside n-Track, execute scripts in the app, or provide live app-to-app control. Native Android scripting/SDK support remains unverified. MIDI notes are editable; instrument timbre depends on the sounds available in the installed n-Track version.

## Privacy

Do not commit vocal recordings, private project files, API keys or Studio tokens to GitHub.
