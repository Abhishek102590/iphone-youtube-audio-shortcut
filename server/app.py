import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import quote

from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

app = FastAPI(title="YouTube Audio Shortcut API", version="1.0.0")


def _ensure_ffmpeg() -> str | None:
    """Return ffmpeg directory if needed, or None if already on PATH."""
    if shutil.which("ffmpeg"):
        return None
    try:
        import static_ffmpeg

        static_ffmpeg.add_paths()
        ffmpeg_path = shutil.which("ffmpeg")
        if ffmpeg_path:
            return os.path.dirname(ffmpeg_path)
    except Exception:
        pass
    return None


def _cleanup_dir(path: str) -> None:
    shutil.rmtree(path, ignore_errors=True)


def _safe_ascii_filename(name: str) -> str:
    cleaned = re.sub(r'[^\x20-\x7E]', '_', name)
    cleaned = re.sub(r'[\\/:*?"<>|]', '_', cleaned).strip()
    return cleaned or "audio"


@app.get("/")
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/download")
def download_audio(
    background_tasks: BackgroundTasks,
    url: str = Query(..., description="YouTube video URL"),
    format: str = Query("mp3", pattern="^(mp3|wav)$", description="Audio format: mp3 or wav"),
):
    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise HTTPException(status_code=400, detail="Invalid URL. Must start with http:// or https://")

    ffmpeg_dir = _ensure_ffmpeg()
    if not shutil.which("ffmpeg"):
        raise HTTPException(status_code=500, detail="ffmpeg is not available on the server.")

    tmpdir = tempfile.mkdtemp(prefix="yt_audio_")
    output_template = os.path.join(tmpdir, "%(title)s.%(ext)s")

    cmd = [
        sys.executable,
        "-m",
        "yt_dlp",
        "--no-playlist",
        "-f",
        "bestaudio/best",
        "-x",
        "--audio-format",
        format,
        "--audio-quality",
        "0",
        "--add-metadata",
    ]
    if format == "mp3":
        cmd.append("--embed-thumbnail")
    if ffmpeg_dir:
        cmd.extend(["--ffmpeg-location", ffmpeg_dir])
    cmd.extend(["-o", output_template, url])

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired:
        _cleanup_dir(tmpdir)
        raise HTTPException(status_code=504, detail="Download timed out.")

    if proc.returncode != 0:
        _cleanup_dir(tmpdir)
        err_msg = (proc.stderr or proc.stdout or "yt-dlp failed").strip()
        raise HTTPException(status_code=400, detail=err_msg[-500:])

    matches = glob.glob(os.path.join(tmpdir, f"*.{format}"))
    if not matches:
        _cleanup_dir(tmpdir)
        raise HTTPException(status_code=500, detail=f"Converted .{format} file not found.")

    filepath = matches[0]
    filename = os.path.basename(filepath)
    ascii_name = _safe_ascii_filename(filename)
    media_type = "audio/mpeg" if format == "mp3" else "audio/wav"

    background_tasks.add_task(_cleanup_dir, tmpdir)
    return FileResponse(
        path=filepath,
        media_type=media_type,
        filename=filename,
        headers={
            "Content-Disposition": (
                f'attachment; filename="{ascii_name}"; '
                f"filename*=UTF-8''{quote(filename)}"
            )
        },
    )
