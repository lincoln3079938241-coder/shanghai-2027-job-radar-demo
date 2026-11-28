from __future__ import annotations

import csv
from pathlib import Path
import re
from typing import Iterable
from unicodedata import normalize
from urllib.parse import urlsplit

import pandas as pd

from backend.services.dedupe import build_canonical_job_key


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_SAMPLE_PATH = ROOT_DIR / "data" / "sample_jobs.csv"

REQUIRED_COLUMNS = [
    "record_id",
    "company_name",
    "company_type",
    "city",
    "district",
    "job_title",
    "job_direction",
    "recruitment_stage",
    "major_restriction",
    "education_requirement",
    "graduation_year",
    "status",
    "deadline",
    "source_name",
    "source_type",
    "source_url",
    "collected_at",
    "updated_at",
    "verification_status",
    "is_sample",
]


SAMPLE_COLUMNS = REQUIRED_COLUMNS + ["canonical_key", "quality_note"]
MATCH_FIELDS = ["company_name", "job_title", "city", "recruitment_stage", "graduation_year"]
TITLE_VARIANT_RE = re.compile(
    r"(数据分析|经营分析|业务分析|策略分析|数据治理|供应链计划|供应链运营|产品运营|用户研究)"
    r"(?:岗位|岗)?(?:\(脱敏示例\)(?:岗位|岗)?)?"
)
CONFLICT_FIELDS = {
    "district": "区域",
    "deadline": "截止日期",
    "status": "样例状态",
    "major_restriction": "专业限制",
}
REVIEW_COLUMNS = [
    "review_group",
    "record_id",
    "company_name",
    "job_title",
    "city",
    "source_name",
    "source_url",
    "status",
    "deadline",
    "match_rule",
    "conflicting_fields",
]


def _as_text_list(values: Iterable[str] | None) -> list[str]:
    return [str(value) for value in (values or []) if str(value)]


def _canonical_key(row: pd.Series) -> str:
    return build_canonical_job_key(
        {
            "company_name": row["company_name"],
            "job_title": row["job_title"],
            "location_city": row["city"],
            "program_name": row["recruitment_stage"],
            "external_job_id": row["record_id"],
            "application_url": row["source_url"],
        }
    )


def load_sample_data(path: Path | str | None = None) -> tuple[pd.DataFrame, list[str]]:
    """Load, standardize and deduplicate the public sample dataset.

    Returns an empty, schema-complete frame plus friendly notices when the
    sample file is unavailable or invalid. The Streamlit page can therefore
    render without a database, API or private configuration.
    """

    sample_path = Path(path) if path else DEFAULT_SAMPLE_PATH
    notices: list[str] = []
    if not sample_path.exists():
        notices.append("未找到公开样例 CSV，页面已切换为空数据模式。")
        return pd.DataFrame(columns=SAMPLE_COLUMNS), notices

    try:
        with sample_path.open(encoding="utf-8-sig", newline="") as sample_file:
            reader = csv.reader(sample_file, strict=True)
            columns = next(reader, [])
            records = [row for row in reader if row]
    except (OSError, UnicodeError, csv.Error):
        notices.append("公开样例 CSV 读取失败，页面已切换为空数据模式。")
        return pd.DataFrame(columns=SAMPLE_COLUMNS), notices

    if len(set(columns)) != len(columns) or any(len(row) != len(columns) for row in records):
        notices.append("样例 CSV 存在重复字段或列数不一致，整份输入已跳过。")
        return pd.DataFrame(columns=SAMPLE_COLUMNS), notices
    if not {"is_sample", "verification_status"}.issubset(columns):
        notices.append("缺少样例标记字段，整份输入已跳过。")
        return pd.DataFrame(columns=SAMPLE_COLUMNS), notices
    frame = pd.DataFrame(records, columns=columns, dtype=str)

    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        notices.append("样例数据缺少部分普通字段，已使用空值补齐：" + "、".join(missing))
    frame = frame.reindex(columns=REQUIRED_COLUMNS, fill_value="")
    frame = frame.apply(lambda column: column.str.strip())
    frame["is_sample"] = frame["is_sample"].str.casefold().eq("true")
    frame["verification_status"] = frame["verification_status"].str.casefold()
    approved = frame["is_sample"] & frame["verification_status"].eq("sample_only")
    rejected_count = int((~approved).sum())
    if rejected_count:
        notices.append(f"已跳过 {rejected_count} 条缺少明确公开样例标记的记录。")
    frame = frame.loc[approved].copy()
    if frame.empty:
        return pd.DataFrame(columns=SAMPLE_COLUMNS), notices

    frame["canonical_key"] = frame.apply(_canonical_key, axis=1)
    duplicate_count = int(frame.duplicated("canonical_key").sum())
    if duplicate_count:
        notices.append(f"发现并移除 {duplicate_count} 条重复样例记录。")
        frame = frame.drop_duplicates("canonical_key", keep="first")

    frame["quality_note"] = frame.apply(build_quality_note, axis=1)
    frame = frame.sort_values(["updated_at", "record_id"], ascending=[False, True]).reset_index(drop=True)
    return frame, notices


