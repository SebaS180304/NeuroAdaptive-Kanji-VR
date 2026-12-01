"""
M1a (tasks/plan.md, Thu 19; D-F6-231, D-F6-234, D-F6-247, D-F6-254): the live monitor's read endpoint.
GET /research/sessions/{id}/live gives one snapshot of what the database already holds (V1.13): top bar, sync,
live indices (the word from the last decision's z, the per-epoch trace against the reference), decisions, the event
console and system lines. The per-channel figures (M1b) are null until live.py writes them. GET /research/live/current
gives the newest IN_PROGRESS session. Read-only, as the whole router.
"""

import json
import math

import pytest
import pytest_asyncio

from tests.test_projection_adaptation import S7, _exec, session  # noqa: F401 (the adaptive S7 fixture)

REF = {"source": "S6", "fallback": False, "n_epochs": 18,
       "indices": {"engagement_index": {"mean": 0.0, "sd": 1.0, "n": 18}, "theta_fz": {"mean": -1.0, "sd": 0.5, "n": 18}}}
SYNC = {"spread_ms": 17.8, "taps": [{"phase": "S3", "valid": True}] * 4 + [{"phase": "S3", "valid": False}]}


@pytest_asyncio.fixture
async def live_session(session):  # noqa: F811
    await _exec("UPDATE experiment_sessions SET status = 'IN_PROGRESS', current_state = :st, assigned_kanji_set = 'B', "
                "visit_number = 2 WHERE id = :s", s=session, st=S7)
    await _exec("INSERT INTO eeg_sessions (session_id, xdf_path, sync_offset_ms, sync_detail, alpha_ratio, alpha_passed, "
                "reference, heartbeat_at) VALUES (:s, 'C:/x.xdf', 14.4, CAST(:d AS jsonb), CAST(:a AS jsonb), true, "
                "CAST(:r AS jsonb), now())", s=session, d=json.dumps(SYNC), a=json.dumps({"P3": 4.9}), r=json.dumps(REF))
    for i, (q, ei, th) in enumerate((("GOOD", math.e, math.exp(-0.5)), ("POOR", None, None))):
        await _exec("INSERT INTO eeg_epochs (session_id, epoch_index, lsl_start, start_ms, end_ms, game_state, chunk_clean, "
                    "clean_fraction, quality, engagement_index, theta_fz) VALUES (:s, :i, 0, :st, :en, :g, :c, 1, :q, :ei, :th)",
                    s=session, i=i, st=i * 2500, en=i * 2500 + 5000, g=S7, c=[True] * 9, q=q, ei=ei, th=th)
    return str(session)


@pytest.mark.asyncio
async def test_the_snapshot_has_every_section(client, live_session):
    r = await client.get(f"/research/sessions/{live_session}/live")
    assert r.status_code == 200
    body = r.json()
    top = body["session"]
    assert top["stage"] == S7 and top["external_code"] == "PROJ0003_TEST" and top["set"] == "B" and top["visit"] == 2
    assert 14600 <= top["elapsed_ms"] < 14600 + 5000   # the newest event plus the moments since it arrived
    assert body["sync"] == {"clear_taps": 4, "taps": 5, "offset_ms": 14.4, "robust_spread_ms": 17.8}
    ind = body["indices"]
    assert ind["reference"] == {"source": "S6", "fallback": False, "n_epochs": 18}
    assert ind["last"] == {"trial_id": "S7-002", "counted": True, "ei_z": -0.41, "ei_band": "Normal",
                           "theta_z": 1.23, "theta_band": "High"}
    assert ind["windows"] == {"counted": 1, "with_eeg": 1}
    assert ind["trace"] == [{"start_ms": 0, "ei_z": pytest.approx(1.0), "theta_z": pytest.approx(1.0)}]  # POOR left out
    assert [d["trial_id"] for d in body["decisions"]] == ["S7-002", "S7-001"]                           # newest first
    assert body["decisions"][0]["eeg_effect"] == "CONFIRMED" and body["decisions"][0]["to_level"] == "HIGH"
    ev = body["events"]
    assert ev[0]["event_type"] == "ADAPTATION_SKIPPED" and ev[0]["elapsed_ms"] == 14600 and len(ev) <= 40
    assert all(set(e) == {"elapsed_ms", "event_type", "trial_id", "flag"} for e in ev)
    sysl = body["system"]
    assert sysl["heartbeat_age_s"] is not None and sysl["alpha_passed"] is True and sysl["bad_channel"] is None
    assert body["signal_quality"] is None   # M1b
    assert body["generated_at"]


