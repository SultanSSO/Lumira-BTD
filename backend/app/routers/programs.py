from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..content import CLUSTERS, RIASEC_DIMENSIONS
from ..analytics import log_event
from ..db import get_db
from ..models import Program

router = APIRouter(prefix="/api/programs", tags=["programs"])

CLUSTER_NAMES = {cluster["slug"]: cluster["name"] for cluster in CLUSTERS}


def _card(program: Program) -> dict:
    return {
        "slug": program.slug,
        "name": program.name,
        "jenjang": program.jenjang,
        "faculty": program.faculty,
        "rumpun": program.rumpun,
        "description": program.description,
        "course_count": len(program.courses),
        "career_prospects": (program.career_prospects or [])[:2],
        "data_confidence": program.data_confidence,
    }


@router.get("")
def list_programs(
    q: str = "",
    faculty: str = "",
    jenjang: str = "",
    rumpun: str = "",
    limit: int = Query(default=80, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Program)
    if q:
        pattern = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Program.name.ilike(pattern),
                Program.faculty.ilike(pattern),
                Program.description.ilike(pattern),
            )
        )
    if faculty:
        query = query.filter(Program.faculty == faculty)
    if jenjang:
        query = query.filter(Program.jenjang == jenjang)
    if rumpun:
        query = query.filter(Program.rumpun == rumpun)
    programs = query.order_by(Program.name.asc()).limit(limit).all()
    return {"total": len(programs), "items": [_card(program) for program in programs]}


@router.get("/facets")
def facets(db: Session = Depends(get_db)):
    programs = db.query(Program).all()
    return {
        "faculties": sorted({program.faculty for program in programs}),
        "jenjang": sorted({program.jenjang for program in programs}),
        "rumpun": sorted({program.rumpun for program in programs}),
        "total": len(programs),
    }


@router.get("/{slug}")
def program_detail(slug: str, db: Session = Depends(get_db)):
    program = db.query(Program).filter(Program.slug == slug).first()
    if program is None:
        raise HTTPException(status_code=404, detail="Prodi tidak ditemukan")

    courses = sorted(program.courses, key=lambda course: (course.semester, course.name))
    semester_groups = []
    for semester in sorted({course.semester for course in courses}):
        semester_groups.append(
            {
                "semester": semester,
                "courses": [
                    {
                        "name": course.name,
                        "credits": course.credits,
                        "cluster": course.cluster_slug,
                        "cluster_name": CLUSTER_NAMES.get(course.cluster_slug, "Umum"),
                    }
                    for course in courses
                    if course.semester == semester
                ],
            }
        )

    riasec_detail = [
        {
            "key": key,
            "name": RIASEC_DIMENSIONS[key]["name"],
            "description": RIASEC_DIMENSIONS[key]["description"],
            "value": value,
        }
        for key, value in sorted((program.riasec or {}).items(), key=lambda item: item[1], reverse=True)
    ]

    log_event(db, "program_detail_viewed", None, program_slug=program.slug)
    db.commit()

    admissions = [
        {
            "year": row.year,
            "jalur": row.jalur,
            "capacity": row.capacity,
            "applicants": row.applicants,
            "ratio": round(row.applicants / row.capacity, 1) if row.capacity and row.applicants else None,
            "notes": row.notes,
            "is_illustrative": row.is_illustrative,
        }
        for row in sorted(program.admissions, key=lambda row: (row.year, row.jalur), reverse=True)
    ]

    return {
        "slug": program.slug,
        "name": program.name,
        "jenjang": program.jenjang,
        "faculty": program.faculty,
        "rumpun": program.rumpun,
        "description": program.description,
        "career_prospects": program.career_prospects or [],
        "accreditation": program.accreditation,
        "official_url": program.official_url,
        "riasec": program.riasec,
        "riasec_detail": riasec_detail,
        "personality": program.personality,
        "relevant_subjects": [
            {"subject": subject, "weight": weight}
            for subject, weight in sorted((program.relevant_subjects or {}).items(), key=lambda item: item[1], reverse=True)
        ],
        "required_tracks": program.required_tracks or [],
        "smk_jurusan": program.smk_jurusan or [],
        "cluster_weights": program.cluster_weights or {},
        "semesters": semester_groups,
        "admissions": admissions,
        "data_updated_at": program.data_updated_at,
        "data_confidence": program.data_confidence,
        "is_illustrative": program.is_illustrative,
    }
