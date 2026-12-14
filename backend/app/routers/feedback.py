from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import current_user, optional_user
from ..analytics import log_event
from ..db import get_db
from ..models import DataReport, Feedback, Program, RecommendationRun, User
from ..schemas import DataReportIn, FeedbackIn

router = APIRouter(prefix="/api", tags=["feedback"])


@router.post("/feedback")
def submit_feedback(
    payload: FeedbackIn,
    user: User | None = Depends(optional_user),
    db: Session = Depends(get_db),
):
    if payload.run_id is not None:
        run = db.get(RecommendationRun, payload.run_id)
        if run is None or user is None or run.user_id != user.id:
            raise HTTPException(status_code=400, detail="Rekomendasi tidak valid")
    feedback = Feedback(
        user_id=user.id if user else None,
        run_id=payload.run_id,
        rating=payload.rating,
        comment=payload.comment.strip()[:2000],
    )
    db.add(feedback)
    log_event(db, "feedback_submitted", user.id if user else None, rating=payload.rating, run_id=payload.run_id)
    db.commit()
    return {"ok": True}


@router.post("/reports")
def submit_data_report(
    payload: DataReportIn,
    user: User | None = Depends(optional_user),
    db: Session = Depends(get_db),
):
    program_id = None
    if payload.program_slug:
        program = db.query(Program).filter(Program.slug == payload.program_slug).first()
        if program is None:
            raise HTTPException(status_code=404, detail="Prodi tidak ditemukan")
        program_id = program.id
    report = DataReport(
        user_id=user.id if user else None,
        program_id=program_id,
        message=payload.message.strip(),
    )
    db.add(report)
    db.commit()
    return {"ok": True, "message": "Terima kasih, laporanmu sudah masuk"}
