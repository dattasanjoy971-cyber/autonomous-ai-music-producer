from aamp.arranger import arrange_around_vocal
import pretty_midi


def test_arranger_uses_selected_instruments_and_vocal_duration(tmp_path):
    analysis = {"key": "F# minor", "tempo_bpm": 96, "duration_seconds": 8.0, "vocal_notes": []}
    output = arrange_around_vocal(analysis, ["piano", "bass", "drums"], tmp_path / "backing.mid")
    midi = pretty_midi.PrettyMIDI(str(output))
    assert [track.name for track in midi.instruments] == ["Acoustic Grand Piano", "Synth Bass 1", "Drums"]
    assert all(track.notes for track in midi.instruments)
    assert max(note.end for track in midi.instruments for note in track.notes) <= 8.0


def test_arranger_requires_user_instrument_selection():
    analysis = {"key": "F# minor", "tempo_bpm": 96, "duration_seconds": 8.0}
    try:
        arrange_around_vocal(analysis, [], "unused.mid")
    except ValueError as exc:
        assert "which instruments" in str(exc)
    else:
        raise AssertionError("Expected a clear error when no instruments are selected.")
