from datetime import date, datetime
from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Company(Base, TimestampMixin):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_name_cn: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    company_name_en: Mapped[str | None] = mapped_column(String(200), nullable=True)
    company_aliases: Mapped[str | None] = mapped_column(Text, nullable=True)
    company_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(80), nullable=True)
    official_website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    careers_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    campus_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    recruitment_platform: Mapped[str | None] = mapped_column(String(100), nullable=True)
    headquarters_city: Mapped[str | None] = mapped_column(String(80), nullable=True)
    has_shanghai_office: Mapped[bool] = mapped_column(Boolean, default=False)
    monitoring_status: Mapped[str] = mapped_column(String(40), default="pending", index=True)
    priority_level: Mapped[int] = mapped_column(Integer, default=3)
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    consecutive_failure_count: Mapped[int] = mapped_column(Integer, default=0)

    jobs: Mapped[list["Job"]] = relationship(back_populates="company")
    programs: Mapped[list["RecruitmentProgram"]] = relationship(back_populates="company")


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_name: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    source_type: Mapped[str] = mapped_column(String(60), index=True)
    source_url: Mapped[str] = mapped_column(String(500))
    official_level: Mapped[int] = mapped_column(Integer, default=20)
    parser_type: Mapped[str] = mapped_column(String(80), default="generic_html")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    crawl_frequency: Mapped[str] = mapped_column(String(40), default="daily")
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    reliability_score: Mapped[float] = mapped_column(Float, default=0.0)

    jobs: Mapped[list["Job"]] = relationship(back_populates="source")


class RecruitmentProgram(Base):
    __tablename__ = "recruitment_programs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    program_name: Mapped[str] = mapped_column(String(200), index=True)
    graduation_year: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    recruitment_type: Mapped[str] = mapped_column(String(60), default="autumn")
    official_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    application_start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    application_deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(40), default="unknown")
    official_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    verification_source: Mapped[str | None] = mapped_column(String(500), nullable=True)
    first_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    company: Mapped[Company] = relationship(back_populates="programs")
    jobs: Mapped[list["Job"]] = relationship(back_populates="program")


class Job(Base, TimestampMixin):
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("canonical_job_key", name="uq_jobs_canonical_job_key"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    recruitment_program_id: Mapped[int | None] = mapped_column(ForeignKey("recruitment_programs.id"), nullable=True)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("sources.id"), nullable=True)
    external_job_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    job_title: Mapped[str] = mapped_column(String(240), index=True)
    job_category: Mapped[str] = mapped_column(String(80), default="其他", index=True)
    department: Mapped[str | None] = mapped_column(String(160), nullable=True)
    employment_type: Mapped[str] = mapped_column(String(80), default="campus")
    graduation_year: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    locations_raw: Mapped[str | None] = mapped_column(String(300), nullable=True)
    location_city: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    location_district: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    job_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    job_requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    education_requirement: Mapped[str | None] = mapped_column(String(200), nullable=True)
    major_requirement: Mapped[str | None] = mapped_column(String(300), nullable=True)
    salary_text: Mapped[str | None] = mapped_column(String(160), nullable=True)
    application_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    published_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    first_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(40), default="open", index=True)
    official_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    verification_status: Mapped[str] = mapped_column(String(60), default="pending_verification", index=True)
    confidence_score: Mapped[float] = mapped_column(Float, default=0)
    match_score: Mapped[float] = mapped_column(Float, default=0)
    match_explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_hash: Mapped[str] = mapped_column(String(64), index=True)
    canonical_job_key: Mapped[str] = mapped_column(String(128), index=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, index=True)

    company: Mapped[Company] = relationship(back_populates="jobs")
    source: Mapped[Source | None] = relationship(back_populates="jobs")
    program: Mapped[RecruitmentProgram | None] = relationship(back_populates="jobs")
    changes: Mapped[list["JobChange"]] = relationship(back_populates="job")
    applications: Mapped[list["PrivateApplication"]] = relationship(back_populates="job")


class JobChange(Base):
    __tablename__ = "job_changes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"))
    change_type: Mapped[str] = mapped_column(String(80), index=True)
    old_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    new_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

    job: Mapped[Job] = relationship(back_populates="changes")


class CrawlRun(Base):
    __tablename__ = "crawl_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("sources.id"), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    run_status: Mapped[str] = mapped_column(String(40), default="running", index=True)
    pages_visited: Mapped[int] = mapped_column(Integer, default=0)
    jobs_found: Mapped[int] = mapped_column(Integer, default=0)
    new_jobs: Mapped[int] = mapped_column(Integer, default=0)
    updated_jobs: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    log_path: Mapped[str | None] = mapped_column(String(500), nullable=True)


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_name: Mapped[str] = mapped_column(String(200))
    job_title: Mapped[str] = mapped_column(String(240))
    source_url: Mapped[str] = mapped_column(String(500))
    submitter_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(40), default="pending", index=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PrivateApplication(Base):
    __tablename__ = "private_applications"
    __table_args__ = (UniqueConstraint("job_id", name="uq_private_applications_job_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"))
    application_status: Mapped[str] = mapped_column(String(60), default="unseen", index=True)
    applied_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    channel: Mapped[str | None] = mapped_column(String(120), nullable=True)
    referral_code: Mapped[str | None] = mapped_column(String(120), nullable=True)
    resume_version: Mapped[str | None] = mapped_column(String(120), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    interview_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    job: Mapped[Job] = relationship(back_populates="applications")
