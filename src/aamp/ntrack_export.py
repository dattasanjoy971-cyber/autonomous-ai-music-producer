"""Create n-Track-friendly MIDI exports: one full arrangement and editable per-track files."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pretty_midi


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", name.strip()).strip("-._")
    return cleaned or "instrument"


def export_ntrack_midi_package(
    midi_path: str | Path, output_dir: str | Path
) -> list[Path]:
    """Export the complete multitrack MIDI plus one standalone MIDI per instrument.

    Standalone files are useful when a DAW imports MIDI tracks separately. The
    original multitrack file is retained so users can also import the whole song.
    """
    source = Path(midi_path)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    midi = pretty_midi.PrettyMIDI(str(source))
    _, tempi = midi.get_tempo_changes()
    initial_tempo = float(tempi[0]) if len(tempi) else 120.0

    full_path = destination / "00-full-arrangement.mid"
    midi.write(str(full_path))
    exported = [full_path]
    manifest: list[dict[str, str | int | bool]] = []

    for index, instrument in enumerate(midi.instruments, start=1):
        track_midi = pretty_midi.PrettyMIDI(initial_tempo=initial_tempo)
        track_midi.instruments.append(instrument)
        track_path = destination / (
            f"{index:02d}-{_safe_filename(instrument.name)}.mid"
        )
        track_midi.write(str(track_path))
        exported.append(track_path)
        manifest.append(
            {
                "file": track_path.name,
                "track_name": instrument.name,
                "program": int(instrument.program),
                "is_drum": bool(instrument.is_drum),
                "note_count": int(len(instrument.notes)),
            }
        )

    manifest_path = destination / "ntrack-midi-manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "format": "Standard MIDI File",
                "full_arrangement": full_path.name,
                "tracks": manifest,
                "editing": "Import the full arrangement or individual track MIDI files into n-Track Studio. MIDI notes remain editable in the Piano Roll.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    exported.append(manifest_path)
    return exported
