"""
Final evaluation API (D-F6-377 (1)), used by the researcher page after the last visit.

The kanji pre-test's item format (self-report, then typed reading and meaning,
auto-graded and reviewed by the researcher) over the participant's 15 effective
kanji plus the never-shown ones of final_unseen.json, in an order fixed by the
participant id. It never touches the pre-test's result or any session.
"""

import json
import random
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.pretest import _participant
from app.db.session import get_db
from app.models.final_eval import FinalEvalResponse, FinalEvaluation
from app.models.participant import Participant
from app.models.pretest import KanjiSubstitution
from app.pretest.rules import UNKNOWN, classify, contract, grade
from app.schemas.pretest import (
    FinalEvalStart, FinalEvalState, PretestAnswer, PretestCheck, PretestGrade, PretestItem,
)

router = APIRouter(prefix="/participants/{participant_id}/final-eval", tags=["final-eval"])

# Content's choice, as records {id, kanji, targetReading, meaning}. Read on each
# request: delivering the file needs no backend restart.
UNSEEN_PATH = Path(__file__).resolve().parents[2] / "pretest" / "final_unseen.json"
UNSEEN_COUNT = 5


def unseen() -> list[dict]:
    return json.loads(UNSEEN_PATH.read_text(encoding="utf-8"))


async def _items(db: AsyncSession, participant: Participant) -> list[dict]:
    """The 20 items in this participant's order; 409 until both halves exist."""
    if participant.pretest_completed_at is None:
        raise HTTPException(status_code=409, detail="pre-test not completed")
    by_char = {k["kanji"]: k for k in contract()["kanji"]}
    char_of = {k["id"]: k["kanji"] for k in contract()["kanji"]}
    rows = (await db.execute(select(KanjiSubstitution).where(
        KanjiSubstitution.participant_id == participant.id,
        KanjiSubstitution.substitute_kanji_id.is_not(None)))).scalars()
    swap = {char_of[r.original_kanji_id]: char_of[r.substitute_kanji_id] for r in rows}
    studied = [by_char[swap.get(c, c)] for members in contract()["sets"].values() for c in members]
    extra = unseen()
    if len(extra) != UNSEEN_COUNT or {k["kanji"] for k in extra} & {k["kanji"] for k in studied}:
        raise HTTPException(status_code=409, detail=f"final_unseen.json needs {UNSEEN_COUNT} kanji this participant never studied")
    items = [{**k, "studied": True} for k in studied] + [{**k, "studied": False} for k in extra]
    random.Random(participant.id.hex).shuffle(items)   # studied and never shown mixed, same order on every request
    return items


async def _state(db: AsyncSession, participant: Participant) -> tuple[FinalEvalState, dict | None, FinalEvaluation | None]:
    items = await _items(db, participant)
    evaluation = await db.get(FinalEvaluation, participant.id)
    done = set((await db.execute(select(FinalEvalResponse.kanji_id)
                                 .where(FinalEvalResponse.participant_id == participant.id))).scalars())
    nxt = next((k for k in items if k["id"] not in done), None) if evaluation else None
    return FinalEvalState(
        modality=evaluation.modality if evaluation else None,
        completed_at=evaluation.completed_at if evaluation else None,
        answered=len(done), total=len(items),
        next=PretestItem(kanji_id=nxt["id"], kanji=nxt["kanji"]) if nxt else None), nxt, evaluation


@router.get("", response_model=FinalEvalState)
async def get_final_eval(participant_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> FinalEvalState:
    return (await _state(db, await _participant(db, participant_id)))[0]


@router.post("/start", response_model=FinalEvalState)
async def start(participant_id: uuid.UUID, payload: FinalEvalStart,
                db: AsyncSession = Depends(get_db)) -> FinalEvalState:
    participant = await _participant(db, participant_id, lock=True)
    await _items(db, participant)
    if await db.get(FinalEvaluation, participant.id) is not None:
        raise HTTPException(status_code=409, detail="final evaluation already started")
    db.add(FinalEvaluation(participant_id=participant.id, modality=payload.modality, verbal_consent=True))
    await db.flush()
    return (await _state(db, participant))[0]


@router.post("/check", response_model=PretestGrade)
async def check_answer(participant_id: uuid.UUID, payload: PretestCheck,
                       db: AsyncSession = Depends(get_db)) -> PretestGrade:
    """Auto-grade only; nothing is stored."""
    items = await _items(db, await _participant(db, participant_id))
    item = next((k for k in items if k["id"] == payload.kanji_id), None)
    if item is None:
        raise HTTPException(status_code=422, detail="unknown kanji_id")
    reading_ok, meaning_ok = grade(item, payload.typed_reading, payload.typed_meaning)
    return PretestGrade(reading_correct=reading_ok, meaning_correct=meaning_ok)


@router.post("/responses", response_model=FinalEvalState)
async def answer(participant_id: uuid.UUID, payload: PretestAnswer,
                 db: AsyncSession = Depends(get_db)) -> FinalEvalState:
    participant = await _participant(db, participant_id, lock=True)
    state, item, evaluation = await _state(db, participant)
    if evaluation is None:
        raise HTTPException(status_code=409, detail="final evaluation not started")
    if item is None or payload.kanji_id != item["id"]:
        # Double submit, a second tab, or a stale page: the page reloads the state.
        raise HTTPException(status_code=409, detail=f"expected kanji {item and item['kanji']}")

    row = FinalEvalResponse(participant_id=participant.id, kanji_id=item["id"], kanji_char=item["kanji"],
                            studied=item["studied"], seq=state.answered + 1,
                            self_report=payload.self_report, classification=UNKNOWN)
    if payload.self_report != "NO":
        row.typed_reading, row.typed_meaning = payload.typed_reading, payload.typed_meaning
        row.reading_correct_auto, row.meaning_correct_auto = grade(item, payload.typed_reading, payload.typed_meaning)
        row.reading_correct, row.meaning_correct = payload.reading_correct, payload.meaning_correct
        row.classification = classify(payload.self_report, payload.reading_correct, payload.meaning_correct)
    db.add(row)
    if row.seq == state.total:
        evaluation.completed_at = datetime.now(timezone.utc)
    await db.flush()
    return (await _state(db, participant))[0]
