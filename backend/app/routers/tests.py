from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import current_user, require_consent, user_state
from ..analytics import log_event
from ..content import BIGFIVE_ITEMS, BIGFIVE_TRAITS, CLUSTERS, RIASEC_DIMENSIONS, RIASEC_ITEMS
from ..db import get_db
from ..models import TestSession, User
from ..schemas import AnswersIn
from ..scoring import score_test
from ..utils import iso_utc

router = APIRouter(prefix="/api/tests", tags=["tests"])

TEST_META = {
    "riasec": {
        "title": "Tes Minat",
        "subtitle": "RIASEC · 36 pernyataan",
        "description": "Nilai seberapa sesuai pernyataan berikut dengan dirimu. Tidak ada jawaban benar atau salah.",
        "items": RIASEC_ITEMS,
        "group_key": "dim",
        "group_meta": RIASEC_DIMENSIONS,
    },
    "bigfive": {
        "title": "Tes Kepribadian",
        "subtitle": "Big Five · 20 pernyataan",
        "description": "Bayangkan dirimu dalam situasi sehari-hari, bukan versi idealmu.",
        "items": BIGFIVE_ITEMS,
        "group_key": "trait",
        "group_meta": BIGFIVE_TRAITS,
    },
}

SCALE = [
    {"value": 1, "label": "Sangat tidak setuju"},
    {"value": 2, "label": "Tidak setuju"},
    {"value": 3, "label": "Netral"},
    {"value": 4, "label": "Setuju"},
    {"value": 5, "label": "Sangat setuju"},
]


def _valid_ids(kind: str) -> set[str]:
    if kind == "riasec":
        return {item["id"] for item in RIASEC_ITEMS}
    if kind == "bigfive":
        return {item["id"] for item in BIGFIVE_ITEMS}
    if kind == "clusters":
        return {cluster["slug"] for cluster in CLUSTERS}
    raise HTTPException(status_code=404, detail="Jenis tes tidak dikenal")


def _session(db: Session, user: User, kind: str) -> TestSession:
    session = db.query(TestSession).filter(TestSession.user_id == user.id, TestSession.kind == kind).first()
    if session is None:
        session = TestSession(user_id=user.id, kind=kind, answers={}, history=[])
        db.add(session)
        db.flush()
    return session


def _questions(kind: str) -> dict:
    if kind == "clusters":
        return {
            "kind": "clusters",
            "title": "Preferensi Mata Kuliah",
            "subtitle": "20 klaster topik",
            "description": "Bayangkan kamu sedang membaca daftar mata kuliah semester pertama. Seberapa tertarik kamu mempelajari tiap topik?",
            "scale": [
                {"value": 1, "label": "Tidak tertarik"},
                {"value": 2, "label": "Kurang tertarik"},
                {"value": 3, "label": "Netral"},
                {"value": 4, "label": "Tertarik"},
                {"value": 5, "label": "Sangat tertarik"},
            ],
            "items": [
                {
                    "id": cluster["slug"],
                    "text": cluster["name"],
                    "description": cluster["description"],
                    "examples": cluster["example_courses"],
                }
                for cluster in CLUSTERS
            ],
        }
    meta = TEST_META[kind]
    return {
        "kind": kind,
        "title": meta["title"],
        "subtitle": meta["subtitle"],
        "description": meta["description"],
        "scale": SCALE,
        "items": meta["items"],
        "groups": meta["group_meta"],
    }


@router.get("/status")
def status(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return user_state(db, user)


@router.get("/history")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    sessions = db.query(TestSession).filter(TestSession.user_id == user.id).all()
    return {
        "tests": [
            {
                "kind": session.kind,
                "completed_at": iso_utc(session.completed_at),
                "scores": session.scores,
                "attempts": len(session.history or []) + (1 if session.status == "completed" else 0),
                "previous": session.history or [],
            }
            for session in sessions
        ]
    }


@router.get("/{kind}")
def get_test(kind: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require_consent(user)
    valid = _valid_ids(kind)
    payload = _questions(kind)
    session = _session(db, user, kind)
    if session.status != "completed" and not session.answers:
        log_event(db, "test_started", user.id, kind=kind)
        db.commit()
    payload["answers"] = {key: value for key, value in (session.answers or {}).items() if key in valid}
    payload["status"] = session.status
    payload["completed"] = session.status == "completed"
    if session.status == "completed":
        payload["scores"] = session.scores
    return payload


@router.put("/{kind}/progress")
def save_progress(
    kind: str,
    payload: AnswersIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    require_consent(user)
    valid = _valid_ids(kind)
    answers = {
        key: int(value)
        for key, value in payload.answers.items()
        if key in valid and str(value).isdigit() and 1 <= int(value) <= 5
    }
    session = _session(db, user, kind)
    session.answers = answers
    db.commit()
    return {"saved": len(answers), "total": len(valid)}


@router.post("/{kind}/submit")
def submit_test(
    kind: str,
    payload: AnswersIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    require_consent(user)
    valid = _valid_ids(kind)
    answers = {
        key: int(value)
        for key, value in payload.answers.items()
        if key in valid and str(value).isdigit() and 1 <= int(value) <= 5
    }
    missing = valid - set(answers)
    if missing:
        raise HTTPException(status_code=400, detail=f"Masih ada {len(missing)} pernyataan yang belum dijawab")

    session = _session(db, user, kind)
    if session.status == "completed" and session.scores:
        previous = list(session.history or [])
        previous.append(
            {
                "completed_at": iso_utc(session.completed_at),
                "scores": session.scores,
            }
        )
        session.history = previous

    session.answers = answers
    session.scores = score_test(kind, answers)
    session.status = "completed"
    session.completed_at = datetime.now(timezone.utc)
    log_event(db, "test_completed", user.id, kind=kind, code=session.scores.get("code"))
    db.commit()
    db.refresh(user)
    return {
        "scores": session.scores,
        "state": user_state(db, user),
    }
