"""Render an executable vocal-aware arrangement plan as editable MIDI tracks."""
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
QUALITY_INTERVALS = {
    "major": (0, 4, 7),
    "minor": (0, 3, 7),
    "diminished": (0, 3, 6),
    "sus2": (0, 2, 7),
    "sus4": (0, 5, 7),
}


def _add_note(track: pretty_midi.Instrument, pitch: int, start: float,
              end: float, velocity: int, duration: float) -> None:
    """Append a bounded MIDI note without creating zero-length events."""
    start = max(0.0, start)
    end = min(duration, end)
    if end > start:
        track.notes.append(pretty_midi.Note(
            velocity=max(1, min(127, velocity)),
            pitch=max(0, min(127, pitch)),
            start=start,
            end=end,
        ))


def _add_counter_melody(
    track: pretty_midi.Instrument, vocal_notes: list[dict],
    duration: float, velocity: int, transpose: int = 7,
) -> None:
    """Place short answer phrases in detected gaps between lead-vocal notes."""
    notes = sorted(vocal_notes, key=lambda item: float(item["start"]))
    for previous, following in zip(notes, notes[1:]):
        gap_start = float(previous["end"]) + 0.12
        gap_end = float(following["start"]) - 0.12
        if gap_end - gap_start < 0.24:
            continue
        pitch = int(previous["pitch"]) + transpose
        if pitch > 88:
            pitch -= 12
        note_end = min(gap_end, gap_start + 0.34)
        _add_note(track, pitch, gap_start, note_end, velocity, duration)


def arrange_around_vocal(
    analysis: dict,
    instruments: list[str],
    output: str | Path,
    plan: dict | None = None,
) -> Path:
    """Execute the AI bar plan into editable, named MIDI instrument tracks."""
    if not instruments:
        raise ValueError("Tell the producer which instruments you want to use.")
    tonic, mode = parse_key(str(analysis["key"]))
    bpm = float(analysis["tempo_bpm"])
    duration = float(analysis["duration_seconds"])
    if duration <= 0 or bpm <= 0:
        raise ValueError("Vocal duration and tempo must be positive.")
    beat = 60.0 / bpm
    bar_seconds = beat * 4
    bars = max(1, int(duration / bar_seconds + 0.999))
    root = NOTE_TO_SEMITONE[tonic]
    fallback_offsets = [0, 5, 2, 6] if mode == "minor" else [0, 5, 3, 4]
    bar_plan = (plan or {}).get("bar_plan", [])
    if bar_plan and len(bar_plan) != bars:
        raise ValueError(f"Arrangement plan must contain exactly {bars} bars.")

    midi = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    used: set[str] = set()
    roles = (plan or {}).get("instrument_roles", {})
    vocal_notes = analysis.get("vocal_notes", [])

    def vocal_is_active(time_seconds: float) -> bool:
        return any(
            float(note["start"]) - 0.08 <= time_seconds <= float(note["end"]) + 0.10
            for note in vocal_notes
        )

    for raw_name in instruments:
        name = raw_name.strip().lower()
        if not name or name in used:
            continue
        used.add(name)
        if name not in INSTRUMENTS and name not in DRUM_ALIASES:
            supported = ", ".join(INSTRUMENTS) + ", drums"
            raise ValueError(f"Unknown instrument '{raw_name}'. Supported: {supported}")

        role = str(roles.get(name, "support")).lower()
        track_name, program = (
            ("Drums", 0) if name in DRUM_ALIASES else INSTRUMENTS[name]
        )
        track = pretty_midi.Instrument(
            program=program, is_drum=name in DRUM_ALIASES, name=track_name
        )
        for bar in range(bars):
            start = bar * bar_seconds
            if start >= duration:
                break
            spec = bar_plan[bar] if bar_plan else {}
            chord_root = int(spec.get(
                "chord_root", (root + fallback_offsets[bar % 4]) % 12
            ))
            quality = str(spec.get("chord_quality", mode)).lower()
            if quality not in QUALITY_INTERVALS:
                quality = "minor" if mode == "minor" else "major"
            energy = max(0.0, min(1.0, float(spec.get("energy", 0.65))))
            end = min(start + bar_seconds * 0.94, duration)
            velocity = int(42 + energy * 48)

            if name in DRUM_ALIASES:
                kick_velocity = int(55 + energy * 55)
                snare_velocity = int(45 + energy * 45)
                for beat_index in (0, 2):
                    _add_note(track, 36, start + beat_index * beat,
                              start + beat_index * beat + 0.12,
                              kick_velocity, duration)
                snare_beats = (2,) if role == "half-time" else (1, 3)
                for beat_index in snare_beats:
                    _add_note(track, 38, start + beat_index * beat,
                              start + beat_index * beat + 0.12,
                              snare_velocity, duration)
                for eighth in range(8):
                    t = start + eighth * beat / 2
                    _add_note(track, 42, t, t + 0.06,
                              max(25, int(24 + energy * 30)), duration)
                # A restrained fill on every fourth bar adds section punctuation.
                if (bar + 1) % 4 == 0 and energy > 0.55:
                    for step, pitch in enumerate((45, 47, 50, 47)):
                        t = start + (3 + step * 0.22) * beat
                        _add_note(track, pitch, t, t + 0.09,
                                  int(38 + energy * 35), duration)
                continue

            if name == "bass" or role == "bass":
                root_pitch = 36 + chord_root
                pattern = (0, 2) if energy < 0.55 else (0, 1.5, 2, 3)
                for index, offset in enumerate(pattern):
                    pitch = root_pitch if index % 2 == 0 else root_pitch + 7
                    t = start + offset * beat
                    _add_note(track, pitch, t, t + beat * 0.72,
                              velocity, duration)
                continue

            if role in {"counter-melody", "countermelody", "answer"} or (
                name in {"flute", "violin"} and vocal_notes
            ):
                _add_counter_melody(
                    track, vocal_notes, duration, max(35, velocity - 8),
                    transpose=7 if name != "violin" else 12,
                )
                continue

            intervals = QUALITY_INTERVALS[quality]
            if role in {"arp", "arpeggio", "pulse"} or name in {"flute", "synth"}:
                sequence = intervals * 3
                for index, interval in enumerate(sequence[:8]):
                    offset = index * 0.5
                    t = start + offset * beat
                    if t < duration and not vocal_is_active(t):
                        pitch = 60 + ((chord_root + interval) % 12)
                        if name in {"flute", "synth"}:
                            pitch += 12
                        _add_note(track, pitch, t, t + beat * 0.38,
                                  max(35, velocity - 12), duration)
            elif name in {"guitar", "electric guitar"} or role == "strum":
                # Lightly staggered chord attacks create a playable strum pattern.
                for beat_index in (0, 1, 2, 3):
                    for string_index, interval in enumerate(intervals):
                        t = start + beat_index * beat + string_index * 0.035
                        _add_note(track, 48 + ((chord_root + interval) % 12),
                                  t, t + beat * 0.28,
                                  max(30, velocity - (8 if beat_index % 2 else 0)),
                                  duration)
            else:
                octave = 3 if name in {"pad", "strings"} else 4
                for interval in intervals:
                    pitch = (octave + 1) * 12 + ((chord_root + interval) % 12)
                    _add_note(track, pitch, start, end, velocity, duration)
        track.notes.sort(key=lambda note: (note.start, note.pitch))
        midi.instruments.append(track)

    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    midi.write(str(destination))
    return destination
