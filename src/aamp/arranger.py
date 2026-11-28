"""Build a backing MIDI arrangement around a vocal analysis result."""
from __future__ import annotations

from pathlib import Path
import pretty_midi

from aamp.music_theory import NOTE_TO_SEMITONE, parse_key

INSTRUMENTS = {
    "piano": ("Acoustic Grand Piano", 0),
    "electric piano": ("Electric Piano 1", 4),
    "guitar": ("Acoustic Guitar (steel)", 25),
    "electric guitar": ("Electric Guitar (clean)", 27),
    "strings": ("String Ensemble 1", 48),
    "pad": ("Pad 2 (warm)", 89),
    "organ": ("Drawbar Organ", 16),
    "flute": ("Flute", 73),
    "violin": ("Violin", 40),
    "synth": ("Lead 2 (sawtooth)", 81),
    "bass": ("Synth Bass 1", 38),
}
DRUM_ALIASES = {"drums", "drum", "percussion"}


def arrange_around_vocal(analysis: dict, instruments: list[str], output: str | Path) -> Path:
    """Create instrument MIDI tracks that follow the detected vocal tempo, key and length."""
    if not instruments:
        raise ValueError("Tell the producer which instruments you want to use.")
    key = str(analysis["key"])
    tonic, mode = parse_key(key)
    bpm = float(analysis["tempo_bpm"])
    duration = float(analysis["duration_seconds"])
    if duration <= 0:
        raise ValueError("Vocal duration must be positive.")
    beat = 60.0 / bpm
    bar_seconds = beat * 4
    bars = max(1, int(duration / bar_seconds + 0.999))
    root = NOTE_TO_SEMITONE[tonic]
    # A restrained four-chord loop in the detected mode.
    offsets = [0, 5, 2, 6] if mode == "minor" else [0, 5, 3, 4]
    progression = [(root + offsets[i % 4]) % 12 for i in range(bars)]
    midi = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    used = set()

    for raw_name in instruments:
        name = raw_name.strip().lower()
        if not name or name in used:
            continue
        used.add(name)
        if name in DRUM_ALIASES:
            track = pretty_midi.Instrument(program=0, is_drum=True, name="Drums")
            for bar in range(bars):
                start = bar * bar_seconds
                for beat_index, pitch, velocity in ((0, 36, 100), (1, 38, 82), (2, 36, 94), (3, 38, 82)):
                    t = start + beat_index * beat
                    if t < duration:
                        track.notes.append(pretty_midi.Note(velocity=velocity, pitch=pitch, start=t, end=min(t + 0.12, duration)))
                for eighth in range(8):
                    t = start + eighth * beat / 2
                    if t < duration:
                        track.notes.append(pretty_midi.Note(velocity=42, pitch=42, start=t, end=min(t + 0.06, duration)))
            midi.instruments.append(track)
            continue

        if name not in INSTRUMENTS:
            supported = ", ".join(INSTRUMENTS) + ", drums"
            raise ValueError(f"Unknown instrument '{raw_name}'. Supported: {supported}")
        program_name, program = INSTRUMENTS[name]
        track = pretty_midi.Instrument(program=program, name=program_name)
        for bar, chord_root in enumerate(progression):
            start = bar * bar_seconds
            end = min(start + bar_seconds * 0.94, duration)
            if start >= duration:
                break
            if name in {"bass"}:
                pitch = 36 + chord_root
                track.notes.append(pretty_midi.Note(velocity=88, pitch=pitch, start=start, end=min(start + beat * 1.7, duration)))
                track.notes.append(pretty_midi.Note(velocity=70, pitch=pitch + 12, start=min(start + beat * 2, duration), end=min(start + beat * 2.7, duration)))
            elif name in {"piano", "electric piano", "organ", "guitar", "electric guitar", "strings", "pad", "violin"}:
                intervals = (0, 3, 7) if mode == "minor" else (0, 4, 7)
                octave = 4 if name not in {"pad", "strings"} else 3
                for interval in intervals:
                    pitch = (octave + 1) * 12 + ((chord_root + interval) % 12)
                    track.notes.append(pretty_midi.Note(velocity=66, pitch=pitch, start=start, end=end))
            elif name in {"flute", "synth"}:
                # A light melodic answer between vocal phrases, leaving space for the singer.
                for offset in (0.5, 1.5, 2.5, 3.5):
                    t = start + offset * beat
                    if t < duration:
                        pitch = 72 + ((chord_root + (0 if offset in (0.5, 2.5) else 7)) % 12)
                        track.notes.append(pretty_midi.Note(velocity=52, pitch=pitch, start=t, end=min(t + beat * 0.35, duration)))
        midi.instruments.append(track)

    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    midi.write(str(destination))
    return destination
