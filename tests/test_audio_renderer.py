import pretty_midi
import pytest

from aamp.audio_renderer import render_midi_stems


def test_renderer_rejects_midi_without_tracks(tmp_path):
    midi_path = tmp_path / "empty.mid"
    pretty_midi.PrettyMIDI().write(str(midi_path))
    soundfont = tmp_path / "soundfont.sf2"
    soundfont.write_bytes(b"placeholder")
    with pytest.raises(ValueError, match="no instrument tracks"):
        render_midi_stems(midi_path, soundfont, tmp_path / "rendered")
