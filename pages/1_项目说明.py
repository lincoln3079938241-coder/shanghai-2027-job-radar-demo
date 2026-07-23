import streamlit as st

from public_demo.ui import inject_styles, render_disclaimer


st.set_page_config(page_title="项目说明 · 2027届秋招岗位雷达", page_icon="📘", layout="wide")
inject_styles()

st.markdown('<span class="portfolio-kicker">AI 产品经理作品集项目 · 项目说明</span>', unsafe_allow_html=True)
st.title("项目说明")
st.caption("本页说明公开 Demo 的产品判断、数据边界与工程实现，不包含虚构成效或不可复现结论。")

st.header("用户痛点")
st.write(
    "校招信息分散在企业官网、公共就业服务网站和高校就业网站；同一岗位常被重复转载，开放状态、毕业年份、地点和专业限制也缺少统一表达。求职者需要反复搜索并手工比对，容易遗漏或误判。"
)

st.header("产品目标")
st.write(
    "把公开招聘入口中的岗位线索转为可追溯、可筛选、可复核的结构化记录，优先服务关注上海、苏州、无锡的 2027 届校招生。产品强调信息整理和规则校验，不替代企业官方招聘页面。"
)

st.header("核心功能")
st.markdown(
    """
- 多来源公开招聘入口配置与采集框架；
- 文本清洗、统一字段、内容哈希和岗位去重；
- 上海、苏州、无锡地区筛选；
- 企业类型、岗位方向、招聘阶段和专业限制筛选；
- 来源、样例更新时间、验证状态与质量提示；
- 数据库或外部接口缺失时自动使用脱敏样例。
"""
)

st.header("产品流程")
st.code(
    "公开招聘入口 → 合规抓取/人工导入 → 字段清洗与标准化 → 去重 → 规则分类与校验 → 结构化筛选 → 质量提示与来源回查",
    language=None,
)

st.header("数据来源原则")
st.markdown(
    """
- 只处理无需登录即可访问的公开招聘入口；
- 优先采用企业官网、政府公共就业服务和高校就业网站；
- 遵守 robots.txt、访问频率限制和网站条款，不绕过验证码或登录；
- 不公开 Cookie、Session、个人投递记录或招聘网站原始数据；
- 样例数据必须显式标记，不把样例岗位当作真实在招岗位。
"""
)

st.header("隐私与免责声明")
st.write(
    "公开版本不需要密钥，不包含私人数据库、账号凭证、个人联系方式或投递记录。数据导出也仅包含当前页面的脱敏样例字段。"
)
render_disclaimer()

st.header("技术架构")
st.markdown(
    """
- **展示层：** Streamlit + pandas；
- **服务层：** FastAPI（保留的原始 API 能力）；
- **数据层：** SQLAlchemy，默认可使用本地 SQLite；
- **采集层：** requests、BeautifulSoup、tenacity 与可扩展 Crawler 接口；
- **规则层：** 毕业年份、地点、岗位方向、来源验证、去重与变更检测；
- **自动化：** GitHub Actions 测试流程；公开 Demo 默认不启用网络抓取。
"""
)

st.header("当前限制和后续规划")
st.markdown(
    """
- 当前公开页面展示脱敏样例，不宣称已覆盖任何特定公司或真实岗位；
- 通用 HTML 解析器无法适配所有动态招聘站点，需要按来源逐个验证；
- 招聘阶段、专业限制等规则仍需人工抽查；
- 后续计划是建立可复现的来源适配测试、异常告警和真实公开数据更新记录；
- 在形成真实 benchmark 前，不发布成功率或覆盖率结论。
"""
)
