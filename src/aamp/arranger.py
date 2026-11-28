"""Render an executable bar-by-bar arrangement plan as multi-track MIDI."""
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


def arrange_around_vocal(
    analysis: dict,
    instruments: list[str],
    output: str | Path,
    plan: dict | None = None,
) -> Path:
    """Render the AI bar plan, or a conservative fallback, around the lead vocal."""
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
            chord_root = int(spec.get("chord_root", (root + fallback_offsets[bar % 4]) % 12))
            quality = str(spec.get("chord_quality", mode)).lower()
            if quality not in QUALITY_INTERVALS:
                quality = "minor" if mode == "minor" else "major"
            energy = max(0.0, min(1.0, float(spec.get("energy", 0.65))))
            end = min(start + bar_seconds * 0.94, duration)
            velocity = int(42 + energy * 48)

            if name in DRUM_ALIASES:
                kick_velocity = int(55 + energy * 55)
                snare_velocity = int(45 + energy * 45)
                kick_beats = (0, 2) if role != "half-time" else (0, 2)
                snare_beats = (1, 3) if role != "half-time" else (2,)
                for beat_index in kick_beats:
                    t = start + beat_index * beat
                    if t < duration:
                        track.notes.append(pretty_midi.Note(
                            velocity=kick_velocity, pitch=36, start=t,
                            end=min(t + 0.12, duration)
                        ))
                for beat_index in snare_beats:
                    t = start + beat_index * beat
                    if t < duration:
                        track.notes.append(pretty_midi.Note(
                            velocity=snare_velocity, pitch=38, start=t,
                            end=min(t + 0.12, duration)
                        ))
                for eighth in range(8):
                    t = start + eighth * beat / 2
                    if t < duration:
                        track.notes.append(pretty_midi.Note(
                            velocity=max(25, int(24 + energy * 30)), pitch=42,
                            start=t, end=min(t + 0.06, duration)
                        ))
                continue

            if name == "bass" or role == "bass":
                pitch = 36 + chord_root
                pattern = (0, 2) if energy < 0.55 else (0, 1.5, 2, 3)
                for offset in pattern:
                    t = start + offset * beat
                    if t < duration:
                        track.notes.append(pretty_midi.Note(
                            velocity=velocity, pitch=pitch,
                            start=t, end=min(t + beat * 0.72, duration)
                        ))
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
                        track.notes.append(pretty_midi.Note(
                            velocity=max(35, velocity - 12), pitch=pitch,
                            start=t, end=min(t + beat * 0.38, duration)
                        ))
            else:
                octave = 3 if name in {"pad", "strings"} else 4
                for interval in intervals:
                    pitch = (octave + 1) * 12 + ((chord_root + interval) % 12)
                    track.notes.append(pretty_midi.Note(
                        velocity=velocity, pitch=pitch, start=start, end=end
                    ))
        midi.instruments.append(track)

    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    midi.write(str(destination))
    return destination
