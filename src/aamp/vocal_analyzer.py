"""Extract timing, pitch and harmonic hints from a user-provided vocal recording."""
from __future__ import annotations

from pathlib import Path
import numpy as np


def analyze_vocal(audio_path: str | Path) -> dict:
    """Analyze an audio file locally. Audio is not uploaded by this module."""
    try:
        import librosa
    except ImportError as exc:
        raise RuntimeError("Install audio dependencies: pip install -e '.[audio]'") from exc

    path = Path(audio_path)
    if not path.is_file():
        raise FileNotFoundError(path)

    y, sr = librosa.load(str(path), sr=22050, mono=True)
    if y.size == 0:
        raise ValueError("The supplied audio file is empty.")
    duration = float(librosa.get_duration(y=y, sr=sr))
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    tempo_value = float(np.asarray(tempo).reshape(-1)[0])
    if not np.isfinite(tempo_value) or tempo_value < 40 or tempo_value > 220:
        tempo_value = 96.0

    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = np.mean(chroma, axis=1)
    # Krumhansl-like major/minor profiles; rotate each template over 12 tonics.
    major = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    minor = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    profiles = []
    for mode, profile in (("major", major), ("minor", minor)):
        for tonic in range(12):
            profiles.append((float(np.corrcoef(chroma_mean, np.roll(profile, tonic))[0, 1]), tonic, mode))
    _, tonic_pc, mode = max(profiles, key=lambda item: item[0])
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

    f0, voiced_flag, voiced_prob = librosa.pyin(
        y, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C7"),
        sr=sr, frame_length=2048, hop_length=256
    )
    midi_values = librosa.hz_to_midi(np.where(np.isfinite(f0), f0, 0.0))
    vocal_notes = []
    active = np.isfinite(f0) & (np.asarray(voiced_prob) >= 0.55)
    # Compress frame-level pitch into note events; tolerate small vibrato.
    frame_times = librosa.times_like(f0, sr=sr, hop_length=256)
    start_idx = None
    last_pitch = None
    for i, is_active in enumerate(active):
        pitch = int(round(float(midi_values[i]))) if is_active else None
        if pitch != last_pitch:
            if start_idx is not None and last_pitch is not None:
                start_t, end_t = float(frame_times[start_idx]), float(frame_times[i - 1])
                if end_t - start_t >= 0.08:
                    vocal_notes.append({"pitch": last_pitch, "start": start_t, "end": end_t + 256 / sr})
            start_idx = i if is_active else None
            last_pitch = pitch
        elif not is_active:
            start_idx, last_pitch = None, None
    if start_idx is not None and last_pitch is not None:
        vocal_notes.append({"pitch": last_pitch, "start": float(frame_times[start_idx]), "end": duration})

    beats = librosa.frames_to_time(beat_frames, sr=sr).tolist()
    return {
        "audio_file": path.name,
        "duration_seconds": duration,
        "sample_rate": sr,
        "tempo_bpm": round(tempo_value, 2),
        "key": f"{names[tonic_pc]} {mode}",
        "beat_times_seconds": [round(float(x), 4) for x in beats],
        "vocal_notes": vocal_notes,
        "vocal_note_count": len(vocal_notes),
        "analysis_method": "librosa chroma + beat tracking + pYIN pitch tracking",
    }
