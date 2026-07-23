import csv
from datetime import date, datetime, timezone

import yaml

import _bootstrap  # noqa: F401
from backend.database import SessionLocal, init_db
from backend.models import Company, Job, JobChange, Source
from backend.services import build_canonical_job_key, build_content_hash
from backend.settings import ROOT_DIR


SAMPLE_PATH = ROOT_DIR / "data" / "sample_jobs.csv"


def load_public_sources(db) -> None:
    data = yaml.safe_load((ROOT_DIR / "config" / "sources.yaml").read_text(encoding="utf-8")) or {}
    for row in data.get("sources", []):
        existing = db.query(Source).filter(Source.source_name == row["source_name"]).one_or_none()
        if existing:
            continue
        db.add(Source(**row, reliability_score=0))


def parse_date(value: str | None) -> date | None:
    value = (value or "").strip()
    return date.fromisoformat(value) if value else None


def load_anonymized_samples(db) -> None:
    if not SAMPLE_PATH.exists():
        print("Public sample file is missing; database initialized without sample rows.")
        return

    with SAMPLE_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    now = datetime.now(timezone.utc)
    for row in rows:
        if (row.get("is_sample") or "").lower() != "true":
            raise ValueError(f"Refusing to seed a row without is_sample=true: {row.get('record_id')}")

        company = db.query(Company).filter(Company.company_name_cn == row["company_name"]).one_or_none()
        if company is None:
            company = Company(
                company_name_cn=row["company_name"],
                company_type=row["company_type"],
                industry="脱敏样例",
                headquarters_city=row["city"],
                has_shanghai_office=row["city"] == "上海",
                monitoring_status="sample_only",
                priority_level=5,
            )
            db.add(company)
            db.flush()

        source = db.query(Source).filter(Source.source_name == row["source_name"]).one_or_none()
        if source is None:
            source = Source(
                source_name=row["source_name"],
                source_type="government",
                source_url=row["source_url"],
                official_level=0,
                parser_type="generic_html",
                enabled=False,
                crawl_frequency="manual",
                reliability_score=0,
            )
            db.add(source)
            db.flush()

        payload = {
            "company_name": row["company_name"],
            "job_title": row["job_title"],
            "location_city": row["city"],
            "locations_raw": "-".join(filter(None, [row["city"], row["district"]])),
            "program_name": row["recruitment_stage"],
            "external_job_id": row["record_id"],
            "application_url": "",
            "job_description": "脱敏样例，仅用于演示结构化字段和筛选。",
            "job_requirements": row["major_restriction"],
            "deadline": row["deadline"],
        }
        canonical_key = build_canonical_job_key(payload)
        if db.query(Job).filter(Job.canonical_job_key == canonical_key).one_or_none():
            continue

        job = Job(
            company_id=company.id,
            source_id=source.id,
            external_job_id=row["record_id"],
            job_title=row["job_title"],
            job_category=row["job_direction"],
            employment_type="campus",
            graduation_year=int(row["graduation_year"]) if row["graduation_year"] else None,
            locations_raw=payload["locations_raw"],
            location_city=row["city"],
            location_district=row["district"] or None,
            job_description=payload["job_description"],
            job_requirements=row["major_restriction"] or None,
            education_requirement=row["education_requirement"] or None,
            major_requirement=row["major_restriction"] or None,
            application_url=None,
            published_at=parse_date(row["collected_at"]),
            deadline=parse_date(row["deadline"]),
            first_seen_at=now,
            last_seen_at=now,
            status=row["status"],
            official_verified=False,
            verification_status="sample_only",
            confidence_score=0,
            match_score=0,
            match_explanation="脱敏样例不生成岗位匹配结论。",
            content_hash=build_content_hash(payload),
            canonical_job_key=canonical_key,
            is_demo=True,
        )
        db.add(job)
        db.flush()
        db.add(JobChange(job_id=job.id, change_type="sample_seeded", new_value=row["record_id"]))


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        load_public_sources(db)
        db.commit()
        load_anonymized_samples(db)
        db.commit()
        print("Initialized public sources and anonymized sample jobs.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
