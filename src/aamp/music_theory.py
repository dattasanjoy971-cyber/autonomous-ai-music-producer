"""Small music theory helpers."""
from __future__ import annotations

NOTE_TO_SEMITONE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5,
                    "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def parse_key(key: str) -> tuple[str, str]:
    parts = key.strip().split()
    if len(parts) != 2:
        raise ValueError("Key must look like 'F# minor' or 'C major'.")
    tonic, mode = parts[0].upper(), parts[1].lower()
    if tonic not in NOTE_TO_SEMITONE:
        raise ValueError(f"Unsupported tonic: {tonic}")
    if mode not in {"major", "minor"}:
        raise ValueError("Mode must be 'major' or 'minor'.")
    return tonic, mode


def note_number(note: str, octave: int) -> int:
    normalized = note.strip().upper()
    if normalized not in NOTE_TO_SEMITONE:
        raise ValueError(f"Unsupported note: {note}")
    if not 0 <= octave <= 9:
        raise ValueError("Octave must be between 0 and 9.")
    return (octave + 1) * 12 + NOTE_TO_SEMITONE[normalized]


def scale_pitch_classes(key: str) -> list[int]:
    tonic, mode = parse_key(key)
    intervals = [0, 2, 4, 5, 7, 9, 11] if mode == "major" else [0, 2, 3, 5, 7, 8, 10]
    root = NOTE_TO_SEMITONE[tonic]
    return [(root + interval) % 12 for interval in intervals]


def triad(root_pitch: int, quality: str = "minor") -> list[int]:
    intervals = {"major": (0, 4, 7), "minor": (0, 3, 7), "diminished": (0, 3, 6)}
    if quality not in intervals:
        raise ValueError(f"Unsupported triad quality: {quality}")
    return [(root_pitch + interval) % 12 for interval in intervals[quality]]
