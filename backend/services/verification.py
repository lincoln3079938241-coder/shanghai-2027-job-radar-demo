from dataclasses import dataclass


@dataclass(frozen=True)
class VerificationResult:
    score: int
    status: str
    reason: str


class OfficialVerificationService:
    source_scores = {
        "company_official": 100,
        "government": 85,
        "university": 85,
        "aggregator": 60,
        "manual_submission": 40,
        "unknown": 20,
    }

    def score_source(self, source_type: str | None, official_level: int | None = None, has_exact_official_job: bool = False) -> VerificationResult:
        if has_exact_official_job:
            return VerificationResult(100, "official_confirmed", "公司官方招聘官网具体岗位")
        if official_level and official_level >= 90:
            return VerificationResult(90, "official_program_confirmed", "公司官方招聘公告")
        score = self.source_scores.get(source_type or "unknown", 20)
        if score >= 85:
            return VerificationResult(score, "official_program_confirmed", "政府或高校就业网引用官方公告")
        if score >= 60:
            return VerificationResult(score, "third_party_only", "可靠聚合平台线索")
        if score >= 40:
            return VerificationResult(score, "pending_verification", "用户提交线索，等待人工审核")
        return VerificationResult(score, "verification_failed", "无法验证的第三方线索")
