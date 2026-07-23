from dataclasses import dataclass


@dataclass(frozen=True)
class JobTypeResult:
    category: str
    confidence: float
    evidence_text: str


class JobTypeClassifier:
    keyword_map = {
        "数据分析": ["数据分析", "data analyst", "BI", "SQL", "Tableau", "pandas"],
        "商业分析": ["商业分析", "business analyst", "经营指标"],
        "策略分析": ["策略", "战略", "策略分析"],
        "经营分析": ["经营分析", "经营管理"],
        "运营分析": ["运营分析", "用户运营", "业务运营"],
        "供应链分析": ["供应链分析", "供应链计划", "S&OP"],
        "物流": ["物流", "仓储", "配送"],
        "数字化产品": ["数字化产品", "数字化转型"],
        "产品经理": ["产品经理", "产品运营", "product manager"],
        "风控策略": ["风控", "风险策略", "信贷策略"],
        "金融分析": ["金融分析", "投研", "行业研究"],
        "咨询": ["咨询", "顾问", "consultant"],
        "市场分析": ["市场分析", "消费者洞察"],
        "软件开发": ["软件开发", "后端", "前端", "Java", "Go", "Python开发"],
        "算法": ["算法", "机器学习", "深度学习"],
        "销售": ["销售", "客户经理", "大客户"],
    }

    def classify(self, fields: dict[str, str | None]) -> JobTypeResult:
        text = " ".join(str(value or "") for value in fields.values()).lower()
        for category, keywords in self.keyword_map.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    return JobTypeResult(category, 0.82, keyword)
        return JobTypeResult("其他", 0.2, "未命中已配置关键词")
