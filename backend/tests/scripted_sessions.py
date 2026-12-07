"""
Two scripted sessions for the adaptation tests: the events of S6 and S7 as Unity sends them, written by hand.

Every value here is invented (ids, times, answers); no participant produced them. They stand for the two cases
the estimator was designed against (Planteamiento_Tecnico_F5a.md §4.3):

- SLOW_ERRORS: slow errors at the start of S7, a pair of slow errors in S7-008 and S7-009, and later single slow
  errors (S7-011, S7-017) that on their own must not read as overload.
- STEADY: no errors, some idle time in most trials, a wider spread of response times.

Idle comes only in TRIAL_COMPLETED, as in sessions recorded before §2.2, so that path stays covered.
"""

SLOW_ERRORS = "5c21a000-0000-4000-8000-000000000001"
STEADY = "5c21a000-0000-4000-8000-000000000002"

T1, T2, T3 = "T1_MEANING_TO_KANJI", "T2_KANJI_TO_MEANING", "T3_KANJI_TO_READING"
S6, S7, S8 = "S6_GUIDED_PRACTICE_CALIBRATION", "S7_EXPERIMENTAL_RETRIEVAL", "S8_IMMEDIATE_ASSESSMENT"
GAP_MS = 1_500          # from an answer to the next trial
PERIPHERAL_AFTER_MS = 200

# (trial type, response time ms, correct, idle ms) per trial, in order.
_SCRIPT = {
    SLOW_ERRORS: {
        "S6": [(T3, 9800, False, 0), (T3, 2100, False, 0), (T3, 4200, True, 0), (T1, 2600, True, 0),
               (T1, 2400, True, 0), (T1, 2350, True, 0), (T2, 2250, True, 1100), (T2, 2450, True, 0),
               (T2, 2150, True, 0)],
        "S7": [(T3, 7000, False, 3500), (T3, 450, True, 0), (T3, 6100, False, 0), (T2, 1700, True, 0),
               (T2, 2000, True, 1250), (T1, 1500, True, 0), (T2, 2300, True, 1150), (T3, 3900, False, 0),
               (T3, 5000, False, 0), (T1, 1900, True, 0), (T3, 5600, False, 1700), (T3, 2100, True, 0),
               (T1, 2300, True, 0), (T1, 1700, True, 1300), (T1, 1650, True, 1100), (T1, 1500, True, 1400),
               (T3, 6300, False, 2400), (T1, 2250, True, 0), (T2, 2300, True, 1200), (T2, 2550, True, 0)],
        # a peripheral event before the answer of a trial, or PERIPHERAL_AFTER_MS after it (during its feedback)
        "peripheral_before": {"S6-004", "S7-011", "S7-020"},
        "peripheral_after": {"S7-005"},
    },
    STEADY: {
        "S6": [(T2, 4500, True, 2500), (T3, 2400, True, 1500), (T1, 2500, True, 1400), (T3, 5000, True, 2700),
               (T1, 1700, True, 1100), (T2, 2600, True, 0), (T1, 2200, True, 1700), (T3, 4100, True, 3400),
               (T2, 3400, True, 2300)],
        "S7": [(T2, 2300, True, 0), (T3, 2200, True, 0), (T2, 2700, True, 1200), (T2, 2150, True, 1050),
               (T1, 1750, True, 1000), (T2, 2250, True, 1400), (T2, 1800, True, 1000), (T3, 3300, True, 1700),
               (T3, 3150, True, 2300), (T3, 2050, True, 1400), (T2, 2500, True, 0), (T2, 3800, True, 1350),
               (T1, 1150, True, 0), (T1, 1550, True, 1000), (T1, 2400, True, 0), (T1, 2650, True, 1800),
               (T3, 1850, True, 1600), (T1, 1700, True, 1700), (T1, 1500, True, 1050), (T3, 4400, True, 3000)],
        "peripheral_before": {"S6-006", "S7-008", "S7-016"},
        "peripheral_after": set(),
    },
}


def events(session_id: str) -> list[dict]:
    """The session's events in arrival order, as rows of session_events (id, session_id, event_type, payload)."""
    script = _SCRIPT[session_id]
    out: list[dict] = []
    clock = 400_000

    def add(event_type: str, state: str, **payload) -> None:
        out.append({"id": len(out) + 1, "session_id": session_id, "event_type": event_type,
                    "payload": {"state": state, "esl": "MEDIUM", "lal": "MEDIUM", **payload}})

    for phase, state in (("S6", S6), ("S7", S7)):
        add("STATE_ENTERED", state, session_elapsed_ms=clock)
        clock += 5_000
        for seq, (trial_type, rt, correct, idle) in enumerate(script[phase], start=1):
            trial_id = f"{phase}-{seq:03d}"
            add("TRIAL_STARTED", state, trial_id=trial_id, trial_type=trial_type, trial_sequence=seq,
                session_elapsed_ms=clock)
            if trial_id in script["peripheral_before"]:
                add("PERIPHERAL_EVENT", state, trial_id=trial_id, duration_ms=1500, session_elapsed_ms=clock + 300)
            clock += rt
            add("ANSWER_SELECTED", state, trial_id=trial_id, trial_type=trial_type, trial_sequence=seq,
                is_correct=correct, timed_out=False, response_time_ms=rt, session_elapsed_ms=clock)
            if trial_id in script["peripheral_after"]:
                add("PERIPHERAL_EVENT", state, trial_id=trial_id, duration_ms=1500,
                    session_elapsed_ms=clock + PERIPHERAL_AFTER_MS)
            add("TRIAL_COMPLETED", state, trial_id=trial_id, trial_type=trial_type, is_correct=correct,
                idle_ms=idle, hint_count=0, session_elapsed_ms=clock + 1_000)
            clock += GAP_MS
    out.append({"id": len(out) + 1, "session_id": session_id, "event_type": "STATE_ENTERED",
                "payload": {"state": S8, "esl": "FOCUS", "lal": "OFF", "session_elapsed_ms": clock}})
    return out
