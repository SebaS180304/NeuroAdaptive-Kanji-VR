"""
D-F6-344 and D-F6-345 (tasks/plan.md, Tue 1 Dec): the monitor's layout with traces on and the indices where the EEG
does not decide. Two switches, both off by default: MONITOR_LAYOUT_TR adds `layout` with B1 (the EEG status line,
Contenido_UI_Monitor_Indices.md §8.7); MONITOR_INDICES_NO_EEG adds, in BEHAVIOR_ADAPTIVE and STATIC, `decides` and the
z of each 3-trial window, computed read-only with window.evaluate. Off, the snapshot is the one of before.
"""

import json
import math

import pytest

from app.api.routes.research import eeg_line
from tests.test_projection_adaptation import S7, _exec, session  # noqa: F401
from tests.test_research_live import S4, S5, S6, live_session, mi_on, whole_session, window_on  # noqa: F401


def ep(state, valid=True, grey=False):
    return {"state": state, "valid": valid, "grey": grey}


def run(n_poor, n=24, state=S6):
    return [ep(state, valid=False)] * n_poor + [ep(state)] * (n - n_poor)


def test_b1_before_the_first_epochs_only_says_that_eeg_arrives():
    assert eeg_line([], "S2_VR_TUTORIAL", 0)["state"] == "ARRIVING"
    assert eeg_line([], "SR_BLOCK_R", None)["state"] == "ARRIVING"   # block R sits before S3


def test_b1_before_s6_is_ok_even_when_every_epoch_is_red():
    got = eeg_line(run(24, state=S4), S5, 0)
    assert got == {"state": "OK_BEFORE_S6", "poor": 24, "of": 24, "gap_s": None}


def test_b1_grey_epochs_do_not_count():
    eyes_closed = [ep(S4, valid=False, grey=True)] * 10
    assert eeg_line(eyes_closed + run(3, n=6, state=S4), S4, 0) == {"state": "OK_BEFORE_S6", "poor": 3, "of": 6, "gap_s": None}


def test_b1_gives_the_real_count_since_s6_until_it_has_24_epochs():   # D-F6-361: it rises even if the ICA never comes
    got = eeg_line(run(24, state=S5) + run(5, n=23), S6, 0)
    assert got == {"state": "COUNTING", "poor": 5, "of": 23, "gap_s": None}
    assert eeg_line(run(24, state=S5), S6, 0) == {"state": "COUNTING", "poor": 0, "of": 0, "gap_s": None}


def test_b1_a_silent_live_py_has_its_own_line_and_from_s9_it_has_ended():   # D-F6-361
    assert eeg_line(run(0), S7, 80, 9.6) == {"state": "NO_LIVE", "poor": None, "of": None, "gap_s": 9}
    assert eeg_line(run(0), S7, 80, 5.0)["state"] == "OK"
    assert eeg_line(run(0), S7, 7400, 9.6)["state"] == "NO_EEG"              # no samples either: that is the line
    assert eeg_line(run(0), "S9_SESSION_SUMMARY", 80, 60.0) == {"state": "ENDED", "poor": None, "of": None, "gap_s": None}
    assert eeg_line(run(0), "S9_SESSION_SUMMARY", 80, 1.0)["state"] == "OK"  # still running in the first seconds of S9


@pytest.mark.parametrize("poor, state", [(8, "OK"), (12, "CHECK")])
def test_b1_thresholds_from_s6(poor, state):
    assert eeg_line(run(poor), S7, 0) == {"state": state, "poor": poor, "of": 24, "gap_s": None}


def test_b1_between_9_and_11_keeps_the_last_state_both_ways():
    good, bad = ep(S6), ep(S6, valid=False)
    from_ok = [good] * 24 + [bad] * 10                      # last 24: 10 red, coming from OK
    assert eeg_line(from_ok, S7, 0) == {"state": "OK", "poor": 10, "of": 24, "gap_s": None}
    from_check = [bad] * 24 + [good] * 14                   # last 24: 10 red, coming from Check
    assert eeg_line(from_check, S7, 0) == {"state": "CHECK", "poor": 10, "of": 24, "gap_s": None}


