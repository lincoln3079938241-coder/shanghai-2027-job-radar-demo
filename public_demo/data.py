from __future__ import annotations

from pathlib import Path
from typing import Iterable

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
        notices.append(f"未找到公开样例数据：{sample_path.name}。页面已切换为空数据模式。")
        return pd.DataFrame(columns=REQUIRED_COLUMNS + ["canonical_key", "quality_note"]), notices

    try:
        frame = pd.read_csv(sample_path, dtype=str, keep_default_na=False)
    except Exception as exc:
        notices.append(f"公开样例数据读取失败：{exc}。页面已切换为空数据模式。")
        return pd.DataFrame(columns=REQUIRED_COLUMNS + ["canonical_key", "quality_note"]), notices

    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    for column in missing:
        frame[column] = ""
    if missing:
        notices.append("样例数据缺少部分字段，已使用空值补齐：" + "、".join(missing))

    frame = frame[REQUIRED_COLUMNS].copy()
    text_columns = [column for column in REQUIRED_COLUMNS if column != "is_sample"]
    for column in text_columns:
        frame[column] = frame[column].astype(str).str.strip()
    frame["is_sample"] = frame["is_sample"].astype(str).str.lower().isin({"1", "true", "yes", "是"})
    frame["canonical_key"] = frame.apply(_canonical_key, axis=1)

    duplicate_count = int(frame.duplicated("canonical_key").sum())
    if duplicate_count:
        notices.append(f"发现并移除 {duplicate_count} 条重复样例记录。")
        frame = frame.drop_duplicates("canonical_key", keep="first")

    frame["quality_note"] = frame.apply(build_quality_note, axis=1)
    frame = frame.sort_values(["updated_at", "record_id"], ascending=[False, True]).reset_index(drop=True)
    return frame, notices


def build_quality_note(row: pd.Series) -> str:
    notes: list[str] = []
    if not row.get("deadline"):
        notes.append("截止日期未标注")
    if not row.get("source_url"):
        notes.append("缺少公开来源链接")
    if row.get("verification_status") != "sample_only":
        notes.append("验证状态需复核")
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
    if not frame["is_sample"].all():
        findings.append("存在未标记为样例的记录，公开前必须复核。")
    if not findings:
        findings.append("样例数据的必要字段、去重键和样例标记检查通过。")
    findings.append("所有岗位内容均为脱敏样例，不代表企业当前招聘状态。")
    return findings

