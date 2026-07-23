from __future__ import annotations

import streamlit as st


DISCLAIMER = "本项目仅聚合公开招聘信息，用于个人学习与求职信息管理。岗位状态和要求以企业官方招聘页面为准。"


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {max-width: 1180px; padding-top: 2.5rem; padding-bottom: 3rem;}
        [data-testid="stSidebar"] {border-right: 1px solid #e8e3d8;}
        .portfolio-kicker {
            display: inline-flex; align-items: center; gap: .45rem;
            padding: .35rem .75rem; border: 1px solid #d9d2c3; border-radius: 999px;
            color: #5b5448; background: #faf8f3; font-size: .82rem; letter-spacing: .04em;
        }
        .hero-title {font-size: clamp(2rem, 5vw, 3.7rem); line-height: 1.04; margin: .9rem 0 .7rem;}
        .hero-copy {font-size: 1.1rem; line-height: 1.8; color: #514b42; max-width: 900px;}
        .mode-card {
            border: 1px solid #dfe8e2; border-left: 4px solid #2f7d61;
            border-radius: 10px; padding: .8rem 1rem; background: #f5faf7; margin: 1rem 0 1.4rem;
        }
        .section-label {color: #2f7d61; font-size: .78rem; font-weight: 700; letter-spacing: .12em;}
        .disclaimer {
            margin-top: 2rem; padding: 1rem 1.1rem; border-radius: 10px;
            background: #f4f1eb; color: #5d574d; border: 1px solid #e2ddd3;
        }
        .source-note {color: #6b655b; font-size: .9rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_disclaimer() -> None:
    st.markdown(f'<div class="disclaimer"><strong>免责声明</strong><br>{DISCLAIMER}</div>', unsafe_allow_html=True)