def test_b1_no_eeg_after_5_s_without_samples_at_any_stage():
    assert eeg_line(run(0), S7, 4999)["state"] == "OK"
    assert eeg_line(run(0), S7, 7400) == {"state": "NO_EEG", "poor": None, "of": None, "gap_s": 7}
    assert eeg_line([], "S1_WELCOME_ORIENTATION", 5000)["state"] == "NO_EEG"


@pytest.fixture
def layout_on(monkeypatch, mi_on, window_on):  # noqa: F811
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "monitor_layout_tr", True)


@pytest.fixture
def no_eeg_on(monkeypatch, layout_on):
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "monitor_indices_no_eeg", True)


@pytest.mark.asyncio
async def test_with_the_layout_switch_off_the_snapshot_only_gains_a_null_layout(client, whole_session, mi_on, window_on, monkeypatch):  # noqa: F811
    from app.config import get_settings

    before = (await client.get(f"/research/sessions/{whole_session}/live")).json()
    assert before["layout"] is None and "decides" not in before["indices"]["session"]
    monkeypatch.setattr(get_settings(), "monitor_indices_no_eeg", True)   # alone it adds nothing: it needs the layout
    alone = (await client.get(f"/research/sessions/{whole_session}/live")).json()
    assert alone["layout"] is None and alone["indices"] == before["indices"] and alone["decisions"] == before["decisions"]


@pytest.mark.asyncio
async def test_the_layout_switch_adds_b1_and_changes_nothing_else(client, whole_session, mi_on, window_on, monkeypatch):  # noqa: F811
    from app.config import get_settings

    await _exec("UPDATE eeg_sessions SET eeg_gap_ms = 80 WHERE session_id = :s", s=whole_session)
    before = (await client.get(f"/research/sessions/{whole_session}/live")).json()
    monkeypatch.setattr(get_settings(), "monitor_layout_tr", True)
    after = (await client.get(f"/research/sessions/{whole_session}/live")).json()
    assert after["layout"] == {"b1": {"state": "COUNTING", "poor": 2, "of": 4, "gap_s": None}}   # S7: 4 epochs since S6, 2 POOR
    for key in ("sync", "indices", "decisions", "events", "signal_quality", "autorun"):
        assert after[key] == before[key], key


@pytest.mark.asyncio
async def test_a_decision_carries_dense_and_dense_applies_from_its_eeg_block(client, live_session):  # noqa: F811
    await _exec("UPDATE session_events SET payload = (payload::jsonb || CAST(:p AS jsonb))::json WHERE id = "
                "(SELECT source_event_id FROM adaptation_decisions WHERE session_id = :s AND trial_id = 'S7-002')",
                s=live_session, p=json.dumps({"eeg": {"dense": True, "dense_applies": False}}))
    by_trial = {d["trial_id"]: d for d in (await client.get(f"/research/sessions/{live_session}/live")).json()["decisions"]}
    assert (by_trial["S7-002"]["eeg_dense"], by_trial["S7-002"]["eeg_dense_applies"]) == (True, False)
    assert (by_trial["S7-001"]["eeg_dense"], by_trial["S7-001"]["eeg_dense_applies"]) == (None, None)


async def _three_answered_trials(sid):
    """Three S7 trials answered at 20, 30 and 40 s, and epochs every 2.5 s from 15 s: e^1 against a reference of 0 ± 1."""
    await _exec("DELETE FROM eeg_epochs WHERE session_id = :s", s=sid)
    for n, (start, answer) in enumerate(((15_000, 20_000), (25_000, 30_000), (35_000, 40_000)), start=11):
        trial = f"S7-{n:03d}"
        for kind, ms, extra in (("TRIAL_STARTED", start, {}), ("ANSWER_SELECTED", answer, {"is_correct": True, "response_time_ms": 4000})):
            await _exec("INSERT INTO session_events (session_id, event_type, payload) VALUES (:s, :k, CAST(:p AS json))",
                        s=sid, k=kind, p=json.dumps({"trial_id": trial, "trial_sequence": n, "phase": "S7", "trial_type": "T1",
                                                     "session_elapsed_ms": ms, **extra}))
    for i in range(10):
        await _exec("INSERT INTO eeg_epochs (session_id, epoch_index, lsl_start, start_ms, end_ms, game_state, chunk_clean, "
                    "clean_fraction, quality, engagement_index, theta_fz) VALUES (:s, :i, 0, :st, :en, :g, :c, 1, 'GOOD', :ei, :th)",
                    s=sid, i=100 + i, st=15_000 + i * 2500, en=20_000 + i * 2500, g=S7, c=[True] * 9, ei=math.e, th=math.exp(-0.5))


