"""Command-line interface."""
from pathlib import Path
import json
import zipfile

import typer
from rich import print

from aamp.composer import compose_midi

app = typer.Typer(help="Autonomous AI Music Producer")


def _make_ntrack_package(midi_path: Path, package_dir: Path, zip_path: Path) -> None:
    """Create a full MIDI, one MIDI per instrument, manifest, and Android ZIP."""
    from aamp.ntrack_export import export_ntrack_midi_package

    package_dir.mkdir(parents=True, exist_ok=True)
    exported = export_ntrack_midi_package(midi_path, package_dir)
    guide = package_dir / "IMPORT-IN-NTRACK.txt"
    guide.write_text(
        "n-Track Studio Android MIDI import\\n"
        "1. Extract this ZIP in Files / My Files.\\n"
        "2. In n-Track, open your song and keep a backup copy.\\n"
        "3. Use Add Track / Import audio file and select a .mid file.\\n"
        "4. Import 00-full-arrangement.mid for all parts, OR import the numbered\\n"
        "   instrument .mid files one by one for separate tracks. Do not import\\n"
        "   both the full arrangement and the individual files unless you want duplicates.\\n"
        "5. Double-tap a MIDI part to open Piano Roll and edit notes/velocity.\\n"
        "6. Assign the desired instrument sound to each imported track.\\n"
        "Original vocal is not included in the MIDI package; keep it in your song.\\n",
        encoding="utf-8",
    )
    exported.append(guide)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in exported:
            archive.write(file_path, arcname=file_path.name)
    print(f"[green]n-Track MIDI package:[/green] {package_dir}")
    print(f"[green]Android ZIP:[/green] {zip_path}")


@app.command()
def compose(
    key: str = typer.Option("F# minor", help="Musical key, e.g. 'F# minor'."),
    bpm: int = typer.Option(96, min=40, max=220),
    bars: int = typer.Option(8, min=1, max=128),
    style: str = typer.Option("minor_pop", help="minor_pop, emotional, or cinematic."),
    out: Path = typer.Option(Path("output/demo.mid"), help="Destination MIDI file."),
) -> None:
    """Generate a standalone MIDI sketch without a vocal recording."""
    path = compose_midi(out, key=key, bpm=bpm, bars=bars, style=style)
    print(f"[green]MIDI created:[/green] {path}")


@app.command()
def arrange(
    vocal: Path = typer.Argument(..., exists=True, readable=True),
    instruments: str = typer.Option(
        ..., help="Comma-separated instrument names: piano,guitar,bass,drums,pad,strings,flute,synth"
    ),
    out: Path = typer.Option(Path("output/backing.mid")),
    analysis_out: Path = typer.Option(Path("output/vocal-analysis.json")),
    style: str = typer.Option("artist choice", help="Desired genre, mood or production direction."),
    package_dir: Path = typer.Option(
        Path("output/ntrack-import"), help="Folder for full and per-instrument MIDI files."
    ),
    package_zip: Path = typer.Option(
        Path("output/ntrack-android-import.zip"), help="ZIP ready to transfer to Android."
    ),
) -> None:
    """Analyze a vocal, arrange it, and package editable MIDI files for n-Track Android."""
    from aamp.arranger import arrange_around_vocal
    from aamp.ai_director import create_arrangement_plan
    from aamp.vocal_analyzer import analyze_vocal

    report = analyze_vocal(vocal)
    selected = [item.strip().lower() for item in instruments.split(",") if item.strip()]
    plan = create_arrangement_plan(report, selected, style=style)
    report["arrangement_plan"] = plan
    analysis_out.parent.mkdir(parents=True, exist_ok=True)
    analysis_out.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    result = arrange_around_vocal(report, selected, out, plan=plan)
    _make_ntrack_package(result, package_dir, package_zip)
    print(f"[green]Vocal analyzed:[/green] {report['key']}, {report['tempo_bpm']} BPM")
    print(f"[green]AI arrangement created:[/green] {result}")
    print(f"[green]Analysis and plan saved:[/green] {analysis_out}")


@app.command("ntrack-package")
def ntrack_package(
    midi: Path = typer.Argument(..., exists=True, readable=True),
    package_dir: Path = typer.Option(Path("output/ntrack-import")),
    package_zip: Path = typer.Option(Path("output/ntrack-android-import.zip")),
) -> None:
    """Package an existing multitrack MIDI for import into n-Track Studio Android."""
    _make_ntrack_package(midi, package_dir, package_zip)


@app.command()
def plan(brief: str) -> None:
    """Create a text-only AI production brief (no audio rendering)."""
    from aamp.ai_director import create_arrangement_plan

    sample = {
        "key": "F# minor", "tempo_bpm": 96, "duration_seconds": 20.0,
        "beat_times_seconds": [], "vocal_notes": [], "vocal_note_count": 0,
    }
    instruments = ["piano", "bass", "drums", "pad"]
    print(json.dumps(
        create_arrangement_plan(sample, instruments, style=brief),
        ensure_ascii=False, indent=2,
    ))


@app.command()
def render(
    midi: Path = typer.Argument(..., exists=True, readable=True),
    soundfont: Path = typer.Option(..., exists=True, readable=True, help="Path to a licensed .sf2 SoundFont."),
    out_dir: Path = typer.Option(Path("output/rendered")),
) -> None:
    """Render MIDI tracks to separate WAV stems and create an automatic master mix."""
    from aamp.audio_renderer import render_midi_stems

    result = render_midi_stems(midi, soundfont, out_dir)
    print(f"[green]Rendered {result['stem_count']} audio stems.[/green]")
    print(f"[green]Mastered mix:[/green] {result['mix']}")
