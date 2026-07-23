from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import random
import time
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
import requests
from tenacity import retry, stop_after_attempt, wait_exponential
from backend.settings import get_settings


@dataclass
class CrawlerContext:
    source_name: str
    source_url: str
    source_type: str
    official_level: int = 20
    timeout_seconds: int = 20
    min_delay_seconds: float = 0.8
    max_delay_seconds: float = 2.2


@dataclass
class RawJob:
    company_name: str
    job_title: str
    application_url: str
    locations_raw: str = ""
    job_description: str = ""
    job_requirements: str = ""
    external_job_id: str | None = None
    program_name: str | None = None
    deadline: str | None = None
    published_at: str | None = None
    source_snapshot: str | None = None


class BaseCrawler(ABC):
    source_name = "base"

    def __init__(self, context: CrawlerContext):
        self.context = context
        self.settings = get_settings()
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.settings.crawler_user_agent})

    @abstractmethod
    def supports(self, url: str) -> bool:
        raise NotImplementedError

    def robots_allowed(self, url: str) -> bool:
        parsed = urlparse(url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        parser = RobotFileParser()
        try:
            parser.set_url(robots_url)
            parser.read()
            return parser.can_fetch(self.settings.crawler_user_agent, url)
        except Exception:
            return True

    def polite_delay(self) -> None:
        time.sleep(random.uniform(self.context.min_delay_seconds, self.context.max_delay_seconds))

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8), reraise=True)
    def fetch(self, url: str | None = None) -> str:
        target = url or self.context.source_url
        if not self.robots_allowed(target):
            raise PermissionError(f"robots.txt disallows crawling {target}")
        self.polite_delay()
        response = self.session.get(target, timeout=self.context.timeout_seconds)
        response.raise_for_status()
        return response.text

    @abstractmethod
    def parse(self, html: str) -> list[RawJob]:
        raise NotImplementedError

    def normalize(self, raw_jobs: list[RawJob]) -> list[dict]:
        return [job.__dict__ for job in raw_jobs]

    def validate(self, jobs: list[dict]) -> list[dict]:
        valid = []
        for job in jobs:
            if job.get("company_name") and job.get("job_title") and job.get("application_url"):
                valid.append(job)
        return valid

    def health_check(self) -> bool:
        try:
            self.fetch(self.context.source_url)
            return True
        except Exception:
            return False

    def run(self) -> list[dict]:
        html = self.fetch()
        return self.validate(self.normalize(self.parse(html)))
