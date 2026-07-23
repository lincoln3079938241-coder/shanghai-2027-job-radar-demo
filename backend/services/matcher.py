from dataclasses import dataclass
import yaml


@dataclass(frozen=True)
class MatchScore:
    total_score: int
    location_score: int
    direction_score: int
    skill_score: int
    qualification_score: int
    industry_score: int
    explanation: str
    missing_requirements: list[str]


class MatchScoringService:
    def __init__(self, profile: dict | None = None):
        self.profile = profile or {
            "target_cities": {"上海": 35, "苏州": 28, "无锡": 24},
            "target_directions": ["数据分析", "商业分析", "策略分析", "供应链分析", "运营分析", "数字化产品", "风控策略"],
            "skills": ["Python", "SQL", "Tableau", "Excel", "pandas", "数据可视化", "预测建模", "机器学习", "供应链", "物流", "自动化"],
            "industries": ["互联网", "半导体", "汽车", "金融", "快消", "制造业", "咨询"],
        }

    @classmethod
    def from_yaml(cls, path: str):
        with open(path, "r", encoding="utf-8") as f:
            return cls(yaml.safe_load(f) or {})

    def score(self, job: dict) -> MatchScore:
        location = str(job.get("location_city") or job.get("locations_raw") or "")
        category = str(job.get("job_category") or "")
        text = " ".join(str(job.get(k) or "") for k in ["job_title", "job_description", "job_requirements", "major_requirement"])
        industry = str(job.get("industry") or "")

        location_score = max((score for city, score in self.profile["target_cities"].items() if city in location), default=5)
        direction_score = 25 if any(direction in category or direction in text for direction in self.profile["target_directions"]) else 5
        matched_skills = [skill for skill in self.profile["skills"] if skill.lower() in text.lower()]
        skill_score = min(20, len(matched_skills) * 4)
        industry_score = 10 if any(item in industry for item in self.profile["industries"]) else 3
        qualification_score = 10
        penalties: list[str] = []
        if "三年以上" in text or "3年以上" in text:
            qualification_score -= 8
            penalties.append("要求三年以上经验")
        if "销售" in category and "分析" not in text:
            direction_score = max(0, direction_score - 12)
            penalties.append("偏纯销售")
        if "不接受2027" in text:
            qualification_score = 0
            penalties.append("明确不接受2027届")

        total = max(0, min(100, location_score + direction_score + skill_score + qualification_score + industry_score))
        explanation = f"地点{location_score}，方向{direction_score}，技能命中{len(matched_skills)}项，行业{industry_score}。"
        return MatchScore(total, location_score, direction_score, skill_score, qualification_score, industry_score, explanation, penalties)
