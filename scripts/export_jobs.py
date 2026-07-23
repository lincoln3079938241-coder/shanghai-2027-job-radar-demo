from pathlib import Path
import pandas as pd

import _bootstrap  # noqa: F401
from backend.database import SessionLocal, init_db
from backend.models import Job
from backend.settings import ROOT_DIR


def main():
    init_db()
    db = SessionLocal()
    try:
        rows = []
        for job in db.query(Job).all():
            rows.append(
                {
                    "id": job.id,
                    "company": job.company.company_name_cn,
                    "job_title": job.job_title,
                    "location": job.locations_raw,
                    "category": job.job_category,
                    "deadline": job.deadline,
                    "verification_status": job.verification_status,
                    "match_score": job.match_score,
                    "is_demo": job.is_demo,
                }
            )
        out_dir = ROOT_DIR / "data" / "exports"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "jobs.csv"
        pd.DataFrame(rows).to_csv(out_path, index=False, encoding="utf-8-sig")
        print(out_path)
    finally:
        db.close()


if __name__ == "__main__":
    main()
