from datetime import datetime, timezone
from sqlalchemy.orm import Session
from backend.crawlers import (
    BeisenCrawler,
    CrawlerContext,
    GenericHtmlCrawler,
    GovernmentRecruitmentCrawler,
    ManualCsvImporter,
    MokaCrawler,
    UniversityCareerCrawler,
    WorkdayCrawler,
)
from backend.models import CrawlRun, Source


CRAWLER_CLASSES = [ManualCsvImporter, MokaCrawler, BeisenCrawler, WorkdayCrawler, UniversityCareerCrawler, GovernmentRecruitmentCrawler, GenericHtmlCrawler]


def select_crawler(context: CrawlerContext):
    for crawler_cls in CRAWLER_CLASSES:
        probe = crawler_cls(context)
        if probe.supports(context.source_url):
            return probe
    return GenericHtmlCrawler(context)


def check_one_source(db: Session, source: Source) -> CrawlRun:
    run = CrawlRun(source_id=source.id, run_status="running")
    db.add(run)
    db.flush()
    now = datetime.now(timezone.utc)
    source.last_checked_at = now
    try:
        context = CrawlerContext(source.source_name, source.source_url, source.source_type, source.official_level)
        crawler = select_crawler(context)
        jobs = crawler.run()
        run.run_status = "success"
        run.jobs_found = len(jobs)
        run.pages_visited = 1
        source.last_success_at = now
        source.last_error = None
        source.reliability_score = min(100, max(source.reliability_score, source.official_level))
    except Exception as exc:
        run.run_status = "failed"
        run.error_message = str(exc)[:1000]
        source.last_error = str(exc)[:1000]
    finally:
        run.finished_at = datetime.now(timezone.utc)
        db.commit()
    return run


def check_enabled_sources(db: Session) -> list[CrawlRun]:
    runs: list[CrawlRun] = []
    for source in db.query(Source).filter(Source.enabled.is_(True)).all():
        runs.append(check_one_source(db, source))
    return runs