async def _clock(client, sid: str) -> int:
    return (await client.get(f"/research/sessions/{sid}/live")).json()["session"]["elapsed_ms"]


@pytest.mark.asyncio
async def test_the_clock_keeps_counting_with_no_new_event(client, live_session):   # D-F6-274 (1): T04's S4
    await _exec("UPDATE session_events SET server_received_at = server_received_at - interval '30 seconds' "
                "WHERE session_id = :s", s=live_session)
    assert 14600 + 30_000 <= await _clock(client, live_session) < 14600 + 35_000


@pytest.mark.asyncio
async def test_a_late_event_from_the_queue_does_not_pull_the_clock_back(client, live_session):
    await _exec("INSERT INTO session_events (session_id, event_type, payload) "
                "VALUES (:s, 'VIEW_RECENTERED', '{\"session_elapsed_ms\": 1000}')", s=live_session)
    assert await _clock(client, live_session) >= 14600


@pytest.mark.asyncio
async def test_an_ended_session_shows_its_last_event(client, live_session):
    await _exec("UPDATE experiment_sessions SET status = 'COMPLETED' WHERE id = :s", s=live_session)
    await _exec("UPDATE session_events SET server_received_at = server_received_at - interval '30 seconds' "
                "WHERE session_id = :s", s=live_session)
    assert await _clock(client, live_session) == 14600


@pytest.mark.asyncio
async def test_the_newest_in_progress_session_is_current(client, live_session):
    r = await client.get("/research/live/current")
    assert r.status_code == 200 and r.json() == {"session_id": live_session, "external_code": "PROJ0003_TEST"}


@pytest.mark.asyncio
async def test_with_two_in_progress_the_latest_event_wins(client, live_session):   # D-F6-270 (3)
    other = await _exec("INSERT INTO experiment_sessions (participant_id, condition, status) SELECT participant_id, "
                        "condition, 'IN_PROGRESS' FROM experiment_sessions WHERE id = :s RETURNING id", s=live_session)
    newer = str(other[0][0])   # created after live_session, but with no event: an older hung session wins over it
    assert (await client.get("/research/live/current")).json()["session_id"] == live_session
    await _exec("INSERT INTO session_events (session_id, event_type, payload) VALUES (:s, 'STATE_ENTERED', '{}')", s=newer)
    assert (await client.get("/research/live/current")).json()["session_id"] == newer


@pytest.mark.asyncio
async def test_the_snapshot_says_when_the_session_closed(client, live_session):   # V1.13 sessionEnded (D-F6-270 (4))
    await _exec("UPDATE experiment_sessions SET status = 'COMPLETED', completed_at = now() WHERE id = :s", s=live_session)
    top = (await client.get(f"/research/sessions/{live_session}/live")).json()["session"]
    assert top["status"] == "COMPLETED" and top["completed_at"]


@pytest.mark.asyncio
async def test_an_unknown_session_is_404(client):
    r = await client.get("/research/sessions/00000000-0000-0000-0000-000000000000/live")
    assert r.status_code == 404


S4, S5, S6 = "S4_EEG_BASELINE", "S5_STANDARDIZED_LEARNING", "S6_GUIDED_PRACTICE_CALIBRATION"


@pytest_asyncio.fixture
async def whole_session(live_session):
    """MI (D-F6-277, D-F6-280, D-F6-297 (4)): S4 from 100 s (eyes open 60 s, then closed 45 s), S5 at 210 s, S6 at
    300 s, S7 at 400 s; epochs in each, on top of live_session's two S7 ones (epoch 0 GOOD, 1 POOR)."""
    for state, ms in ((S4, 100_000), (S5, 210_000), (S6, 300_000), (S7, 400_000)):
        await _exec("INSERT INTO session_events (session_id, event_type, payload) VALUES (:s, 'STATE_ENTERED', "
                    "CAST(:p AS json))", s=live_session, p=json.dumps({"state": state, "session_elapsed_ms": ms}))
    await _exec("INSERT INTO session_events (session_id, event_type, payload) VALUES (:s, 'BASELINE_STARTED', CAST(:p AS json))",
                s=live_session, p=json.dumps({"session_elapsed_ms": 100_000, "eyes_open_s": 60.0, "eyes_closed_s": 45.0}))
    rows = [(10, 105_000, S4, "GOOD", math.e, math.e), (11, 110_000, S4, "GOOD", math.e ** 3, math.e ** 3),  # eyes open
            (12, 170_000, S4, "GOOD", 1.0, 1.0),                                                        # eyes closed
            (20, 220_000, S5, "GOOD", math.e ** 2, math.e), (30, 310_000, S6, "ACCEPTABLE", math.e, 1.0),
            (31, 312_500, S6, "POOR", None, None)]
    for i, st, g, q, ei, th in rows:
        await _exec("INSERT INTO eeg_epochs (session_id, epoch_index, lsl_start, start_ms, end_ms, game_state, chunk_clean, "
                    "clean_fraction, quality, engagement_index, theta_fz) VALUES (:s, :i, 0, :st, :en, :g, :c, 1, :q, :ei, :th)",
                    s=live_session, i=i, st=st, en=st + 5000, g=g, c=[True] * 9, q=q, ei=ei, th=th)
    await _exec("UPDATE eeg_sessions SET ica = CAST(:m AS jsonb) WHERE session_id = :s", s=live_session,
                m=json.dumps({"identified": False, "corr": 0.55, "reason": "corr with Fp1 0.55 < 0.7", "mixing": [[1.0]]}))
    return live_session


