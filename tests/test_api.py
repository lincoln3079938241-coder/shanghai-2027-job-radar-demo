from datetime import date, datetime, timezone
from backend.models import Company, Job
from backend.services.dedupe import build_canonical_job_key, build_content_hash


def seed_jobs(db, count=3):
    company = Company(company_name_cn="分页测试公司", industry="互联网")
    db.add(company)
    db.commit()
    db.refresh(company)
    for idx in range(count):
        payload = {
            "company_name": company.company_name_cn,
            "job_title": f"数据分析{idx}",
            "location_city": "上海",
            "external_job_id": str(idx),
            "application_url": f"https://example.com/{idx}",
            "job_description": "SQL Python",
            "job_requirements": "2027届",
            "deadline": date(2026, 9, 1),
        }
        db.add(
            Job(
                company_id=company.id,
                job_title=payload["job_title"],
                job_category="数据分析",
                graduation_year=2027,
                locations_raw="上海",
                location_city="上海",
                published_at=date.today(),
                deadline=payload["deadline"],
                first_seen_at=datetime.now(timezone.utc),
                last_seen_at=datetime.now(timezone.utc),
                status="open",
                verification_status="pending_verification",
                confidence_score=40,
                match_score=80,
                content_hash=build_content_hash(payload),
                canonical_job_key=build_canonical_job_key(payload),
            )
        )
    db.commit()


def test_jobs_pagination(client, db):
    seed_jobs(db, 5)
    response = client.get("/api/jobs?limit=2&offset=0")
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.headers["x-total-count"] == "5"


def test_private_api_requires_token(client):
    assert client.get("/api/private/applications").status_code == 401
    assert client.get("/api/private/applications", headers={"Authorization": "Bearer test-private"}).status_code == 200
