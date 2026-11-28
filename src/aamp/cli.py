"""Command-line interface."""
from pathlib import Path
import json
import typer
from rich import print
from aamp.composer import compose_midi

app = typer.Typer(help="Autonomous AI Music Producer")


@app.command()
def compose(key: str = typer.Option("F# minor", help="Musical key, e.g. 'F# minor'."),
            bpm: int = typer.Option(96, min=40, max=220),
            bars: int = typer.Option(8, min=1, max=128),
            style: str = typer.Option("minor_pop", help="minor_pop, emotional, or cinematic."),
            out: Path = typer.Option(Path("output/demo.mid"), help="Destination MIDI file.")) -> None:
    """Generate a standalone MIDI sketch without a vocal recording."""
    path = compose_midi(out, key=key, bpm=bpm, bars=bars, style=style)
    print(f"[green]MIDI created:[/green] {path}")


@app.command()
def arrange(
    vocal: Path = typer.Argument(..., exists=True, readable=True),
    instruments: str = typer.Option(..., help="Comma-separated instrument names: piano,guitar,bass,drums,pad,strings,flute,synth"),
    out: Path = typer.Option(Path("output/backing.mid")),
    analysis_out: Path = typer.Option(Path("output/vocal-analysis.json")),
) -> None:
    """Analyze a vocal recording and arrange selected backing instruments around it."""
    from aamp.vocal_analyzer import analyze_vocal
    from aamp.arranger import arrange_around_vocal

    report = analyze_vocal(vocal)
    analysis_out.parent.mkdir(parents=True, exist_ok=True)
    analysis_out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    selected = [item.strip() for item in instruments.split(",") if item.strip()]
    result = arrange_around_vocal(report, selected, out)
    print(f"[green]Vocal analyzed:[/green] {report['key']}, {report['tempo_bpm']} BPM")
    print(f"[green]Backing MIDI created:[/green] {result}")
    print(f"[green]Vocal analysis saved:[/green] {analysis_out}")


@app.command()
def plan(brief: str) -> None:
    """Create an optional AI production plan from a text brief."""
    from aamp.ai_director import create_production_plan
    print(json.dumps(create_production_plan(brief), ensure_ascii=False, indent=2))
