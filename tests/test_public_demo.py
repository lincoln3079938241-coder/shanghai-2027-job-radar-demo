from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from public_demo.data import DEFAULT_SAMPLE_PATH, filter_jobs, find_cross_source_candidates, load_sample_data, quality_summary


APP_PATH = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def test_public_sample_loads_and_is_explicitly_anonymized():
    frame, notices = load_sample_data()
    assert notices == []
    assert not frame.empty
    assert frame["is_sample"].all()
    assert frame["company_name"].str.startswith("示例企业").all()
    assert frame["verification_status"].eq("sample_only").all()
    assert set(frame["city"]) == {"上海", "苏州", "无锡"}


def test_public_filters_support_required_dimensions():
    frame, _ = load_sample_data()
    result = filter_jobs(
        frame,
        cities=["苏州"],
        company_types=["民营企业"],
        directions=["产品运营"],
        stages=["官网核验"],
        major_restrictions=["理工类优先"],
        statuses=["待开放"],
    )
    assert result["record_id"].tolist() == ["SAMPLE-005"]


def test_missing_sample_file_returns_friendly_empty_frame(tmp_path: Path):
    frame, notices = load_sample_data(tmp_path / "missing.csv")
    assert frame.empty
    assert notices


def test_duplicate_samples_are_removed(tmp_path: Path):
    source, _ = load_sample_data()
    duplicate = pd.concat([source.drop(columns=["canonical_key", "quality_note"]), source.iloc[[0]].drop(columns=["canonical_key", "quality_note"])])
    path = tmp_path / "duplicate.csv"
    duplicate.to_csv(path, index=False)
    frame, notices = load_sample_data(path)
    assert len(frame) == len(source)
    assert any("重复" in notice for notice in notices)


def test_quality_summary_never_claims_real_jobs():
    frame, _ = load_sample_data()
    findings = quality_summary(frame)
    assert any("脱敏样例" in item for item in findings)


def test_homepage_explains_product_value_and_boundaries():
    app = AppTest.from_file(str(APP_PATH), default_timeout=20).run()
    assert not app.exception
    text = " ".join(item.value for item in app.markdown)
    captions = " ".join(item.value for item in app.caption)
    assert "跨平台搜索成本高" in text
    assert "状态与更新时间不透明" in text
    assert "产品流程" in text
    assert [tab.label for tab in app.tabs] == ["岗位雷达", "跨来源复核", "数据质量", "公开来源"]
    assert any("发现 1 组候选，保留 2 条来源记录" in item.value for item in app.markdown)
    assert "数据自动化、规则筛选、信息管理和产品化展示" in captions
    assert "不包含 Agent、大模型调用、智能推荐或岗位成功率预测" in captions


def test_sample_gate_runs_before_dedupe_and_filtering(tmp_path: Path):
    records = pd.read_csv(DEFAULT_SAMPLE_PATH, dtype=str, keep_default_na=False).iloc[[0]]
    non_sample = records.assign(is_sample="false")
    unreviewed = records.assign(verification_status="verified", company_name="内部记录示例")
    ambiguous = records.assign(is_sample="yes", record_id="ambiguous")
    path = tmp_path / "mixed.csv"
    pd.concat([non_sample, unreviewed, ambiguous, records]).to_csv(path, index=False)

    loaded, notices = load_sample_data(path)

    assert loaded["record_id"].tolist() == ["SAMPLE-001"]
    assert loaded["company_name"].tolist() == ["示例企业A"]
    assert filter_jobs(loaded, keyword="内部记录示例").empty
    assert find_cross_source_candidates(loaded).empty
    assert notices == ["已跳过 3 条缺少明确公开样例标记的记录。"]


@pytest.mark.parametrize("column", ["is_sample", "verification_status"])
def test_missing_sample_gate_column_rejects_the_whole_file(tmp_path: Path, column: str):
    raw = pd.read_csv(DEFAULT_SAMPLE_PATH, dtype=str, keep_default_na=False)
    path = tmp_path / "missing-sample-field.csv"
    raw.drop(columns=column).to_csv(path, index=False)

    loaded, notices = load_sample_data(path)

    assert loaded.empty
    assert {"record_id", "canonical_key", "quality_note"}.issubset(loaded.columns)
    assert "整份输入已跳过" in notices[0]


@pytest.mark.parametrize(
    "contents",
    [
        "record_id,verification_status,is_sample,is_sample\nambiguous,sample_only,true,false\n",
        "record_id,verification_status,is_sample\nextra,ambiguous,sample_only,true\n",
    ],
)
def test_ambiguous_csv_structure_is_not_allowed(tmp_path: Path, contents: str):
    path = tmp_path / "ambiguous.csv"
    path.write_text(contents, encoding="utf-8")

    loaded, notices = load_sample_data(path)

    assert loaded.empty
    assert "整份输入已跳过" in notices[0]


def test_bundled_cross_source_candidate_keeps_both_records_and_conflicts():
    samples, _ = load_sample_data()
    matches = find_cross_source_candidates(samples)

    assert len(samples) == 10
    assert set(matches["record_id"]) == {"SAMPLE-001", "SAMPLE-010"}
    assert matches["review_group"].nunique() == 1
    assert matches["source_url"].nunique() == 2
    assert matches["conflicting_fields"].tolist() == ["截止日期、样例状态"] * 2
    assert matches["deadline"].tolist() == ["2026-09-15", "2026-09-20"]


def test_cross_source_comparison_normalizes_text_but_requires_distinct_hosts():
    raw, _ = load_sample_data()
    samples = raw[raw["record_id"].isin(["SAMPLE-001", "SAMPLE-010"])].copy()
    first, second = samples.index
    samples.loc[second, "company_name"] = "  示例企业Ａ "
    assert len(find_cross_source_candidates(samples)) == 2

    samples.loc[second, "source_url"] = "https://firstjob.shec.edu.cn/another-path"
    assert find_cross_source_candidates(samples).empty

    samples.loc[second, "source_url"] = "https://www.szrc.cn/szrcw/"
    samples.loc[second, "city"] = ""
    assert find_cross_source_candidates(samples).empty
