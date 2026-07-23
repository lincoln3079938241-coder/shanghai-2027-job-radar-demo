from datetime import date
from backend.models import Company, Job
from backend.services.dedupe import build_canonical_job_key, build_content_hash, upsert_job_with_changes


def make_job(company_id: int, deadline: date, description: str) -> Job:
    payload = {
        "company_name": "测试公司",
        "job_title": "数据分析",
        "location_city": "上海",
        "program_name": "2027校招",
        "external_job_id": "x1",
        "application_url": "https://example.com/job/x1",
        "job_description": description,
        "job_requirements": "SQL",
        "deadline": deadline,
    }
    return Job(
        company_id=company_id,
        job_title="数据分析",
        job_category="数据分析",
        graduation_year=2027,
        locations_raw="上海",
        location_city="上海",
        deadline=deadline,
        status="open",
        verification_status="pending_verification",
        confidence_score=40,
        content_hash=build_content_hash(payload),
        canonical_job_key=build_canonical_job_key(payload),
    )


def test_content_hash_changes_when_description_changes():
    a = build_content_hash({"job_title": "A", "job_description": "old"})
    b = build_content_hash({"job_title": "A", "job_description": "new"})
    assert a != b


def test_upsert_detects_new_and_deadline_change(db):
    company = Company(company_name_cn="测试公司")
    db.add(company)
    db.commit()
    db.refresh(company)

    first, changes = upsert_job_with_changes(db, make_job(company.id, date(2026, 9, 1), "old"), {})
    db.commit()
    assert first.id
    assert changes[0].change_type == "newly_added"

    second, changes = upsert_job_with_changes(db, make_job(company.id, date(2026, 9, 9), "new"), {})
    db.commit()
    assert second.id == first.id
    assert {change.change_type for change in changes} >= {"deadline_changed", "description_changed"}
