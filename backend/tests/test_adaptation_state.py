"""
F5a per-session adaptation state (Planteamiento_Tecnico_F5a.md §2.2): the live
path that the WebSocket feeds, over the two scripted sessions of
tests/scripted_sessions.py. No database.
"""

import json

import pytest

from app.adaptation.estimator import ESTIMATOR_V1
from app.adaptation.rules import CHANGE_ASSISTANCE, COOLDOWN, NO_CHANGE
from app.adaptation.state import SessionAdaptationState
from tests import scripted_sessions as S

SLOW, STEADY = S.SLOW_ERRORS, S.STEADY


@pytest.fixture(autouse=True)
def _clean_test_participants():
    """Overrides the conftest fixture: these tests do not touch the database."""
    yield


@pytest.fixture(scope="module")
def events():
    return {sid: S.events(sid) for sid in (SLOW, STEADY)}


def _feed(condition, evs):
    state = SessionAdaptationState(condition, ESTIMATOR_V1)    # the frozen v1 checks
    pending = [p for e in evs if (p := state.feed(e["event_type"], e.get("payload") or {})) is not None]
    return state, pending


def test_static_never_reaches_the_estimator(events):
    state, pending = _feed("STATIC", events[SLOW])
    assert pending == [] and state.engine is None and state.profile is None


def test_one_decision_per_answered_s7_trial(events):
    _, pending = _feed("BEHAVIOR_ADAPTIVE", events[SLOW])
    ids = [p.decision.trial_id for p in pending]
    assert ids == [f"S7-{i:03d}" for i in range(1, 21)]


def test_slow_live_path_raises_assistance_at_s7_010(events):
    _, pending = _feed("BEHAVIOR_ADAPTIVE", events[SLOW])
    d = {p.decision.trial_id: p for p in pending}
    first = next(p for p in pending if p.decision.action != NO_CHANGE)
    assert first.decision.trial_id == "S7-010"
    assert (first.decision.action, first.decision.to_level) == (CHANGE_ASSISTANCE, "HIGH")
    msg = first.message()
    assert msg["type"] == "DECISION" and msg["proactive_cues"] is True and msg["decision_id"].startswith("d-")
    assert d["S7-011"].decision.reason_code == COOLDOWN


def test_a_skipped_change_is_corrected_from_the_reported_levels(events):
    # the script never applies anything: S7-011 still reports LAL MEDIUM
    state, _ = _feed("BEHAVIOR_ADAPTIVE", events[SLOW])
    assert state.engine.lal == "MEDIUM" and state.engine.moved == ()


def test_steady_never_changes(events):
    _, pending = _feed("BEHAVIOR_ADAPTIVE", events[STEADY])
    assert len(pending) == 20 and all(p.decision.action == NO_CHANGE for p in pending)


def test_rebuild_gives_the_same_state(events):
    evs = events[SLOW]
    live, pending = _feed("BEHAVIOR_ADAPTIVE", evs)
    cut = next(i for i, e in enumerate(evs) if e["event_type"] == "ANSWER_SELECTED"
               and (e["payload"] or {}).get("trial_id") == "S7-012")
    rebuilt = SessionAdaptationState.rebuild("BEHAVIOR_ADAPTIVE", evs[:cut], ESTIMATOR_V1)
    for e in evs[cut:]:
        rebuilt.feed(e["event_type"], e.get("payload") or {})
    assert rebuilt.engine == live.engine
    assert {k: v.as_dict() for k, v in rebuilt.decisions.items()} == \
           {k: v.as_dict() for k, v in live.decisions.items()}


def test_decision_event_carries_context_and_latency(events):
    _, pending = _feed("BEHAVIOR_ADAPTIVE", events[SLOW])
    p = next(x for x in pending if x.decision.trial_id == "S7-010").event_payload(12.345)
    for key in ("state", "session_elapsed_ms", "esl", "lal", "trial_id", "trial_sequence"):
        assert key in p
    assert p["source"] == "BACKEND" and p["decision_latency_ms"] == 12.35
    assert p["estimator_version"] == "behavior-v1" and p["rules_version"] == "rules-v1"
    assert "slow_errors" in p["evidence"]
    assert json.loads(json.dumps(p)) == p


# X1 · the live EEG in the decision (D-F6-171, D-F6-172) ---------------------------------------------------------

def _low_ei(trial_id, first_start_ms, decision_ms):
    """An eeg_source: what window.evaluate() gives over the session's epochs (here, EI z -2 in every window)."""
    return {"counted": True, "non_poor": 3, "clean_s": 9.0,
            "z": {"engagement_index": -2.0, "theta_fz": 0.0, "alpha_parietal": 0.0, "theta_beta": None}}


def _feed_eeg(condition, evs, source):
    state = SessionAdaptationState(condition, ESTIMATOR_V1)
    pending = [p for e in evs if (p := state.feed(e["event_type"], e.get("payload") or {}, eeg_source=source))]
    return state, pending


def test_multimodal_decisions_carry_their_eeg_block(events):
    seen = []
    _, pending = _feed_eeg("MULTIMODAL_ADAPTIVE", events[SLOW], lambda *a: seen.append(a) or _low_ei(*a))
    assert len(pending) == 20 and all(p.decision.version == "rules-v2-mm" for p in pending)
    payload = pending[5].event_payload(1.0)
    assert payload["eeg"]["ei_z"] == -2.0 and payload["rules_version"] == "rules-v2-mm"
    tid, first_start, decision = seen[5]
    assert tid == "S7-006" and first_start <= decision     # the window ends at the answer (D-F6-177)


def test_multimodal_without_a_source_is_unavailable_never_an_error(events):
    _, pending = _feed_eeg("MULTIMODAL_ADAPTIVE", events[SLOW], None)
    assert {p.decision.eeg["effect"] for p in pending} == {"UNAVAILABLE"}


@pytest.mark.parametrize("condition", ["STATIC", "BEHAVIOR_ADAPTIVE"])
def test_the_other_conditions_never_read_the_eeg(events, condition):
    def boom(*_a):
        raise AssertionError("read the EEG")
    _, pending = _feed_eeg(condition, events[SLOW], boom)
    assert all(p.decision.eeg is None for p in pending)


def test_rebuild_of_a_multimodal_session_decides_as_live(events):
    live, pending = _feed_eeg("MULTIMODAL_ADAPTIVE", events[SLOW], _low_ei)
    stored = []
    by_trial = {p.decision.trial_id: p for p in pending}
    for e in events[SLOW]:
        stored.append(e)
        if e["event_type"] == "ANSWER_SELECTED" and (p := by_trial.get((e.get("payload") or {}).get("trial_id"))):
            stored.append({"event_type": "ADAPTATION_DECISION", "payload": p.event_payload(1.0)})
    rebuilt = SessionAdaptationState.rebuild("MULTIMODAL_ADAPTIVE", stored, ESTIMATOR_V1)
    assert rebuilt.engine == live.engine                      # last_eeg included: a lead survives a reconnect
    assert {t: d.as_dict() for t, d in rebuilt.decisions.items()} == {t: p.decision.as_dict() for t, p in by_trial.items()}
