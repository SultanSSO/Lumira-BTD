import csv
import io

from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import (
    AdmissionStat,
    AppConfig,
    Cluster,
    Course,
    DataReport,
    Event,
    Feedback,
    Profile,
    Program,
    RecommendationRun,
    TestSession,
    User,
)
from ..schemas import ProgramImportRow, WeightsIn
from ..constants import DEFAULT_WEIGHTS

router = APIRouter(prefix="/api/admin", tags=["admin"])
settings = get_settings()


def require_admin(x_admin_key: str = Header(default="")) -> None:
    if x_admin_key != settings.admin_key:
        raise HTTPException(status_code=401, detail="Admin key tidak valid")


@router.get("/stats")
def stats(_: None = Depends(require_admin), db: Session = Depends(get_db)):
    return {
        "users": db.query(User).count(),
        "profiles": db.query(Profile).count(),
        "programs": db.query(Program).count(),
        "courses": db.query(Course).count(),
        "clusters": db.query(Cluster).count(),
        "recommendation_runs": db.query(RecommendationRun).count(),
        "feedback": db.query(Feedback).count(),
        "data_reports": db.query(DataReport).count(),
        "events": db.query(Event).count(),
        "test_sessions": db.query(TestSession).count(),
    }


@router.get("/config/weights")
def get_weights(_: None = Depends(require_admin), db: Session = Depends(get_db)):
    row = db.get(AppConfig, "recommendation_weights")
    return {"weights": row.value if row else DEFAULT_WEIGHTS}


@router.put("/config/weights")
def put_weights(
    payload: WeightsIn,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    weights = payload.model_dump()
    if sum(weights.values()) <= 0:
        raise HTTPException(status_code=400, detail="Total bobot harus lebih dari 0")
    row = db.get(AppConfig, "recommendation_weights")
    if row is None:
        row = AppConfig(key="recommendation_weights")
        db.add(row)
    row.value = {key: round(value, 4) for key, value in weights.items()}
    db.commit()
    return {"weights": row.value}


@router.post("/import/programs")
def import_programs(
    rows: list[ProgramImportRow],
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    created = 0
    updated = 0
    for row in rows:
        data = row.model_dump()
        extra = data.pop("extra", None) or {}
        data.update(extra)
        program = db.query(Program).filter(Program.slug == data["slug"]).first()
        if program is None:
            program = Program(slug=data["slug"])
            db.add(program)
            created += 1
        else:
            updated += 1
        for field, value in data.items():
            if field != "slug":
                setattr(program, field, value)
        program.data_confidence = data.get("data_confidence") or "manual"
        program.is_illustrative = False
    db.commit()
    return {"created": created, "updated": updated}


@router.post("/import/admissions")
def import_admissions(
    file: UploadFile = File(...),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    raw = file.file.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw))
    imported = 0
    errors: list[str] = []
    for line_number, row in enumerate(reader, start=2):
        slug = (row.get("program_slug") or "").strip()
        program = db.query(Program).filter(Program.slug == slug).first()
        if program is None:
            errors.append(f"Baris {line_number}: prodi '{slug}' tidak ditemukan")
            continue
        try:
            year = int(row.get("year") or 0)
            jalur = (row.get("jalur") or "").strip().upper()
            capacity = int(row["capacity"]) if row.get("capacity") else None
            applicants = int(row["applicants"]) if row.get("applicants") else None
        except ValueError:
            errors.append(f"Baris {line_number}: angka tidak valid")
            continue
        if not year or jalur not in {"SNBP", "SNBT", "MANDIRI"}:
            errors.append(f"Baris {line_number}: year/jalur tidak valid")
            continue
        db.query(AdmissionStat).filter(
            AdmissionStat.program_id == program.id,
            AdmissionStat.year == year,
            AdmissionStat.jalur == jalur,
        ).delete()
        db.add(
            AdmissionStat(
                program_id=program.id,
                year=year,
                jalur=jalur,
                capacity=capacity,
                applicants=applicants,
                notes=(row.get("notes") or "").strip()[:300],
                is_illustrative=False,
            )
        )
        imported += 1
    db.commit()
    return {"imported": imported, "errors": errors}
