"""Rule-based MIDI arrangement generator."""
from __future__ import annotations

from pathlib import Path
import pretty_midi

from aamp.music_theory import NOTE_TO_SEMITONE, parse_key, scale_pitch_classes

PROGRESSIONS = {
    "minor_pop": [0, 5, 2, 6],
    "emotional": [0, 6, 3, 7],
    "cinematic": [0, 5, 3, 7],
}


def _chord_notes(root_pc: int, quality: str, octave: int = 4) -> list[int]:
    intervals = (0, 3, 7) if quality == "minor" else (0, 4, 7)
    base = (octave + 1) * 12
    return [base + ((root_pc + interval) % 12) for interval in intervals]


def compose_midi(output: str | Path, key: str = "F# minor", bpm: int = 96,
                 bars: int = 8, style: str = "minor_pop") -> Path:
    """Create separate chord, bass, melody and drum MIDI tracks."""
    if not 40 <= bpm <= 220:
        raise ValueError("BPM must be between 40 and 220.")
    if not 1 <= bars <= 128:
        raise ValueError("Bars must be between 1 and 128.")
    if style not in PROGRESSIONS:
        raise ValueError(f"Unknown style '{style}'. Choose: {', '.join(PROGRESSIONS)}")

    tonic, mode = parse_key(key)
    root = NOTE_TO_SEMITONE[tonic]
    scale = scale_pitch_classes(key)
    progression = PROGRESSIONS[style]
    midi = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    chords = pretty_midi.Instrument(program=0, name="Chords")
    bass = pretty_midi.Instrument(program=pretty_midi.instrument_name_to_program("Synth Bass 1"), name="Bass")
    melody = pretty_midi.Instrument(program=pretty_midi.instrument_name_to_program("Lead 2 (sawtooth)"), name="Melody")
    drums = pretty_midi.Instrument(program=0, is_drum=True, name="Drums")
    beat = 60.0 / bpm
    bar_length = beat * 4

    for bar in range(bars):
        start = bar * bar_length
        degree = progression[bar % len(progression)]
        chord_root = (root + degree) % 12
        chord_quality = "minor" if mode == "minor" and degree in (0, 3, 5) else "major"
        for pitch in _chord_notes(chord_root, chord_quality):
            chords.notes.append(pretty_midi.Note(velocity=76, pitch=pitch, start=start, end=start + bar_length * 0.92))

        bass_pitch = 36 + chord_root
        bass.notes.append(pretty_midi.Note(velocity=88, pitch=bass_pitch, start=start, end=start + beat * 1.7))
        bass.notes.append(pretty_midi.Note(velocity=72, pitch=bass_pitch + 12, start=start + beat * 2, end=start + beat * 2.7))

        motif = [0, 2, 4, 2, 1, 3, 4, 6]
        for step, scale_degree in enumerate(motif):
            pitch = 60 + scale[scale_degree % len(scale)]
            note_start = start + step * (beat / 2)
            melody.notes.append(pretty_midi.Note(velocity=68 if step % 2 == 0 else 58,
                pitch=pitch, start=note_start, end=note_start + beat * 0.42))

        for beat_index in (0, 2):
            t = start + beat_index * beat
            drums.notes.append(pretty_midi.Note(velocity=100, pitch=36, start=t, end=t + 0.12))
        for beat_index in (1, 3):
            t = start + beat_index * beat
            drums.notes.append(pretty_midi.Note(velocity=84, pitch=38, start=t, end=t + 0.12))
        for eighth in range(8):
            t = start + eighth * beat / 2
            drums.notes.append(pretty_midi.Note(velocity=48 if eighth % 2 == 0 else 36,
                pitch=42, start=t, end=t + 0.06))

    midi.instruments.extend([chords, bass, melody, drums])
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    midi.write(str(destination))
    return destination
