import zipfile

import pretty_midi

from aamp.cli import _make_ntrack_package


def test_cli_package_contains_full_midi_per_track_and_android_guide(tmp_path):
    midi = pretty_midi.PrettyMIDI(initial_tempo=100)
    piano = pretty_midi.Instrument(program=0, name="Piano")
    piano.notes.append(pretty_midi.Note(velocity=90, pitch=60, start=0, end=0.5))
    bass = pretty_midi.Instrument(program=38, name="Bass")
    bass.notes.append(pretty_midi.Note(velocity=80, pitch=36, start=0, end=0.5))
    midi.instruments.extend([piano, bass])
    source = tmp_path / "arrangement.mid"
    midi.write(str(source))

    package_dir = tmp_path / "ntrack-import"
    zip_path = tmp_path / "ntrack-android-import.zip"
    _make_ntrack_package(source, package_dir, zip_path)

    assert (package_dir / "00-full-arrangement.mid").is_file()
    assert (package_dir / "01-Piano.mid").is_file()
    assert (package_dir / "02-Bass.mid").is_file()
    guide = (package_dir / "IMPORT-IN-NTRACK.txt").read_text()
    assert "Double-tap a MIDI part" in guide
    with zipfile.ZipFile(zip_path) as archive:
        names = set(archive.namelist())
    assert "00-full-arrangement.mid" in names
    assert "01-Piano.mid" in names
    assert "02-Bass.mid" in names
    assert "IMPORT-IN-NTRACK.txt" in names