@pytest.fixture
def mi_on(monkeypatch):
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "monitor_live_indices", True)


@pytest.mark.asyncio
async def test_with_the_mi_switch_off_the_snapshot_is_as_before(client, whole_session):
    ind = (await client.get(f"/research/sessions/{whole_session}/live")).json()["indices"]
    assert ind["session"] is None
    assert len(ind["trace"]) == 6   # the D-F6-234 form, untouched: the non-POOR epochs against the reference


@pytest.mark.asyncio
async def test_mi_gives_every_live_epoch_on_its_stage_scale(client, whole_session, mi_on):
    s = (await client.get(f"/research/sessions/{whole_session}/live")).json()["indices"]["session"]
    assert [x["state"] for x in s["stages"]][-4:] == [S4, S5, S6, S7]   # the base fixture has its own S7 entry first
    assert s["stages"][-4]["ms"] == 100_000
    assert s["eyes_closed_ms"] == [160_000, 205_000]
    assert s["ica"] == {"identified": False, "corr": 0.55, "reason": "corr with Fp1 0.55 < 0.7",
                        "switched_to_nosound_at": None, "switch_reason": None}   # the matrix never leaves the backend
    ep = {e["i"]: e for e in s["epochs"]}
    assert [e["i"] for e in s["epochs"]] == [0, 1, 10, 11, 12, 20, 30, 31]      # every epoch, POOR ones too, in order
    assert ep[10]["unit"] == "ln" and ep[10]["ei"] == pytest.approx(1.0) and not ep[10]["grey"]
    assert ep[12]["grey"] and ep[12]["valid"]                                   # eyes closed: grey, not red
    # S5: provisional z against the eyes-open S4 epochs only (ln 1 and 3: mean 2, SD sqrt 2), not the closed one
    assert ep[20]["unit"] == "z" and ep[20]["ei"] == pytest.approx(0.0, abs=1e-6) and ep[20]["theta"] == pytest.approx(-1 / math.sqrt(2), abs=1e-6)
    assert ep[30]["unit"] == "ln" and ep[30]["ei"] == pytest.approx(1.0) and ep[30]["theta"] == pytest.approx(0.0, abs=1e-6)
    assert ep[31]["valid"] is False and ep[31]["ei"] is None and ep[31]["theta"] is None   # POOR: red, no value
    assert ep[0]["unit"] == "z" and ep[0]["ei"] == pytest.approx(1.0) and ep[0]["theta"] == pytest.approx(1.0)  # S7, ref
    assert ep[1]["valid"] is False


@pytest.mark.asyncio
async def test_mi_without_s4_eyes_open_epochs_leaves_s5_without_a_value(client, live_session, mi_on):
    await _exec("INSERT INTO eeg_epochs (session_id, epoch_index, lsl_start, start_ms, end_ms, game_state, chunk_clean, "
                "clean_fraction, quality, engagement_index, theta_fz) VALUES (:s, 5, 0, 220000, 225000, :g, :c, 1, 'GOOD', 2, 2)",
                s=live_session, g=S5, c=[True] * 9)
    s = (await client.get(f"/research/sessions/{live_session}/live")).json()["indices"]["session"]
    five = next(e for e in s["epochs"] if e["i"] == 5)
    assert five["unit"] == "z" and five["ei"] is None and s["eyes_closed_ms"] is None


