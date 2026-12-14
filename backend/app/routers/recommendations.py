import secrets
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import current_user, require_consent
from ..analytics import log_event
from ..db import get_db
from ..models import RecommendationRun, User
from ..recommender import run_recommendation
from ..utils import iso_utc

router = APIRouter(prefix="/api", tags=["recommendations"])


def _serialize_run(run: RecommendationRun) -> dict:
    payload = dict(run.result or {})
    payload.update(
        {
            "id": run.id,
            "created_at": iso_utc(run.created_at),
            "share_token": run.share_token,
        }
    )
    return payload


@router.post("/recommendations")
def create_recommendation(user: User = Depends(current_user), db: Session = Depends(get_db)):
    require_consent(user)
    try:
        result = run_recommendation(db, user)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    run = RecommendationRun(user_id=user.id, weights=result["weights"], result=result)
    db.add(run)
    db.commit()
    db.refresh(run)
    log_event(db, "recommendation_generated", user.id, run_id=run.id, top=result["items"][0]["program"]["slug"])
    db.commit()
    return _serialize_run(run)


@router.get("/recommendations/latest")
def latest_recommendation(user: User = Depends(current_user), db: Session = Depends(get_db)):
    run = (
        db.query(RecommendationRun)
        .filter(RecommendationRun.user_id == user.id)
        .order_by(RecommendationRun.created_at.desc())
        .first()
    )
    if run is None:
        raise HTTPException(status_code=404, detail="Belum ada rekomendasi")
    log_event(db, "recommendation_viewed", user.id, run_id=run.id)
    db.commit()
    return _serialize_run(run)


@router.get("/recommendations/history")
def recommendation_history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    runs = (
        db.query(RecommendationRun)
        .filter(RecommendationRun.user_id == user.id)
        .order_by(RecommendationRun.created_at.desc())
        .limit(30)
        .all()
    )
    return {
        "items": [
            {
                "id": run.id,
                "created_at": iso_utc(run.created_at),
                "top": [
                    {"slug": item["program"]["slug"], "name": item["program"]["name"], "percent": item["percent"]}
                    for item in (run.result or {}).get("items", [])[:3]
                ],
            }
            for run in runs
        ]
    }


@router.get("/recommendations/{run_id}")
def get_recommendation(run_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    run = db.get(RecommendationRun, run_id)
    if run is None or run.user_id != user.id:
        raise HTTPException(status_code=404, detail="Rekomendasi tidak ditemukan")
    log_event(db, "recommendation_viewed", user.id, run_id=run.id)
    db.commit()
    return _serialize_run(run)


@router.post("/recommendations/{run_id}/share")
def share_recommendation(run_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    run = db.get(RecommendationRun, run_id)
    if run is None or run.user_id != user.id:
        raise HTTPException(status_code=404, detail="Rekomendasi tidak ditemukan")
    if not run.share_token:
        run.share_token = secrets.token_urlsafe(12)
        db.commit()
    return {"token": run.share_token, "url": f"/hasil/berbagi/{run.share_token}"}


@router.get("/share/{token}")
def shared_result(token: str, db: Session = Depends(get_db)):
    run = db.query(RecommendationRun).filter(RecommendationRun.share_token == token).first()
    if run is None:
        raise HTTPException(status_code=404, detail="Tautan tidak ditemukan")
    result = dict(run.result or {})
    # Tautan publik tidak boleh memuat nilai rapor atau komponen akademik personal.
    items = []
    for item in result.get("items", []):
        shared_item = dict(item)
        shared_item["reasons"] = [
            reason
            for reason in item.get("reasons", [])
            if isinstance(reason, dict) and reason.get("kind") != "academic"
        ]
        shared_item["components"] = {
            key: value for key, value in (item.get("components") or {}).items() if key != "academic"
        }
        items.append(shared_item)
    result["items"] = items
    result.pop("weights", None)
    return {
        "created_at": iso_utc(run.created_at),
        "result": result,
        "shared": True,
    }
