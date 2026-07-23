from sqlalchemy.orm import Session
from backend.models import Job


def get_job_by_canonical_key(db: Session, canonical_job_key: str) -> Job | None:
    return db.query(Job).filter(Job.canonical_job_key == canonical_job_key).one_or_none()
