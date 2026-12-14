import os
import tempfile

import pytest
from fastapi.testclient import TestClient

os.environ["PP_DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["PP_SEED_ON_START"] = "true"
os.environ["PP_DEV_AUTH"] = "true"
os.environ["PP_ADMIN_KEY"] = "test-admin"

from app.db import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import AdmissionStat, Event, Program, User  # noqa: E402
from app.recommender import run_recommendation  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def login(client: TestClient) -> None:
    response = client.post("/api/auth/dev")
    assert response.status_code == 200, response.text


def consent_and_profile(client: TestClient, track: str = "MIPA", school_type: str = "SMA") -> None:
    response = client.post(
        "/api/auth/consent",
        json={"privacy": True, "parental": True, "birth_year": 2008},
    )
    assert response.status_code == 200, response.text
    response = client.put(
        "/api/profile",
        json={
            "nickname": "Rani",
            "school_name": "SMA Negeri 1",
            "school_type": school_type,
            "track": track,
            "province": "DI Yogyakarta",
            "kelas": "12",
            "grades": {
                "Matematika": 88,
                "Fisika": 80,
                "Kimia": 90,
                "Biologi": 87,
                "Bahasa Indonesia": 85,
                "Bahasa Inggris": 86,
                "Ekonomi": 84,
                "Sosiologi": 83,
                "Geografi": 82,
                "Sejarah": 81,
            },
            "birth_year": 2008,
            "parental": True,
        },
    )
    assert response.status_code == 200, response.text


RIASEC_PATTERN = {"R": 2, "I": 5, "A": 3, "S": 4, "E": 2, "C": 4}
BIGFIVE_PATTERN = {"O": 4, "C": 4, "E": 2, "A": 4, "S": 3}


def complete_tests(client: TestClient) -> None:
    for kind in ["riasec", "bigfive", "clusters"]:
        payload = client.get(f"/api/tests/{kind}").json()
        answers = {}
        for item in payload["items"]:
            if kind == "riasec":
                answers[item["id"]] = RIASEC_PATTERN[item["dim"]]
            elif kind == "bigfive":
                answers[item["id"]] = BIGFIVE_PATTERN[item["trait"]]
            else:
                answers[item["id"]] = 5 if item["id"] in {"kimia", "bio"} else 3
        response = client.post(f"/api/tests/{kind}/submit", json={"answers": answers})
        assert response.status_code == 200, response.text


def test_health_and_seed(client: TestClient):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["programs"] == 55


def test_catalog_is_public_and_filterable(client: TestClient):
    response = client.get("/api/programs", params={"jenjang": "D4"})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 6
    assert all(item["jenjang"] == "D4" for item in data["items"])

    detail = client.get("/api/programs/farmasi").json()
    assert detail["name"] == "Farmasi"
    assert len(detail["semesters"]) == 8
    assert sum(len(group["courses"]) for group in detail["semesters"]) >= 35


def test_detail_404(client: TestClient):
    assert client.get("/api/programs/tidak-ada").status_code == 404


def test_consent_required_before_tests(client: TestClient):
    login(client)
    response = client.get("/api/tests/riasec")
    assert response.status_code == 403


def test_minor_requires_parental_consent(client: TestClient):
    login(client)
    response = client.post("/api/auth/consent", json={"privacy": True, "parental": False, "birth_year": 2010})
    assert response.status_code == 400


def test_submit_requires_all_answers(client: TestClient):
    login(client)
    consent_and_profile(client)
    payload = client.get("/api/tests/riasec").json()
    partial = {payload["items"][0]["id"]: 3}
    response = client.post("/api/tests/riasec/submit", json={"answers": partial})
    assert response.status_code == 400


def test_full_flow_recommendation(client: TestClient):
    login(client)
    consent_and_profile(client)
    complete_tests(client)

    state = client.get("/api/auth/me").json()
    assert state["next_step"] == "results"

    response = client.post("/api/recommendations")
    assert response.status_code == 200, response.text
    data = response.json()
    assert len(data["items"]) == 5
    scores = [item["score"] for item in data["items"]]
    assert scores == sorted(scores, reverse=True)
    assert data["items"][0]["percent"] >= data["items"][-1]["percent"]

    top = data["items"][0]
    assert top["reasons"]
    assert set(top["components"]) == {"interest", "personality", "academic", "coursework"}
    assert top["components"]["academic"]["available"] is True

    history = client.get("/api/recommendations/history")
    assert history.status_code == 200, history.text
    assert history.json()["items"][0]["id"] == data["id"]


def test_recommendation_matches_interest_profile(client: TestClient):
    login(client)
    consent_and_profile(client)
    complete_tests(client)
    data = client.post("/api/recommendations").json()
    names = [item["program"]["name"] for item in data["items"]]
    # Profil Investigative tinggi + Kimia/Biologi kuat seharusnya mendekatkan prodi saintek kesehatan.
    assert any(name in names for name in ["Farmasi", "Biologi", "Kimia", "Kedokteran Gigi"])


def test_weights_are_configurable(client: TestClient):
    response = client.put(
        "/api/admin/config/weights",
        headers={"x-admin-key": "test-admin"},
        json={"interest": 0.7, "personality": 0.0, "academic": 0.3, "coursework": 0.0},
    )
    assert response.status_code == 200
    weights = client.get("/api/admin/config/weights", headers={"x-admin-key": "test-admin"}).json()["weights"]
    assert weights["interest"] == 0.7

    login(client)
    consent_and_profile(client)
    complete_tests(client)
    data = client.post("/api/recommendations").json()
    assert data["weights"]["interest"] == 0.7

    client.put(
        "/api/admin/config/weights",
        headers={"x-admin-key": "test-admin"},
        json={"interest": 0.35, "personality": 0.10, "academic": 0.25, "coursework": 0.30},
    )


def test_admin_requires_key(client: TestClient):
    assert client.get("/api/admin/stats").status_code == 401
    assert client.get("/api/admin/stats", headers={"x-admin-key": "test-admin"}).status_code == 200


def test_share_link_strips_academic_data(client: TestClient):
    login(client)
    consent_and_profile(client)
    complete_tests(client)
    run = client.post("/api/recommendations").json()
    share = client.post(f"/api/recommendations/{run['id']}/share").json()

    public = client.get(f"/api/share/{share['token']}")
    assert public.status_code == 200
    payload = public.json()["result"]
    assert "weights" not in payload
    for item in payload["items"]:
        assert "academic" not in item["components"]
        assert all(reason["kind"] != "academic" for reason in item["reasons"])
        assert "Nilai " not in " ".join(reason["text"] for reason in item["reasons"])


def test_eligibility_flag_for_track_mismatch(client: TestClient):
    login(client)
    consent_and_profile(client, track="IPS")
    complete_tests(client)
    data = client.post("/api/recommendations").json()
    ineligible = [item for item in data["items"] if not item["eligible"]]
    for item in ineligible:
        assert item["eligibility_note"]


def test_smk_eligibility(client: TestClient):
    login(client)
    consent_and_profile(client, track="Akuntansi", school_type="SMK")
    complete_tests(client)
    data = client.post("/api/recommendations").json()
    assert data["items"]


def test_history_records_attempts(client: TestClient):
    login(client)
    consent_and_profile(client)
    complete_tests(client)
    payload = client.get("/api/tests/riasec").json()
    answers = {item["id"]: 4 for item in payload["items"]}
    client.post("/api/tests/riasec/submit", json={"answers": answers})

    history = client.get("/api/tests/history").json()["tests"]
    riasec = next(item for item in history if item["kind"] == "riasec")
    assert riasec["attempts"] >= 2
    assert riasec["previous"]


def test_feedback_and_data_report(client: TestClient):
    login(client)
    assert client.post("/api/feedback", json={"rating": 5, "comment": "Membantu"}).status_code == 200
    assert client.post("/api/reports", json={"program_slug": "farmasi", "message": "Kurikulum perlu dicek"}).status_code == 200
    assert client.post("/api/reports", json={"program_slug": "tidak-ada", "message": "Data salah"}).status_code == 404


def test_delete_account_removes_everything(client: TestClient):
    login(client)
    consent_and_profile(client)
    complete_tests(client)
    client.post("/api/recommendations")
    db = SessionLocal()
    try:
        user = db.query(User).order_by(User.id.desc()).first()
        user_id = user.id
        assert db.query(Event).filter(Event.user_id == user_id).count() > 0
    finally:
        db.close()
    assert client.delete("/api/account").status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    db = SessionLocal()
    try:
        assert db.query(Event).filter(Event.user_id == user_id).count() == 0
    finally:
        db.close()


def test_program_import_and_admissions_csv(client: TestClient):
    headers = {"x-admin-key": "test-admin"}
    response = client.post(
        "/api/admin/import/programs",
        headers=headers,
        json=[
            {
                "slug": "prodi-uji",
                "name": "Prodi Uji",
                "jenjang": "S1",
                "faculty": "Fakultas Uji",
                "rumpun": "saintek",
                "description": "Prodi hasil impor.",
                "career_prospects": ["Analis"],
                "riasec": {"R": 40, "I": 90, "A": 20, "S": 30, "E": 20, "C": 60},
                "personality": {"O": 70, "C": 60, "E": 30, "A": 40, "S": 60},
                "relevant_subjects": {"Matematika": 2},
                "cluster_weights": {"matematika": 1.0},
                "required_tracks": ["MIPA"],
                "data_updated_at": "2025-08-01",
                "data_confidence": "manual",
            }
        ],
    )
    assert response.status_code == 200
    assert response.json()["created"] == 1

    csv_body = "program_slug,year,jalur,capacity,applicants,notes\nprodi-uji,2025,SNBT,20,120,uji impor\n"
    response = client.post(
        "/api/admin/import/admissions",
        headers=headers,
        files={"file": ("admissions.csv", csv_body, "text/csv")},
    )
    assert response.status_code == 200, response.text
    assert response.json()["imported"] == 1
    assert response.json()["errors"] == []

    db = SessionLocal()
    try:
        program = db.query(Program).filter(Program.slug == "prodi-uji").first()
        assert program is not None
        rows = db.query(AdmissionStat).filter(AdmissionStat.program_id == program.id).all()
        assert len(rows) == 1
        assert rows[0].capacity == 20
        assert rows[0].is_illustrative is False
    finally:
        db.close()


def test_missing_component_is_renormalized(client: TestClient):
    login(client)
    client.post("/api/auth/consent", json={"privacy": True, "parental": True, "birth_year": 2008})
    client.put(
        "/api/profile",
        json={
            "nickname": "Tanpa Nilai",
            "school_name": "",
            "school_type": "SMA",
            "track": "MIPA",
            "province": "",
            "kelas": "12",
            "grades": {},
            "birth_year": 2008,
            "parental": True,
        },
    )
    complete_tests(client)
    data = client.post("/api/recommendations").json()
    top = data["items"][0]
    assert top["components"]["academic"]["available"] is False
    assert top["score"] > 0
    assert any("akademik" in note.lower() for note in top["data_notes"])