async def _counts(sid):
    from tests.test_projection_adaptation import _scalar

    return [await _scalar(f"SELECT count(*) FROM {t} WHERE session_id = :s", s=sid)
            for t in ("session_events", "eeg_epochs", "adaptation_decisions")]


@pytest.mark.asyncio
async def test_where_the_eeg_does_not_decide_the_api_gives_the_window_z_and_writes_nothing(client, whole_session, no_eeg_on):  # noqa: F811
    await _exec("UPDATE experiment_sessions SET condition = 'BEHAVIOR_ADAPTIVE' WHERE id = :s", s=whole_session)
    await _three_answered_trials(whole_session)
    rows = await _counts(whole_session)
    s = (await client.get(f"/research/sessions/{whole_session}/live")).json()["indices"]["session"]
    assert s["decides"] is False
    last = s["windows"][-1]
    assert (last["trial_id"], last["counted"]) == ("S7-013", True)
    assert last["ei_z"] == pytest.approx(1.0) and last["theta_z"] == pytest.approx(1.0)   # (ln e - 0) / 1; (-0.5 + 1) / 0.5
    assert await _counts(whole_session) == rows                                            # read only


@pytest.mark.asyncio
async def test_in_the_multimodal_condition_the_switch_only_says_that_the_eeg_decides(client, whole_session, layout_on, monkeypatch):  # noqa: F811
    from app.config import get_settings

    await _exec("UPDATE experiment_sessions SET condition = 'MULTIMODAL_ADAPTIVE' WHERE id = :s", s=whole_session)
    before = (await client.get(f"/research/sessions/{whole_session}/live")).json()
    monkeypatch.setattr(get_settings(), "monitor_indices_no_eeg", True)
    after = (await client.get(f"/research/sessions/{whole_session}/live")).json()
    assert after["indices"]["session"].pop("decides") is True and "windows" not in after["indices"]["session"]
    assert after["indices"] == before["indices"] and after["decisions"] == before["decisions"]


# ---------- //review of the branch (1 Dec): what B1 and the layout must not do ----------

def test_s10_is_stage_10_not_stage_1():
    assert eeg_line(run(0), "S10_HCI_SELF_REPORT", 0)["state"] == "OK"


@pytest.mark.asyncio
async def test_b1_is_blank_when_live_py_is_silent_or_never_gave_a_gap(client, whole_session, layout_on):  # noqa: F811
    url = f"/research/sessions/{whole_session}/live"
    await _exec("UPDATE eeg_sessions SET heartbeat_at = NULL WHERE session_id = :s", s=whole_session)
    assert (await client.get(url)).json()["layout"] == {"b1": None}            # before live.py's first heartbeat: blank
    await _exec("UPDATE eeg_sessions SET eeg_gap_ms = 80, heartbeat_at = now() - interval '30 seconds' WHERE session_id = :s",
                s=whole_session)
    assert (await client.get(url)).json()["layout"]["b1"] == {"state": "NO_LIVE", "poor": None, "of": None, "gap_s": 30}
    await _exec("UPDATE eeg_sessions SET heartbeat_at = now() WHERE session_id = :s", s=whole_session)
    assert (await client.get(url)).json()["layout"]["b1"]["state"] == "COUNTING"


@pytest.mark.asyncio
async def test_the_layout_needs_the_window_view(client, whole_session, mi_on, monkeypatch):  # noqa: F811
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "monitor_layout_tr", True)             # MONITOR_INDICES_WINDOW off
    assert (await client.get(f"/research/sessions/{whole_session}/live")).json()["layout"] is None


@pytest.mark.asyncio
async def test_a_failure_in_the_layout_never_costs_the_snapshot(client, whole_session, no_eeg_on, monkeypatch):  # noqa: F811
    from app.api.routes import research

    async def boom(*a):
        raise KeyError("trial_id")

    await _exec("UPDATE experiment_sessions SET condition = 'STATIC' WHERE id = :s", s=whole_session)
    monkeypatch.setattr(research, "_reading_windows", boom)
    r = await client.get(f"/research/sessions/{whole_session}/live")
    assert r.status_code == 200 and "windows" not in r.json()["indices"]["session"]
