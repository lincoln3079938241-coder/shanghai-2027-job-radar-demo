from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from public_demo.data import filter_jobs, load_sample_data, quality_summary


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
    assert "数据自动化、规则筛选、信息管理和产品化展示" in captions
    assert "不包含 Agent、大模型调用、智能推荐或岗位成功率预测" in captions
