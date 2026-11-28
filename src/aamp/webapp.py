"""Authenticated upload API for the Android-friendly AI Music Producer web studio."""
from __future__ import annotations

import hmac
import json
import os
import shutil
import uuid
import zipfile
from pathlib import Path
from typing import Annotated

from fastapi import BackgroundTasks, Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse

BASE_DIR = Path(__file__).resolve().parents[2]
WEB_DIR = BASE_DIR / "web"
OUTPUT_DIR = Path(os.getenv("AAMP_OUTPUT_DIR", "/tmp/aamp-jobs"))
MAX_UPLOAD_BYTES = int(os.getenv("AAMP_MAX_UPLOAD_BYTES", str(35 * 1024 * 1024)))
ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac", ".ogg"}
JOBS: dict[str, dict] = {}

app = FastAPI(title="Autonomous AI Music Producer", version="0.3.0")


def _authorized(token: str | None) -> bool:
    expected = os.getenv("AAMP_WEB_TOKEN", "")
    return bool(expected and token and hmac.compare_digest(expected, token))


def require_access(x_app_token: Annotated[str | None, Header()] = None) -> None:
    if not os.getenv("AAMP_WEB_TOKEN"):
        raise HTTPException(
            status_code=503,
            detail="Studio is not configured. Set AAMP_WEB_TOKEN in the hosting environment.",
        )
    if not _authorized(x_app_token):
        raise HTTPException(status_code=401, detail="Invalid studio access token.")


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    page = WEB_DIR / "index.html"
    if not page.is_file():
        raise HTTPException(status_code=500, detail="Studio interface is missing.")
    return page.read_text(encoding="utf-8")


def _run_production(job_id: str, vocal_path: Path, instruments: list[str], style: str) -> None:
    job_dir = OUTPUT_DIR / job_id
    try:
        JOBS[job_id]["status"] = "analyzing"
        from aamp.vocal_analyzer import analyze_vocal
        from aamp.ai_director import create_arrangement_plan
        from aamp.arranger import arrange_around_vocal
        from aamp.ntrack_export import export_ntrack_midi_package

        analysis = analyze_vocal(vocal_path)
        JOBS[job_id]["status"] = "composing"
        plan = create_arrangement_plan(analysis, instruments, style=style)
        analysis["arrangement_plan"] = plan
        (job_dir / "vocal-analysis.json").write_text(
            json.dumps(analysis, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        midi_path = arrange_around_vocal(
            analysis, instruments, job_dir / "backing-arrangement.mid", plan=plan
        )
        ntrack_files = export_ntrack_midi_package(
            midi_path, job_dir / "ntrack-import"
        )
        output_files = [
            midi_path,
            job_dir / "vocal-analysis.json",
            *ntrack_files,
        ]
        audio_rendered = False
        soundfont = os.getenv("AAMP_SOUNDFONT")
        if soundfont and Path(soundfont).is_file() and shutil.which("fluidsynth"):
            JOBS[job_id]["status"] = "rendering_audio"
            from aamp.audio_renderer import render_midi_stems

            rendered = render_midi_stems(midi_path, soundfont, job_dir / "audio")
            output_files.extend(Path(item) for item in rendered["stems"])
            output_files.append(Path(rendered["mix"]))
            audio_rendered = True

        bundle = job_dir / "producer-output.zip"
        with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in output_files:
                archive.write(path, arcname=path.relative_to(job_dir))
        JOBS[job_id].update(
            {
                "status": "completed",
                "key": analysis["key"],
                "tempo_bpm": analysis["tempo_bpm"],
                "duration_seconds": analysis["duration_seconds"],
                "audio_rendered": audio_rendered,
                "midi_tracks_exported": len(ntrack_files) - 2,
                "download": f"/api/jobs/{job_id}/download",
            }
        )
    except Exception as exc:  # Keep the failure visible to the user, not a server traceback.
        JOBS[job_id].update({"status": "failed", "error": str(exc)[:500]})
    finally:
        try:
            vocal_path.unlink(missing_ok=True)
        except OSError:
            pass


@app.post("/api/jobs", dependencies=[Depends(require_access)])
async def create_job(
    background_tasks: BackgroundTasks,
    vocal: UploadFile = File(...),
    instruments: str = Header(default="", alias="X-Instruments"),
    style: str = Header(default="artist choice", alias="X-Production-Style"),
):
    extension = Path(vocal.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=415, detail="Use WAV, MP3, M4A, FLAC or OGG audio.")
    selected = [item.strip().lower() for item in instruments.split(",") if item.strip()]
    if not selected:
        raise HTTPException(status_code=400, detail="Choose at least one instrument.")
    job_id = uuid.uuid4().hex
    job_dir = OUTPUT_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=False)
    vocal_path = job_dir / f"lead-vocal{extension}"
    size = 0
    try:
        with vocal_path.open("wb") as destination:
            while chunk := await vocal.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise HTTPException(status_code=413, detail="Audio upload exceeds the 35 MB limit.")
                destination.write(chunk)
    except Exception:
        shutil.rmtree(job_dir, ignore_errors=True)
        raise
    finally:
        await vocal.close()

    JOBS[job_id] = {"status": "queued"}
    background_tasks.add_task(_run_production, job_id, vocal_path, selected, style[:240])
    return {"job_id": job_id, "status": "queued"}


@app.get("/api/jobs/{job_id}", dependencies=[Depends(require_access)])
def get_job(job_id: str) -> dict:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found. Jobs reset when the server restarts.")
    return {"job_id": job_id, **job}


@app.get("/api/jobs/{job_id}/download", dependencies=[Depends(require_access)])
def download_job(job_id: str):
    job = JOBS.get(job_id)
    bundle = OUTPUT_DIR / job_id / "producer-output.zip"
    if not job or job.get("status") != "completed" or not bundle.is_file():
        raise HTTPException(status_code=404, detail="Production package is not ready.")
    return FileResponse(bundle, filename="autonomous-ai-music-producer-output.zip")
