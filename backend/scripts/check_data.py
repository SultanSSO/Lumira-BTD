"""Validasi dataset prodi sebelum import atau rilis.

Jalankan dari backend/: .venv/bin/python scripts/check_data.py
Exit code 1 jika ada error struktural.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.content import BIGFIVE_TRAITS, CLUSTERS, RIASEC_DIMENSIONS  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.models import Program  # noqa: E402

CLUSTER_SLUGS = {cluster["slug"] for cluster in CLUSTERS}


def main() -> int:
    db = SessionLocal()
    errors: list[str] = []
    warnings: list[str] = []
    try:
        programs = db.query(Program).order_by(Program.name).all()
        for program in programs:
            label = f"{program.slug} ({program.name})"
            if set(program.riasec or {}) != set(RIASEC_DIMENSIONS):
                errors.append(f"{label}: profil RIASEC tidak lengkap")
            elif any(not 0 <= int(value) <= 100 for value in program.riasec.values()):
                errors.append(f"{label}: nilai RIASEC di luar 0-100")
            if set(program.personality or {}) != set(BIGFIVE_TRAITS):
                errors.append(f"{label}: profil Big Five tidak lengkap")
            weights = program.cluster_weights or {}
            if not weights:
                errors.append(f"{label}: cluster_weights kosong")
            else:
                unknown = set(weights) - CLUSTER_SLUGS
                if unknown:
                    errors.append(f"{label}: klaster tidak dikenal {sorted(unknown)}")
                if abs(sum(weights.values()) - 1) > 0.02:
                    warnings.append(f"{label}: total cluster_weights = {sum(weights.values()):.3f}")
            if not program.relevant_subjects:
                warnings.append(f"{label}: relevant_subjects kosong")
            if not program.required_tracks:
                warnings.append(f"{label}: required_tracks kosong")
            if len(program.courses) < 20:
                warnings.append(f"{label}: hanya {len(program.courses)} mata kuliah")
            if not program.admissions:
                warnings.append(f"{label}: data jalur masuk kosong")
            if program.data_confidence not in {"seed", "manual", "verified"}:
                warnings.append(f"{label}: data_confidence tidak dikenal")

        print(f"Prodi diperiksa: {len(programs)}")
        print(f"Error: {len(errors)} · Peringatan: {len(warnings)}")
        for error in errors:
            print(f"  ERROR   {error}")
        for warning in warnings:
            print(f"  WARN    {warning}")
        return 1 if errors else 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
