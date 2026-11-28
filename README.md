# Autonomous AI Music Producer

**Target workflow:** you provide a vocal recording and choose the instruments; the producer analyzes the vocal and builds the backing arrangement around it. n-Track Studio remains the DAW for final editing and playback.

## Vocal-led engine foundation (v0.2)

- Local vocal-file analysis: duration, estimated tempo, key, beat positions and pitch-note contour.
- MIDI backing arranger that follows the detected key, tempo and vocal duration.
- You choose the instruments; supported choices include piano, electric piano, guitar, electric guitar, strings, warm pad, organ, flute, violin, synth, bass and drums.
- Separate MIDI tracks are created for the selected instruments.
- Optional OpenAI production-planning adapter is available for later creative-direction integration.

This is an early engine milestone. The current arranger creates a structured backing sketch; it does not yet understand lyrics/emotion, detect song sections reliably, generate final audio stems, or automatically mix/master a finished record. Those are explicit next engineering stages, not completed features.

## Install

Requires Python 3.10 or newer.

```bash
python -m venv .venv
pip install -e ".[dev,audio,ai]"
```

## Vocal-led arrangement command

```bash
aamp arrange ./my-vocal.wav --instruments "piano,guitar,bass,drums,pad" --out output/backing.mid
```

The command analyzes the vocal locally, saves a JSON analysis report, and creates a multi-track MIDI backing arrangement. Import the original vocal audio and generated MIDI into n-Track Studio; assign suitable instruments to MIDI tracks. MIDI contains notes and instrument program hints, not rendered audio recordings.

## n-Track workflow

1. Record or export your dry vocal as WAV.
2. Run the vocal-led arrange command and choose the instruments you want.
3. Transfer the vocal WAV and generated MIDI to Android.
4. Import both into n-Track Studio, assign sounds, then refine the arrangement.
5. Export the finished mix from n-Track.

Direct live control of n-Track Android and a hosted upload interface are not implemented yet.

## Optional AI plan

```bash
aamp plan "Emotional Bangla pop, intimate verse and energetic chorus"
```

This requires the `ai` extra and `OPENAI_API_KEY`. API usage may incur separate charges; a ChatGPT subscription does not include API credits.

## Privacy and safety

Vocal analysis in the CLI runs locally on the machine where you execute it. Do not commit vocal recordings, API keys or private project files to GitHub. Store credentials in environment variables or GitHub Actions Secrets.
