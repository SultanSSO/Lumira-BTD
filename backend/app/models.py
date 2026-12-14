from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    google_sub = Column(String(255), unique=True)
    name = Column(String(120), nullable=False, default="")
    picture = Column(String(500))
    is_demo = Column(Boolean, default=False, nullable=False)
    birth_year = Column(Integer)
    consent_at = Column(DateTime(timezone=True))
    parental_consent_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=utcnow)

    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    test_sessions = relationship("TestSession", back_populates="user", cascade="all, delete-orphan")
    recommendation_runs = relationship("RecommendationRun", back_populates="user", cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    nickname = Column(String(80), nullable=False, default="")
    school_name = Column(String(160), default="")
    school_type = Column(String(10), nullable=False, default="SMA")
    track = Column(String(20), nullable=False, default="MIPA")
    province = Column(String(80), default="")
    kelas = Column(String(10), default="12")
    grades = Column(JSON, default=dict)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="profile")


class TestSession(Base):
    __tablename__ = "test_sessions"
    __table_args__ = (UniqueConstraint("user_id", "kind", name="uq_user_test_kind"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    kind = Column(String(30), nullable=False)  # riasec | bigfive | clusters
    status = Column(String(20), default="draft", nullable=False)
    answers = Column(JSON, default=dict)
    scores = Column(JSON)
    history = Column(JSON, default=list)
    completed_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="test_sessions")


class Program(Base):
    __tablename__ = "programs"

    id = Column(Integer, primary_key=True)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    name = Column(String(160), nullable=False)
    jenjang = Column(String(10), nullable=False)  # S1 | D4
    faculty = Column(String(160), nullable=False)
    rumpun = Column(String(20), nullable=False)  # saintek | soshum | vokasi
    description = Column(Text, default="")
    career_prospects = Column(JSON, default=list)
    accreditation = Column(String(20))
    official_url = Column(String(400))
    riasec = Column(JSON, default=dict)
    personality = Column(JSON, default=dict)
    relevant_subjects = Column(JSON, default=dict)
    cluster_weights = Column(JSON, default=dict)
    required_tracks = Column(JSON, default=list)
    smk_jurusan = Column(JSON, default=list)
    data_updated_at = Column(String(20), default="")
    data_confidence = Column(String(30), default="seed")
    is_illustrative = Column(Boolean, default=True)

    courses = relationship("Course", back_populates="program", cascade="all, delete-orphan")
    admissions = relationship("AdmissionStat", back_populates="program", cascade="all, delete-orphan")


class Cluster(Base):
    __tablename__ = "clusters"

    id = Column(Integer, primary_key=True)
    slug = Column(String(60), unique=True, nullable=False)
    name = Column(String(120), nullable=False)
    description = Column(Text, default="")
    example_courses = Column(JSON, default=list)
    sort_order = Column(Integer, default=0)


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True)
    program_id = Column(Integer, ForeignKey("programs.id"), nullable=False)
    semester = Column(Integer, nullable=False)
    name = Column(String(200), nullable=False)
    credits = Column(Integer, default=3)
    cluster_slug = Column(String(60))
    description = Column(Text)

    program = relationship("Program", back_populates="courses")


class AdmissionStat(Base):
    __tablename__ = "admissions"

    id = Column(Integer, primary_key=True)
    program_id = Column(Integer, ForeignKey("programs.id"), nullable=False)
    year = Column(Integer, nullable=False)
    jalur = Column(String(20), nullable=False)  # SNBP | SNBT | MANDIRI
    capacity = Column(Integer)
    applicants = Column(Integer)
    notes = Column(String(300), default="")
    is_illustrative = Column(Boolean, default=True)

    program = relationship("Program", back_populates="admissions")


class RecommendationRun(Base):
    __tablename__ = "recommendation_runs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    weights = Column(JSON, default=dict)
    result = Column(JSON, default=dict)
    share_token = Column(String(40), unique=True)

    user = relationship("User", back_populates="recommendation_runs")


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    run_id = Column(Integer, ForeignKey("recommendation_runs.id"))
    rating = Column(Integer, nullable=False)
    comment = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class DataReport(Base):
    __tablename__ = "data_reports"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    program_id = Column(Integer, ForeignKey("programs.id"))
    message = Column(Text, nullable=False)
    status = Column(String(20), default="open")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class AppConfig(Base):
    __tablename__ = "app_config"

    key = Column(String(80), primary_key=True)
    value = Column(JSON, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True)
    name = Column(String(60), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    props = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)
