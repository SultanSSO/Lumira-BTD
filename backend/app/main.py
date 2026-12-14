from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .db import SessionLocal, init_db
from .models import Program
from .routers import admin, auth, account, feedback, profile, programs, recommendations, tests
from .seed import seed

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    if settings.seed_on_start:
        db = SessionLocal()
        try:
            if db.query(Program).count() == 0:
                seed(db)
        finally:
            db.close()
    yield


app = FastAPI(
    title="Lumira API",
    description="API platform rekomendasi program studi UGM untuk siswa SMA/SMK/MA.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(tests.router)
app.include_router(programs.router)
app.include_router(recommendations.router)
app.include_router(account.router)
app.include_router(feedback.router)
app.include_router(admin.router)


@app.get("/api/health", tags=["system"])
def health():
    db = SessionLocal()
    try:
        return {"status": "ok", "programs": db.query(Program).count()}
    finally:
        db.close()


@app.get("/", include_in_schema=False)
def root():
    return {"name": settings.app_name, "docs": "/docs", "health": "/api/health"}
