"""
The monitor's LabRecorder and autorun lines (option A of D-F6-338 (4)), read from the newest autorun-*.log: what
autorun.py already writes, line by line, log first (autorun._Tee). Read-only: it touches neither autorun, live.py,
the recorder nor the database. Behind MONITOR_AUTORUN_STATUS, off by default.

shortcut: it sees what autorun wrote, not whether the recorder is alive, nor a console blocked mid-session (the log
still gets each thread's first line). Upgrade to autorun's own heartbeat (option B) after the pilot.
"""

from datetime import datetime
from pathlib import Path

LOG_DIR = Path("logs")  # backend/logs: the same folder on the PC (autorun) and in the container (/app/logs)
NOT_CLOSING_S = 30  # autorun stops the recorder right after S9; over this without its line, look at its window


def parse(text: str, session_id: str, completed_at: datetime | None, now: datetime) -> dict | None:
    """The status in one autorun log for this session; None when the log is another session's.
    Presence of each line, not its order: a blocked console releases lines late (30 Nov, 18:04)."""
    lines = text.splitlines()
    sessions = [line.split()[1] for line in lines if line.startswith("session ") and len(line.split()) == 2]
    ended = next((line for line in lines if line.startswith("autorun ended")), None)
    exit_code = int(ended.rsplit(" ", 1)[1]) if ended and ended.rsplit(" ", 1)[1].lstrip("-").isdigit() else None
    if not sessions:  # an autorun that died before Play (database down) is not waiting (//review, 1 Dec)
        return {"recorder": None, "autorun": "ENDED" if ended else "WAITING_FOR_PLAY", "exit_code": exit_code,
                "not_closing": False}
    if sessions[0] != session_id:
        return None
    has = lambda start: any(line.startswith(start) for line in lines)  # noqa: E731
    # a recorder lost mid-session (autorun.recording_lost) sends the operator to the LabRecorder window: manual
    manual = has("recording: manual") or has("RECORDING STOPPED at")
    # autorun's finally stops the recorder without a line: once autorun ended, nothing records (//review, 1 Dec)
    stopped = has("recording stopped") or ended is not None
    recorder = "MANUAL" if manual else "STOPPED" if stopped else "RECORDING" if has("RECORDING (automatic)") else None
    autorun = "ENDED" if ended else "CLOSING" if has("session COMPLETED") else "RUNNING"
    late = completed_at is not None and (now - completed_at).total_seconds() > NOT_CLOSING_S
    return {"recorder": recorder, "autorun": autorun, "exit_code": exit_code,
            "not_closing": bool(late and not (manual or stopped or ended))}


def read(log_dir: Path, session_id: str, completed_at: datetime | None, now: datetime) -> dict | None:
    """parse() of the newest log (the name carries its start time), or of the one before it when the newest is an
    autorun still waiting for Play (a second window opened mid-session). None: no log, or it cannot be read.
    Never raises: the monitor polls this every second."""
    try:
        texts = [p.read_text(encoding="utf-8", errors="replace")
                 for p in sorted(log_dir.glob("autorun-*.log"), key=lambda p: p.name, reverse=True)[:3]]
        if not texts:
            return None
        # the newest log that has reached Play; one that is still waiting does not hide the session before it
        played = next((t for t in texts if any(line.startswith("session ") for line in t.splitlines())), texts[0])
        return parse(played, session_id, completed_at, now)
    except Exception:  # noqa: BLE001
        return None
