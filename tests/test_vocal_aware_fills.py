import pretty_midi

from aamp.arranger import arrange_around_vocal


def test_melodic_fill_stays_out_of_detected_vocal_phrases(tmp_path):
    analysis = {
        "key": "F# minor",
        "tempo_bpm": 120,
        "duration_seconds": 2.0,
        "vocal_notes": [{"pitch": 69, "start": 0.0, "end": 2.0}],
    }
    output = arrange_around_vocal(analysis, ["flute"], tmp_path / "fills.mid")
    midi = pretty_midi.PrettyMIDI(str(output))
    assert midi.instruments[0].notes == []
