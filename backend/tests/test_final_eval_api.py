"""
Final evaluation API (D-F6-377 (1)): the pre-test's item format over the
participant's 15 effective kanji plus 5 never shown, with its modality.
"""

import pytest

from app.api.routes import final_eval
from app.pretest.rules import contract

UNSEEN = [{"id": f"UNSEEN_{i}", "kanji": c, "targetReading": r, "meaning": m}
          for i, (c, r, m) in enumerate([("犬", "いぬ", "dog"), ("空", "そら", "sky"), ("森", "もり", "forest"),
                                         ("星", "ほし", "star"), ("島", "しま", "island")])]


@pytest.fixture(autouse=True)
def _unseen(monkeypatch):
    monkeypatch.setattr(final_eval, "unseen", lambda: UNSEEN)


def _url(pid: str, tail: str = "") -> str:
    return f"/participants/{pid}/final-eval{tail}"


@pytest.mark.asyncio
async def test_full_final_evaluation_with_a_substitution(client, pretested):
    pid = await pretested("TEST_FINAL", known={"月"})
    substitute = (await client.get(f"/participants/{pid}/pretest")).json()["substitutions"][0]["substitute"]

    state = (await client.get(_url(pid))).json()
    assert state == {"modality": None, "completed_at": None, "answered": 0, "total": 20, "next": None}
    # Nothing is answered before the modality and the verbal consent are recorded.
    assert (await client.post(_url(pid, "/responses"), json={"kanji_id": "x", "self_report": "NO"})).status_code == 409
    assert (await client.post(_url(pid, "/start"), json={"modality": "REMOTE", "verbal_consent": False})).status_code == 422

    state = (await client.post(_url(pid, "/start"), json={"modality": "REMOTE", "verbal_consent": True})).json()
    assert state["modality"] == "REMOTE" and state["next"] is not None
    assert set(state["next"]) == {"kanji_id", "kanji"}          # never a reading or a meaning
    assert (await client.post(_url(pid, "/start"), json={"modality": "IN_PERSON", "verbal_consent": True})).status_code == 409

    first = state["next"]
    grade = (await client.post(_url(pid, "/check"), json={"kanji_id": "UNSEEN_0", "typed_reading": "inu", "typed_meaning": "a dog"})).json()
    assert grade == {"reading_correct": True, "meaning_correct": True}
    assert (await client.post(_url(pid, "/responses"), json={"kanji_id": "nope", "self_report": "NO"})).status_code == 409

    asked = []
    while state["next"] is not None:
        asked.append(state["next"]["kanji"])
        body = {"kanji_id": state["next"]["kanji_id"], "self_report": "NO"}
        if len(asked) == 1:
            body = {**body, "self_report": "YES", "typed_reading": "x", "typed_meaning": "x",
                    "reading_correct": True, "meaning_correct": False}
        state = (await client.post(_url(pid, "/responses"), json=body)).json()

    studied = [c for members in contract()["sets"].values() for c in members]
    studied[studied.index("月")] = substitute
    assert sorted(asked) == sorted(studied + [k["kanji"] for k in UNSEEN])
    assert asked[0] == first["kanji"] and asked != studied + [k["kanji"] for k in UNSEEN]   # mixed
    assert state["answered"] == 20 and state["completed_at"] is not None and state["modality"] == "REMOTE"
    assert (await client.post(_url(pid, "/responses"), json={"kanji_id": first["kanji_id"], "self_report": "NO"})).status_code == 409
    assert (await client.get(_url(pid))).json() == state


@pytest.mark.asyncio
async def test_needs_the_pretest_and_the_five_unseen_kanji(client, pretested, monkeypatch):
    resp = await client.post("/participants", json={"external_code": "TEST_FINAL_NP", "consent_obtained": True})
    assert (await client.get(_url(resp.json()["id"]))).status_code == 409        # no pre-test

    pid = await pretested("TEST_FINAL")
    monkeypatch.setattr(final_eval, "unseen", lambda: UNSEEN[:4])
    assert (await client.get(_url(pid))).status_code == 409
    monkeypatch.setattr(final_eval, "unseen", lambda: UNSEEN[:4] + [{**UNSEEN[4], "kanji": "月"}])   # a studied one
    assert (await client.post(_url(pid, "/start"), json={"modality": "IN_PERSON", "verbal_consent": True})).status_code == 409


_REAL_UNSEEN = final_eval.unseen      # before the fixture above replaces it


@pytest.mark.asyncio
async def test_the_delivered_unseen_kanji_grade_and_a_whole_evaluation_can_be_typed_in(client, pretested, monkeypatch):
    """Content's five kanji (D-F6-378 (1)), read from final_unseen.json as the portal does."""
    monkeypatch.setattr(final_eval, "unseen", _REAL_UNSEEN)
    real = _REAL_UNSEEN()
    assert [k["kanji"] for k in real] == list("公母羽形南")
    pid = await pretested("TEST_FINAL")
    state = (await client.post(_url(pid, "/start"), json={"modality": "REMOTE", "verbal_consent": True})).json()
    assert state["total"] == 20

    for k in real:                      # the reading as written, and each accepted meaning
        for meaning in k["meaning"].split(","):
            body = {"kanji_id": k["id"], "typed_reading": k["targetReading"], "typed_meaning": meaning}
            assert (await client.post(_url(pid, "/check"), json=body)).json() == {"reading_correct": True, "meaning_correct": True}
    wrong = {"kanji_id": real[1]["id"], "typed_reading": "chichi", "typed_meaning": "father"}
    assert (await client.post(_url(pid, "/check"), json={**wrong})).json() == {"reading_correct": False, "meaning_correct": False}
    romaji = {"kanji_id": real[1]["id"], "typed_reading": "haha", "typed_meaning": "Mother"}
    assert (await client.post(_url(pid, "/check"), json=romaji)).json() == {"reading_correct": True, "meaning_correct": True}

    while state["next"] is not None:    # typed in from paper: a written answer for every kanji
        body = {"kanji_id": state["next"]["kanji_id"], "self_report": "UNSURE", "typed_reading": "x", "typed_meaning": "x",
                "reading_correct": False, "meaning_correct": False}
        state = (await client.post(_url(pid, "/responses"), json=body)).json()
    assert state["answered"] == 20 and state["completed_at"] is not None
