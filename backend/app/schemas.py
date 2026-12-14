from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class ConsentIn(BaseModel):
    privacy: bool
    parental: bool = False
    birth_year: int | None = Field(default=None, ge=1990, le=2012)


class ProfileIn(BaseModel):
    nickname: str = Field(min_length=1, max_length=80)
    school_name: str = Field(default="", max_length=160)
    school_type: Literal["SMA", "SMK", "MA"] = "SMA"
    track: str = Field(default="MIPA", max_length=40)
    province: str = Field(default="", max_length=80)
    kelas: str = Field(default="12", max_length=10)
    grades: dict[str, float] = Field(default_factory=dict)
    birth_year: int | None = Field(default=None, ge=1990, le=2012)
    parental: bool = False

    @field_validator("grades")
    @classmethod
    def validate_grades(cls, value: dict[str, float]) -> dict[str, float]:
        cleaned: dict[str, float] = {}
        for subject, grade in value.items():
            if not isinstance(grade, (int, float)):
                continue
            cleaned[subject.strip()] = max(0.0, min(100.0, float(grade)))
        return cleaned


class AnswersIn(BaseModel):
    answers: dict[str, int]


class FeedbackIn(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = ""
    run_id: int | None = None


class DataReportIn(BaseModel):
    program_slug: str | None = None
    message: str = Field(min_length=5, max_length=2000)


class WeightsIn(BaseModel):
    interest: float = Field(ge=0, le=1)
    personality: float = Field(ge=0, le=1)
    academic: float = Field(ge=0, le=1)
    coursework: float = Field(ge=0, le=1)


class ProgramImportRow(BaseModel):
    slug: str
    name: str
    jenjang: str = "S1"
    faculty: str
    rumpun: str = "saintek"
    description: str = ""
    career_prospects: list[str] = Field(default_factory=list)
    official_url: str | None = None
    riasec: dict[str, int] = Field(default_factory=dict)
    personality: dict[str, int] = Field(default_factory=dict)
    relevant_subjects: dict[str, float] = Field(default_factory=dict)
    cluster_weights: dict[str, float] = Field(default_factory=dict)
    required_tracks: list[str] = Field(default_factory=list)
    smk_jurusan: list[str] = Field(default_factory=list)
    data_updated_at: str = ""
    data_confidence: str = "manual"
    extra: dict[str, Any] | None = None
