import pretty_midi
from aamp.composer import compose_midi


def test_compose_creates_four_tracks(tmp_path):
    output = tmp_path / "sample.mid"
    result = compose_midi(output, key="F# minor", bpm=96, bars=2)
    assert result.exists()
    midi = pretty_midi.PrettyMIDI(str(result))
    assert [track.name for track in midi.instruments] == ["Chords", "Bass", "Melody", "Drums"]
    assert all(track.notes for track in midi.instruments)
