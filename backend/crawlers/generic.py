from __future__ import annotations

import csv
from pathlib import Path
from bs4 import BeautifulSoup
from backend.crawlers.base import BaseCrawler, RawJob


class GenericHtmlCrawler(BaseCrawler):
    source_name = "generic_html"

    def supports(self, url: str) -> bool:
        return url.startswith("http")

    def parse(self, html: str) -> list[RawJob]:
        soup = BeautifulSoup(html, "html.parser")
        jobs: list[RawJob] = []
        for link in soup.select("a[href]"):
            text = " ".join(link.get_text(" ", strip=True).split())
            href = link.get("href") or ""
            if not text or len(text) > 80:
                continue
            if any(kw in text for kw in ["校招", "校园招聘", "实习", "管培", "分析", "产品", "算法"]):
                jobs.append(RawJob(company_name=self.context.source_name, job_title=text, application_url=href, source_snapshot=text))
        return jobs


class MokaCrawler(GenericHtmlCrawler):
    source_name = "moka"

    def supports(self, url: str) -> bool:
        return "mokahr" in url or "moka" in url


class BeisenCrawler(GenericHtmlCrawler):
    source_name = "beisen"

    def supports(self, url: str) -> bool:
        return "italent" in url or "beisen" in url


class WorkdayCrawler(GenericHtmlCrawler):
    source_name = "workday"

    def supports(self, url: str) -> bool:
        return "myworkdayjobs" in url


class UniversityCareerCrawler(GenericHtmlCrawler):
    source_name = "university_career"

    def supports(self, url: str) -> bool:
        return any(token in url for token in ["career", "job", "jyzx", "jyzd", "student"])


class GovernmentRecruitmentCrawler(GenericHtmlCrawler):
    source_name = "government_recruitment"

    def supports(self, url: str) -> bool:
        return ".gov.cn" in url or "gov" in url


class ManualCsvImporter(BaseCrawler):
    source_name = "manual_csv"

    def supports(self, url: str) -> bool:
        return url.endswith(".csv") or Path(url).exists()

    def fetch(self, url: str | None = None) -> str:
        path = Path(url or self.context.source_url)
        return path.read_text(encoding="utf-8")

    def parse(self, html: str) -> list[RawJob]:
        rows = csv.DictReader(html.splitlines())
        jobs = []
        for row in rows:
            jobs.append(
                RawJob(
                    company_name=row.get("company_name", ""),
                    job_title=row.get("job_title", ""),
                    application_url=row.get("application_url", ""),
                    locations_raw=row.get("locations_raw", ""),
                    job_description=row.get("job_description", ""),
                    job_requirements=row.get("job_requirements", ""),
                    external_job_id=row.get("external_job_id") or None,
                    program_name=row.get("program_name") or None,
                    deadline=row.get("deadline") or None,
                    published_at=row.get("published_at") or None,
                )
            )
        return jobs
