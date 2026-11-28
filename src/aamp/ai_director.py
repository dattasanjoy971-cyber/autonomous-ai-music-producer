"""AI arrangement director: converts vocal analysis into an executable song plan."""
from __future__ import annotations

import json
import os
from typing import Any

PLAN_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "genre": {"type": "string"},
        "mood": {"type": "string"},
        "key": {"type": "string"},
        "tempo_bpm": {"type": "number"},
        "sections": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "start_bar": {"type": "integer"},
                    "end_bar": {"type": "integer"},
                    "energy": {"type": "number"},
                },
                "required": ["name", "start_bar", "end_bar", "energy"],
                "additionalProperties": False,
            },
        },
        "bar_plan": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "chord_root": {"type": "integer"},
                    "chord_quality": {
                        "type": "string",
                        "enum": ["major", "minor", "diminished", "sus2", "sus4"],
                    },
                    "energy": {"type": "number"},
                    "section": {"type": "string"},
                },
                "required": ["chord_root", "chord_quality", "energy", "section"],
                "additionalProperties": False,
            },
        },
        "instrument_roles": {
            "type": "object",
            "additionalProperties": {"type": "string"},
        },
        "production_notes": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "genre", "mood", "key", "tempo_bpm", "sections", "bar_plan",
        "instrument_roles", "production_notes",
    ],
    "additionalProperties": False,
}


def _validate_plan(plan: dict[str, Any], expected_bars: int, instruments: list[str]) -> dict:
    if not isinstance(plan, dict):
        raise ValueError("AI arrangement must be a JSON object.")
    bars = plan.get("bar_plan")
    if not isinstance(bars, list) or len(bars) != expected_bars:
        raise ValueError(f"AI must return exactly {expected_bars} bar plans.")
    for index, bar in enumerate(bars):
        if not 0 <= int(bar["chord_root"]) <= 11:
            raise ValueError(f"Invalid chord root in bar {index + 1}.")
        if not 0 <= float(bar["energy"]) <= 1:
            raise ValueError(f"Invalid energy value in bar {index + 1}.")
    roles = plan.get("instrument_roles", {})
    if not isinstance(roles, dict):
        raise ValueError("instrument_roles must be an object.")
    plan["instrument_roles"] = {
        name: str(roles.get(name, "support")) for name in instruments
    }
    return plan


def create_arrangement_plan(
    analysis: dict, instruments: list[str], style: str = "artist choice"
) -> dict:
    """Ask the hosted model for a structured, bar-by-bar arrangement plan."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Set OPENAI_API_KEY in the secure runtime environment to enable AI arrangement."
        )
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Install the AI extra: pip install -e '.[ai]'") from exc

    duration = float(analysis["duration_seconds"])
    bpm = float(analysis["tempo_bpm"])
    expected_bars = max(1, int(duration / (60.0 / bpm * 4) + 0.999))
    compact_analysis = {
        "key_estimate": analysis.get("key"),
        "tempo_bpm_estimate": bpm,
        "duration_seconds": duration,
        "beat_times_seconds": analysis.get("beat_times_seconds", [])[:512],
        "vocal_notes": analysis.get("vocal_notes", [])[:300],
        "vocal_note_count": analysis.get("vocal_note_count", 0),
        "expected_bars": expected_bars,
    }
    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=os.getenv("AAMP_MODEL", "gpt-4.1"),
        instructions=(
            "You are an expert record producer, arranger, composer and vocal-aware music director. "
            "Create a musically coherent, original arrangement around the supplied lead vocal. "
            "Respect the detected vocal key, tempo, timing and pitch contour; do not overwrite the "
            "lead vocal. Infer phrase gaps from vocal note timing. Create a real song form with "
            "intro, verse, pre-chorus, chorus, bridge and outro when appropriate; section ranges "
            "must cover the whole song without exceeding the requested bar count. Use tension and "
            "release, harmonic movement, rhythmic contrast, instrument dynamics and tasteful fills. "
            "Assign a useful role to every selected instrument. Return exactly one bar_plan item per "
            "expected bar. chord_root is pitch class 0=C through 11=B. Keep energy between 0 and 1. "
            "Make the plan executable, not generic prose. Never claim audio has been rendered."
        ),
        input=json.dumps(
            {"analysis": compact_analysis, "selected_instruments": instruments, "style": style},
            ensure_ascii=False,
        ),
        text={
            "format": {
                "type": "json_schema",
                "name": "vocal_led_arrangement",
                "strict": True,
                "schema": PLAN_SCHEMA,
            }
        },
    )
    try:
        plan = json.loads(response.output_text)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("The AI director did not return a valid structured arrangement.") from exc
    return _validate_plan(plan, expected_bars, instruments)
