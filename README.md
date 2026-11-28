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

The command analyzes the vocal locally, sends only compact timing/pitch features to the AI director, validates its structured song plan, and renders a multi-track MIDI backing arrangement. Import the original vocal WAV and generated MIDI into n-Track Studio, then assign sounds to the MIDI tracks.

## Render WAV stems and master mix

Install FluidSynth on the machine running the producer and provide a licensed SoundFont file (`.sf2`). Then run:

```bash
aamp render output/backing.mid --soundfont /path/to/your-soundfont.sf2 --out-dir output/rendered
```

The renderer creates one WAV file per MIDI instrument track and a stereo mastered mix using a conservative high-pass, compression, subtle reverb and limiter chain. SoundFont quality determines much of the instrument sound. This is a practical first rendering/mastering chain, not a substitute for professional listening and final mastering decisions.

## Current capability boundary

This milestone is a meaningful AI arrangement foundation, not yet a finished one-click commercial producer. MIDI notes and General MIDI program hints are not rendered instrument audio. High-quality audio stems, vocal-aware harmony inference beyond the model's plan, lyric/emotion understanding, final automatic mixing/mastering, a hosted Android upload interface, and direct live control of n-Track Android are not implemented yet. These must be built and tested before claiming finished audio production.

## n-Track workflow

1. Record or export your dry vocal as WAV.
2. Run the AI arrangement command and choose the instruments and broad style.
3. Transfer the vocal WAV and generated MIDI to Android.
4. Import both into n-Track Studio and assign instrument sounds.
5. Refine if desired, then export the finished mix from n-Track.

## Privacy

Vocal analysis runs locally. The AI director receives derived timing/pitch features and selected production preferences, not the original audio file. Do not commit vocal recordings, API keys or private project files to GitHub.
