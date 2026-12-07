"""
X2 (tasks/todo.md): replay.py with the EEG. Every S7 decision gets the window an eeg source gives (from an XDF:
the epochs cut as live.py cuts them, D-F6-171), except while EEG_STATUS said the process was down, as live did not
have it either. Without a source the replay is the one it always was. No database.
"""

import json

import pytest

from app.adaptation import replay
from tests import scripted_sessions as S

COUNTED = {"counted": True, "non_poor": 4, "clean_s": 9.0,
           "z": {"engagement_index": 0.1, "theta_fz": 0.2, "alpha_parietal": 0.3, "theta_beta": 0.0}}


@pytest.fixture(autouse=True)
def _clean_test_participants():
    """Overrides the conftest fixture: these tests do not touch the database."""
    yield


def _events() -> list[dict]:
    return S.events(S.SLOW_ERRORS)


def _status(after_id: float, status: str, elapsed_ms: int) -> dict:
    return {"id": after_id, "session_id": S.SLOW_ERRORS, "event_type": "EEG_STATUS",
            "payload": {"status": status, "session_elapsed_ms": elapsed_ms}}


def test_an_exported_file_is_read_by_session_prefix(tmp_path) -> None:
    path = tmp_path / "events.json"
    path.write_text(json.dumps({"events": S.events(S.STEADY) + _events()}), encoding="utf-8")
    assert replay.load_from_file(path, S.SLOW_ERRORS[:36]) == _events()
    with pytest.raises(SystemExit):
        replay.load_from_file(path, "5c21a000")       # both sessions start like this


def test_without_an_eeg_source_no_decision_has_an_eeg_block() -> None:
    _, rows = replay.replay(_events())
    assert rows and all(r["decision"].eeg is None for r in rows)


def test_with_a_source_every_s7_decision_has_its_window() -> None:
    seen = []

    def source(first_start_ms, decision_ms):
        seen.append((first_start_ms, decision_ms))
        return COUNTED

    _, rows = replay.replay(_events(), eeg_source=source)
    assert len(seen) == len(rows)
    assert all(r["decision"].eeg["counted"] is True for r in rows)
    assert all(lo <= hi for lo, hi in seen)


def test_a_window_while_the_process_was_down_does_not_count() -> None:
    events = _events()
    _, rows = replay.replay(events, eeg_source=lambda *_: COUNTED)
    answered = [r["trial"].answered_ms for r in rows]
    down_at, up_at = answered[3] - 1, answered[6] - 1          # down before the 4th decision, back before the 7th
    # stored at the end, as the backend writes them; the replay reads them by their time
    with_status = events + [_status(10**9, "PROCESS_DOWN", down_at), _status(10**9 + 1, "CONNECTED", up_at)]
    _, rows = replay.replay(with_status, eeg_source=lambda *_: COUNTED)
    counted = [r["decision"].eeg["counted"] for r in rows]
    assert counted[:3] == [True] * 3 and counted[3:6] == [False] * 3 and all(counted[6:])


def test_hitches_over_100_ms_per_state() -> None:
    markers = [(1.0, {"event": "FRAME_HITCH", "duration_ms": 150.0, "state": "S7_EXPERIMENTAL_RETRIEVAL"}),
               (2.0, {"event": "FRAME_HITCH", "duration_ms": 90.0, "state": "S7_EXPERIMENTAL_RETRIEVAL"}),
               (3.0, {"event": "FRAME_HITCH", "duration_ms": 120.0, "state": "S4_EEG_BASELINE"}),
               (4.0, {"event": "STATE_ENTERED", "state": "S8_IMMEDIATE_ASSESSMENT"})]
    assert replay.hitches_per_state(markers) == {"S7_EXPERIMENTAL_RETRIEVAL": (1, 150.0), "S4_EEG_BASELINE": (1, 120.0)}


def test_the_ica_model_a_decision_saw_stops_holding_at_the_switch() -> None:
    """D-F6-341: replay gives each window the ICA as live had it at that decision (the switch is an LSL time)."""
    from app.adaptation.replay import ica_at

    cut = [{"lsl_start": 97.5, "start_ms": None}, {"lsl_start": 100.0, "start_ms": 1_000}]   # the 1st: no clock yet
    held = {"identified": True, "corr": 0.9}
    assert ica_at(held, cut, 50_000) == held and ica_at(None, cut, 50_000) is None
    switched = {**held, "switched_to_nosound_at": 110.0, "switch_reason": "F3 out after S6"}   # = 11 000 ms
    assert ica_at(switched, cut, 10_999) == held          # decided before the switch: the ICA still held
    assert ica_at(switched, cut, 11_000) == switched      # from the switch on: fallback (2)
    assert ica_at(switched, cut[:1], 10_000) == switched  # no epoch on the session clock: the careful side
