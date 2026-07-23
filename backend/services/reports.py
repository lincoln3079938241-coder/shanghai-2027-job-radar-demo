import json
import os
import smtplib
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.models import CrawlRun, Job, JobChange, Source, Submission
from backend.settings import ROOT_DIR, get_settings


def build_daily_report(db: Session, report_date: date | None = None) -> dict:
    report_date = report_date or datetime.now(timezone.utc).date()
    start = datetime.combine(report_date, datetime.min.time(), tzinfo=timezone.utc)
    soon = report_date + timedelta(days=7)
    new_jobs = db.query(Job).filter(Job.first_seen_at >= start, Job.location_city == "上海").all()
    failed_sources = db.query(Source).filter(Source.last_error.is_not(None)).all()
    top_jobs = db.query(Job).order_by(Job.match_score.desc()).limit(10).all()
    closing_jobs = db.query(Job).filter(Job.deadline.is_not(None), Job.deadline <= soon, Job.status == "open").limit(20).all()
    pending_submissions = db.query(Submission).filter(Submission.status == "pending").count()
    crawl_total = db.query(CrawlRun).count()
    crawl_failed = db.query(CrawlRun).filter(CrawlRun.run_status == "failed").count()
    return {
        "date": report_date.isoformat(),
        "new_shanghai_jobs": [{"id": j.id, "company": j.company.company_name_cn, "title": j.job_title} for j in new_jobs],
        "official_confirmed_count": db.query(Job).filter(Job.official_verified.is_(True)).count(),
        "top_matched_jobs": [{"id": j.id, "title": j.job_title, "score": j.match_score} for j in top_jobs],
        "closing_jobs": [{"id": j.id, "title": j.job_title, "deadline": j.deadline.isoformat() if j.deadline else None} for j in closing_jobs],
        "closed_jobs": db.query(JobChange).filter(JobChange.change_type == "closed", JobChange.detected_at >= start).count(),
        "failed_sources": [{"name": s.source_name, "error": s.last_error} for s in failed_sources],
        "pending_submissions": pending_submissions,
        "source_check_count": crawl_total,
        "source_check_failure_count": crawl_failed,
    }


def write_daily_report(db: Session, report_date: date | None = None) -> tuple[Path, Path]:
    data = build_daily_report(db, report_date)
    out_dir = ROOT_DIR / "data" / "daily_reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{data['date']}.json"
    md_path = out_dir / f"{data['date']}.md"
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    md_lines = [
        f"# 2027届秋招岗位雷达日报 {data['date']}",
        "",
        f"- 今日新增上海岗位：{len(data['new_shanghai_jobs'])}",
        f"- 官网确认岗位：{data['official_confirmed_count']}",
        f"- 待验证线索：{data['pending_submissions']}",
        f"- 来源检查次数：{data['source_check_count']}",
        f"- 来源异常次数：{data['source_check_failure_count']}",
        "",
        "## 匹配度最高岗位",
    ]
    md_lines += [f"- {item['title']}：{item['score']}" for item in data["top_matched_jobs"]]
    md_lines += ["", "## 抓取失败来源"]
    md_lines += [f"- {item['name']}：{item['error']}" for item in data["failed_sources"]] or ["- 无"]
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return md_path, json_path


def maybe_send_email(subject: str, body: str) -> bool:
    settings = get_settings()
    required = [settings.smtp_host, settings.smtp_username, settings.smtp_password, settings.email_from, settings.email_to]
    if not all(required):
        return False
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.email_from
    msg["To"] = settings.email_to
    msg.set_content(body)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as server:
        server.starttls()
        server.login(settings.smtp_username, settings.smtp_password)
        server.send_message(msg)
    return True
