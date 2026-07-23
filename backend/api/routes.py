from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from sqlalchemy import asc, desc, func, or_
from sqlalchemy.orm import Session, joinedload
from backend.crawlers.runner import check_enabled_sources
from backend.database import get_db
from backend.models import Company, CrawlRun, Job, JobChange, PrivateApplication, Source, Submission
from backend.schemas import (
    CompanyCreate,
    CompanyOut,
    JobOut,
    PrivateApplicationCreate,
    PrivateApplicationOut,
    SourceCreate,
    SourceOut,
    SubmissionCreate,
    SubmissionOut,
)
from backend.settings import get_settings


router = APIRouter(prefix="/api")


def require_token(expected: str, authorization: str | None) -> None:
    if not expected:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="private endpoint disabled")
    token = ""
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:]
    if token != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized")


def require_admin(authorization: str | None = Header(default=None)) -> None:
    require_token(get_settings().admin_token, authorization)


def require_private(authorization: str | None = Header(default=None)) -> None:
    require_token(get_settings().private_token, authorization)


def capped_limit(limit: int = Query(default=20, ge=1, le=100)) -> int:
    return limit


@router.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(func.count(Job.id).select())
    return {"ok": True, "service": "shanghai-2027-job-radar", "time": datetime.now(timezone.utc).isoformat()}


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    since = datetime.now(timezone.utc) - timedelta(hours=24)
    total_runs = db.query(CrawlRun).filter(CrawlRun.started_at >= since).count()
    failed_runs = db.query(CrawlRun).filter(CrawlRun.started_at >= since, CrawlRun.run_status == "failed").count()
    today = datetime.now(timezone.utc).date()
    return {
        "today_new_companies": 0,
        "today_new_shanghai_jobs": db.query(Job).filter(func.date(Job.first_seen_at) == today, Job.location_city == "上海").count(),
        "official_confirmed_jobs": db.query(Job).filter(Job.official_verified.is_(True)).count(),
        "pending_submissions": db.query(Submission).filter(Submission.status == "pending").count(),
        "last_updated_at": db.query(func.max(Job.updated_at)).scalar(),
        "configured_company_records": db.query(Company).count(),
        "source_checks_24h": total_runs,
        "source_check_failures_24h": failed_runs,
    }


@router.get("/jobs", response_model=list[JobOut])
def list_jobs(
    response: Response,
    db: Session = Depends(get_db),
    limit: int = Depends(capped_limit),
    offset: int = Query(default=0, ge=0),
    search: str | None = None,
    company: str | None = None,
    district: str | None = None,
    category: str | None = None,
    industry: str | None = None,
    recruitment_type: str | None = None,
    verification_status: str | None = None,
    only_today: bool = False,
    only_open: bool = False,
    only_2027: bool = False,
    min_score: int | None = Query(default=None, ge=0, le=100),
    sort: str = "latest",
):
    query = db.query(Job).options(joinedload(Job.company), joinedload(Job.source)).join(Company)
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Job.job_title.like(like), Company.company_name_cn.like(like), Job.job_description.like(like)))
    if company:
        query = query.filter(Company.company_name_cn.like(f"%{company}%"))
    if district:
        query = query.filter(Job.location_district == district)
    if category:
        query = query.filter(Job.job_category == category)
    if industry:
        query = query.filter(Company.industry == industry)
    if verification_status:
        query = query.filter(Job.verification_status == verification_status)
    if only_today:
        query = query.filter(func.date(Job.first_seen_at) == datetime.now(timezone.utc).date())
    if only_open:
        query = query.filter(Job.status == "open")
    if only_2027:
        query = query.filter(Job.graduation_year == 2027)
    if min_score is not None:
        query = query.filter(Job.match_score >= min_score)
    sort_map = {
        "latest": desc(Job.first_seen_at),
        "deadline": asc(Job.deadline),
        "match": desc(Job.match_score),
        "trust": desc(Job.confidence_score),
        "company": asc(Company.company_name_cn),
    }
    total = query.count()
    response.headers["X-Total-Count"] = str(total)
    return query.order_by(sort_map.get(sort, desc(Job.first_seen_at))).offset(offset).limit(limit).all()


