import datetime as dt

import jwt
from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from .config import get_settings
from .db import get_db
from .models import User
from .utils import iso_utc

SESSION_COOKIE = "lumira_session"
settings = get_settings()


def create_session_token(user_id: int) -> str:
    now = dt.datetime.now(dt.timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + dt.timedelta(days=settings.session_days),
    }
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def set_session_cookie(response: Response, user_id: int) -> None:
    response.set_cookie(
        SESSION_COOKIE,
        create_session_token(user_id),
        max_age=settings.session_days * 86400,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE, path="/")


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        raise HTTPException(status_code=401, detail="Belum masuk")
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
        user_id = int(payload["sub"])
    except Exception:
        raise HTTPException(status_code=401, detail="Sesi tidak valid")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Akun tidak ditemukan")
    return user


def optional_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
        return db.get(User, int(payload["sub"]))
    except Exception:
        return None


def require_consent(user: User) -> None:
    if user.consent_at is None:
        raise HTTPException(status_code=403, detail="Setujui kebijakan privasi terlebih dahulu")


def user_state(db: Session, user: User) -> dict:
    profile = user.profile
    tests = {session.kind: session for session in user.test_sessions}
    profile_completed = bool(profile and profile.nickname and profile.track)
    test_state = {}
    for kind, label in [("riasec", "Tes minat"), ("bigfive", "Tes kepribadian"), ("clusters", "Preferensi mata kuliah")]:
        session = tests.get(kind)
        test_state[kind] = {
            "label": label,
            "status": session.status if session else "not_started",
            "answered": len(session.answers or {}) if session else 0,
            "completed": bool(session and session.status == "completed"),
            "completed_at": iso_utc(session.completed_at) if session else None,
        }

    if not user.consent_at:
        next_step = "consent"
    elif not profile_completed:
        next_step = "profile"
    elif not test_state["riasec"]["completed"]:
        next_step = "test:riasec"
    elif not test_state["bigfive"]["completed"]:
        next_step = "test:bigfive"
    elif not test_state["clusters"]["completed"]:
        next_step = "test:clusters"
    else:
        next_step = "results"

    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "picture": user.picture,
            "is_demo": user.is_demo,
            "consented": user.consent_at is not None,
            "birth_year": user.birth_year,
        },
        "profile": {
            "nickname": profile.nickname if profile else "",
            "school_name": profile.school_name if profile else "",
            "school_type": profile.school_type if profile else "SMA",
            "track": profile.track if profile else "MIPA",
            "province": profile.province if profile else "",
            "kelas": profile.kelas if profile else "12",
            "grades": profile.grades if profile else {},
            "completed": profile_completed,
        },
        "tests": test_state,
        "next_step": next_step,
    }
