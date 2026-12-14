from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from .content import BIGFIVE_TRAITS, CLUSTERS, RIASEC_DIMENSIONS
from .constants import DEFAULT_WEIGHTS
from .models import AppConfig, Profile, Program, TestSession, User

CLUSTER_NAMES = {cluster["slug"]: cluster["name"] for cluster in CLUSTERS}
COMPONENT_LABELS = {
    "interest": "Kecocokan minat",
    "personality": "Kecocokan kepribadian",
    "academic": "Kecocokan akademik",
    "coursework": "Kecocokan mata kuliah",
}


def get_weights(db: Session) -> dict[str, float]:
    row = db.get(AppConfig, "recommendation_weights")
    stored = row.value if row and isinstance(row.value, dict) else {}
    weights = {**DEFAULT_WEIGHTS, **stored}
    return {key: float(value) for key, value in weights.items()}


def _similarity(student: dict[str, float], program: dict[str, float], keys: list[str]) -> float:
    diffs = [abs(float(student.get(key, 0)) - float(program.get(key, 0)) / 100) for key in keys]
    return max(0.0, 1 - (sum(diffs) / len(diffs)))


def _top_keys(values: dict[str, float], count: int = 2) -> list[str]:
    return [key for key, _ in sorted(values.items(), key=lambda item: item[1], reverse=True)[:count]]


def _eligibility(profile: Profile, program: Program) -> tuple[bool, str]:
    if not profile:
        return True, ""
    if profile.school_type == "SMK":
        allowed = program.smk_jurusan or []
        if allowed and profile.track not in allowed:
            return False, (
                "Untuk lulusan SMK, prodi ini umumnya menerima jurusan "
                + ", ".join(allowed[:3])
                + ". Cek ketentuan resmi sebelum memilih."
            )
        return True, ""
    allowed_tracks = program.required_tracks or []
    if allowed_tracks and profile.track not in allowed_tracks:
        return False, (
            f"Prodi ini umumnya membuka untuk jurusan {', '.join(allowed_tracks)}. "
            "Cek ketentuan jalur masuk yang berlaku."
        )
    return True, ""


def _academic_fit(profile: Profile | None, program: Program) -> tuple[float | None, float]:
    if profile is None or not profile.grades:
        return None, 0.0
    grades = profile.grades or {}
    subjects = program.relevant_subjects or {}
    total_weight = 0.0
    weighted = 0.0
    for subject, weight in subjects.items():
        if subject in grades:
            total_weight += float(weight)
            weighted += (float(grades[subject]) / 100) * float(weight)
    if total_weight == 0:
        # fall back to overall average so the component is not silently dropped
        values = [float(value) for value in grades.values() if isinstance(value, (int, float))]
        if not values:
            return None, 0.0
        return (sum(values) / len(values)) / 100, 0.3
    coverage = total_weight / sum(float(weight) for weight in subjects.values()) if subjects else 0.0
    return weighted / total_weight, coverage


def _coursework_fit(session: TestSession | None, program: Program) -> tuple[float | None, float]:
    if session is None or not session.scores:
        return None, 0.0
    interests = session.scores.get("interests", {})
    weights = program.cluster_weights or {}
    total_weight = 0.0
    weighted = 0.0
    for slug, weight in weights.items():
        if slug in interests:
            total_weight += float(weight)
            weighted += (float(interests[slug]) / 5) * float(weight)
    if total_weight == 0:
        return None, 0.0
    return weighted / total_weight, total_weight


def _reasons(
    student_riasec: dict[str, float],
    personality_scores: dict[str, float] | None,
    profile: Profile | None,
    program: Program,
    coursework_session: TestSession | None,
    components: dict[str, float | None],
) -> list[dict[str, str]]:
    reasons: list[dict[str, str]] = []
    negative_note: dict[str, str] | None = None
    prodi_riasec = {key: float(value) / 100 for key, value in (program.riasec or {}).items()}
    student_top = _top_keys(student_riasec)
    prodi_top = _top_keys(prodi_riasec)
    shared = [key for key in student_top if key in prodi_top]
    if shared:
        names = " dan ".join(RIASEC_DIMENSIONS[key]["name"] for key in shared)
        reasons.append({"kind": "interest", "text": f"Minat {names} kamu kuat dan sejalan dengan pola prodi ini."})
    else:
        student_names = " dan ".join(RIASEC_DIMENSIONS[key]["name"] for key in student_top)
        prodi_names = " dan ".join(RIASEC_DIMENSIONS[key]["name"] for key in prodi_top)
        negative_note = {
            "kind": "caveat",
            "text": (
                f"Minat utamamu ({student_names}) belum sepenuhnya sejalan dengan prodi ini, "
                f"yang lebih menonjol pada minat {prodi_names}."
            ),
        }

    if profile and profile.grades and components.get("academic") is not None:
        subjects = program.relevant_subjects or {}
        graded = [(subject, float(profile.grades[subject])) for subject in subjects if subject in profile.grades]
        graded.sort(key=lambda item: subjects[item[0]], reverse=True)
        if graded[:2]:
            parts = [f"{subject} {grade:.0f}" for subject, grade in graded[:2]]
            opening = "Nilai " + " dan ".join(parts)
            if components["academic"] >= 0.8:
                reasons.append({"kind": "academic", "text": f"{opening} termasuk kuat untuk prodi ini."})
            elif components["academic"] >= 0.7:
                reasons.append({"kind": "academic", "text": f"{opening} cukup mendukung untuk prodi ini."})
            else:
                reasons.append({"kind": "academic", "text": f"{opening} masih perlu ditingkatkan untuk prodi ini."})

    if coursework_session and coursework_session.scores and components.get("coursework") is not None:
        interests = coursework_session.scores.get("interests", {})
        ranked = sorted(
            [(slug, weight, interests[slug]) for slug, weight in (program.cluster_weights or {}).items() if slug in interests],
            key=lambda item: float(item[1]) * float(item[2]),
            reverse=True,
        )
        if ranked[:2]:
            parts = [f"{CLUSTER_NAMES.get(slug, slug)} ({int(interest)}/5)" for slug, _, interest in ranked[:2]]
            reasons.append({"kind": "coursework", "text": "Kamu tertarik pada klaster " + " dan ".join(parts) + "."})

    if personality_scores and components.get("personality") is not None:
        student_personality = {key: float(value) for key, value in personality_scores.items()}
        prodi_personality = {key: float(value) / 100 for key, value in (program.personality or {}).items()}
        student_trait = _top_keys(student_personality, 1)
        prodi_trait = _top_keys(prodi_personality, 1)
        if student_trait and prodi_trait and student_trait[0] == prodi_trait[0].upper():
            reasons.append(
                {
                    "kind": "personality",
                    "text": f"Pola kerja prodi ini sejalan dengan {BIGFIVE_TRAITS[student_trait[0]]['name'].lower()}mu.",
                }
            )

    return reasons[:4] + ([negative_note] if negative_note else [])


