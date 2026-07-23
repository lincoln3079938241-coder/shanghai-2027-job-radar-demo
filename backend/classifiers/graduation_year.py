from dataclasses import dataclass
import re


@dataclass(frozen=True)
class GraduationResult:
    graduation_year: int | None
    confidence: float
    evidence_text: str


class GraduationYearClassifier:
    explicit_patterns = [
        r"2027\s*届",
        r"27\s*届",
        r"2027\s*年\s*毕业",
        r"海内外\s*2027\s*届",
        r"2026\s*年\s*9\s*月\s*[至\-~到]\s*2027\s*年\s*8\s*月\s*毕业",
    ]
    negative_patterns = [r"2026\s*届", r"2028\s*届", r"不接受\s*2027", r"非\s*2027\s*届"]

    def classify(self, fields: dict[str, str | None]) -> GraduationResult:
        text = " ".join(str(fields.get(key) or "") for key in ["program_name", "job_title", "job_description", "job_requirements", "page_context"])
        for pattern in self.negative_patterns:
            match = re.search(pattern, text, re.I)
            if match:
                return GraduationResult(None, 0.1, match.group(0))
        for pattern in self.explicit_patterns:
            match = re.search(pattern, text, re.I)
            if match:
                confidence = 0.95 if "program_name" in fields and re.search(pattern, fields.get("program_name") or "", re.I) else 0.85
                return GraduationResult(2027, confidence, match.group(0))
        if re.search(r"应届|校园招聘|校招", text):
            return GraduationResult(None, 0.45, "出现应届/校招但未明确年份")
        return GraduationResult(None, 0.0, "未发现毕业年份证据")