# ---------- MI outside S7 (D-F6-308 (3), D-F6-309 (4), D-F6-320): MONITOR_INDICES_WINDOW ----------

@pytest.fixture
def window_on(monkeypatch):
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "monitor_indices_window", True)


@pytest.mark.asyncio
async def test_with_the_window_switch_off_mi_is_as_before(client, whole_session, mi_on):
    s = (await client.get(f"/research/sessions/{whole_session}/live")).json()["indices"]["session"]
    assert "view" not in s and "at_ms" not in s["ica"]
    assert all(set(e) == {"i", "start_ms", "state", "trial_id", "valid", "grey", "excluded", "unit", "ei", "theta"}
               for e in s["epochs"])


@pytest.mark.asyncio
async def test_the_window_switch_alone_adds_nothing_without_mi(client, whole_session, window_on):
    assert (await client.get(f"/research/sessions/{whole_session}/live")).json()["indices"]["session"] is None


@pytest.mark.asyncio
async def test_the_window_view_gives_ln_everywhere_and_the_ica_time(client, whole_session, mi_on, window_on):
    s = (await client.get(f"/research/sessions/{whole_session}/live")).json()["indices"]["session"]
    assert s["view"] == "window"
    ep = {e["i"]: e for e in s["epochs"]}
    # S5 and S7: ln of the index, beside the z the S7 view keeps using
    assert ep[20]["ln_ei"] == pytest.approx(2.0) and ep[20]["ln_theta"] == pytest.approx(1.0) and ep[20]["unit"] == "z"
    assert ep[0]["ln_ei"] == pytest.approx(1.0) and ep[0]["ei"] == pytest.approx(1.0)
    assert ep[31]["ln_ei"] is None and ep[31]["ln_theta"] is None      # POOR: no value
    assert ep[10]["end_ms"] == 110_000
    assert s["ica"]["at_ms"] == 301_000                                # S6 entry + EDGE_S: when live.py fits it
    assert s["ica"]["switch_ms"] is None and s["ica"]["switch_channel"] is None


@pytest.mark.asyncio
async def test_a_switch_to_rule_2_after_s6_carries_its_own_time_and_channel(client, whole_session, mi_on, window_on):
    # //review: F3 out in S4 (bad_channel_from_ms is the first channel's), Pz out in S7 switches to rule (2)
    await _exec("UPDATE eeg_sessions SET ica = CAST(:m AS jsonb), bad_channel = 'F3,Pz', bad_channel_from_ms = 150000 "
                "WHERE session_id = :s", s=whole_session, m=json.dumps(
                    {"identified": True, "corr": 0.8, "switched_to_nosound_at": 420.0, "switch_reason": "Pz out after S6"}))
    ica = (await client.get(f"/research/sessions/{whole_session}/live")).json()["indices"]["session"]["ica"]
    # the fixture's epochs have lsl_start 0 at start_ms = epoch 0's 0 ms: LSL 420 s is session 420 000 ms
    assert ica["switch_ms"] == 420_000 and ica["switch_channel"] == "Pz"


@pytest.mark.asyncio
async def test_the_per_channel_figures_appear_when_live_py_writes_them(client, live_session):   # M1b
    snap = {"channels": [{"label": "Fp1", "l60_uv": 112.0, "rms_uv": 14.0, "over_pct": 0.8, "status": "OK",
                          "flat": False, "sync_tap": False, "mark_60": False}],
            "session_60_uv": 102.0, "session_60_status": "OK", "window_lsl": [0, 5], "computed_lsl": 7}
    await _exec("UPDATE eeg_sessions SET monitor = CAST(:m AS jsonb), monitor_at = now() WHERE session_id = :s",
                s=live_session, m=json.dumps(snap))
    sq = (await client.get(f"/research/sessions/{live_session}/live")).json()["signal_quality"]
    assert sq["channels"][0]["status"] == "OK" and sq["session_60_uv"] == 102.0 and 0 <= sq["age_s"] < 5


# ---------- TR3 (D-F6-301 (5)): GET /research/sessions/{id}/live/traces ----------

@pytest.fixture
def tr_on(monkeypatch):
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "eeg_monitor_traces", True)


async def _bins(sid, times):
    for t in times:
        await _exec("INSERT INTO eeg_trace_bins (session_id, t_ms, mins, maxs) VALUES (:s, :t, :a, :b)",
                    s=sid, t=t, a=[-1.0] * 8, b=[1.0] * 8)
    await _exec("UPDATE eeg_sessions SET traces_now = CAST(:n AS jsonb), traces_at = now(), bad_channel = 'Fz' "
                "WHERE session_id = :s", s=sid, n=json.dumps({"rms_uv": [15.0] * 8, "t_ms": times[-1], "taps": [41_500]}))


