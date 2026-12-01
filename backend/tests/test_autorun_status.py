"""
Option A of D-F6-338 (4): the monitor's LabRecorder and autorun lines, read from the newest autorun-*.log (what
autorun already writes). Read-only: nothing here touches autorun, live.py, the recorder or the database.
The texts below are the shapes of the four logs of 30 Nov 2026, with made-up ids; the real logs (git-ignored) are
read too when they are on this machine.
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from app.eeg import autorun_status as st

SID = "11111111-2222-3333-4444-555555555555"
HEAD = f"""log: C:\\somewhere\\backend\\logs\\autorun-20261130-000000.log
waiting for a new session (Play in Unity)...
session {SID}
  LabRecorder file must contain ses-11111111: C:/somewhere/sub-X/ses-11111111/eeg/x.xdf
RECORDING (automatic): AURA + UnityMarkers of SomePC -> C:/somewhere/sub-X/ses-11111111/eeg/x.xdf
recording: automatic (LabRecorderCLI)
live: AURA at 250.0 Hz and UnityMarkers; cutting from the end of S3; EEG rule ica
waiting for S4 (AURA at 250.0 Hz and UnityMarkers)...
live: tap 1/5: clear (peak 12514 uV) - 1 clear so far
"""
TAIL = """live epochs saved before the stop: 378 rows -> logs\\11111111-live_epochs.csv (D-F6-240 (4))
recording stopped (LabRecorderCLI exit 0)
XDF closed.
both streams recorded
autorun ended · exit code 0
"""
NOW = datetime(2026, 11, 30, 18, 30, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _clean_test_participants():
    """Overrides the conftest fixture: no database here."""
    yield


def test_before_play_autorun_waits_and_nothing_records() -> None:
    s = st.parse("log: x\nwaiting for a new session (Play in Unity)...\n", SID, None, NOW)
    assert s == {"recorder": None, "autorun": "WAITING_FOR_PLAY", "exit_code": None, "not_closing": False}


def test_a_session_running_records_and_runs() -> None:      # the aborted start of 16:26 never went further
    s = st.parse(HEAD, SID, None, NOW)
    assert (s["recorder"], s["autorun"], s["not_closing"]) == ("RECORDING", "RUNNING", False)


def test_a_closed_session_says_stopped_and_ended_with_its_exit_code() -> None:   # 16:47 and 19:30
    s = st.parse(HEAD + "session COMPLETED (S9).\n" + TAIL, SID, NOW - timedelta(minutes=5), NOW)
    assert s == {"recorder": "STOPPED", "autorun": "ENDED", "exit_code": 0, "not_closing": False}


def test_closing_is_between_completed_and_the_exit_line() -> None:
    s = st.parse(HEAD + "session COMPLETED (S9).\n", SID, NOW - timedelta(seconds=10), NOW)
    assert (s["recorder"], s["autorun"], s["not_closing"]) == ("RECORDING", "CLOSING", False)   # 10 s: still normal


def test_completed_for_over_30_s_without_the_stop_line_warns() -> None:   # 18:04: the console blocked autorun
    s = st.parse(HEAD + "session COMPLETED (S9).\n", SID, NOW - timedelta(seconds=31), NOW)
    assert s["not_closing"] is True and s["recorder"] == "RECORDING"
    # the database says COMPLETED before the log does: the warning does not wait for autorun's own line
    assert st.parse(HEAD, SID, NOW - timedelta(seconds=31), NOW)["not_closing"] is True
    assert st.parse(HEAD, SID, NOW - timedelta(seconds=30), NOW)["not_closing"] is False


def test_lines_out_of_order_read_the_same() -> None:   # 18:04: taps 2-5 came out after "session COMPLETED"
    late = HEAD + "session COMPLETED (S9).\nlive: tap 2/5: clear (peak 11149 uV) - 2 clear so far\n" + TAIL
    assert st.parse(late, SID, NOW - timedelta(minutes=3), NOW)["autorun"] == "ENDED"


def test_a_manual_recording_says_manual() -> None:
    text = HEAD.replace("RECORDING (automatic): AURA + UnityMarkers of SomePC ->", "NOT recording automatically, reason: x ->") \
               .replace("recording: automatic (LabRecorderCLI)", "recording: manual (LabRecorder GUI) - x")
    s = st.parse(text, SID, NOW - timedelta(minutes=2), NOW)
    assert s["recorder"] == "MANUAL" and s["not_closing"] is False   # nothing of autorun's to close


def test_a_log_of_another_session_says_nothing() -> None:
    assert st.parse(HEAD, "99999999-0000-0000-0000-000000000000", None, NOW) is None


def test_read_takes_the_newest_log_and_survives_a_missing_folder(tmp_path: Path) -> None:
    assert st.read(tmp_path / "nowhere", SID, None, NOW) is None
    assert st.read(tmp_path, SID, None, NOW) is None                      # no log at all
    (tmp_path / "autorun-20261130-164728.log").write_text(HEAD + "session COMPLETED (S9).\n" + TAIL, encoding="utf-8")
    (tmp_path / "autorun-20261130-180408.log").write_text(HEAD, encoding="utf-8")   # the newer one wins, by name
    assert st.read(tmp_path, SID, None, NOW)["autorun"] == "RUNNING"


# ---------- //review of 1 Dec (D-F6-348 (3)): the cases where the lines reassured too much ----------

def test_a_recorder_lost_mid_session_says_manual_and_never_not_closing() -> None:
    lost = (HEAD + "RECORDING STOPPED at 07:12 (LabRecorderCLI exit 1, see logs/x.txt)\n"
            "  its part is kept as C:/somewhere/x_partial.xdf\n"
            "  MANUAL: in LabRecorder press Update, tick AURA and UnityMarkers, Start, now\n")
    assert st.parse(lost, SID, None, NOW)["recorder"] == "MANUAL"
    done = lost + "session COMPLETED (S9). Now Stop in LabRecorder.\n"
    got = st.parse(done, SID, NOW - timedelta(seconds=120), NOW)
    assert (got["recorder"], got["autorun"], got["not_closing"]) == ("MANUAL", "CLOSING", False)


def test_autorun_ended_without_the_stop_line_does_not_say_recording() -> None:   # Ctrl+C or a crash: finally stops it
    got = st.parse(HEAD + "Traceback (most recent call last):\nautorun ended · exit code 1\n", SID, None, NOW)
    assert got == {"recorder": "STOPPED", "autorun": "ENDED", "exit_code": 1, "not_closing": False}


def test_autorun_dead_before_play_is_not_waiting() -> None:   # 12 Nov: the database refused the connection
    text = "log: x\nwaiting for a new session (Play in Unity)...\nTraceback (most recent call last):\nautorun ended · exit code 1\n"
    assert st.parse(text, SID, None, NOW) == {"recorder": None, "autorun": "ENDED", "exit_code": 1, "not_closing": False}


def test_a_second_autorun_waiting_does_not_hide_the_running_session(tmp_path: Path) -> None:
    (tmp_path / "autorun-20261201-170101.log").write_text(HEAD, encoding="utf-8")
    (tmp_path / "autorun-20261201-170336.log").write_text("log: x\nwaiting for a new session (Play in Unity)...\n", encoding="utf-8")
    assert st.read(tmp_path, SID, None, NOW)["autorun"] == "RUNNING"
    assert st.read(tmp_path, "99999999-0000-0000-0000-000000000000", None, NOW) is None   # still another session's


def test_read_never_raises(tmp_path: Path, monkeypatch) -> None:
    (tmp_path / "autorun-20261201-170101.log").write_text(HEAD, encoding="utf-8")
    monkeypatch.setattr(st, "parse", lambda *a: 1 / 0)
    assert st.read(tmp_path, SID, None, NOW) is None


REAL = sorted(Path("logs").glob("autorun-20261130-*.log"))


@pytest.mark.skipif(len(REAL) < 4, reason="the 30 Nov logs are git-ignored and not on this machine")
def test_the_four_real_logs_of_30_nov() -> None:
    def of(name: str, completed_s_ago: int | None):
        text = next(p for p in REAL if name in p.name).read_text(encoding="utf-8", errors="replace")
        sid = next(line.split()[1] for line in text.splitlines() if line.startswith("session ") and len(line.split()) == 2)
        return st.parse(text, sid, None if completed_s_ago is None else NOW - timedelta(seconds=completed_s_ago), NOW)

    assert (of("162642", None)["recorder"], of("162642", None)["autorun"]) == ("RECORDING", "RUNNING")   # aborted start
    for name in ("164728", "180408", "193015"):
        assert of(name, 600) == {"recorder": "STOPPED", "autorun": "ENDED", "exit_code": 0, "not_closing": False}
    # 18:04 as the monitor would have seen it at 18:26, with the console blocked: the log stops at COMPLETED
    blocked = next(p for p in REAL if "180408" in p.name).read_text(encoding="utf-8", errors="replace")
    cut = blocked[:blocked.index("session COMPLETED (S9).") + len("session COMPLETED (S9).\n")]
    sid = next(line.split()[1] for line in cut.splitlines() if line.startswith("session ") and len(line.split()) == 2)
    assert st.parse(cut, sid, NOW - timedelta(seconds=45), NOW)["not_closing"] is True