@router.get("/jobs/{job_id}", response_model=JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).options(joinedload(Job.company), joinedload(Job.source)).filter(Job.id == job_id).one_or_none()
    if not job:
        raise HTTPException(404, "job not found")
    return job


@router.get("/companies", response_model=list[CompanyOut])
def list_companies(response: Response, db: Session = Depends(get_db), limit: int = Depends(capped_limit), offset: int = 0, search: str | None = None):
    query = db.query(Company)
    if search:
        query = query.filter(or_(Company.company_name_cn.like(f"%{search}%"), Company.company_name_en.like(f"%{search}%")))
    response.headers["X-Total-Count"] = str(query.count())
    return query.order_by(Company.priority_level, Company.company_name_cn).offset(offset).limit(limit).all()


@router.get("/companies/{company_id}", response_model=CompanyOut)
def get_company(company_id: int, db: Session = Depends(get_db)):
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(404, "company not found")
    return company


@router.get("/changes")
def list_changes(response: Response, db: Session = Depends(get_db), limit: int = Depends(capped_limit), offset: int = 0, change_type: str | None = None):
    query = db.query(JobChange).order_by(desc(JobChange.detected_at))
    if change_type:
        query = query.filter(JobChange.change_type == change_type)
    response.headers["X-Total-Count"] = str(query.count())
    return query.offset(offset).limit(limit).all()


@router.get("/sources/status", response_model=list[SourceOut])
def source_status(db: Session = Depends(get_db), limit: int = Depends(capped_limit), offset: int = 0):
    return db.query(Source).order_by(Source.source_type, Source.source_name).offset(offset).limit(limit).all()


@router.post("/submissions", response_model=SubmissionOut, status_code=201)
def create_submission(payload: SubmissionCreate, db: Session = Depends(get_db)):
    if payload.website:
        raise HTTPException(400, "spam detected")
    submission = Submission(
        company_name=payload.company_name.strip(),
        job_title=payload.job_title.strip(),
        source_url=str(payload.source_url),
        submitter_note=(payload.submitter_note or "").strip() or None,
        status="pending",
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission


@router.post("/admin/companies", response_model=CompanyOut, dependencies=[Depends(require_admin)])
def admin_create_company(payload: CompanyCreate, db: Session = Depends(get_db)):
    company = Company(**payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@router.post("/admin/sources", response_model=SourceOut, dependencies=[Depends(require_admin)])
def admin_create_source(payload: SourceCreate, db: Session = Depends(get_db)):
    source = Source(**payload.model_dump())
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


@router.post("/admin/crawl", dependencies=[Depends(require_admin)])
def admin_crawl(db: Session = Depends(get_db)):
    runs = check_enabled_sources(db)
    failed = [run for run in runs if run.run_status != "success"]
    return {"runs": len(runs), "failed": len(failed)}


@router.patch("/admin/submissions/{submission_id}", response_model=SubmissionOut, dependencies=[Depends(require_admin)])
def admin_review_submission(submission_id: int, status_value: str, db: Session = Depends(get_db)):
    submission = db.get(Submission, submission_id)
    if not submission:
        raise HTTPException(404, "submission not found")
    if status_value not in {"pending", "verified", "rejected", "duplicate"}:
        raise HTTPException(400, "invalid status")
    submission.status = status_value
    submission.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(submission)
    return submission


@router.get("/private/applications", response_model=list[PrivateApplicationOut], dependencies=[Depends(require_private)])
def private_applications(db: Session = Depends(get_db), limit: int = Depends(capped_limit), offset: int = 0):
    return db.query(PrivateApplication).offset(offset).limit(limit).all()


@router.post("/private/applications", response_model=PrivateApplicationOut, dependencies=[Depends(require_private)])
def private_create_application(payload: PrivateApplicationCreate, db: Session = Depends(get_db)):
    item = PrivateApplication(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/private/applications/{application_id}", response_model=PrivateApplicationOut, dependencies=[Depends(require_private)])
def private_update_application(application_id: int, payload: PrivateApplicationCreate, db: Session = Depends(get_db)):
    item = db.get(PrivateApplication, application_id)
    if not item:
        raise HTTPException(404, "application not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item
