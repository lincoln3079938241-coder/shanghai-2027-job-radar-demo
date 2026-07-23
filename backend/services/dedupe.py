import hashlib
import re
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from backend.models import Job, JobChange


def normalize_text(value: str | None) -> str:
    value = value or ""
    value = re.sub(r"\s+", "", value.lower())
    value = re.sub(r"[^\w\u4e00-\u9fff:/.-]", "", value)
    return value


def build_content_hash(payload: dict[str, object]) -> str:
    parts = [
        normalize_text(str(payload.get("job_title") or "")),
        normalize_text(str(payload.get("job_description") or "")),
        normalize_text(str(payload.get("job_requirements") or "")),
        normalize_text(str(payload.get("deadline") or "")),
        normalize_text(str(payload.get("locations_raw") or "")),
    ]
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def build_canonical_job_key(payload: dict[str, object]) -> str:
    external_id = normalize_text(str(payload.get("external_job_id") or ""))
    application_url = normalize_text(str(payload.get("application_url") or ""))
    company = normalize_text(str(payload.get("company_name") or payload.get("company_name_cn") or ""))
    title = normalize_text(str(payload.get("job_title") or ""))
    city = normalize_text(str(payload.get("location_city") or payload.get("locations_raw") or ""))
    program = normalize_text(str(payload.get("program_name") or ""))
    raw = "|".join([company, title, city, program, external_id, application_url])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def upsert_job_with_changes(db: Session, job: Job, payload: dict[str, object]) -> tuple[Job, list[JobChange]]:
    existing = db.query(Job).filter(Job.canonical_job_key == job.canonical_job_key).one_or_none()
    changes: list[JobChange] = []
    now = datetime.now(timezone.utc)
    if existing is None:
        job.first_seen_at = job.first_seen_at or now
        job.last_seen_at = now
        db.add(job)
        db.flush()
        change = JobChange(job_id=job.id, change_type="newly_added", old_value=None, new_value=job.job_title)
        db.add(change)
        changes.append(change)
        return job, changes

    fields = {
        "deadline": "deadline_changed",
        "locations_raw": "location_changed",
        "verification_status": "verification_changed",
    }
    for field, change_type in fields.items():
        new_value = getattr(job, field)
        old_value = getattr(existing, field)
        if str(new_value) != str(old_value):
            change = JobChange(job_id=existing.id, change_type=change_type, old_value=str(old_value), new_value=str(new_value))
            db.add(change)
            changes.append(change)
            setattr(existing, field, new_value)

    if existing.content_hash != job.content_hash:
        change = JobChange(job_id=existing.id, change_type="description_changed", old_value=existing.content_hash, new_value=job.content_hash)
        db.add(change)
        changes.append(change)
        existing.content_hash = job.content_hash

    if existing.status == "closed" and job.status == "open":
        change = JobChange(job_id=existing.id, change_type="reopened", old_value="closed", new_value="open")
        db.add(change)
        changes.append(change)
    existing.last_seen_at = now
    existing.status = job.status
    if job.match_score is not None:
        existing.match_score = job.match_score
    if job.match_explanation is not None:
        existing.match_explanation = job.match_explanation
    return existing, changes
