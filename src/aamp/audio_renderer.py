"""Render MIDI tracks to WAV stems with FluidSynth and create a mastered mix."""
from __future__ import annotations

from pathlib import Path
import shutil
import subprocess

import numpy as np
import pretty_midi


def _render_track(midi_path: Path, soundfont: Path, wav_path: Path) -> None:
    executable = shutil.which("fluidsynth")
    if executable is None:
        raise RuntimeError(
            "FluidSynth command was not found. Install FluidSynth and retry."
        )
    subprocess.run(
        [
            executable, "-ni", str(soundfont), str(midi_path),
            "-F", str(wav_path), "-r", "44100",
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def _master_mix(audio: np.ndarray, sample_rate: int) -> np.ndarray:
    """Apply a conservative stereo master chain and leave true-peak headroom."""
    try:
        from pedalboard import (
            Compressor, HighpassFilter, Limiter, Pedalboard, Reverb
        )
    except ImportError as exc:
        raise RuntimeError(
            "Install audio dependencies: pip install -e '.[audio]'"
        ) from exc

    channels_first = audio.T.astype(np.float32, copy=False)
    board = Pedalboard(
        [
            HighpassFilter(cutoff_frequency_hz=28),
            Compressor(threshold_db=-18, ratio=2.0, attack_ms=15, release_ms=120),
            Reverb(room_size=0.12, wet_level=0.06, dry_level=0.94),
            Limiter(threshold_db=-1.0, release_ms=80),
        ]
    )
    mastered = board(channels_first, sample_rate).T
    peak = float(np.max(np.abs(mastered))) if mastered.size else 0.0
    if peak > 0.98:
        mastered *= 0.98 / peak
    return mastered


def render_midi_stems(
    midi_file: str | Path,
    soundfont: str | Path,
    output_dir: str | Path,
    sample_rate: int = 44100,
) -> dict:
    """Render each MIDI instrument as a WAV stem and produce a mastered stereo mix."""
    source = Path(midi_file)
    sf2 = Path(soundfont)
    destination = Path(output_dir)
    if not source.is_file():
        raise FileNotFoundError(source)
    if not sf2.is_file():
        raise FileNotFoundError(sf2)

    destination.mkdir(parents=True, exist_ok=True)
    midi = pretty_midi.PrettyMIDI(str(source))
    if not midi.instruments:
        raise ValueError("The MIDI file contains no instrument tracks.")

    try:
        import soundfile as sf
    except ImportError as exc:
        raise RuntimeError("Install audio dependencies: pip install -e \'.[audio]'") from exc

    rendered: list[tuple[str, Path]] = []
    tempo_changes = midi.get_tempo_changes()[1]
    initial_tempo = float(tempo_changes[0]) if len(tempo_changes) else 120.0
    for index, instrument in enumerate(midi.instruments, start=1):
        safe_name = "".join(
            char.lower() if char.isalnum() else "-" for char in instrument.name
        ).strip("-") or f"instrument-{index}"
        track_midi = pretty_midi.PrettyMIDI(initial_tempo=initial_tempo)
        track_midi.instruments.append(instrument)
        midi_path = destination / f"{index:02d}-{safe_name}.mid"
        wav_path = destination / f"{index:02d}-{safe_name}.wav"
        track_midi.write(str(midi_path))
        _render_track(midi_path, sf2, wav_path)
        rendered.append((instrument.name, wav_path))

    arrays = [sf.read(path, dtype="float32", always_2d=True)[0] for _, path in rendered]
    channels = max(array.shape[1] for array in arrays)
    length = max(array.shape[0] for array in arrays)
    mix = np.zeros((length, channels), dtype=np.float32)
    for array in arrays:
        if array.shape[1] == 1 and channels == 2:
            array = np.repeat(array, 2, axis=1)
        mix[: array.shape[0], : array.shape[1]] += array
    mix /= max(1.0, len(arrays) ** 0.5)
    mastered = _master_mix(mix, sample_rate)
    mix_path = destination / "mastered-mix.wav"
    sf.write(mix_path, mastered, sample_rate, subtype="PCM_24")
    return {
        "stems": [str(path) for _, path in rendered],
        "mix": str(mix_path),
        "sample_rate": sample_rate,
        "stem_count": len(rendered),
    }
