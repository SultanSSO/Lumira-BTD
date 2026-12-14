from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import current_user, user_state
from ..analytics import log_event
from ..db import get_db
from ..models import Profile, User
from ..schemas import ProfileIn

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("")
def get_profile(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return user_state(db, user)


@router.put("")
def put_profile(
    payload: ProfileIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    if user.consent_at is None:
        raise HTTPException(status_code=403, detail="Setujui kebijakan privasi terlebih dahulu")

    profile = user.profile
    if profile is None:
        profile = Profile(user_id=user.id)
        db.add(profile)

    profile.nickname = payload.nickname.strip()
    profile.school_name = payload.school_name.strip()
    profile.school_type = payload.school_type
    profile.track = payload.track
    profile.province = payload.province.strip()
    profile.kelas = payload.kelas
    profile.grades = payload.grades
    profile.updated_at = datetime.now(timezone.utc)

    if payload.birth_year:
        user.birth_year = payload.birth_year
        age = datetime.now(timezone.utc).year - payload.birth_year
        if age < 18 and not (payload.parental or user.parental_consent_at):
            raise HTTPException(status_code=400, detail="Pengguna di bawah 18 tahun memerlukan izin orang tua/wali")
        if payload.parental and user.parental_consent_at is None:
            user.parental_consent_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(user)
    if profile.nickname and profile.track:
        log_event(db, "profile_completed", user.id, school_type=profile.school_type, track=profile.track)
        db.commit()
    return user_state(db, user)
