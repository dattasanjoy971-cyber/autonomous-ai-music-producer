import json

import pretty_midi

from aamp.ntrack_export import export_ntrack_midi_package


def test_exports_full_and_individual_editable_midi_tracks(tmp_path):
    midi = pretty_midi.PrettyMIDI(initial_tempo=96)
    piano = pretty_midi.Instrument(program=0, name="Acoustic Grand Piano")
    piano.notes.append(pretty_midi.Note(velocity=90, pitch=60, start=0, end=0.5))
    bass = pretty_midi.Instrument(program=38, name="Synth Bass 1")
    bass.notes.append(pretty_midi.Note(velocity=80, pitch=36, start=0, end=0.5))
    drums = pretty_midi.Instrument(program=0, is_drum=True, name="Drums")
    drums.notes.append(pretty_midi.Note(velocity=100, pitch=36, start=0, end=0.1))
    midi.instruments.extend([piano, bass, drums])
    source = tmp_path / "arrangement.mid"
    midi.write(str(source))

    output = tmp_path / "ntrack-import"
    files = export_ntrack_midi_package(source, output)

    assert len(files) == 5  # full MIDI + three track MIDI files + manifest
    full = pretty_midi.PrettyMIDI(str(output / "00-full-arrangement.mid"))
    assert [track.name for track in full.instruments] == [
        "Acoustic Grand Piano", "Synth Bass 1", "Drums"
    ]
    piano_file = pretty_midi.PrettyMIDI(
        str(output / "01-Acoustic-Grand-Piano.mid")
    )
    assert len(piano_file.instruments) == 1
    assert piano_file.instruments[0].notes[0].pitch == 60
    assert piano_file.instruments[0].notes[0].velocity == 90
    manifest = json.loads((output / "ntrack-midi-manifest.json").read_text())
    assert [item["track_name"] for item in manifest["tracks"]] == [
        "Acoustic Grand Piano", "Synth Bass 1", "Drums"
    ]
