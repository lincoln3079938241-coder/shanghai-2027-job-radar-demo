# 2027届秋招岗位雷达

> 用样例数据准入、来源记录去重和跨来源复核，展示如何构建可追溯的岗位清单。

面向 2027 届校招生的公开岗位智能监测与筛选工具。项目保留了多来源采集、清洗去重、字段标准化、地区与岗位筛选、来源追溯、异常提示等核心能力。公开 Demo 默认读取脱敏样例，不需要数据库、API Key 或任何私有配置。

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://shanghai-2027-job-radar-demo.streamlit.app/)

- GitHub：[https://github.com/lincoln3079938241-coder/shanghai-2027-job-radar-demo](https://github.com/lincoln3079938241-coder/shanghai-2027-job-radar-demo)
- 公开 Demo：[https://shanghai-2027-job-radar-demo.streamlit.app/](https://shanghai-2027-job-radar-demo.streamlit.app/)
- 作者：陈蔚昕（Weixin Chen）

## 用户问题与产品目标

**用户问题：** 校招信息分散在企业官网、公共就业服务与高校网站；同一岗位可能被重复转载，来源、更新时间、招聘阶段和专业限制也缺少统一表达。求职者需要反复搜索、复制和比对，容易遗漏或误判。

**产品目标：** 把公开招聘入口中的岗位线索转成可追溯、可筛选、可复核的结构化清单，降低重复搜索成本，同时保留来源、更新时间与质量状态，方便用户回到官方页面确认。

**能力边界：** 当前项目主要是数据自动化、规则筛选、信息管理和产品化展示，不包含 Agent、大模型调用、智能推荐或岗位成功率预测。

## 产品截图

![2027届秋招岗位雷达公开 Demo](docs/product-screenshot.png)

## 核心功能

- 多来源公开招聘入口配置与合规采集框架；
- 样例标记准入、字段标准化和来源记录去重；
- 跨来源候选复核，保留原记录并标出字段冲突；
- 上海、苏州、无锡地区筛选；
- 企业类型、岗位方向、招聘阶段、专业限制等筛选；
- 数据来源、样例更新时间和异常状态展示；
- 数据库或外部接口缺失时自动进入脱敏样例模式；
- 项目说明、数据边界、隐私原则和免责声明。

公开页面不展示成功率、虚构岗位总量或不可复现的 benchmark，也不声称覆盖尚未验证的公司或岗位。

## 技术栈

- 展示：Streamlit、pandas
- API：FastAPI
- 数据：SQLAlchemy、SQLite（可选）
- 采集：requests、BeautifulSoup、tenacity
- 规则：毕业年份、地点、岗位方向、来源验证、去重和变更检测
- 测试：pytest、FastAPI TestClient

本项目现阶段主要是数据采集、规则筛选和自动化工程，不包含大模型或 Agent 功能。

## 产品 / 数据流程

```text
公开样例 CSV
  → 校验两项样例标记
  → 字段标准化与来源记录去重
  → 跨来源候选复核
  → Streamlit 筛选、下载与来源回查
```

## 样例准入与跨来源复核

- 只有同时明确标记为 `is_sample=true` 和 `verification_status=sample_only` 的记录进入公开表格、筛选和下载。缺少任一标记列时按空数据处理。拒绝提示仅展示拒绝原因或记录数量。
- 来源记录继续使用包含来源 ID 与链接的去重键。同一键保留首条记录。来源不同的候选保留各自的 ID 和链接，供读者对照。
- 候选组要求企业、城市、阶段和毕业年份经过 Unicode NFKC、大小写、空白规范化后完全一致，并且至少涉及两个不同来源域名。指定岗位名称允许「岗」「岗位」后缀和样例标记的差异。资历、实习、部门等标题限定词完整保留，宽泛标题也保留原写法。区域、截止日期、状态和专业限制出现不同非空值时记为冲突。

内置的 10 条脱敏记录中，`SAMPLE-001` 的「数据分析岗」与 `SAMPLE-010` 的「数据分析」构成一组标题变体候选。截止日期分别是 2026-09-15 和 2026-09-20，样例状态也不同。规则将两条来源和原始标题并列展示，留给用户复核。

运行 `python -m scripts.benchmark_title_matching` 可重算 19 对人工标注合成样例的匹配结果。完全一致规则召回 2/8 对正例，加入指定标题变体后召回 6/8。两种规则在 11 对负例上均无误报，检出候选的精确率分别是 2/2 和 6/6。两对未检出的正例也保留在报告中，方便检查扩展规则会增加哪些覆盖范围。这组数字仅描述合成样例上的规则行为。

## 本地运行

推荐 Python 3.12。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit_app.py
```

打开终端中显示的本地地址。默认会读取 `data/sample_jobs.csv`；即使没有 `.env`、数据库或外部 API，页面也应正常运行。

可选的后端测试：

```powershell
pytest -q
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

使用 `python -m pytest -q tests/test_public_demo.py` 复核样例准入、去重、候选分组和 Streamlit 页面。

## 公开样例与数据原则

- `data/sample_jobs.csv` 是结构化脱敏样例，企业名和岗位内容不对应真实招聘；
- 样例通过 `is_sample=true` 和 `verification_status=sample_only` 明确标识；
- 公开来源链接只是招聘入口参考，不代表存在对应岗位；
- 网络抓取默认关闭，不绕过登录、验证码、robots.txt 或访问限制；
- `data/raw/`、`data/private/`、数据库、日志、Cookie 和 Session 不进入版本库。

## Streamlit Community Cloud

部署配置：

- Repository：当前公开 GitHub 仓库
- Branch：`main`
- Main file path：`streamlit_app.py`
- Secrets：无需配置

## 隐私与免责声明

公开版本不包含个人投递记录、联系方式、账号凭证、私有数据库或招聘网站原始文件。安全审计记录见 [docs/SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md)。

**本项目仅聚合公开招聘信息，用于个人学习与求职信息管理。岗位状态和要求以企业官方招聘页面为准。**

## 当前限制

- 当前公开 Demo 展示脱敏样例，不宣称已覆盖任何公司或真实岗位；
- 通用解析器不能适配所有动态招聘网站，来源需逐个验证；
- 招聘阶段和专业限制仍需人工抽查；
- 在形成真实、可复现的 benchmark 前，不发布效果或覆盖率结论。

## 迭代记录与后续规划

- **MVP：** 建立来源配置、基础采集接口、清洗与统一字段；
- **规则化：** 增加毕业年份、地区、岗位方向、招聘阶段、专业限制、去重与变更检测；
- **公开版：** 切换为无需数据库和密钥的脱敏样例模式，增加来源与质量提示；
- **下一步：** 建立逐来源解析测试、异常告警、核验时间与状态变更日志；只有在获得合规、真实、可复现的数据后，才评估搜索耗时或遗漏率。
