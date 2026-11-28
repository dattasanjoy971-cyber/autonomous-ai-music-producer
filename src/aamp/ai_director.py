"""Optional OpenAI arrangement planner. Returned plans are advisory only."""
from __future__ import annotations
import json
import os


def create_production_plan(brief: str) -> dict:
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("Set OPENAI_API_KEY to use the optional AI planner.")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Install the optional dependency: pip install -e '.[ai]'") from exc
    client = OpenAI()
    response = client.responses.create(
        model=os.getenv("AAMP_MODEL", "gpt-4.1-mini"),
        input=[
            {"role": "system", "content": (
                "Act as a music production planner. Return only valid JSON with keys genre, key, "
                "bpm, mood, sections, instruments, arrangement_notes. Never return code, shell "
                "commands, credentials, or claim that audio has been rendered."
            )},
            {"role": "user", "content": brief},
        ],
    )
    try:
        plan = json.loads(response.output_text.strip())
    except json.JSONDecodeError as exc:
        raise ValueError("The model did not return valid JSON.") from exc
    if not isinstance(plan, dict):
        raise ValueError("The production plan must be a JSON object.")
    return plan