def _normalize_match_value(value: str) -> str:
    return "".join(normalize("NFKC", value).casefold().split())


def _source_host(url: str) -> str:
    try:
        parsed = urlsplit(url)
        if parsed.scheme in {"http", "https"} and parsed.hostname:
            return parsed.hostname.rstrip(".").removeprefix("www.")
    except ValueError:
        pass
    return ""


def find_cross_source_candidates(frame: pd.DataFrame, *, match_title_variants: bool = True) -> pd.DataFrame:
    """Show provenance rows that may describe the same posting.

    The exact title rule is retained as a comparison baseline for evaluation.
    """
    if frame.empty:
        return pd.DataFrame(columns=REVIEW_COLUMNS)

    match_values = frame[MATCH_FIELDS].apply(lambda column: column.map(_normalize_match_value))
    exact_titles = match_values["job_title"].copy()
    if match_title_variants:
        def title_key(title: str) -> str:
            variant = TITLE_VARIANT_RE.fullmatch(title)
            return variant[1] if variant else title

        match_values["job_title"] = exact_titles.map(title_key)
    hosts = frame["source_url"].map(_source_host)
    complete = match_values.ne("").all(axis=1) & hosts.ne("")
    match_values = match_values.loc[complete]
    groups = []
    for _, matches in match_values.groupby(MATCH_FIELDS, sort=True):
        if hosts.loc[matches.index].nunique() < 2:
            continue
        records = frame.loc[matches.index].copy()
        conflicts = [
            label
            for column, label in CONFLICT_FIELDS.items()
            if len(set(records[column].map(_normalize_match_value)) - {""}) > 1
        ]
        records["review_group"] = len(groups) + 1
        records["match_rule"] = "title_variant" if exact_titles.loc[matches.index].nunique() > 1 else "exact_title"
        records["conflicting_fields"] = "、".join(conflicts)
        groups.append(records[REVIEW_COLUMNS])

    return pd.concat(groups, ignore_index=True) if groups else pd.DataFrame(columns=REVIEW_COLUMNS)


def build_quality_note(row: pd.Series) -> str:
    notes: list[str] = []
    if not row.get("deadline"):
        notes.append("截止日期未标注")
    if not row.get("source_url"):
        notes.append("缺少公开来源链接")
    if not notes:
        return "字段完整；岗位内容仍为脱敏样例"
    return "；".join(notes) + "（脱敏样例）"


def filter_jobs(
    frame: pd.DataFrame,
    *,
    keyword: str = "",
    cities: Iterable[str] | None = None,
    company_types: Iterable[str] | None = None,
    directions: Iterable[str] | None = None,
    stages: Iterable[str] | None = None,
    major_restrictions: Iterable[str] | None = None,
    statuses: Iterable[str] | None = None,
) -> pd.DataFrame:
    result = frame.copy()
    if result.empty:
        return result

    keyword = keyword.strip()
    if keyword:
        searchable = result[["company_name", "job_title", "job_direction", "major_restriction"]].agg(" ".join, axis=1)
        result = result[searchable.str.contains(keyword, case=False, na=False, regex=False)]

    filters = {
        "city": _as_text_list(cities),
        "company_type": _as_text_list(company_types),
        "job_direction": _as_text_list(directions),
        "recruitment_stage": _as_text_list(stages),
        "major_restriction": _as_text_list(major_restrictions),
        "status": _as_text_list(statuses),
    }
    for column, selected in filters.items():
        if selected:
            result = result[result[column].isin(selected)]
    return result.reset_index(drop=True)


def quality_summary(frame: pd.DataFrame) -> list[str]:
    if frame.empty:
        return ["当前没有可检查的数据记录。"]
    findings: list[str] = []
    if frame["source_url"].eq("").any():
        findings.append("存在缺少公开来源链接的样例记录。")
    if frame["deadline"].eq("").any():
        findings.append("部分样例记录未标注截止日期。")
    if frame["canonical_key"].duplicated().any():
        findings.append("存在重复记录，需要重新执行去重。")
    if not (frame["is_sample"] & frame["verification_status"].eq("sample_only")).all():
        findings.append("存在未标记为样例的记录，公开前必须复核。")
    if not findings:
        findings.append("样例数据的必要字段、去重键和样例标记检查通过。")
    findings.append("所有岗位内容均为脱敏样例，不代表企业当前招聘状态。")
    return findings

