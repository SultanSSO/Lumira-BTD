import secrets
from datetime import datetime, timezone
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..auth import (
    clear_session_cookie,
    current_user,
    set_session_cookie,
    user_state,
)
from ..analytics import log_event
from ..config import get_settings
from ..constants import DEMO_EMAIL
from ..db import get_db
from ..models import User
from ..schemas import ConsentIn

router = APIRouter(prefix="/api/auth", tags=["auth"])
settings = get_settings()

OAUTH_STATE_COOKIE = "lumira_oauth_state"


@router.get("/config")
def auth_config():
    return {
        "google_enabled": bool(settings.google_client_id and settings.google_client_secret),
        "dev_auth": settings.dev_auth,
    }


@router.get("/google/login")
def google_login():
    if not (settings.google_client_id and settings.google_client_secret):
        raise HTTPException(status_code=503, detail="Google OAuth belum dikonfigurasi")
    state = secrets.token_urlsafe(24)
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "prompt": "select_account",
    }
    response = RedirectResponse(f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}")
    response.set_cookie(OAUTH_STATE_COOKIE, state, max_age=600, httponly=True, samesite="lax", secure=settings.cookie_secure)
    return response


@router.get("/google/callback")
def google_callback(request: Request, code: str = "", state: str = "", db: Session = Depends(get_db)):
    if not (settings.google_client_id and settings.google_client_secret):
        raise HTTPException(status_code=503, detail="Google OAuth belum dikonfigurasi")
    if not code or not state or state != request.cookies.get(OAUTH_STATE_COOKIE):
        raise HTTPException(status_code=400, detail="State OAuth tidak valid")

    token_response = httpx.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": settings.google_redirect_uri,
            "grant_type": "authorization_code",
        },
        timeout=15,
    )
    if token_response.status_code != 200:
        raise HTTPException(status_code=400, detail="Gagal menukar kode OAuth")
    access_token = token_response.json()["access_token"]

    info_response = httpx.get(
        "https://openidconnect.googleapis.com/v1/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=15,
    )
    if info_response.status_code != 200:
        raise HTTPException(status_code=400, detail="Gagal mengambil profil Google")
    info = info_response.json()

    user = db.query(User).filter(User.google_sub == info["sub"]).first()
    if user is None:
        user = db.query(User).filter(User.email == info.get("email", "")).first()
    if user is None:
        user = User(email=info.get("email", f"google-{info['sub']}@lumira.local"), is_demo=False)
        db.add(user)
    user.google_sub = info["sub"]
    user.name = info.get("name", user.name or "")
    user.picture = info.get("picture")
    db.commit()
    db.refresh(user)
    log_event(db, "login", user.id, method="google")
    db.commit()

    response = RedirectResponse(settings.frontend_url + "/mulai")
    set_session_cookie(response, user.id)
    response.delete_cookie(OAUTH_STATE_COOKIE)
    return response


@router.post("/dev")
def dev_login(response: Response, reuse: bool = False, db: Session = Depends(get_db)):
    if not settings.dev_auth:
        raise HTTPException(status_code=403, detail="Login demo dinonaktifkan")
    if reuse:
        user = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if user is None:
            from ..seed import seed_demo

            seed_demo(db)
            user = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if user is not None:
            log_event(db, "login", user.id, method="demo")
            db.commit()
            set_session_cookie(response, user.id)
            return user_state(db, user)
    suffix = secrets.token_hex(4)
    user = User(
        email=f"demo-{suffix}@lumira.local",
        name="Siswa Demo",
        is_demo=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    log_event(db, "login", user.id, method="demo")
    db.commit()
    set_session_cookie(response, user.id)
    return user_state(db, user)


@router.get("/me")
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return user_state(db, user)


@router.post("/consent")
def consent(
    payload: ConsentIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    if not payload.privacy:
        raise HTTPException(status_code=400, detail="Persetujuan kebijakan privasi wajib")
    now = datetime.now(timezone.utc)
    if payload.birth_year:
        age = now.year - payload.birth_year
        if age < 18 and not payload.parental:
            raise HTTPException(status_code=400, detail="Pengguna di bawah 18 tahun memerlukan izin orang tua/wali")
        user.birth_year = payload.birth_year
    user.consent_at = user.consent_at or now
    if payload.parental and user.parental_consent_at is None:
        user.parental_consent_at = now
    db.commit()
    db.refresh(user)
    return user_state(db, user)


@router.post("/logout")
def logout(response: Response):
    clear_session_cookie(response)
    return {"ok": True}