def score_program(
    program: Program,
    profile: Profile | None,
    riasec_session: TestSession,
    bigfive_session: TestSession | None,
    clusters_session: TestSession | None,
    weights: dict[str, float],
) -> dict[str, Any]:
    riasec_scores = (riasec_session.scores or {}).get("normalized", {})
    personality_scores = (bigfive_session.scores or {}).get("normalized", {}) if bigfive_session else None

    interest = _similarity(riasec_scores, program.riasec or {}, list(RIASEC_DIMENSIONS.keys()))
    personality = (
        _similarity(personality_scores, program.personality or {}, list(BIGFIVE_TRAITS.keys()))
        if personality_scores
        else None
    )
    academic, academic_coverage = _academic_fit(profile, program)
    coursework, coursework_coverage = _coursework_fit(clusters_session, program)

    raw_components: dict[str, float | None] = {
        "interest": interest,
        "personality": personality,
        "academic": academic,
        "coursework": coursework,
    }
    available = {key: value for key, value in raw_components.items() if value is not None}
    weight_sum = sum(weights.get(key, 0) for key in available)
    final = sum(available[key] * weights.get(key, 0) for key in available) / weight_sum if weight_sum else 0.0

    eligible, eligibility_note = _eligibility(profile, program)
    data_notes: list[str] = []
    if academic is None:
        data_notes.append("Nilai mapel relevan belum lengkap; komponen akademik tidak dihitung.")
    elif academic_coverage < 0.6:
        data_notes.append("Sebagian nilai mapel relevan belum diisi; kecocokan akademik dihitung dari data yang ada.")
    if coursework is None:
        data_notes.append("Preferensi mata kuliah belum lengkap; komponen mata kuliah tidak dihitung.")

    components = {
        key: {
            "label": COMPONENT_LABELS[key],
            "score": round(value, 4) if value is not None else None,
            "weight": weights.get(key, 0),
            "available": value is not None,
        }
        for key, value in raw_components.items()
    }

    return {
        "program": {
            "slug": program.slug,
            "name": program.name,
            "jenjang": program.jenjang,
            "faculty": program.faculty,
            "rumpun": program.rumpun,
            "description": program.description,
            "career_prospects": program.career_prospects or [],
            "data_confidence": program.data_confidence,
        },
        "score": round(final, 4),
        "percent": round(final * 100),
        "components": components,
        "reasons": _reasons(riasec_scores, personality_scores, profile, program, clusters_session, raw_components),
        "eligible": eligible,
        "eligibility_note": eligibility_note,
        "data_notes": data_notes,
        "coverage": {
            "academic": round(academic_coverage, 2),
            "coursework": round(coursework_coverage, 2),
        },
    }


def run_recommendation(db: Session, user: User) -> dict[str, Any]:
    sessions = {session.kind: session for session in user.test_sessions if session.status == "completed"}
    riasec_session = sessions.get("riasec")
    if riasec_session is None:
        raise ValueError("Tes minat RIASEC belum selesai")
    profile = user.profile
    if profile is None or not profile.nickname:
        raise ValueError("Profil belum lengkap")

    weights = get_weights(db)
    programs = db.query(Program).all()
    scored = [
        score_program(
            program,
            profile,
            riasec_session,
            sessions.get("bigfive"),
            sessions.get("clusters"),
            weights,
        )
        for program in programs
    ]
    scored.sort(key=lambda item: item["score"], reverse=True)
    top = scored[:5]

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "weights": weights,
        "total_programs": len(programs),
        "items": top,
        "missing_tests": [
            kind for kind in ["bigfive", "clusters"] if kind not in sessions
        ],
    }
