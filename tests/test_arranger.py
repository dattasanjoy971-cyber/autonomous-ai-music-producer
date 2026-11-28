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


def test_arranger_executes_ai_chord_and_energy_plan(tmp_path):
    analysis = {"key": "F# minor", "tempo_bpm": 96, "duration_seconds": 8.0}
    plan = {
        "bar_plan": [
            {"chord_root": 9, "chord_quality": "major", "energy": 0.3, "section": "verse"},
            {"chord_root": 4, "chord_quality": "minor", "energy": 0.9, "section": "chorus"},
            {"chord_root": 9, "chord_quality": "major", "energy": 0.3, "section": "verse"},
            {"chord_root": 4, "chord_quality": "minor", "energy": 0.9, "section": "chorus"},
        ],
        "instrument_roles": {"piano": "arp", "bass": "bass"},
    }
    output = arrange_around_vocal(
        analysis, ["piano", "bass"], tmp_path / "planned.mid", plan=plan
    )
    midi = pretty_midi.PrettyMIDI(str(output))
    assert len(midi.instruments) == 2
    assert len(midi.instruments[0].notes) > 4


def test_counter_melody_answers_only_in_vocal_gaps(tmp_path):
    analysis = {
        "key": "F# minor",
        "tempo_bpm": 120,
        "duration_seconds": 4.0,
        "vocal_notes": [
            {"pitch": 69, "start": 0.0, "end": 0.7},
            {"pitch": 71, "start": 1.2, "end": 1.8},
            {"pitch": 73, "start": 2.6, "end": 3.1},
        ],
    }
    output = arrange_around_vocal(
        analysis, ["flute"], tmp_path / "counter.mid"
    )
    midi = pretty_midi.PrettyMIDI(str(output))
    notes = midi.instruments[0].notes
    assert notes
    assert all(note.start >= 0.74 for note in notes)
    assert all(
        not (vocal["start"] - 0.08 <= note.start <= vocal["end"] + 0.10)
        for note in notes for vocal in analysis["vocal_notes"]
    )


def test_guitar_strum_and_four_bar_drum_fill_are_editable(tmp_path):
    analysis = {
        "key": "C major", "tempo_bpm": 120, "duration_seconds": 8.0,
        "vocal_notes": [],
    }
    plan = {
        "bar_plan": [
            {"chord_root": 0, "chord_quality": "major", "energy": 0.9, "section": "chorus"}
            for _ in range(4)
        ],
        "instrument_roles": {"guitar": "strum"},
    }
    output = arrange_around_vocal(
        analysis, ["guitar", "drums"], tmp_path / "groove.mid", plan=plan
    )
    midi = pretty_midi.PrettyMIDI(str(output))
    guitar, drums = midi.instruments
    assert len(guitar.notes) >= 36
    assert any(note.pitch == 45 for note in drums.notes)
    assert all(1 <= note.velocity <= 127 for track in midi.instruments for note in track.notes)
