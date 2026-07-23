import _bootstrap  # noqa: F401
from backend.crawlers.runner import check_enabled_sources
from backend.database import SessionLocal, init_db
from backend.services.reports import maybe_send_email, write_daily_report


def main():
    init_db()
    db = SessionLocal()
    try:
        runs = check_enabled_sources(db)
        md_path, json_path = write_daily_report(db)
        sent = maybe_send_email("上海 27 届秋招雷达日报", md_path.read_text(encoding="utf-8"))
        print(f"daily report: {md_path}")
        print(f"daily json: {json_path}")
        print("email sent" if sent else "email skipped: SMTP env vars are not fully configured")
        if any(run.run_status == "failed" for run in runs):
            raise SystemExit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