@pytest.mark.asyncio
async def test_traces_off_answer_empty_with_the_reason(client, live_session):
    r = (await client.get(f"/research/sessions/{live_session}/live/traces")).json()
    assert r["on"] is False and r["bins"] == [] and r["now"] is None and "off" in r["reason"]


@pytest.mark.asyncio
async def test_traces_give_the_bins_after_since_the_now_values_taps_and_stages(client, live_session, tr_on):
    await _bins(live_session, [40_000, 40_040, 40_080])
    r = (await client.get(f"/research/sessions/{live_session}/live/traces", params={"since": 40_000})).json()
    assert r["on"] is True and r["reason"] is None
    assert [b["t_ms"] for b in r["bins"]] == [40_040, 40_080] and r["bins"][0]["maxs"] == [1.0] * 8
    assert r["labels"] == ["Fp1", "F3", "Fz", "F4", "Cz", "P3", "Pz", "P4"]
    assert r["now"]["rms_uv"] == [15.0] * 8 and r["now"]["taps"] == [41_500] and 0 <= r["now"]["age_s"] < 5
    assert r["excluded"] == "Fz" and r["stages"][-1]["state"] == S7
    assert (await client.get(f"/research/sessions/{live_session}/live/traces")).json()["bins"][0]["t_ms"] == 40_000


@pytest.mark.asyncio
async def test_traces_of_an_unknown_session_are_404(client, tr_on):
    assert (await client.get("/research/sessions/00000000-0000-0000-0000-000000000000/live/traces")).status_code == 404


# ---------- option A of D-F6-338 (4): the LabRecorder and autorun lines, behind MONITOR_AUTORUN_STATUS ----------

@pytest.mark.asyncio
async def test_with_the_autorun_switch_off_the_snapshot_says_nothing_of_autorun(client, live_session, tmp_path, monkeypatch):
    from app.eeg import autorun_status

    monkeypatch.setattr(autorun_status, "LOG_DIR", tmp_path)
    (tmp_path / "autorun-20261130-000000.log").write_text(f"session {live_session}\nRECORDING (automatic): x\n", encoding="utf-8")
    assert (await client.get(f"/research/sessions/{live_session}/live")).json()["autorun"] is None


@pytest.mark.asyncio
async def test_with_the_autorun_switch_on_the_snapshot_reads_the_newest_log(client, live_session, tmp_path, monkeypatch):
    from app.config import get_settings
    from app.eeg import autorun_status

    monkeypatch.setattr(get_settings(), "monitor_autorun_status", True)
    monkeypatch.setattr(autorun_status, "LOG_DIR", tmp_path)
    url = f"/research/sessions/{live_session}/live"
    no_log = {"recorder": None, "autorun": "NO_LOG", "exit_code": None, "not_closing": False}
    assert (await client.get(url)).json()["autorun"] == no_log                     # no log: the page says "No log" (§9, D-F6-361)
    log = tmp_path / "autorun-20261130-000000.log"
    log.write_text(f"session {live_session}\nRECORDING (automatic): x\n", encoding="utf-8")
    assert (await client.get(url)).json()["autorun"] == {"recorder": "RECORDING", "autorun": "RUNNING", "exit_code": None,
                                                          "not_closing": False}
    # COMPLETED 40 s ago and autorun has not stopped the recorder: the warning of 30 Nov, 18:26
    await _exec("UPDATE experiment_sessions SET status = 'COMPLETED', completed_at = now() - interval '40 seconds' "
                "WHERE id = :s", s=live_session)
    assert (await client.get(url)).json()["autorun"]["not_closing"] is True
    log.write_text(log.read_text(encoding="utf-8") + "recording stopped (LabRecorderCLI exit 0)\nautorun ended · exit code 0\n",
                   encoding="utf-8")
    assert (await client.get(url)).json()["autorun"] == {"recorder": "STOPPED", "autorun": "ENDED", "exit_code": 0,
                                                          "not_closing": False}
    (tmp_path / "autorun-20261130-999999.log").write_text("session 99999999-0000-0000-0000-000000000000\n", encoding="utf-8")
    assert (await client.get(url)).json()["autorun"] == no_log                     # the newest log is another session's
