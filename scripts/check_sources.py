import _bootstrap  # noqa: F401
from backend.crawlers.runner import check_enabled_sources
from backend.database import SessionLocal, init_db


def main():
    init_db()
    db = SessionLocal()
    try:
        runs = check_enabled_sources(db)
        failed = [run for run in runs if run.run_status != "success"]
        for run in runs:
            print(f"source_id={run.source_id} status={run.run_status} jobs_found={run.jobs_found}")
        if failed:
            raise SystemExit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
