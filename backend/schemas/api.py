from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_name_cn: str
    company_name_en: str | None = None
    company_type: str | None = None
    industry: str | None = None
    official_website: str | None = None
    careers_url: str | None = None
    campus_url: str | None = None
    recruitment_platform: str | None = None
    headquarters_city: str | None = None
    has_shanghai_office: bool
    monitoring_status: str
    priority_level: int
    last_checked_at: datetime | None = None
    last_success_at: datetime | None = None
    consecutive_failure_count: int


class CompanyCreate(BaseModel):
    company_name_cn: str = Field(min_length=1, max_length=200)
    company_name_en: str | None = Field(default=None, max_length=200)
    company_type: str | None = Field(default=None, max_length=80)
    industry: str | None = Field(default=None, max_length=80)
    official_website: str | None = Field(default=None, max_length=500)
    careers_url: str | None = Field(default=None, max_length=500)
    campus_url: str | None = Field(default=None, max_length=500)
    recruitment_platform: str | None = Field(default=None, max_length=100)
    headquarters_city: str | None = Field(default=None, max_length=80)
    has_shanghai_office: bool = False
    monitoring_status: str = "pending"
    priority_level: int = Field(default=3, ge=1, le=5)


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source_name: str
    source_type: str
    source_url: str
    official_level: int
    parser_type: str
    enabled: bool
    crawl_frequency: str
    last_checked_at: datetime | None = None
    last_success_at: datetime | None = None
    last_error: str | None = None
    reliability_score: float


class SourceCreate(BaseModel):
    source_name: str = Field(min_length=1, max_length=200)
    source_type: str = Field(pattern="^(company_official|government|university|aggregator|manual_submission)$")
    source_url: str = Field(min_length=4, max_length=500)
    official_level: int = Field(default=20, ge=0, le=100)
    parser_type: str = "generic_html"
    enabled: bool = True
    crawl_frequency: str = "daily"


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    source_id: int | None = None
    job_title: str
    job_category: str
    employment_type: str
    graduation_year: int | None = None
    locations_raw: str | None = None
    location_city: str | None = None
    location_district: str | None = None
    job_description: str | None = None
    job_requirements: str | None = None
    application_url: str | None = None
    published_at: date | None = None
    deadline: date | None = None
    first_seen_at: datetime | None = None
    last_seen_at: datetime | None = None
    status: str
    official_verified: bool
    verification_status: str
    confidence_score: float
    match_score: float
    match_explanation: str | None = None
    is_demo: bool
    company: CompanyOut | None = None
    source: SourceOut | None = None


class SubmissionCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=200)
    job_title: str = Field(min_length=1, max_length=240)
    source_url: HttpUrl
    submitter_note: str | None = Field(default=None, max_length=1000)
    website: str | None = Field(default=None, max_length=100)


class SubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_name: str
    job_title: str
    source_url: str
    submitter_note: str | None = None
    status: str
    submitted_at: datetime
    reviewed_at: datetime | None = None


class PrivateApplicationCreate(BaseModel):
    job_id: int
    application_status: str = "to_apply"
    applied_at: date | None = None
    channel: str | None = Field(default=None, max_length=120)
    referral_code: str | None = Field(default=None, max_length=120)
    resume_version: str | None = Field(default=None, max_length=120)
    notes: str | None = Field(default=None, max_length=2000)
    interview_date: datetime | None = None


class PrivateApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    job_id: int
    application_status: str
    applied_at: date | None = None
    channel: str | None = None
    resume_version: str | None = None
    notes: str | None = None
    interview_date: datetime | None = None
    updated_at: datetime
