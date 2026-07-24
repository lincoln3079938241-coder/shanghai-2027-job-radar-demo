from __future__ import annotations

import pandas as pd
import streamlit as st

from public_demo.data import filter_jobs, load_sample_data, quality_summary
from public_demo.ui import inject_styles, render_disclaimer


st.set_page_config(
    page_title="2027届秋招岗位雷达",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_styles()

st.markdown('<span class="portfolio-kicker">AI 产品经理作品集项目 · 公开 Demo</span>', unsafe_allow_html=True)
st.markdown('<h1 class="hero-title">2027届秋招岗位雷达：从分散入口到可追溯清单</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-copy">面向2027届校招生的公开岗位监测与筛选工具。通过公开信息采集、字段清洗、规则校验和结构化展示，减少跨平台重复搜索，并让来源、更新时间与质量状态可回查。</p>',
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="product-grid">
      <div class="product-card">
        <div class="eyebrow">用户痛点 01</div>
        <strong>跨平台搜索成本高</strong>
        <p>企业官网、公共就业服务和高校网站入口分散，需要反复打开与记录。</p>
      </div>
      <div class="product-card">
        <div class="eyebrow">用户痛点 02</div>
        <strong>信息分散，容易遗漏</strong>
        <p>地点、方向、毕业年份和专业限制缺少统一字段，手工比对负担高。</p>
      </div>
      <div class="product-card">
        <div class="eyebrow">数据问题</div>
        <strong>状态与更新时间不透明</strong>
        <p>转载内容可能重复或过时，需要保留来源、核验状态和异常提示。</p>
      </div>
      <div class="product-card">
        <div class="eyebrow">产品价值</div>
        <strong>一次整理，持续筛选</strong>
        <p>把公开线索转为可筛选、可下载、可回查的结构化清单，减少重复劳动。</p>
      </div>
    </div>
    <div class="workflow-line"><b>产品流程：</b>
    公开招聘入口 → 合规采集或人工导入 → 清洗与字段标准化 → 去重与变更检测
    → 地区/方向/阶段/专业规则 → 结构化筛选 → 来源回查与质量提示</div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="mode-card">
      <strong>当前运行模式：脱敏样例</strong><br>
      无需数据库、API Key 或外部接口即可浏览。样例只演示字段结构、筛选与质量提示，不代表任何企业当前有岗或项目已覆盖该企业。
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption("能力边界：当前项目主要是数据自动化、规则筛选、信息管理和产品化展示；不包含 Agent、大模型调用、智能推荐或岗位成功率预测。")

jobs, load_notices = load_sample_data()
for notice in load_notices:
    st.warning(notice)

with st.sidebar:
    st.header("筛选岗位")
    keyword = st.text_input("关键词", placeholder="岗位、方向或专业")

    def options(column: str) -> list[str]:
        if jobs.empty or column not in jobs:
            return []
        return sorted(value for value in jobs[column].unique().tolist() if value)

    cities = st.multiselect("地区", options("city"), default=options("city"))
    company_types = st.multiselect("企业类型", options("company_type"))
    directions = st.multiselect("岗位方向", options("job_direction"))
    stages = st.multiselect("招聘阶段", options("recruitment_stage"))
    majors = st.multiselect("专业限制", options("major_restriction"))
    statuses = st.multiselect("样例状态", options("status"))
    st.caption("所有筛选结果均来自脱敏样例数据。")

filtered = filter_jobs(
    jobs,
    keyword=keyword,
    cities=cities,
    company_types=company_types,
    directions=directions,
    stages=stages,
    major_restrictions=majors,
    statuses=statuses,
)

overview, quality, sources = st.tabs(["岗位雷达", "数据质量", "公开来源"])

with overview:
    st.markdown('<div class="section-label">STRUCTURED FILTERING</div>', unsafe_allow_html=True)
    st.subheader("结构化岗位视图")
    st.caption("下表仅用于演示清洗、去重、标准化和多维筛选；企业名及岗位内容均已脱敏。")
    if filtered.empty:
        st.info("当前筛选条件下没有样例记录。请放宽筛选条件，或检查公开样例数据文件。")
    else:
        display = filtered[
            [
                "company_name",
                "company_type",
                "job_title",
                "city",
                "district",
                "job_direction",
                "recruitment_stage",
                "major_restriction",
                "status",
                "deadline",
                "source_name",
                "updated_at",
                "quality_note",
                "source_url",
            ]
        ].rename(
            columns={
                "company_name": "企业（脱敏）",
                "company_type": "企业类型",
                "job_title": "岗位（脱敏样例）",
                "city": "城市",
                "district": "区域",
                "job_direction": "岗位方向",
                "recruitment_stage": "招聘阶段",
                "major_restriction": "专业限制",
                "status": "样例状态",
                "deadline": "截止日期（样例）",
                "source_name": "公开入口",
                "updated_at": "样例更新时间",
                "quality_note": "数据质量提示",
                "source_url": "来源链接",
            }
        )
        st.dataframe(
            display,
            hide_index=True,
            use_container_width=True,
            column_config={
                "来源链接": st.column_config.LinkColumn("来源链接", display_text="打开公开入口"),
                "数据质量提示": st.column_config.TextColumn("数据质量提示", width="large"),
            },
        )
        csv_bytes = display.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "下载当前筛选结果（脱敏样例）",
            data=csv_bytes,
            file_name="public_sample_jobs_filtered.csv",
            mime="text/csv",
        )

with quality:
    st.markdown('<div class="section-label">DATA QUALITY</div>', unsafe_allow_html=True)
    st.subheader("异常状态与质量提示")
    for finding in quality_summary(jobs):
        st.write("— " + finding)
    st.info("真实采集任务中，来源失败、字段缺失、重复记录和验证状态会进入日志或日报；公开 Demo 不执行网络抓取。")

with sources:
    st.markdown('<div class="section-label">PUBLIC SOURCES</div>', unsafe_allow_html=True)
    st.subheader("公开招聘入口")
    st.caption("这些链接在 2026-07-23 可公开访问，仅作为入口参考；不代表当前存在特定 2027 届岗位。")
    if jobs.empty:
        st.info("暂无来源配置可展示。")
    else:
        source_view = (
            jobs[["source_name", "source_type", "source_url", "updated_at"]]
            .drop_duplicates("source_url")
            .rename(
                columns={
                    "source_name": "来源",
                    "source_type": "来源类型",
                    "source_url": "公开入口",
                    "updated_at": "最近人工核验",
                }
            )
        )
        st.dataframe(
            source_view,
            hide_index=True,
            use_container_width=True,
            column_config={"公开入口": st.column_config.LinkColumn("公开入口", display_text="访问")},
        )

render_disclaimer()
