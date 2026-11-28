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
    """Generate a multi-track MIDI sketch."""
    path = compose_midi(out, key=key, bpm=bpm, bars=bars, style=style)
    print(f"[green]MIDI created:[/green] {path}")


@app.command()
def plan(brief: str) -> None:
    """Create an optional AI production plan from a text brief."""
    from aamp.ai_director import create_production_plan
    print(json.dumps(create_production_plan(brief), ensure_ascii=False, indent=2))
