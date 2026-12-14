import sys
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from .constants import DEFAULT_WEIGHTS, DEMO_EMAIL
from .content import BIGFIVE_ITEMS, CLUSTERS, RIASEC_ITEMS
from .db import SessionLocal, init_db
from .models import AdmissionStat, AppConfig, Cluster, Course, Program
from .seed_data import PROGRAMS, generate_admissions, generate_courses

PROGRAM_FIELDS = [
    "name",
    "jenjang",
    "faculty",
    "rumpun",
    "description",
    "career_prospects",
    "riasec",
    "personality",
    "relevant_subjects",
    "cluster_weights",
    "required_tracks",
    "smk_jurusan",
    "data_updated_at",
    "data_confidence",
]


def seed(db: Session | None = None, reset: bool = False) -> None:
    owns_session = db is None
    db = db or SessionLocal()
    try:
        if reset:
            from .models import DataReport, Event, Feedback, Profile, RecommendationRun, TestSession, User

            for model in [Feedback, DataReport, RecommendationRun, TestSession, Profile, Event, User]:
                db.query(model).delete()
            db.query(AdmissionStat).delete()
            db.query(Course).delete()
            db.query(Program).delete()
            db.query(Cluster).delete()
            db.commit()

        for index, cluster_data in enumerate(CLUSTERS):
            cluster = db.query(Cluster).filter(Cluster.slug == cluster_data["slug"]).first()
            if cluster is None:
                cluster = Cluster(slug=cluster_data["slug"])
                db.add(cluster)
            cluster.name = cluster_data["name"]
            cluster.description = cluster_data["description"]
            cluster.example_courses = cluster_data["example_courses"]
            cluster.sort_order = index
        db.flush()

        for program_data in PROGRAMS:
            program = db.query(Program).filter(Program.slug == program_data["slug"]).first()
            if program is None:
                program = Program(slug=program_data["slug"])
                db.add(program)
            for field in PROGRAM_FIELDS:
                setattr(program, field, program_data[field])
            db.flush()

            db.query(Course).filter(Course.program_id == program.id).delete()
            db.query(AdmissionStat).filter(AdmissionStat.program_id == program.id).delete()
            for course_data in generate_courses(program_data):
                db.add(Course(program_id=program.id, **course_data))
            for admission_data in generate_admissions(program_data):
                db.add(AdmissionStat(program_id=program.id, **admission_data))

        if db.get(AppConfig, "recommendation_weights") is None:
            db.add(AppConfig(key="recommendation_weights", value=DEFAULT_WEIGHTS))

        db.commit()
        seed_demo(db)
        print(f"Seed selesai: {len(CLUSTERS)} klaster, {len(PROGRAMS)} prodi, 1 akun demo.")
    finally:
        if owns_session:
            db.close()


def seed_demo(db: Session) -> None:
    """Akun demo terisi supaya alur hasil bisa langsung dilihat."""
    from .models import Profile, RecommendationRun, TestSession, User
    from .recommender import run_recommendation
    from .scoring import score_test

    if db.query(User).filter(User.email == DEMO_EMAIL).first():
        return

    now = datetime.now(timezone.utc)
    user = User(
        email=DEMO_EMAIL,
        name="Rani (Demo)",
        is_demo=True,
        birth_year=2008,
        consent_at=now,
        parental_consent_at=now,
    )
    db.add(user)
    db.flush()

    db.add(
        Profile(
            user_id=user.id,
            nickname="Rani",
            school_name="SMA Negeri 1 Yogyakarta",
            school_type="SMA",
            track="MIPA",
            province="DI Yogyakarta",
            kelas="12",
            grades={
                "Matematika": 88,
                "Fisika": 80,
                "Kimia": 90,
                "Biologi": 87,
                "Bahasa Indonesia": 85,
                "Bahasa Inggris": 86,
            },
        )
    )

    riasec_pattern = {"R": 2, "I": 5, "A": 3, "S": 4, "E": 2, "C": 4}
    bigfive_pattern = {"O": 4, "C": 4, "E": 2, "A": 4, "S": 3}
    cluster_scores = {
        "matematika": 4, "fisika": 3, "kimia": 5, "bio": 5, "bumi": 3, "komputasi": 3,
        "ekonomi": 2, "bisnis": 2, "hukum": 2, "politik": 2, "komunikasi": 3, "bahasa": 3,
        "sejarah": 2, "seni": 2, "psikologi": 3, "pertanian": 3, "klinik": 4,
        "arsitektur": 2, "akuntansi": 2, "pendidikan": 2,
    }

    answers_by_kind = {
        "riasec": {item["id"]: riasec_pattern[item["dim"]] for item in RIASEC_ITEMS},
        "bigfive": {item["id"]: bigfive_pattern[item["trait"]] for item in BIGFIVE_ITEMS},
        "clusters": {cluster["slug"]: cluster_scores.get(cluster["slug"], 3) for cluster in CLUSTERS},
    }

    for kind, answers in answers_by_kind.items():
        db.add(
            TestSession(
                user_id=user.id,
                kind=kind,
                status="completed",
                answers=answers,
                scores=score_test(kind, answers),
                completed_at=now,
                history=[],
            )
        )
    db.commit()

    user = db.query(User).filter(User.email == DEMO_EMAIL).first()
    result = run_recommendation(db, user)
    db.add(RecommendationRun(user_id=user.id, weights=result["weights"], result=result))
    db.commit()


if __name__ == "__main__":
    init_db()
    seed(reset="--reset" in sys.argv)
